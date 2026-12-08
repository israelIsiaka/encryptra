// Drives the real screens. The core tests call functions directly, which missed a crash:
// a background job started from inside a screen tried to carry the whole screen with it.

import 'dart:io';

import 'package:encryptra/core/vault.dart';
import 'package:encryptra/main.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  testWidgets('create a password, then hide details in a note', (tester) async {
    final dir = Directory.systemTemp.createTempSync('encryptra-app');
    addTearDown(() => dir.deleteSync(recursive: true));
    final vault = Vault(File('${dir.path}/keys.vault'));
    await tester.pumpWidget(EncryptraApp(vault: vault));

    final fields = find.byType(TextField);
    await tester.enterText(fields.at(0), 'long enough password');
    await tester.enterText(fields.at(1), 'long enough password');
    await tester.tap(find.text('Create password'));
    // The password check runs on a background isolate, so give it real time.
    await tester.runAsync(() async {
      for (var i = 0; i < 300 && !vault.unlocked; i++) {
        await Future<void>.delayed(const Duration(milliseconds: 100));
      }
    });
    await tester.pump(const Duration(milliseconds: 500)); // the busy spinner never settles behind the dialog
    expect(find.text('Unlock with face or fingerprint?'), findsOneWidget); // offered right after the password is made
    await tester.tap(find.text('Not now'));
    await tester.pumpAndSettle();
    expect(vault.unlocked, isTrue);
    expect(vault.file.existsSync(), isTrue);

    await tester.enterText(find.byType(TextField), 'Mrs Hadiza Ibrahim (0803 555 1234) needs clean water.');
    await tester.pump();
    await tester.tap(find.text('Find details'));
    await tester.pumpAndSettle();
    expect(find.text('0803 555 1234'), findsOneWidget); // listed for review
    await tester.scrollUntilVisible(find.byType(SelectableText), 200, scrollable: find.byType(Scrollable).first);
    final safe = tester.widget<SelectableText>(find.byType(SelectableText)).data!;
    expect(safe, contains('[PERSON_1]'));
    expect(safe, isNot(contains('0803')));
    expect(safe, isNot(contains('Hadiza')));
  });
}
