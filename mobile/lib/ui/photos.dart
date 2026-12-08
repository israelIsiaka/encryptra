import 'dart:typed_data';

import 'package:flutter/gestures.dart' show DragStartBehavior;
import 'package:material_ui/material_ui.dart';
import 'package:image_picker/image_picker.dart';

import '../core/photos.dart';
import 'common.dart';

/// Remove the hidden details a phone records (location, camera, date) and blur faces or name tags.
class PhotosScreen extends StatefulWidget {
  const PhotosScreen({super.key});
  @override
  State<PhotosScreen> createState() => _PhotosScreenState();
}

class _PhotosScreenState extends State<PhotosScreen> {
  Uint8List? _bytes;
  String _name = '';
  Size _size = Size.zero; // the photo's own size in pixels
  final _areas = <Rect>[]; // in photo pixels
  Offset? _from;
  Rect? _drawing;
  bool _busy = false;

  Future<void> _pick(ImageSource source) async {
    // imageQuality makes iPhones hand over a JPEG instead of HEIC, which the cleaner can read.
    final x = await ImagePicker().pickImage(source: source, imageQuality: 100, requestFullMetadata: false);
    if (x == null) return;
    final bytes = await x.readAsBytes();
    final decoded = await decodeImageFromList(bytes);
    setState(() {
      _bytes = bytes;
      _name = x.name.toLowerCase().endsWith('.png') ? x.name : '${x.name.split('.').first}.jpg';
      _size = Size(decoded.width.toDouble(), decoded.height.toDouble());
      _areas.clear();
    });
  }

  Future<void> _save() async {
    setState(() => _busy = true);
    try {
      final dir = await workDir();
      final bytes = _bytes!, name = _name;
      final areas = [for (final r in _areas) (r.left.round(), r.top.round(), r.width.round(), r.height.round())];
      final out = await saveSafeCopyInBackground(bytes, name, dir, areas);
      if (mounted) await offerFile(context, out);
    } on Object catch (e) {
      if (mounted) toast(context, '$e');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final bytes = _bytes;
    final cs = Theme.of(context).colorScheme;
    return ListView(padding: const EdgeInsets.all(16), children: [
      section(context, 'Safe photos',
          'Phones record where and when a photo was taken. The safe copy leaves all of that behind.'),
      Row(children: [
        Expanded(
          child: OutlinedButton.icon(
              onPressed: () => _pick(ImageSource.gallery), icon: const Icon(Icons.photo_library), label: const Text('Choose photo')),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: OutlinedButton.icon(
              onPressed: () => _pick(ImageSource.camera), icon: const Icon(Icons.photo_camera), label: const Text('Take photo')),
        ),
      ]),
      if (bytes != null) ...[
        const SizedBox(height: 16),
        Text('Drag across faces, name tags or signs to blur them.', style: TextStyle(color: cs.onSurfaceVariant)),
        const SizedBox(height: 8),
        AspectRatio(
          aspectRatio: _size.width / _size.height,
          child: LayoutBuilder(builder: (context, box) {
            final scale = box.maxWidth / _size.width; // screen points per photo pixel
            Rect toScreen(Rect r) => Rect.fromLTRB(r.left * scale, r.top * scale, r.right * scale, r.bottom * scale);
            Offset toPhoto(Offset o) => Offset((o.dx / scale).clamp(0, _size.width), (o.dy / scale).clamp(0, _size.height));
            void start(DragStartDetails d) => _from = toPhoto(d.localPosition);
            void update(DragUpdateDetails d) => setState(() => _drawing = Rect.fromPoints(_from!, toPhoto(d.localPosition)));
            void end(DragEndDetails _) => setState(() {
                  if (_drawing != null && _drawing!.width > 4 && _drawing!.height > 4) _areas.add(_drawing!);
                  _drawing = null;
                });
            // Vertical and horizontal drags rather than a pan: the page's own scrolling claims a
            // vertical drag before a pan is sure, so a pan here never got a drag across the photo.
            return GestureDetector(
              dragStartBehavior: DragStartBehavior.down, // the box starts where the finger landed
              onVerticalDragStart: start,
              onVerticalDragUpdate: update,
              onVerticalDragEnd: end,
              onHorizontalDragStart: start,
              onHorizontalDragUpdate: update,
              onHorizontalDragEnd: end,
              child: Stack(fit: StackFit.expand, children: [
                ClipRRect(borderRadius: BorderRadius.circular(8), child: Image.memory(bytes, fit: BoxFit.fill)),
                for (final r in [..._areas, if (_drawing != null) _drawing!])
                  Positioned.fromRect(
                    rect: toScreen(r),
                    child: Container(
                      decoration: BoxDecoration(
                        color: Colors.black.withValues(alpha: .55),
                        border: Border.all(color: Colors.white, width: 2), // shows up on any photo
                      ),
                      child: const Center(child: Icon(Icons.blur_on, color: Colors.white)),
                    ),
                  ),
              ]),
            );
          }),
        ),
        const SizedBox(height: 8),
        Row(children: [
          Text(_areas.isEmpty ? 'No areas blurred' : '${_areas.length} ${_areas.length == 1 ? 'area' : 'areas'} to blur'),
          const Spacer(),
          if (_areas.isNotEmpty)
            TextButton(onPressed: () => setState(_areas.removeLast), child: const Text('Undo last')),
        ]),
        const SizedBox(height: 8),
        FilledButton.icon(
          onPressed: _busy ? null : _save,
          icon: const Icon(Icons.check),
          label: const Text('Save safe copy'),
          style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        ),
      ],
    ]);
  }
}
