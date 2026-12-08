// The Dart detector must find exactly what the desktop (Python) detector finds.
// Answers come from tool/golden.py; rerun it after changing the desktop patterns.
import 'dart:convert';
import 'dart:io';

import 'package:encryptra/core/masking.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final cases = jsonDecode(File('test/fixtures/detect.json').readAsStringSync()) as List;

  test('finds the same details as the desktop app in ${cases.length} test sentences', () {
    final wrong = <String>[];
    for (final c in cases) {
      final text = c['text'] as String;
      final session = Session();
      final found = Detector().find(text);
      final got = [for (final d in found) [d.text, d.kind, d.source, d.enabled, d.label]];
      final masked = apply(text, found, session);
      if (jsonEncode(got) != jsonEncode(c['found']) || masked != c['masked']) {
        wrong.add('$text\n  python: ${jsonEncode(c['found'])}\n  dart:   ${jsonEncode(got)}');
      }
    }
    expect(wrong, isEmpty, reason: wrong.take(8).join('\n\n'));
  });

  test('restore puts the details back, however the AI wrote the codes', () {
    final (text, n) = restore('Call [PERSON_1] on [Phone 1] or PHONE_1. [PLACE_9] stays.',
        {'PERSON_1': 'Hadiza Ibrahim', 'PHONE_1': '0803 555 1234'});
    expect(text, 'Call Hadiza Ibrahim on 0803 555 1234 or 0803 555 1234. [PLACE_9] stays.');
    expect(n, 3);
  });
}
