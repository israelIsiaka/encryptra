// Full run of the app on a real phone, simulator or emulator:
//   flutter test integration_test -d <device>
// Drives every tab through the real screens. The system file and photo pickers, the
// Share sheet and the face/fingerprint prompt belong to the phone, not the app, so the
// steps behind them (encrypt/decrypt, photo cleaning) are run on the device directly.

import 'dart:convert';
import 'dart:io';

import 'package:encryptra/core/filecrypt.dart';
import 'package:encryptra/core/photos.dart';
import 'package:encryptra/core/vault.dart';
import 'package:encryptra/main.dart';
import 'package:encryptra/ui/open_document.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:integration_test/integration_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';

const pw = 'integration test password';
const note = 'Mrs Hadiza Ibrahim (0803 555 1234, hadiza@example.org) needs clean water in Kano.';

/// Pump until [f] shows up; background isolates need real time to finish.
Future<void> waitFor(WidgetTester t, Finder f, {int seconds = 90}) async {
  final end = DateTime.now().add(Duration(seconds: seconds));
  while (DateTime.now().isBefore(end)) {
    await t.pump(const Duration(milliseconds: 200));
    if (f.evaluate().isNotEmpty) return;
  }
  final shown = find.byType(Text).hitTestable().evaluate().map((e) => (e.widget as Text).data).whereType<String>();
  throw TestFailure('Timed out waiting for $f. On screen: ${shown.join(' | ')}');
}

/// A one-page PDF with [lines] of text, built by hand so the test needs no PDF writer.
String tinyPdf(List<String> lines) {
  final text = [for (final (i, l) in lines.indexed) 'BT /F1 14 Tf 72 ${720 - i * 20} Td ($l) Tj ET'].join('\n');
  final objects = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
    '<< /Length ${text.length} >>\nstream\n$text\nendstream',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
  ];
  final out = StringBuffer('%PDF-1.4\n');
  final offsets = <int>[];
  for (final (i, o) in objects.indexed) {
    offsets.add(out.length);
    out.write('${i + 1} 0 obj\n$o\nendobj\n');
  }
  final xref = out.length;
  out.write('xref\n0 ${objects.length + 1}\n0000000000 65535 f \n');
  for (final o in offsets) {
    out.write('${o.toString().padLeft(10, '0')} 00000 n \n');
  }
  out.write('trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n$xref\n%%EOF\n');
  return '$out';
}

Future<void> tab(WidgetTester t, String label) async {
  await t.tap(find.descendant(of: find.byType(NavigationBar), matching: find.text(label)));
  await t.pumpAndSettle();
}

