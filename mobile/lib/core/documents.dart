// Read the files staff bring (text, CSV, Excel, Word, PDF) as text.
// A port of the reading half of the desktop app's encryptra/core/documents.py.

import 'dart:convert';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:archive/archive.dart';
import 'package:xml/xml.dart';

import 'masking.dart';

const textTypes = {'txt', 'md'}, tableTypes = {'csv', 'xlsx'}, wordTypes = {'docx'}, pdfTypes = {'pdf'};
final supportedTypes = {...textTypes, ...tableTypes, ...wordTypes, ...pdfTypes};
const maxOpenMb = 50; // same as the desktop app: keeps the review screen responsive

String extensionOf(String name) => name.contains('.') ? name.split('.').last.toLowerCase() : '';

class FileReadError implements Exception {
  final String message;
  FileReadError(this.message);
  @override
  String toString() => message;
}

// ---- Plain text ------------------------------------------------------------
String readText(Uint8List raw) {
  if (raw.length >= 2 && (raw[0] == 0xFF && raw[1] == 0xFE || raw[0] == 0xFE && raw[1] == 0xFF)) {
    final le = raw[0] == 0xFF;
    final units = [for (var i = 2; i + 1 < raw.length; i += 2) le ? raw[i] | raw[i + 1] << 8 : raw[i] << 8 | raw[i + 1]];
    return String.fromCharCodes(units);
  }
  final start = raw.length >= 3 && raw[0] == 0xEF && raw[1] == 0xBB && raw[2] == 0xBF ? 3 : 0;
  try {
    return utf8.decode(raw.sublist(start));
  } on FormatException {
    return latin1.decode(raw); // ponytail: latin-1 stands in for Windows-1252; only “smart quotes” differ
  }
}

// ---- Tables -----------------------------------------------------------------
const hide = 'hide', scan = 'scan', keep = 'keep'; // column roles, as on the desktop

const _headerHints = [
  (r'name|beneficiary|client|surname|first|last|guardian|parent|spouse|contact person', 'PERSON'),
  (r'phone|mobile|tel|whatsapp|gsm', 'PHONE'),
  (r'e-?mail', 'EMAIL'),
  (r'address|location|village|camp|shelter|lga|ward|town|city|street|house', 'PLACE'),
  (r'\bnin\b|bvn|passport|national id|id ?(no|number)|card', 'ID'),
  (r'account|iban|nuban', 'ACCOUNT'),
  (r'birth|dob', 'DATE'),
  (r'religion|faith|ethnic|tribe|diagnos|health|medical|disabilit|hiv|condition|illness|treatment|'
      r'sexual|orientation|gbv|incident|criminal|conviction|asylum|immigration|biometric|fingerprint', 'SENSITIVE'),
  (r'card no|card number|pan\b', 'CARD'),
  (r'plate|vehicle|car reg', 'VEHICLE'),
  (r'gps|coordinates|latitude|longitude|lat\b|lng\b|lon\b', 'PLACE'),
  (r'facebook|twitter|instagram|tiktok|handle|social|website|url|\bip\b', 'ONLINE'),
];
const _scanHints = r'note|message|comment|description|story|narrative|details|remarks|summary|complaint|request';

class Column {
  final String name, role, kind;
  const Column(this.name, this.role, this.kind);
}

class Table {
  final List<String> headers;
  final List<List<String>> rows;
  late final List<Column> columns = [
    for (var i = 0; i < headers.length; i++) suggestColumn(headers[i], [for (final r in rows) r[i]]),
  ];
  Table(this.headers, this.rows);
}

/// Headings from the first row, every row padded to the same width, empty rows dropped.
Table tableFromGrid(List<List<String>> grid, String name) {
  grid = grid.where((r) => r.any((c) => c.trim().isNotEmpty)).toList();
  if (grid.isEmpty) throw FileReadError('$name is empty.');
  final width = grid.map((r) => r.length).reduce((a, b) => a > b ? a : b);
  List<String> pad(List<String> r) => [...r, for (var i = r.length; i < width; i++) ''];
  final first = pad(grid.first);
  return Table([for (var i = 0; i < width; i++) first[i].trim().isEmpty ? 'Column ${i + 1}' : first[i].trim()],
      [for (final r in grid.skip(1)) pad(r)]);
}

