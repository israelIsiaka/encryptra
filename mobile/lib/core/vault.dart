// The key vault: one file, encrypted with the staff member's master password.
// Same format as the desktop app's encryptra/core/vault.py, so a vault backup made
// on a computer opens on a phone and the other way round.

import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:pointycastle/export.dart';

import 'filecrypt.dart';

const format = 'encryptra-vault';
const version = 1;
const scryptN = 1 << 17, scryptR = 8, scryptP = 1; // OWASP's recommended cost, as on the desktop
const minPassword = 10;

const kindFile = 'file', kindPdf = 'pdf', kindMask = 'mask';

class WrongPassword implements Exception {
  @override
  String toString() => 'That password does not open this vault.';
}

class VaultError implements Exception {
  final String message;
  VaultError(this.message);
  @override
  String toString() => message;
}

Uint8List derive(String password, Uint8List salt, int n, int r, int p) =>
    (Scrypt()..init(ScryptParameters(n, r, p, 32, salt))).process(Uint8List.fromList(utf8.encode(password)));

String now() {
  final t = DateTime.now(), o = t.timeZoneOffset;
  String two(int v) => v.abs().toString().padLeft(2, '0');
  final iso = t.toIso8601String().split('.').first;
  return '$iso${o.isNegative ? '-' : '+'}${two(o.inHours)}:${two(o.inMinutes % 60)}';
}

String today() => DateTime.now().toIso8601String().substring(0, 10);

String daysFromToday(int days) =>
    days > 0 ? DateTime.now().add(Duration(days: days)).toIso8601String().substring(0, 10) : '';

class Entry {
  final Map<String, dynamic> raw; // every field, so fields from a newer desktop version survive a save
  Entry(this.raw);
  String get id => raw['id'] as String;
  String get kind => raw['kind'] as String;
  String get label => raw['label'] as String? ?? '';
  String get created => raw['created'] as String? ?? '';
  String get secret => raw['secret'] as String? ?? '';
  Map<String, String> get mapping => Map<String, String>.from(raw['mapping'] as Map? ?? {});
  String get expires => raw['expires'] as String? ?? '';
}

class Vault {
  final File file;
  List<Entry> entries = [];
  Map<String, dynamic> settings = {}; // kept as-is; the phone reads only what it needs
  Uint8List? _key;
  Map<String, dynamic>? _kdf;

  Vault(this.file);

  bool get exists => file.existsSync();
  bool get unlocked => _key != null;
  Uint8List? get key => _key; // for face or fingerprint unlock, which keeps it in the phone's secure storage

  /// Everything needed to open the vault without the password again, for running scrypt off the UI thread.
  static Map<String, dynamic> readOuter(File f) {
    final Map<String, dynamic> outer;
    try {
      outer = jsonDecode(f.readAsStringSync()) as Map<String, dynamic>;
    } on Object catch (e) {
      throw VaultError('The key vault could not be read: $e');
    }
    if (outer['format'] != format) throw VaultError('This is not an Encryptra key vault.');
    if ((outer['version'] as int? ?? 0) > version) {
      throw VaultError('This vault was made by a newer version of the app. Please update.');
    }
    final kdf = outer['kdf'] as Map<String, dynamic>;
    final n = kdf['n'] as int? ?? 0, r = kdf['r'] as int? ?? 0, p = kdf['p'] as int? ?? 0;
    // A changed or damaged file must not be able to weaken the key or ask for unlimited memory.
    if (!(n >= 1 << 14 && n <= 1 << 20 && r >= 1 && r <= 16 && p >= 1 && p <= 4)) {
      throw VaultError('The key vault is damaged: its password settings are not valid.');
    }
    return outer;
  }

  /// keyFor on a background isolate. Must stay static: a closure made inside a widget would drag the widget along.
  static Future<Uint8List> keyForInBackground(Map<String, dynamic> outer, String password) =>
      Isolate.run(() => keyFor(outer, password));

