import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

import '../core/masking.dart';
import '../core/pii.dart';
import '../core/vault.dart';
import 'common.dart';

/// Paste a note, review what was found, then copy the safe version for any AI app.
class HideScreen extends StatefulWidget {
  final Vault vault;
  const HideScreen({super.key, required this.vault});
  @override
  State<HideScreen> createState() => _HideScreenState();
}

class _HideScreenState extends State<HideScreen> {
  final _text = TextEditingController();
  List<Detection>? _found; // null until the person taps Find details
  Session _session = Session();

  String get _safe => _found == null ? '' : apply(_text.text, _found!, _session = Session());

  Future<void> _paste() async {
    final clip = await Clipboard.getData(Clipboard.kTextPlain);
    if (clip?.text?.isNotEmpty ?? false) setState(() => (_text.text = clip!.text!, _found = null));
  }

  void _find() {
    FocusScope.of(context).unfocus();
    setState(() => _found = settingsDetector(widget.vault).find(_text.text));
  }

  Future<void> _copy() async {
    final safe = _safe;
    if (_session.mapping.isNotEmpty) {
      // Keep the codes, so the AI's reply can be filled back in on the Restore tab, even days later.
      final firstLine = _text.text.trim().split('\n').first;
      widget.vault.add(kindMask, firstLine.length > 40 ? '${firstLine.substring(0, 40)}…' : firstLine,
          mapping: _session.mapping);
    }
    await Clipboard.setData(ClipboardData(text: safe));
    if (!mounted) return;
    toast(context, 'Safe version copied. Paste it into your AI app.');
    setState(() {
      _text.clear();
      _found = null;
    });
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final found = _found;
    return ListView(padding: const EdgeInsets.all(16), children: [
      section(context, 'Hide details', 'Paste a note. Names, phone numbers and other details become codes like [PERSON_1].'),
      TextField(
        controller: _text,
        minLines: 6,
        maxLines: 14,
        onChanged: (_) => setState(() => _found = null),
        decoration: InputDecoration(
          labelText: 'What you write',
          alignLabelWithHint: true,
          suffixIcon: IconButton(tooltip: 'Paste', icon: const Icon(Icons.content_paste), onPressed: _paste),
        ),
      ),
      const SizedBox(height: 12),
      if (found == null)
        FilledButton.icon(
          onPressed: _text.text.trim().isEmpty ? null : _find,
          icon: const Icon(Icons.search),
          label: const Text('Find details'),
          style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        )
      else ...[
        Text(
          found.isEmpty
              ? 'Nothing was found. Check the note yourself before sharing it.'
              : 'Ticked details will be hidden. Untick anything that is safe to share.',
          style: TextStyle(color: cs.onSurfaceVariant),
        ),
        for (final d in found)
          CheckboxListTile(
            value: d.enabled,
            onChanged: (v) => setState(() => d.enabled = v ?? false),
            title: Text(d.text),
            subtitle: Text('${kinds[d.kind]} · ${d.label}'),
            contentPadding: EdgeInsets.zero,
            controlAffinity: ListTileControlAffinity.leading,
          ),
        const SizedBox(height: 8),
        Text('What the AI sees', style: Theme.of(context).textTheme.labelLarge),
        const SizedBox(height: 6),
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            border: Border.all(color: cs.outlineVariant),
            borderRadius: BorderRadius.circular(12),
          ),
          child: SelectableText(_safe),
        ),
        const SizedBox(height: 12),
        FilledButton.icon(
          onPressed: _copy,
          icon: const Icon(Icons.copy),
          label: const Text('Copy safe version'),
          style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        ),
      ],
    ]);
  }
}