/// Guess what a column holds from its heading, then from its contents.
Column suggestColumn(String header, List<String> values) {
  final h = header.toLowerCase();
  for (final (pattern, kind) in _headerHints) {
    if (RegExp(pattern).hasMatch(h)) return Column(header, hide, kind);
  }
  final sample = values.take(200).where((v) => v.trim().isNotEmpty).toList();
  if (sample.isNotEmpty) {
    final probe = Detector(suggestNames: false);
    final hits = <String, int>{};
    for (final v in sample) {
      for (final d in probe.find(v)) {
        if (d.end - d.start >= v.trim().length - 2) hits[d.kind] = (hits[d.kind] ?? 0) + 1;
      }
    }
    if (hits.isNotEmpty) {
      final best = hits.entries.reduce((a, b) => b.value > a.value ? b : a);
      if (best.value >= sample.length / 2) return Column(header, hide, best.key);
    }
    final avg = sample.fold<int>(0, (n, v) => n + v.length) / sample.length;
    if (RegExp(_scanHints).hasMatch(h) || avg > 40) return Column(header, scan, 'OTHER');
  }
  return Column(header, keep, 'OTHER');
}

const rareBelow = 3; // a mix of details shared by fewer people than this can single someone out

/// Rows still one of a kind once names are hidden, judged by the short columns left visible
/// (age, sex, ward...). Returns how many, and the columns that make them stand out most.
/// ponytail: a plain count of matching rows (k-anonymity, k=3), the same as the desktop app.
(int, List<String>) rareRows(Table t) {
  final cols = [
    for (var i = 0; i < t.columns.length; i++)
      if (t.columns[i].role == keep && t.rows.isNotEmpty && t.rows.fold<int>(0, (n, r) => n + r[i].length) / t.rows.length <= 30) i,
  ];
  if (cols.isEmpty) return (0, <String>[]);
  String key(List<String> r) => [for (final i in cols) r[i].split(RegExp(r'\s+')).where((w) => w.isNotEmpty).join(' ').toLowerCase()].join('\u0000');
  final counts = <String, int>{};
  for (final r in t.rows) {
    counts[key(r)] = (counts[key(r)] ?? 0) + 1;
  }
  final rare = t.rows.where((r) => counts[key(r)]! < rareBelow).length;
  int spread(int i) => {for (final r in t.rows) r[i].trim().toLowerCase()}.length;
  final top = [...cols]..sort((a, b) => spread(b).compareTo(spread(a)));
  return (rare, [for (final i in top.take(3)) t.headers[i]]);
}

/// Every value in a hidden column, to be hidden wherever it appears, including in notes.
Map<String, String> knownTerms(Table t) => {
      for (var i = 0; i < t.columns.length; i++)
        if (t.columns[i].role == hide)
          for (final r in t.rows)
            if (r[i].trim().isNotEmpty) r[i]: t.columns[i].kind,
    };

String tableToText(Table t) {
  String cell(String v) => RegExp(r'[",\r\n]').hasMatch(v) ? '"${v.replaceAll('"', '""')}"' : v;
  return [for (final r in [t.headers, ...t.rows]) r.map(cell).join(',')].join('\n');
}

List<List<String>> parseCsv(String text) {
  final firstLine = text.split('\n').first;
  final delim = [',', ';', '\t', '|'].reduce((a, b) => b.allMatches(firstLine).length > a.allMatches(firstLine).length ? b : a);
  final rows = <List<String>>[];
  var row = <String>[], cell = StringBuffer();
  var quoted = false;
  for (var i = 0; i < text.length; i++) {
    final c = text[i];
    if (quoted) {
      if (c == '"' && i + 1 < text.length && text[i + 1] == '"') {
        cell.write('"');
        i++;
      } else if (c == '"') {
        quoted = false;
      } else {
        cell.write(c);
      }
    } else if (c == '"') {
      quoted = true;
    } else if (c == delim) {
      row.add('$cell');
      cell = StringBuffer();
    } else if (c == '\n' || c == '\r') {
      if (c == '\r' && i + 1 < text.length && text[i + 1] == '\n') i++;
      rows.add([...row, '$cell']);
      row = [];
      cell = StringBuffer();
    } else {
      cell.write(c);
    }
  }
  if (cell.isNotEmpty || row.isNotEmpty) rows.add([...row, '$cell']);
  return rows;
}

// ---- Excel ------------------------------------------------------------------
XmlDocument? _xml(Archive zip, String path) {
  final f = zip.findFile(path);
  return f == null ? null : XmlDocument.parse(utf8.decode(f.content));
}

Archive _unzip(Uint8List bytes, String name) {
  try {
    return ZipDecoder().decodeBytes(bytes);
  } on Object {
    throw FileReadError('$name could not be read. It may be damaged, or not really this type of file.');
  }
}