  static Uint8List keyFor(Map<String, dynamic> outer, String password) {
    final kdf = outer['kdf'] as Map<String, dynamic>;
    return derive(password, base64.decode(kdf['salt'] as String), kdf['n'] as int, kdf['r'] as int, kdf['p'] as int);
  }

  void create(String password, {Uint8List? key, Map<String, dynamic>? kdf}) {
    if (password.length < minPassword) throw VaultError('Use at least $minPassword characters.');
    _kdf = kdf ?? newKdf();
    _key = key ?? keyFor({'kdf': _kdf}, password);
    entries = [];
    settings = {};
    save();
  }

  static Map<String, dynamic> newKdf() =>
      {'name': 'scrypt', 'salt': base64.encode(randomBytes(16)), 'n': scryptN, 'r': scryptR, 'p': scryptP};

  /// Open with a key already derived (see [keyFor]); throws [WrongPassword] if it is wrong.
  void openWith(Map<String, dynamic> outer, Uint8List key) {
    final Uint8List inner;
    try {
      inner = gcm(false, key, base64.decode(outer['nonce'] as String), base64.decode(outer['data'] as String),
          Uint8List.fromList(utf8.encode(format)));
    } on DecryptError {
      throw WrongPassword();
    } on FormatException catch (e) {
      throw VaultError('The key vault is damaged: $e');
    }
    final data = jsonDecode(utf8.decode(inner)) as Map<String, dynamic>;
    entries = [for (final e in data['entries'] as List? ?? []) Entry(Map<String, dynamic>.from(e as Map))];
    settings = Map<String, dynamic>.from(data['settings'] as Map? ?? {});
    _key = key;
    _kdf = outer['kdf'] as Map<String, dynamic>;
  }

  void unlock(String password) {
    final outer = readOuter(file);
    openWith(outer, keyFor(outer, password));
  }

  void lock() {
    _key = null;
    entries = [];
    settings = {};
  }

  void save() {
    final key = _key;
    if (key == null) throw VaultError('The vault is locked.');
    final inner = utf8.encode(jsonEncode({'entries': [for (final e in entries) e.raw], 'settings': settings}));
    final nonce = randomBytes(12);
    final outer = {
      'format': format,
      'version': version,
      'kdf': _kdf,
      'nonce': base64.encode(nonce),
      'data': base64.encode(gcm(true, key, nonce, Uint8List.fromList(inner), Uint8List.fromList(utf8.encode(format)))),
    };
    file.parent.createSync(recursive: true);
    // Write a temp file and swap it in, keeping the previous version, so a crash never loses keys.
    final tmp = File('${file.path}.tmp')..writeAsStringSync(jsonEncode(outer), flush: true);
    if (file.existsSync()) file.copySync(_previous.path);
    tmp.renameSync(file.path);
  }

  File get _previous => File(file.path.replaceFirst(RegExp(r'\.[^./]*$'), '') + '.previous');

  Entry add(String kind, String label, {String? id, String secret = '', Map<String, String>? mapping}) {
    final days = (kind == kindMask ? settings['mask_days'] : settings['file_days']) as int? ?? 0;
    final e = Entry({
      'id': id ?? hex(randomBytes(16)),
      'kind': kind,
      'label': label,
      'created': now(),
      'secret': secret,
      'mapping': mapping ?? <String, String>{},
      'source': '',
      'output': '',
      'expires': daysFromToday(days),
    });
    entries.add(e);
    save();
    return e;
  }

  Entry? get(String id) => entries.where((e) => e.id == id).firstOrNull;

  void remove(String id) {
    entries.removeWhere((e) => e.id == id);
    save();
  }

  /// Destroy keys whose delete date has come. Returns the labels of what was destroyed.
  List<String> purgeExpired() {
    final t = today();
    final gone = entries.where((e) => e.expires.isNotEmpty && e.expires.compareTo(t) <= 0).toList();
    if (gone.isEmpty) return [];
    entries.removeWhere(gone.contains);
    save();
    save(); // so the kept previous copy forgets the keys too
    return [for (final e in gone) e.label];
  }
}
