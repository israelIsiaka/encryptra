// "Open a file" on Hide and Restore: a Word, PDF, Excel, CSV or text file becomes text, as on the desktop.

import 'package:file_picker/file_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';
import 'package:pdfrx_engine/pdfrx_engine.dart';

import '../core/documents.dart';
import 'common.dart';

class OpenedDocument {
  final String name, text;
  final Map<String, String> known; // values from a table's name, phone... columns: always hidden
  final String? warning; // rows that still stand out with names hidden
  const OpenedDocument(this.name, this.text, {this.known = const {}, this.warning});
}

/// Asks for a file and reads it. Null if the person backed out or the file could not be read (they are told why).
Future<OpenedDocument?> openDocument(BuildContext context) async {
  final picked = await pickFile();
  if (picked == null) return null;
  final (file, name) = picked;
  try {
    final ext = extensionOf(name);
    if (!supportedTypes.contains(ext)) {
      throw FileReadError('$name cannot be opened here. Use a .txt, .docx, .pdf, .csv or .xlsx file. '
          'To lock other files, use Files.');
    }
    if (file.lengthSync() > maxOpenMb * 1024 * 1024) {
      throw FileReadError('$name is larger than $maxOpenMb MB. Split it into smaller files, '
          'or protect it as a whole in Files.');
    }
    final bytes = file.readAsBytesSync();
    if (pdfTypes.contains(ext)) return OpenedDocument(name, await readPdf(file.path, name));
    if (textTypes.contains(ext)) return OpenedDocument(name, readText(bytes));
    if (wordTypes.contains(ext)) return OpenedDocument(name, await readDocxInBackground(bytes, name));

    // A table: CSV, or one sheet of an Excel file.
    var grid = ext == 'csv' ? parseCsv(readText(bytes)) : null;
    if (grid == null) {
      final sheets = await readXlsxInBackground(bytes, name);
      var sheet = sheets.keys.first;
      if (sheets.length > 1) {
        if (!context.mounted) return null;
        final chosen = await _chooseSheet(context, name, sheets.keys.toList());
        if (chosen == null) return null;
        sheet = chosen;
      }
      grid = sheets[sheet]!;
    }
    final table = tableFromGrid(grid, name);
    final (rare, cols) = rareRows(table);
    return OpenedDocument(name, tableToText(table),
        known: knownTerms(table),
        warning: rare == 0
            ? null
            : '${rare == 1 ? '1 of ${table.rows.length} rows is' : '$rare of ${table.rows.length} rows are'} '
                'the only one, or one of very few, with their mix of ${cols.join(', ')}. Someone who knows the '
                'community could still tell who they are. Hide one of these columns, or group the values '
                '(for example ages 30–39) before sharing.');
  } on FileReadError catch (e) {
    if (context.mounted) toast(context, e.message);
    return null;
  } finally {
    await FilePicker.clearTemporaryFiles(); // the picker's copy of the original never stays on the phone
  }
}

Future<String?> _chooseSheet(BuildContext context, String name, List<String> names) => showDialog<String>(
      context: context,
      builder: (d) => SimpleDialog(
        title: const Text('Choose a sheet'),
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 0, 24, 8),
            child: Text('$name has ${names.length} sheets with details in them. The others are left out, '
                'so open the file again for each one you need.'),
          ),
          for (final n in names) SimpleDialogOption(onPressed: () => Navigator.pop(d, n), child: Text(n)),
        ],
      ),
    );

var _pdfiumReady = false;

/// The text of every page. ponytail: no OCR, so a scanned PDF is refused rather than read, as on the desktop.
Future<String> readPdf(String path, String name) async {
  if (!_pdfiumReady) {
    Pdfrx.cacheDirectoryPath ??= (await getTemporaryDirectory()).path;
    await PdfrxEntryFunctions.instance.init();
    _pdfiumReady = true;
  }
  final PdfDocument doc;
  var tries = 0;
  try {
    // Many PDFs are locked only against editing, with an empty password to open them.
    doc = await PdfDocument.openFile(path, passwordProvider: () => tries++ == 0 ? '' : null);
  } on PdfPasswordException {
    throw FileReadError('$name is locked with a password. Open it in a PDF reader, save a copy without the '
        'password, then open that copy here.');
  } on Object {
    throw FileReadError('$name could not be read. It may be damaged.');
  }
  try {
    final pages = <String>[];
    for (final page in doc.pages) {
      pages.add(((await page.loadSearchText(ensureLoaded: true)) ?? '').trim());
    }
    final text = cleanPdfText(pages.join('\n\n'));
    if (text.trim().isEmpty) {
      throw FileReadError('$name has no text this app can read. It may be a scan or a photo of a page. '
          'Hide details in it with Photos, or type the text out.');
    }
    return text;
  } finally {
    await doc.dispose();
  }
}