/// Every sheet with something in it, in workbook order, hidden sheets included (as on the desktop).
Map<String, List<List<String>>> readXlsx(Uint8List bytes, String name) {
  final zip = _unzip(bytes, name);
  final book = _xml(zip, 'xl/workbook.xml');
  if (book == null) throw FileReadError('$name is not an Excel workbook.');
  final rels = {
    for (final r in _xml(zip, 'xl/_rels/workbook.xml.rels')?.findAllElements('Relationship') ?? <XmlElement>[])
      r.getAttribute('Id'): r.getAttribute('Target')!,
  };
  final shared = [
    for (final si in _xml(zip, 'xl/sharedStrings.xml')?.findAllElements('si') ?? <XmlElement>[])
      si.findAllElements('t').map((t) => t.innerText).join(),
  ];
  int col(String ref) {
    var n = 0;
    for (final c in ref.toUpperCase().codeUnits.takeWhile((c) => c >= 65 && c <= 90)) {
      n = n * 26 + c - 64;
    }
    return n - 1;
  }

  final sheets = <String, List<List<String>>>{};
  for (final s in book.findAllElements('sheet')) {
    final rid = s.attributes.firstWhere((a) => a.name.local == 'id' && a.name.prefix != null).value;
    var target = rels[rid] ?? '';
    target = target.startsWith('/') ? target.substring(1) : 'xl/$target';
    final grid = <List<String>>[];
    for (final row in _xml(zip, target)?.findAllElements('row') ?? <XmlElement>[]) {
      final cells = <String>[];
      for (final c in row.findElements('c')) {
        final ref = c.getAttribute('r');
        final i = ref == null ? cells.length : col(ref);
        final v = c.getElement('v')?.innerText ?? '';
        final text = switch (c.getAttribute('t')) {
          's' => shared[int.parse(v)],
          'inlineStr' => c.findAllElements('t').map((t) => t.innerText).join(),
          'b' => v == '1' ? 'TRUE' : 'FALSE',
          _ => v, // ponytail: dates come out as Excel day numbers; format them if staff need dates readable
        };
        while (cells.length < i) {
          cells.add('');
        }
        cells.add(text);
      }
      grid.add(cells);
    }
    if (grid.any((r) => r.any((c) => c.trim().isNotEmpty))) sheets[s.getAttribute('name') ?? 'Sheet'] = grid;
  }
  if (sheets.isEmpty) throw FileReadError('$name is empty.');
  return sheets;
}

// ---- Word -------------------------------------------------------------------
/// Paragraphs in reading order, tables included, then headers and footers.
String readDocx(Uint8List bytes, String name) {
  final zip = _unzip(bytes, name);
  final body = _xml(zip, 'word/document.xml');
  if (body == null) throw FileReadError('$name is not a Word document.');
  final parts = [
    body,
    for (final f in zip.files)
      if (RegExp(r'^word/(header|footer)\d*\.xml$').hasMatch(f.name)) XmlDocument.parse(utf8.decode(f.content)),
  ];
  final lines = <String>[];
  for (final doc in parts) {
    for (final p in doc.findAllElements('w:p')) {
      final b = StringBuffer();
      for (final e in p.descendantElements) {
        switch (e.name.qualified) {
          case 'w:t':
            b.write(e.innerText);
          case 'w:tab':
            b.write('\t');
          case 'w:br' || 'w:cr':
            b.write('\n');
        }
      }
      lines.add('$b');
    }
  }
  return lines.join('\n');
}

// ---- PDF --------------------------------------------------------------------
/// Tidy text taken out of a PDF, as the desktop app does.
String cleanPdfText(String text) {
  // PDFs often store "fi" and "fl" as one ligature character, which would hide names like "Rufai".
  const ligatures = {'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'ﬅ': 'st', 'ﬆ': 'st'};
  ligatures.forEach((k, v) => text = text.replaceAll(k, v));
  text = text.replaceAll(RegExp(r'\r\n?'), '\n'); // PDFium ends lines Windows-style
  // Some PDF writers place each word separately, which reads back as tabs: "0803\t555\t1234".
  text = text.replaceAll(RegExp(r'[ \t]+'), ' ');
  // Join a line to the next when the sentence carries on; emails and links stay on their own line.
  return text.replaceAll(RegExp(r'(?<=\S) ?\n(?=[a-z])(?!\S*[@/])'), ' ');
}

/// Off the screen's thread; top-level, so the background job carries only the file's bytes.
Future<String> readDocxInBackground(Uint8List bytes, String name) => Isolate.run(() => readDocx(bytes, name));
Future<Map<String, List<List<String>>>> readXlsxInBackground(Uint8List bytes, String name) =>
    Isolate.run(() => readXlsx(bytes, name));