/// The text field on the tab that is showing (the others stay built behind it).
Finder visibleField() => find.byType(TextField).hitTestable();

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('every tab, end to end', (t) async {
    final dir = await Directory((await getTemporaryDirectory()).path).createTemp('it');
    final vault = Vault(File('${dir.path}/keys.vault'));
    await t.pumpWidget(EncryptraApp(vault: vault));
    await t.pumpAndSettle();

    // ---- Create password: the checks, then the real thing
    final fields = find.byType(TextField);
    await t.enterText(fields.at(0), 'short');
    await t.enterText(fields.at(1), 'short');
    await t.tap(find.text('Create password'));
    await t.pump();
    expect(find.text('Use at least 10 characters.'), findsOneWidget);

    await t.enterText(fields.at(0), pw);
    await t.enterText(fields.at(1), '${pw}x');
    await t.tap(find.text('Create password'));
    await t.pump();
    expect(find.text('The two passwords are not the same.'), findsOneWidget);

    await t.enterText(fields.at(1), pw);
    await t.tap(find.text('Create password'));
    await waitFor(t, find.text('Unlock with face or fingerprint?'));
    await t.tap(find.text('Not now'));
    await waitFor(t, find.text('Hide details'));
    expect(vault.unlocked, isTrue);

    // ---- Hide
    await t.enterText(visibleField(), note);
    await t.pump();
    await t.tap(find.text('Find details'));
    await t.pumpAndSettle();
    for (final s in ['Hadiza Ibrahim', '0803 555 1234', 'hadiza@example.org']) {
      expect(find.text(s), findsOneWidget, reason: 'should be listed: $s');
    }
    String safe() => t.widget<SelectableText>(find.byType(SelectableText).hitTestable()).data!;
    expect(safe(), isNot(contains('hadiza@example.org')));

    // Untick the email: it must then stay in the safe version.
    await t.tap(find.text('hadiza@example.org'));
    await t.pump();
    expect(safe(), contains('hadiza@example.org'));
    expect(safe(), isNot(contains('Hadiza Ibrahim')));
    expect(safe(), isNot(contains('0803')));
    final safeText = safe();

    await t.scrollUntilVisible(find.text('Copy safe version'), 200, scrollable: find.byType(Scrollable).first);
    await t.tap(find.text('Copy safe version'));
    await t.pumpAndSettle();
    expect((await Clipboard.getData(Clipboard.kTextPlain))?.text, safeText);
    final masks = vault.entries.where((e) => e.kind == kindMask).toList();
    expect(masks, hasLength(1));
    final mapping = masks.single.mapping;
    final person = mapping.entries.firstWhere((e) => e.value == 'Hadiza Ibrahim').key;
    final phone = mapping.entries.firstWhere((e) => e.value == '0803 555 1234').key;

    // ---- Restore: an "AI reply" that uses the codes comes back with the real details
    await tab(t, 'Restore');
    await t.enterText(visibleField(), 'Please call [$person] on [$phone] today.');
    await t.pump();
    final restored = t.widget<SelectableText>(find.byType(SelectableText).hitTestable()).data!;
    expect(restored, 'Please call Hadiza Ibrahim on 0803 555 1234 today.');
    expect(find.textContaining('Filled in 2 details'), findsOneWidget);
    await t.enterText(visibleField(), 'A reply with no codes at all.');
    await t.pump();
    expect(find.text('No codes from your hidden notes were found in this reply.'), findsOneWidget);

    // ---- Open a file: the PDF engine loads on this phone and reads what the desktop reads
    expect(find.text('Open a Word, PDF, Excel, CSV or text file'), findsOneWidget);
    final pdf = File('${dir.path}/reply.pdf')..writeAsStringSync(tinyPdf(['Please call Hadiza Ibrahim on', '0803 555 1234 today.']));
    expect(await readPdf(pdf.path, 'reply.pdf'), 'Please call Hadiza Ibrahim on\n0803 555 1234 today.');

    // ---- Files: the screen, then the encrypt/open steps behind the system file picker
    await tab(t, 'Files');
    expect(find.text('Protect a file'), findsOneWidget);
    expect(find.text('Open a protected file'), findsOneWidget);

    final big = Uint8List.fromList(List.generate(2 * 1024 * 1024 + 321, (i) => (i * 31 + 7) & 0xff));
    final src = File('${dir.path}/report.pdf')..writeAsBytesSync(big);
    final key = newKey(), id = hex(randomBytes(16));
    final locked = await encryptFileInBackground(src, dir, id, key, name: 'report.pdf');
    expect(locked.path, endsWith('.encryptra'));
    expect(readKeyId(locked), id);
    vault.add(kindFile, 'report.pdf', id: id, secret: base64.encode(key));
    final outDir = await Directory('${dir.path}/out').create();
    final opened = await decryptFileInBackground(locked, outDir, base64.decode(vault.get(id)!.secret));
    expect(opened.uri.pathSegments.last, 'report.pdf');
    expect(opened.readAsBytesSync(), big);
    await expectLater(decryptFileInBackground(locked, outDir, newKey()), throwsA(isA<DecryptError>()));

    // ---- Photos: the screen, then the cleaning step behind the photo picker
    await tab(t, 'Photos');
    expect(find.text('Choose photo'), findsOneWidget);
    expect(find.text('Take photo'), findsOneWidget);

    final photo = img.Image(width: 120, height: 90);
    for (final p in photo) {
      p.setRgb(p.x * 2, p.y * 2, (p.x * p.y) & 0xff);
    }
    photo.exif.imageIfd['Make'] = 'PhoneMaker';
    photo.exif.imageIfd['Model'] = 'Model X';
    final jpg = img.encodeJpg(photo);
    expect(latin1.decode(jpg, allowInvalid: true), contains('PhoneMaker'));
    final safePhoto = await saveSafeCopyInBackground(jpg, 'IMG_0001.jpg', dir, [(0, 0, 60, 45)]);
    expect(safePhoto.uri.pathSegments.last, 'IMG_0001 (safe).jpg');
    final cleanBytes = safePhoto.readAsBytesSync();
    final cleanText = latin1.decode(cleanBytes, allowInvalid: true);
    expect(cleanText, isNot(contains('PhoneMaker')));
    expect(cleanText, isNot(contains('Exif')));
    final clean = img.decodeJpg(cleanBytes)!;
    expect((clean.width, clean.height), (120, 90));

    // ---- Keys: list, add a key line from someone else, delete, lock and unlock
    await tab(t, 'Keys');
    expect(find.text('report.pdf'), findsOneWidget);
    expect(find.textContaining('Hidden details'), findsOneWidget);

    final otherKey = newKey(), otherId = hex(randomBytes(16));
    await t.tap(find.text('Add a key'));
    await t.pumpAndSettle();
    await t.enterText(find.byType(TextField).last, exportKey(otherId, otherKey));
    await t.tap(find.text('Add'));
    await t.pumpAndSettle();
    expect(base64.decode(vault.get(otherId)!.secret), otherKey);
    expect(find.text('Added key'), findsOneWidget);

    await t.tap(find.text('Added key'));
    await t.pumpAndSettle();
    await t.tap(find.text('Delete'));
    await t.pumpAndSettle();
    await t.tap(find.widgetWithText(FilledButton, 'Delete'));
    await t.pumpAndSettle();
    expect(vault.get(otherId), isNull);
    expect(find.text('Added key'), findsNothing);

    // Search by file name
    await t.enterText(visibleField(), 'report');
    await t.pump();
    expect(find.text('report.pdf'), findsOneWidget);
    expect(find.textContaining('Hidden details'), findsNothing);
    await t.enterText(visibleField(), '');
    await t.pump();

    await t.tap(find.text('Lock now'));
    await t.pumpAndSettle();
    expect(vault.unlocked, isFalse);
    expect(find.text('Enter your master password.'), findsOneWidget);

    await t.enterText(find.byType(TextField), 'not the password at all');
    await t.tap(find.text('Unlock'));
    await waitFor(t, find.text('That password does not open this vault.'));

    await t.enterText(find.byType(TextField), pw);
    await t.tap(find.text('Unlock'));
    await waitFor(t, find.text('Keys'));
    expect(vault.unlocked, isTrue);

    // Everything was saved to disk, not just kept in memory.
    final fromDisk = Vault(vault.file);
    final outer = Vault.readOuter(fromDisk.file);
    fromDisk.openWith(outer, await Vault.keyForInBackground(outer, pw));
    expect(fromDisk.entries.map((e) => e.kind).toSet(), {kindFile, kindMask});

    await dir.delete(recursive: true);
  });
}
