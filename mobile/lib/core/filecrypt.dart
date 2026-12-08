// Encrypt any file with its own key (AES-256-GCM), in records so large files work.
// Byte-for-byte the same format as the desktop app's encryptra/core/filecrypt.py:
//
//   magic   "ECR1"          4 bytes
//   key id  16 bytes        which vault entry holds the key
//   prefix  8 random bytes  nonce = prefix + 4-byte record number
//   records [4-byte big-endian length][ciphertext + 16-byte tag] ...
//
// Record 0 holds the original file name; the rest hold the contents. Each record's
// associated data is header + record number + last-record flag.

import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:math';
import 'dart:typed_data';

import 'package:pointycastle/export.dart';

const magic = [0x45, 0x43, 0x52, 0x31]; // "ECR1"
const suffix = '.encryptra';
const chunk = 1024 * 1024;
const headerLen = 4 + 16 + 8;

class DecryptError implements Exception {
  final String message;
  DecryptError(this.message);
  @override
  String toString() => message;
}

final _rng = Random.secure();

Uint8List randomBytes(int n) => Uint8List.fromList(List.generate(n, (_) => _rng.nextInt(256)));

Uint8List newKey() => randomBytes(32);

String hex(List<int> b) => b.map((x) => x.toRadixString(16).padLeft(2, '0')).join();

Uint8List unhex(String s) {
  if (s.length.isOdd || !RegExp(r'^[0-9a-fA-F]*$').hasMatch(s)) throw const FormatException('not hex');
  return Uint8List.fromList([for (var i = 0; i < s.length; i += 2) int.parse(s.substring(i, i + 2), radix: 16)]);
}

Uint8List _u32(int v) => Uint8List(4)..buffer.asByteData().setUint32(0, v);

Uint8List _cat(List<List<int>> parts) => Uint8List.fromList([for (final p in parts) ...p]);

Uint8List _nonce(Uint8List prefix, int index) => _cat([prefix, _u32(index)]);

Uint8List _aad(Uint8List header, int index, bool last) => _cat([header, _u32(index), [last ? 1 : 0]]);

/// AES-256-GCM, ciphertext followed by the 16-byte tag (same layout as Python's AESGCM).
Uint8List gcm(bool encrypt, Uint8List key, Uint8List nonce, Uint8List data, Uint8List aad) {
  final c = GCMBlockCipher(AESEngine())..init(encrypt, AEADParameters(KeyParameter(key), 128, nonce, aad));
  try {
    return c.process(data);
  } on InvalidCipherTextException {
    throw DecryptError('The key does not match, or the file was changed after it was encrypted.');
  }
}

String readKeyId(File f) {
  final raf = f.openSync();
  try {
    final header = raf.readSync(headerLen);
    if (header.length < headerLen || !_isMagic(header)) throw DecryptError('This is not a file encrypted by Encryptra.');
    return hex(header.sublist(4, 20));
  } finally {
    raf.closeSync();
  }
}

bool _isMagic(List<int> h) => h[0] == magic[0] && h[1] == magic[1] && h[2] == magic[2] && h[3] == magic[3];

/// Never overwrite: report.pdf -> report (2).pdf.
File freePath(File f) {
  if (!f.existsSync()) return f;
  final dir = f.parent.path, name = f.uri.pathSegments.last;
  final dot = name.lastIndexOf('.');
  final stem = dot > 0 ? name.substring(0, dot) : name, ext = dot > 0 ? name.substring(dot) : '';
  for (var n = 2;; n++) {
    final c = File('$dir/$stem ($n)$ext');
    if (!c.existsSync()) return c;
  }
}

// Background versions. Top-level on purpose: a closure made inside a widget would drag the widget along.
Future<File> encryptFileInBackground(File src, Directory outDir, String keyId, Uint8List key, {String? name}) =>
    Isolate.run(() => encryptFile(src, outDir, keyId, key, name: name));
Future<File> decryptFileInBackground(File src, Directory outDir, Uint8List key) =>
    Isolate.run(() => decryptFile(src, outDir, key));

