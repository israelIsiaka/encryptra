import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

import '../core/masking.dart';
import '../core/vault.dart';
import 'common.dart';
import 'open_document.dart';

/// Paste the AI's reply; the codes are filled back in from the note they came from.
class RestoreScreen extends StatefulWidget {
  final Vault vault;
  const RestoreScreen({super.key, required this.vault});
  @override
  State<RestoreScreen> createState() => _RestoreScreenState();
}

class _RestoreScreenState extends State<RestoreScreen> {
  final _reply = TextEditingController();

  Future<void> _paste() async {
    final clip = await Clipboard.getData(Clipboard.kTextPlain);
    if (clip?.text?.isNotEmpty ?? false) setState(() => _reply.text = clip!.text!);
  }

  Future<void> _open() async {
    final doc = await openDocument(context);
    if (doc != null && mounted) setState(() => _reply.text = doc.text);
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    final (entry, n) = bestEntry(_reply.text, widget.vault.entries);
    final restored = entry == null ? '' : restore(_reply.text, entry.mapping).$1;
    return ListView(padding: const EdgeInsets.all(16), children: [
      section(context, 'Restore details', "Paste the AI's reply. Codes like [PERSON_1] get the real details back."),
      TextField(
        controller: _reply,
        minLines: 6,
        maxLines: 14,
        onChanged: (_) => setState(() {}),
        decoration: InputDecoration(
          labelText: "The AI's reply",
          alignLabelWithHint: true,
          suffixIcon: IconButton(tooltip: 'Paste', icon: const Icon(Icons.content_paste), onPressed: _paste),
        ),
      ),
      const SizedBox(height: 8),
      Align(
        alignment: Alignment.centerLeft,
        child: TextButton.icon(
          onPressed: _open,
          icon: const Icon(Icons.file_open_outlined),
          label: const Text('Open a Word, PDF, Excel, CSV or text file'),
        ),
      ),
      const SizedBox(height: 4),
      if (_reply.text.trim().isNotEmpty && entry == null)
        Text('No codes from your hidden notes were found in this reply.', style: TextStyle(color: cs.onSurfaceVariant)),
      if (entry != null) ...[
        Text('Filled in $n ${n == 1 ? 'detail' : 'details'} from "${entry.label}".',
            style: TextStyle(color: cs.onSurfaceVariant)),
        const SizedBox(height: 8),
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(border: Border.all(color: cs.primary), borderRadius: BorderRadius.circular(12)),
          child: SelectableText(restored),
        ),
        const SizedBox(height: 12),
        FilledButton.icon(
          onPressed: () async {
            await Clipboard.setData(ClipboardData(text: restored));
            if (context.mounted) toast(context, 'Copied with the real details.');
          },
          icon: const Icon(Icons.copy),
          label: const Text('Copy'),
          style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        ),
      ],
    ]);
  }
}

