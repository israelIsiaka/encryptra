// Files and vaults must open on both the desktop (Python) and the phone (Dart) app.
import 'dart:convert';
import 'dart:io';

import 'package:encryptra/core/filecrypt.dart';
import 'package:encryptra/core/vault.dart';
import 'package:flutter_test/flutter_test.dart';

const password = 'long enough password';

void main() {
  late Directory dir;
  setUp(() => dir = Directory.systemTemp.createTempSync('encryptra'));
  tearDown(() => dir.deleteSync(recursive: true));

  ProcessResult python(String mode) {
    final r = Process.runSync('python3', ['tool/crypto_fixtures.py', mode, dir.path]);
    if (r.exitCode != 0) fail('python $mode failed:\n${r.stdout}\n${r.stderr}');
    return r;
  }

  test('opens a vault and files made by the desktop app', () {
    python('make');
    final v = Vault(File('${dir.path}/py.vault'));
    expect(() => v.unlock('wrong password!'), throwsA(isA<WrongPassword>()));
    v.unlock(password);
    final key = v.entries.firstWhere((e) => e.kind == kindFile);
    expect(v.entries.last.mapping, {'PERSON_1': 'Musa Bello', 'PHONE_1': '0803 555 1234'});
    for (final name in ['note.txt', 'big.bin', 'empty.txt']) {
      final enc = File('${dir.path}/$name$suffix');
      expect(readKeyId(enc), key.id);
      final out = decryptFile(enc, Directory.systemTemp.createTempSync(), base64.decode(key.secret));
      expect(out.uri.pathSegments.last, name);
      expect(out.readAsBytesSync(), File('${dir.path}/plain/$name').readAsBytesSync());
    }
  });

  test('makes a vault and files the desktop app can open', () {
    final plain = Directory('${dir.path}/dart-plain')..createSync();
    File('${plain.path}/dart-note.txt').writeAsStringSync('Hadiza Ibrahim, 0803 555 1234\n');
    File('${plain.path}/dart-big.bin').writeAsBytesSync(List.generate(chunk * 2 + 5, (i) => i % 241));
    final v = Vault(File('${dir.path}/dart.vault'))..create(password);
    final key = newKey();
    final e = v.add(kindFile, 'dart-note.txt', secret: base64.encode(key));
    v.add(kindMask, 'case note', mapping: {'PERSON_1': 'Hadiza Ibrahim'});
    for (final name in ['dart-note.txt', 'dart-big.bin']) {
      encryptFile(File('${plain.path}/$name'), dir, e.id, key);
    }
    expect(python('check').stdout.toString().trim(), 'ok');
  });

  test('a changed byte or wrong key is refused', () {
    final src = File('${dir.path}/a.txt')..writeAsStringSync('secret');
    final key = newKey();
    final enc = encryptFile(src, dir, hex(randomBytes(16)), key);
    expect(() => decryptFile(enc, dir, newKey()), throwsA(isA<DecryptError>()));
    final bytes = enc.readAsBytesSync()..[40] ^= 1;
    enc.writeAsBytesSync(bytes);
    expect(() => decryptFile(enc, dir, key), throwsA(isA<DecryptError>()));
  });

  test('key lines match the desktop format', () {
    final key = newKey(), id = hex(randomBytes(16));
    final (pid, pkey) = parseKey(exportKey(id, key));
    expect(pid, id);
    expect(pkey, key);
    expect(() => parseKey('NOPE:1:2'), throwsFormatException);
  });
}