File encryptFile(File src, Directory outDir, String keyId, Uint8List key, {String? name}) {
  name ??= src.uri.pathSegments.last;
  final out = freePath(File('${outDir.path}/$name$suffix'));
  final header = _cat([magic, unhex(keyId), randomBytes(8)]);
  final prefix = header.sublist(20);
  final tmp = File('${out.path}.part');
  final fin = src.openSync(), fout = tmp.openSync(mode: FileMode.write);
  try {
    fout.writeFromSync(header);
    void put(int index, Uint8List data, bool last) {
      final sealed = gcm(true, key, _nonce(prefix, index), data, _aad(header, index, last));
      fout.writeFromSync(_u32(sealed.length));
      fout.writeFromSync(sealed);
    }

    put(0, utf8.encode(jsonEncode({'name': name})), false);
    var index = 1, data = fin.readSync(chunk);
    while (true) {
      final following = fin.readSync(chunk);
      put(index, data, following.isEmpty);
      if (following.isEmpty) break;
      index++;
      data = following;
    }
    fout.closeSync();
    tmp.renameSync(out.path);
    return out;
  } finally {
    fin.closeSync();
    try {
      fout.closeSync();
    } on FileSystemException {/* already closed */}
    if (tmp.existsSync()) tmp.deleteSync();
  }
}

File decryptFile(File src, Directory outDir, Uint8List key) {
  final fin = src.openSync();
  final total = fin.lengthSync();
  try {
    final header = fin.readSync(headerLen);
    if (header.length < headerLen || !_isMagic(header)) throw DecryptError('This is not a file encrypted by Encryptra.');
    final prefix = header.sublist(20);

    (Uint8List, bool) take(int index) {
      final sizeRaw = fin.readSync(4);
      if (sizeRaw.length < 4) throw DecryptError('The file is incomplete. It may have been cut short while copying.');
      final size = sizeRaw.buffer.asByteData().getUint32(0);
      if (size > chunk + 16) throw DecryptError('The file is damaged.');
      final sealed = fin.readSync(size);
      final last = fin.positionSync() >= total; // nothing after this record
      return (gcm(false, key, _nonce(prefix, index), sealed, _aad(header, index, last)), last);
    }

    final (meta, _) = take(0);
    final out = freePath(File('${outDir.path}/${safeName(jsonDecode(utf8.decode(meta))['name'] ?? '')}'));
    final tmp = File('${out.path}.part');
    final fout = tmp.openSync(mode: FileMode.write);
    try {
      var index = 1, last = false;
      while (!last) {
        final (data, l) = take(index);
        fout.writeFromSync(data);
        last = l;
        index++;
      }
      fout.closeSync();
      tmp.renameSync(out.path);
      return out;
    } finally {
      try {
        fout.closeSync();
      } on FileSystemException {/* already closed */}
      if (tmp.existsSync()) tmp.deleteSync();
    }
  } finally {
    fin.closeSync();
  }
}

/// Keep only a plain file name: never a folder path from inside an encrypted file.
String safeName(Object? name) {
  final n = '$name'.replaceAll('\\', '/').split('/').last.trim();
  return (n.isEmpty || n == '.' || n == '..') ? 'decrypted' : n;
}

/// A single line staff can send to a colleague by a separate channel.
String exportKey(String keyId, Uint8List key) => 'ENCRYPTRA1:$keyId:${hex(key)}';

(String, Uint8List) parseKey(String text) {
  final parts = text.trim().split(':');
  if (parts.length != 3 || parts[0] != 'ENCRYPTRA1') {
    throw const FormatException('This is not an Encryptra key. It should start with ENCRYPTRA1.');
  }
  try {
    final id = unhex(parts[1]), key = unhex(parts[2]);
    if (id.length == 16 && key.length == 32) return (parts[1].toLowerCase(), key);
  } on FormatException {/* fall through */}
  throw const FormatException('This key is incomplete. Copy the whole line and try again.');
}
