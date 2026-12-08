// Make photos safe to share: drop hidden details (GPS location, camera, date) and blur chosen areas.
// A port of the desktop app's encryptra/core/photos.py. The picture is redrawn into a brand-new
// image, so nothing from the original file's metadata is carried over.
//
// ponytail: staff mark faces, name tags and signs by hand, as on the desktop.

import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:image/image.dart' as img;

import 'filecrypt.dart' show freePath;

const blocks = 6; // a blurred area becomes about 6 x 6 blocks: too coarse to recognise a face or read a name

class PhotoError implements Exception {
  final String message;
  PhotoError(this.message);
  @override
  String toString() => message;
}

/// Each type is read only by its own decoder, never guessed from the contents.
img.Image load(Uint8List bytes, String name) {
  final ext = name.toLowerCase().split('.').last;
  final img.Image? image = switch (ext) {
    'jpg' || 'jpeg' => img.decodeJpg(bytes),
    'png' => img.decodePng(bytes),
    'webp' => img.decodeWebP(bytes),
    'tif' || 'tiff' => img.decodeTiff(bytes),
    'bmp' => img.decodeBmp(bytes),
    _ => throw PhotoError('$name is not a supported photo type.'),
  };
  if (image == null) throw PhotoError('$name could not be opened as a photo.');
  return img.bakeOrientation(image); // apply the phone's rotation before the rotation tag is dropped
}

/// A fresh copy of the picture only, with each area (x, y, w, h in image pixels) turned into large blocks.
img.Image blurred(img.Image image, List<(int, int, int, int)> areas) {
  final fresh = img.Image(width: image.width, height: image.height, numChannels: image.hasAlpha ? 4 : 3);
  img.compositeImage(fresh, image); // pixels only: no EXIF, GPS, XMP or text chunks
  for (var (x, y, w, h) in areas) {
    final x0 = x.clamp(0, fresh.width), y0 = y.clamp(0, fresh.height);
    w = (x + w).clamp(0, fresh.width) - x0;
    h = (y + h).clamp(0, fresh.height) - y0;
    if (w <= 0 || h <= 0) continue;
    final area = img.copyCrop(fresh, x: x0, y: y0, width: w, height: h);
    final small = img.copyResize(area,
        width: w < blocks ? w : blocks, height: h < blocks ? h : blocks, interpolation: img.Interpolation.average);
    final big = img.copyResize(small, width: w, height: h, interpolation: img.Interpolation.nearest);
    img.compositeImage(fresh, big, dstX: x0, dstY: y0);
  }
  return fresh;
}

/// saveSafeCopy on a background isolate (top-level so the closure carries only its arguments).
Future<File> saveSafeCopyInBackground(Uint8List bytes, String name, Directory outDir, List<(int, int, int, int)> areas) =>
    Isolate.run(() => saveSafeCopy(bytes, name, outDir, areas));

/// Write "NAME (safe).jpg" (or .png) into [outDir]. The original is never changed.
File saveSafeCopy(Uint8List bytes, String name, Directory outDir, List<(int, int, int, int)> areas) {
  final dot = name.lastIndexOf('.');
  final stem = dot > 0 ? name.substring(0, dot) : name;
  final png = name.toLowerCase().endsWith('.png');
  final out = freePath(File('${outDir.path}/$stem (safe).${png ? 'png' : 'jpg'}'));
  final safe = blurred(load(bytes, name), areas);
  out.writeAsBytesSync(png ? img.encodePng(safe) : img.encodeJpg(safe, quality: 92));
  return out;
}
