import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

import '../core/masking.dart';
import '../core/pii.dart';
import '../core/vault.dart';

// The desktop app's colours, taken from its icon (packaging/icon.svg).
const navy = Color(0xFF123A63);
const paleBlue = Color(0xFFDCE8F5);

ThemeData theme(Brightness b) {
  final dark = b == Brightness.dark;
  final scheme = ColorScheme.fromSeed(
    seedColor: navy,
    brightness: b,
    primary: dark ? paleBlue : navy,
    onPrimary: dark ? navy : Colors.white,
  );
  return ThemeData(
    colorScheme: scheme,
    useMaterial3: true,
    fontFamily: 'Inter', // bundled, so both phones show the same letters (SF is not allowed on Android)
    inputDecorationTheme: const InputDecorationTheme(border: OutlineInputBorder()),
  );
}

void toast(BuildContext context, String message) =>
    ScaffoldMessenger.of(context)..hideCurrentSnackBar()..showSnackBar(SnackBar(content: Text(message)));

/// A folder for files the app makes; they leave the phone only through Save or Share.
Future<Directory> workDir() async {
  final d = Directory('${(await getTemporaryDirectory()).path}/out');
  return d..createSync(recursive: true);
}

/// Offer the finished file: save it where the person chooses, or send it to another app.
Future<void> offerFile(BuildContext context, File file) async {
  final name = file.uri.pathSegments.last;
  await showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (sheet) => SafeArea(
      child: Column(mainAxisSize: MainAxisSize.min, children: [
        ListTile(title: Text(name, style: const TextStyle(fontWeight: FontWeight.w600))),
        ListTile(
          leading: const Icon(Icons.save_alt),
          title: const Text('Save to the phone'),
          onTap: () async {
            Navigator.pop(sheet);
            final saved = await FilePicker.saveFile(fileName: name, bytes: file.readAsBytesSync());
            if (saved != null && context.mounted) toast(context, 'Saved $name');
          },
        ),
        ListTile(
          leading: const Icon(Icons.ios_share),
          title: const Text('Share or open in another app'),
          onTap: () async {
            Navigator.pop(sheet);
            await SharePlus.instance.share(ShareParams(files: [XFile(file.path)]));
          },
        ),
      ]),
    ),
  );
}

/// Pick one file; returns the picker's private copy and the original name, or null if the person backed out.
/// Call [FilePicker.clearTemporaryFiles] when done, so no unprotected copy stays behind.
Future<(File, String)?> pickFile() async {
  final f = await FilePicker.pickFile();
  if (f?.path == null) return null;
  return (File(f!.path!), f.name);
}

/// A detector set up from the same settings the desktop app uses (Settings › Hiding).
Detector settingsDetector(Vault v) {
  final s = v.settings;
  List<String> list(String k) => [for (final x in s[k] as List? ?? []) '$x'];
  final det = Detector(
    never: list('never_hide'),
    patterns: {for (final k in patternKinds) if (!list('off_patterns').contains(k)) k},
    suggestNames: s['suggest_names'] as bool? ?? true,
  );
  for (final term in list('always_hide')) {
    det.addKnown(term, 'OTHER');
  }
  return det;
}

/// The hidden-details record whose codes fill in the most of [text]; the newest wins a tie.
(Entry?, int) bestEntry(String text, List<Entry> entries) {
  Entry? best;
  var bestN = 0;
  final newest = entries.where((e) => e.kind == kindMask).toList()..sort((a, b) => b.created.compareTo(a.created));
  for (final e in newest) {
    final n = restore(text, e.mapping).$2;
    if (n > bestN) (best, bestN) = (e, n);
  }
  return (best, bestN);
}

Widget section(BuildContext context, String title, String hint) => Padding(
      padding: const EdgeInsets.fromLTRB(4, 4, 4, 12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(title, style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700)),
        const SizedBox(height: 4),
        Text(hint, style: TextStyle(color: Theme.of(context).colorScheme.onSurfaceVariant)),
      ]),
    );
