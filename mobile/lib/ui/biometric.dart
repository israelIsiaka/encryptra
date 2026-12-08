// Unlock with face or fingerprint instead of typing the master password.
//
// The vault key (what the password turns into) is kept in the phone's secure storage:
// the iOS Keychain or the Android Keystore. The phone itself refuses to hand it back
// until a face or fingerprint matches, so the app never decides on its own.
// If someone adds a new face or finger to the phone, the stored key stops working
// and the master password is needed again.

import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../core/vault.dart';

const _name = 'vault_key';
const _storage = FlutterSecureStorage(
  iOptions: IOSOptions(
    accessibility: KeychainAccessibility.unlocked_this_device, // never leaves this phone, not even in backups
    accessControlFlags: [AccessControlFlag.biometryCurrentSet],
  ),
  aOptions: AndroidOptions.biometric(
    enforceBiometrics: true,
    // flutter_secure_storage 11.2.0 treats a fresh install as an "algorithm change" and migrates;
    // the migration leaves an unlocked cipher cached for the rest of the app session, so later
    // reads skip the fingerprint. Without migration it resets the (empty) store and starts in
    // ask-every-time mode. resetOnError only fires when stored data will not decrypt after a
    // successful fingerprint; a cancelled or failed fingerprint never wipes anything (checked in
    // FlutterSecureStorage.read: auth errors go straight to onError).
    migrateOnAlgorithmChange: false,
    resetOnError: true,
    requireBiometricsPerOperation: true, // ask every time, not once per app run
    biometricType: AndroidBiometricType.strongBiometricOnly, // the phone's PIN does not count
    biometricPromptTitle: 'Unlock Encryptra',
    biometricPromptNegativeButton: 'Use password',
  ),
);

/// Whether face or fingerprint unlock is turned on. A plain marker file, because
/// asking the secure storage itself could pop up the face or fingerprint prompt.
File _marker(Vault v) => File('${v.file.path}.biometric');
bool biometricOn(Vault v) => _marker(v).existsSync();

/// Throws if the phone has no face or fingerprint set up.
Future<void> turnOnBiometric(Vault v) async {
  final key = v.key;
  if (key == null) throw StateError('Unlock first.');
  await _storage.write(key: _name, value: base64.encode(key));
  _marker(v).writeAsStringSync('');
}

Future<void> turnOffBiometric(Vault v) async {
  _marker(v).deleteIfExists();
  try {
    await _storage.delete(key: _name);
  } on Object {
    // already gone, or the phone's face or fingerprint settings changed: nothing left to remove
  }
}

/// Shows the phone's face or fingerprint prompt, then opens the vault.
/// Returns false if the person cancelled. Throws [BiometricGone] when the stored key no longer works.
///
/// On Android the plugin never reports the "Use password" button (its handler is empty), so this
/// future can stay pending forever: callers must not block the screen while waiting.
Future<bool> unlockWithBiometric(Vault v) async {
  String? saved;
  try {
    saved = await _storage.read(key: _name);
  } on Object catch (e) {
    if (_cancelled(e)) return false;
    if ('$e'.contains('KeyPermanentlyInvalidated')) {
      await turnOffBiometric(v); // Android: a new finger or face was added
      throw BiometricGone();
    }
    throw BiometricFailed(); // e.g. too many tries: keep it on, use the password this time
  }
  if (saved == null) {
    await turnOffBiometric(v); // the phone dropped it, e.g. a new face or finger was added
    throw BiometricGone();
  }
  if (v.unlocked) return true; // the password got there first
  try {
    v.openWith(Vault.readOuter(v.file), Uint8List.fromList(base64.decode(saved)));
    return true;
  } on WrongPassword {
    await turnOffBiometric(v); // the vault was replaced, e.g. by a backup from the computer
    throw BiometricGone();
  }
}

/// iOS: errSecUserCanceled (-128). Android BiometricPrompt: 5 canceled, 10 user canceled, 13 "Use password" tapped.
bool _cancelled(Object e) =>
    e is PlatformException &&
    (e.details == -128 || RegExp(r'error \[(5|10|13)\]').hasMatch(e.message ?? ''));

class BiometricFailed implements Exception {
  @override
  String toString() => 'Face or fingerprint did not unlock. Type your master password.';
}

class BiometricGone implements Exception {
  @override
  String toString() => 'Face or fingerprint unlock was turned off because the phone\'s settings changed. '
      'Type your master password, then turn it on again in Keys.';
}

extension on File {
  void deleteIfExists() {
    if (existsSync()) deleteSync();
  }
}
