// The phone reads the same files the same way as the desktop app. Expected values come from running
// the desktop's encryptra/core/documents.py on the files in test/fixtures/docs.

import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:encryptra/core/documents.dart';
import 'package:flutter_test/flutter_test.dart';

Uint8List fixture(String name) => File('test/fixtures/docs/$name').readAsBytesSync();

void main() {
  test('Word: paragraphs, table cells, then the header', () {
    expect(readDocx(fixture('note.docx'), 'note.docx'),
        'Case note for Hadiza Ibrahim\nPhone\n0803 555 1234\nShe lives in Fagge.\nConfidential: Kano office');
  });

  test('Excel: sheets with something in them, and the columns the desktop suggests', () {
    final sheets = readXlsx(fixture('visits.xlsx'), 'visits.xlsx');
    expect(sheets.keys, ['Visits', 'Staff']);
    final t = tableFromGrid(sheets['Visits']!, 'visits.xlsx');
    expect([for (final c in t.columns) (c.name, c.role, c.kind)], [
      ('Beneficiary', hide, 'PERSON'),
      ('Phone', hide, 'PHONE'),
      ('Ward', hide, 'PLACE'),
      ('Age', keep, 'OTHER'),
      ('Notes', scan, 'OTHER'),
    ]);
    final (rare, standOut) = rareRows(t);
    expect((rare, standOut.join()), (3, 'Age'));
    expect(knownTerms(t)['Musa Bello'], 'PERSON'); // so "asked for Musa Bello" in a note is hidden too
    expect(tableToText(t).split('\n')[1], 'Hadiza Ibrahim,0803 555 1234,Fagge,34,"Needs clean water, asked for Musa Bello"');
  });

  test('CSV: quotes, semicolons and Windows line ends', () {
    expect(parseCsv('Name;Note\r\n"Bello; Musa";"said ""hi"""\r\nAmina;\r\n'), [
      ['Name', 'Note'],
      ['Bello; Musa', 'said "hi"'],
      ['Amina', ''],
    ]);
  });

  test('Text: UTF-8 with a BOM, UTF-16, and old Windows files', () {
    expect(readText(Uint8List.fromList([0xEF, 0xBB, 0xBF, ...utf8.encode('Zoé')])), 'Zoé');
    expect(readText(Uint8List.fromList([0xFF, 0xFE, 0x5A, 0, 0xE9, 0])), 'Zé');
    expect(readText(Uint8List.fromList([0x5A, 0xE9])), 'Zé');
  });

  test('PDF text is tidied as on the desktop', () {
    expect(cleanPdfText('Mr Ruﬁ\tBello\nsaid hello\nhadiza@example.org'), 'Mr Rufi Bello said hello\nhadiza@example.org');
  });

  test('Damaged files are refused with a plain message', () {
    expect(() => readDocx(Uint8List.fromList(utf8.encode('not a zip')), 'x.docx'), throwsA(isA<FileReadError>()));
    expect(() => readXlsx(fixture('note.docx'), 'note.xlsx'), throwsA(isA<FileReadError>()));
  });
}
