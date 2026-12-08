import 'dart:convert';

import 'package:file_picker/file_picker.dart';
import 'package:material_ui/material_ui.dart';

import '../core/filecrypt.dart';
import '../core/vault.dart';
import 'common.dart';

/// Encrypt any file with its own key, or open a .encryptra file (from this phone or a computer).
class FilesScreen extends StatefulWidget {
  final Vault vault;
  const FilesScreen({super.key, required this.vault});
  @override
  State<FilesScreen> createState() => _FilesScreenState();
}

class _FilesScreenState extends State<FilesScreen> {
  bool _busy = false;

  Future<void> _run(Future<void> Function() job) async {
    setState(() => _busy = true);
    try {
      await job();
    } on Object catch (e) {
      if (mounted) toast(context, '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _protect() => _run(() async {
        final picked = await pickFile();
        if (picked == null) return;
        final (src, name) = picked;
        final dir = await workDir();
        final key = newKey(), id = hex(randomBytes(16));
        try {
          final out = await encryptFileInBackground(src, dir, id, key, name: name);
          widget.vault.add(kindFile, name, id: id, secret: base64.encode(key));
          if (mounted) await offerFile(context, out);
        } finally {
          await FilePicker.clearTemporaryFiles(); // the unprotected copy never stays on the phone
        }
      });

  Future<void> _open() => _run(() async {
        final picked = await pickFile();
        if (picked == null) return;
        final (src, name) = picked;
        final dir = await workDir();
        try {
          final id = readKeyId(src);
          var secret = widget.vault.get(id)?.secret;
          if (secret == null || secret.isEmpty) {
            if (!mounted) return;
            final line = await _askForKey(name);
            if (line == null) return;
            final (keyId, key) = parseKey(line);
            if (keyId != id) throw DecryptError('That key belongs to a different file.');
            secret = base64.encode(key);
            widget.vault.add(kindFile, name.replaceAll(suffix, ''), id: id, secret: secret);
          }
          final key = base64.decode(secret);
          final out = await decryptFileInBackground(src, dir, key);
          if (mounted) await offerFile(context, out);
        } finally {
          await FilePicker.clearTemporaryFiles();
        }
      });

  Future<String?> _askForKey(String name) {
    final c = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (d) => AlertDialog(
        title: const Text('Key needed'),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          Text('This phone has no key for $name. Paste the key line the sender gave you. It starts with ENCRYPTRA1.'),
          const SizedBox(height: 12),
          TextField(controller: c, autofocus: true, maxLines: 3, decoration: const InputDecoration(labelText: 'Key')),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(d, c.text), child: const Text('Open file')),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListView(padding: const EdgeInsets.all(16), children: [
      section(context, 'Protect files',
          'Lock any file with its own key. Only someone with the key can open it, on a phone or a computer.'),
      _Action(
        icon: Icons.lock_outline,
        title: 'Protect a file',
        body: 'Choose a file. You get a .encryptra copy to save or send. The key stays in your vault.',
        onTap: _busy ? null : _protect,
      ),
      const SizedBox(height: 12),
      _Action(
        icon: Icons.lock_open,
        title: 'Open a protected file',
        body: 'Choose a .encryptra file. If the key is not on this phone, paste the key line you were given.',
        onTap: _busy ? null : _open,
      ),
      if (_busy) const Padding(padding: EdgeInsets.all(24), child: Center(child: CircularProgressIndicator())),
    ]);
  }
}

class _Action extends StatelessWidget {
  final IconData icon;
  final String title, body;
  final VoidCallback? onTap;
  const _Action({required this.icon, required this.title, required this.body, this.onTap});
  @override
  Widget build(BuildContext context) => Card.outlined(
        child: ListTile(
          contentPadding: const EdgeInsets.all(16),
          leading: Icon(icon, size: 32, color: Theme.of(context).colorScheme.primary),
          title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600)),
          subtitle: Padding(padding: const EdgeInsets.only(top: 4), child: Text(body)),
          onTap: onTap,
        ),
      );
}
