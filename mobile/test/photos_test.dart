import 'dart:io';

import 'package:encryptra/core/photos.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;

void main() {
  late Directory dir;
  setUp(() => dir = Directory.systemTemp.createTempSync('photos'));
  tearDown(() => dir.deleteSync(recursive: true));

  img.Image photo() {
    final p = img.Image(width: 120, height: 80);
    for (final px in p) {
      px
        ..r = (px.x * 2) % 256
        ..g = (px.y * 3) % 256
        ..b = (px.x * px.y) % 256;
    }
    p.exif.imageIfd['Make'] = 'PhoneMaker';
    return p;
  }

  test('the safe copy has no location or camera details and the original is untouched', () {
    final bytes = img.encodeJpg(photo());
    expect(String.fromCharCodes(bytes).contains('Exif'), isTrue, reason: 'the test photo must start with EXIF');
    final out = saveSafeCopy(bytes, 'IMG_1.jpg', dir, []);
    expect(out.uri.pathSegments.last, 'IMG_1 (safe).jpg');
    final raw = String.fromCharCodes(out.readAsBytesSync());
    expect(raw.contains('Exif'), isFalse, reason: 'no EXIF block, so no GPS, camera or date');
    expect(raw.contains('PhoneMaker'), isFalse);
    expect(String.fromCharCodes(bytes).contains('PhoneMaker'), isTrue, reason: 'the original still has it');
    expect(saveSafeCopy(bytes, 'IMG_1.jpg', dir, []).uri.pathSegments.last, 'IMG_1 (safe) (2).jpg');
  });

  test('a blurred area becomes a few flat blocks', () {
    final out = blurred(photo(), [(10, 10, 60, 60)]);
    final colours = <int>{};
    for (var y = 10; y < 70; y++) {
      for (var x = 10; x < 70; x++) {
        final p = out.getPixel(x, y);
        colours.add((p.r.toInt() << 16) | (p.g.toInt() << 8) | p.b.toInt());
      }
    }
    expect(colours.length, lessThanOrEqualTo(blocks * blocks));
    expect(out.getPixel(100, 5), photo().getPixel(100, 5), reason: 'outside the area is unchanged');
  });

  test('an unknown type is refused', () {
    expect(() => load(img.encodePng(photo()), 'x.svg'), throwsA(isA<PhotoError>()));
  });
}
