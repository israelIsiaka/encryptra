import 'package:material_ui/material_ui.dart';

import '../core/vault.dart';
import 'biometric.dart';
import 'common.dart';

/// Create the master password the first time, then unlock with it.
/// The password check takes a second or two (it is meant to be slow for attackers), so it runs off-screen.
class LockScreen extends StatefulWidget {
  final Vault vault;
  final VoidCallback onUnlocked;
  final bool askFaceFirst; // false after "Lock now", so the prompt does not jump straight back up
  const LockScreen({super.key, required this.vault, required this.onUnlocked, this.askFaceFirst = true});
  @override
  State<LockScreen> createState() => _LockScreenState();
}

class _LockScreenState extends State<LockScreen> {
  final _pw = TextEditingController(), _again = TextEditingController();
  String _error = '';
  bool _busy = false, _show = false;

  bool get _creating => !widget.vault.exists;

  @override
  void initState() {
    super.initState();
    if (widget.askFaceFirst && !_creating && biometricOn(widget.vault)) {
      WidgetsBinding.instance.addPostFrameCallback((_) => _face());
    }
  }

  // Not busy while waiting: the prompt's "Use password" button may never report back
  // (see unlockWithBiometric), and the password field has to keep working.
  Future<void> _face() async {
    setState(() => _error = '');
    try {
      if (await unlockWithBiometric(widget.vault) && mounted) widget.onUnlocked();
    } on Object catch (e) {
      if (mounted) setState(() => _error = '$e');
    }
  }

  /// Right after the password is made: offer face or fingerprint for next time.
  Future<void> _offerFace() async {
    final yes = await showDialog<bool>(
      context: context,
      builder: (d) => AlertDialog(
        icon: const Icon(Icons.fingerprint),
        title: const Text('Unlock with face or fingerprint?'),
        content: const Text('Next time, open Encryptra with your face or fingerprint instead of typing '
            'the password. You can still use the password, and turn this off in Keys.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d, false), child: const Text('Not now')),
          FilledButton(onPressed: () => Navigator.pop(d, true), child: const Text('Turn on')),
        ],
      ),
    );
    if (yes != true) return;
    try {
      await turnOnBiometric(widget.vault);
    } on Object {
      if (mounted) toast(context, 'Set up Face ID or a fingerprint in the phone\'s settings first, then turn this on in Keys.');
    }
  }

  Future<void> _go() async {
    if (_busy) return;
    final pw = _pw.text;
    setState(() => _error = '');
    if (_creating) {
      if (pw.length < minPassword) return setState(() => _error = 'Use at least $minPassword characters.');
      if (pw != _again.text) return setState(() => _error = 'The two passwords are not the same.');
    }
    setState(() => _busy = true);
    try {
      if (_creating) {
        final kdf = Vault.newKdf();
        final key = await Vault.keyForInBackground({'kdf': kdf}, pw);
        widget.vault.create(pw, key: key, kdf: kdf);
        if (mounted) await _offerFace();
      } else {
        final outer = Vault.readOuter(widget.vault.file);
        final key = await Vault.keyForInBackground(outer, pw);
        widget.vault.openWith(outer, key);
      }
      _pw.clear();
      _again.clear();
      widget.onUnlocked();
    } on WrongPassword catch (e) {
      // Select what was typed, so typing again replaces it.
      _pw.selection = TextSelection(baseOffset: 0, extentOffset: _pw.text.length);
      setState(() => _error = '$e');
    } on VaultError catch (e) {
      setState(() => _error = '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  /// Use a key vault backup from the computer app (Keys › Back up), so the same keys work on the phone.
  Future<void> _restoreBackup() async {
    final picked = await pickFile();
    if (picked == null || !mounted) return;
    final (file, _) = picked;
    final pw = await _askPassword();
    if (pw == null || !mounted) return;
    setState(() => _busy = true);
    try {
      final tmp = file.copySync('${widget.vault.file.path}.import');
      final outer = Vault.readOuter(tmp);
      final key = await Vault.keyForInBackground(outer, pw);
      Vault(tmp).openWith(outer, key); // proves the password opens it before anything is replaced
      if (widget.vault.exists) widget.vault.file.copySync('${widget.vault.file.path}.before-import');
      tmp.renameSync(widget.vault.file.path);
      widget.vault.openWith(outer, key);
      widget.onUnlocked();
    } on Object catch (e) {
      setState(() => _error = e is WrongPassword ? 'That password does not open this backup.' : '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<String?> _askPassword() {
    final c = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (d) => AlertDialog(
        title: const Text('Password for this backup'),
        content: TextField(controller: c, obscureText: true, autofocus: true,
            decoration: const InputDecoration(labelText: 'Master password used on the computer')),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(d, c.text), child: const Text('Open backup')),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                Center(child: Image.asset('assets/icon/app.png', width: 96, height: 96, semanticLabel: 'Encryptra')),
                const SizedBox(height: 16),
                Text('Encryptra', textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w700)),
                const SizedBox(height: 8),
                Text(
                  _creating
                      ? 'Create a master password. It protects every key on this phone. '
                          'Nobody can recover it for you, so keep it somewhere safe.'
                      : 'Enter your master password.',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: cs.onSurfaceVariant),
                ),
                const SizedBox(height: 24),
                TextField(
                  controller: _pw,
                  obscureText: !_show,
                  autofocus: true,
                  onSubmitted: (_) => _creating ? null : _go(),
                  decoration: InputDecoration(
                    labelText: 'Master password',
                    suffixIcon: IconButton(
                      tooltip: _show ? 'Hide password' : 'Show password',
                      icon: Icon(_show ? Icons.visibility_off : Icons.visibility),
                      onPressed: () => setState(() => _show = !_show),
                    ),
                  ),
                ),
                if (_creating) ...[
                  const SizedBox(height: 12),
                  TextField(controller: _again, obscureText: !_show,
                      onSubmitted: (_) => _go(), decoration: const InputDecoration(labelText: 'Type it again')),
                ],
                if (_error.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  Text(_error, style: TextStyle(color: cs.error)),
                ],
                const SizedBox(height: 20),
                FilledButton(
                  onPressed: _busy ? null : _go,
                  style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
                  child: _busy
                      ? const SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2.5))
                      : Text(_creating ? 'Create password' : 'Unlock'),
                ),
                if (!_creating && biometricOn(widget.vault)) ...[
                  const SizedBox(height: 12),
                  OutlinedButton.icon(
                    onPressed: _busy ? null : _face,
                    icon: const Icon(Icons.fingerprint),
                    label: const Text('Unlock with face or fingerprint'),
                    style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(52)),
                  ),
                ],
                const SizedBox(height: 8),
                TextButton(
                  onPressed: _busy ? null : _restoreBackup,
                  child: const Text('Use a key vault backup from your computer'),
                ),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

