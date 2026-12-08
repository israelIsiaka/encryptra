import 'dart:convert';

import 'package:file_picker/file_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

import '../core/filecrypt.dart';
import '../core/vault.dart';
import 'biometric.dart';
import 'common.dart';

/// Every key and hidden-details record on this phone, searchable by file name.
class KeysScreen extends StatefulWidget {
  final Vault vault;
  final VoidCallback onLock;
  const KeysScreen({super.key, required this.vault, required this.onLock});
  @override
  State<KeysScreen> createState() => _KeysScreenState();
}

class _KeysScreenState extends State<KeysScreen> {
  String _query = '';

  static const _what = {kindFile: 'File key', kindPdf: 'PDF password', kindMask: 'Hidden details'};

  /// A key someone gave you: a .encryptrakey file from the computer app, or a pasted key line.
  Future<void> _addKey() async {
    final c = TextEditingController();
    final fromFile = Object();
    final answer = await showDialog<Object>(
      context: context,
      builder: (d) => AlertDialog(
        title: const Text('Add a key'),
        content: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          OutlinedButton.icon(
            onPressed: () => Navigator.pop(d, fromFile),
            icon: const Icon(Icons.file_open_outlined),
            label: const Text('Choose a .encryptrakey file'),
          ),
          const SizedBox(height: 16),
          TextField(controller: c, maxLines: 3,
              decoration: const InputDecoration(labelText: 'Or paste a key', hintText: 'ENCRYPTRA1:…')),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(d, c.text), child: const Text('Add')),
        ],
      ),
    );
    if (answer == null || !mounted) return;
    var line = '$answer', label = 'Added key';
    if (identical(answer, fromFile)) {
      final picked = await pickFile();
      if (picked == null) return;
      final (file, name) = picked;
      try {
        line = file.readAsStringSync();
        label = name.replaceFirst(RegExp(r'\.encryptrakey$', caseSensitive: false), ''); // the desktop names it after the file
      } on Object {
        if (mounted) toast(context, '$name is not a key file.');
        return;
      } finally {
        await FilePicker.clearTemporaryFiles(); // a key in plain text: no copy stays behind
      }
      if (!mounted) return;
    }
    try {
      final (id, key) = parseKey(line);
      if (widget.vault.get(id) != null) return toast(context, 'This key is already on the phone.');
      widget.vault.add(kindFile, label, id: id, secret: base64.encode(key));
      setState(() {});
      toast(context, 'Key for $label added. Files locked with it now open on this phone.');
    } on FormatException catch (e) {
      toast(context, e.message);
    }
  }

  Future<void> _backup() async {
    final dir = await workDir();
    final copy = widget.vault.file.copySync('${dir.path}/Encryptra keys backup.vault');
    if (mounted) await offerFile(context, copy);
  }

  Future<void> _details(Entry e) async {
    await showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheet) => SafeArea(
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          ListTile(title: Text(e.label, style: const TextStyle(fontWeight: FontWeight.w600)),
              subtitle: Text('${_what[e.kind] ?? e.kind} · made ${e.created.split('T').first}'
                  '${e.expires.isEmpty ? '' : ' · deleted on ${e.expires}'}')),
          if (e.kind == kindFile)
            ListTile(
              leading: const Icon(Icons.key),
              title: const Text('Copy key to send to someone'),
              subtitle: const Text('Send it a different way from the file, for example by text if the file went by email.'),
              onTap: () {
                Clipboard.setData(ClipboardData(text: exportKey(e.id, base64.decode(e.secret))));
                Navigator.pop(sheet);
                toast(context, 'Key copied.');
              },
            ),
          if (e.kind == kindPdf)
            ListTile(
              leading: const Icon(Icons.password),
              title: const Text('Copy PDF password'),
              onTap: () {
                Clipboard.setData(ClipboardData(text: e.secret));
                Navigator.pop(sheet);
                toast(context, 'Password copied.');
              },
            ),
          ListTile(
            leading: Icon(Icons.delete_outline, color: Theme.of(context).colorScheme.error),
            title: const Text('Delete'),
            subtitle: Text(e.kind == kindMask
                ? 'Replies using these codes can no longer be filled in.'
                : 'Files locked with this key can never be opened again unless someone else has the key.'),
            onTap: () async {
              Navigator.pop(sheet);
              final sure = await showDialog<bool>(
                context: context,
                builder: (d) => AlertDialog(
                  title: Text('Delete "${e.label}"?'),
                  content: const Text('This cannot be undone.'),
                  actions: [
                    TextButton(onPressed: () => Navigator.pop(d, false), child: const Text('Keep')),
                    FilledButton(onPressed: () => Navigator.pop(d, true), child: const Text('Delete')),
                  ],
                ),
              );
              if (sure ?? false) setState(() => widget.vault.remove(e.id));
            },
          ),
        ]),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final shown = widget.vault.entries.reversed
        .where((e) => _query.isEmpty || e.label.toLowerCase().contains(_query.toLowerCase()))
        .toList();
    return ListView(padding: const EdgeInsets.all(16), children: [
      section(context, 'Keys', 'Every key and hidden note on this phone. They are locked with your master password.'),
      TextField(
        onChanged: (v) => setState(() => _query = v),
        decoration: const InputDecoration(prefixIcon: Icon(Icons.search), hintText: 'Search by file name'),
      ),
      const SizedBox(height: 8),
      Wrap(spacing: 8, children: [
        ActionChip(avatar: const Icon(Icons.add, size: 18), label: const Text('Add a key'), onPressed: _addKey),
        ActionChip(avatar: const Icon(Icons.backup_outlined, size: 18), label: const Text('Back up vault'), onPressed: _backup),
        ActionChip(avatar: const Icon(Icons.lock_outline, size: 18), label: const Text('Lock now'), onPressed: widget.onLock),
      ]),
      SwitchListTile(
        contentPadding: EdgeInsets.zero,
        secondary: const Icon(Icons.fingerprint),
        title: const Text('Unlock with face or fingerprint'),
        value: biometricOn(widget.vault),
        onChanged: (on) async {
          try {
            on ? await turnOnBiometric(widget.vault) : await turnOffBiometric(widget.vault);
          } on Object {
            if (context.mounted) toast(context, 'Set up Face ID or a fingerprint in the phone\'s settings first.');
          }
          if (mounted) setState(() {});
        },
      ),
      if (shown.isEmpty)
        const Padding(padding: EdgeInsets.all(24), child: Center(child: Text('Nothing here yet.'))),
      for (final e in shown)
        ListTile(
          contentPadding: EdgeInsets.zero,
          leading: Icon(e.kind == kindMask ? Icons.visibility_off_outlined : Icons.key_outlined),
          title: Text(e.label, maxLines: 1, overflow: TextOverflow.ellipsis),
          subtitle: Text('${_what[e.kind] ?? e.kind} · ${e.created.split('T').first}'),
          trailing: const Icon(Icons.chevron_right),
          onTap: () => _details(e),
        ),
    ]);
  }
}
