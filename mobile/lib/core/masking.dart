// Find personal details in text, replace them with tokens, and put them back.
// A port of the desktop app's encryptra/core/masking.py.

import 'pii.dart';

const sourceKnown = 'known', sourcePattern = 'pattern', sourceManual = 'manual';
const sourceSuggested = 'suggested', sourceClue = 'clue', sourceTopic = 'topic';
const _priority = {sourceManual: 0, sourceKnown: 1, sourcePattern: 2, sourceSuggested: 3, sourceClue: 4, sourceTopic: 5};

const _name = "[$up](?:[$lo'’-]|(?:(?<=['’-])|(?<=Mc)|(?<=Mac))[$up])*[$lo]";
const _particle = r'(?:van|von|der|den|de|del|della|degli|di|da|dos|das|du|la|le|zu|ter|ten|af|av|bin|ibn|Ó|Ní|Nic|Mac|Uí)';
const _fullName = '$_name(?:[ \\t]+(?:$_particle[ \\t]+){0,2}$_name){0,2}';
const _titles = r'Mr|Mrs|Ms|Mx|Miss|Dr|Mallam|Malam|Alhaji|Alhaja|Hajiya|Chief|Pastor|Rev|Madam|Mama|Baba|Barr|Engr|'
    r'Prof|Sir|Dame|Herr|Frau|Hr|Fr|Monsieur|Madame|Mademoiselle|Mme|Mlle|M(?=\.)|Señor|Señora|'
    r'Señorita|Sr|Sra|Srta|Don|Doña|Dona|Signor|Signora|Signorina|Sig|Sig\.ra|Dott|Dott\.ssa|Dhr|Mevr|'
    r'Mevrouw|Meneer|Pani|Senhor|Senhora';
final _honorific = rx('\\b(?:$_titles)\\.?\\s+($_fullName)');
final _title = rx('^(?:${_titles.toLowerCase()})\\.?\\s+');
final _intro = rx(r"(?i:\b(?:my name is|named|called|name:|je m['’]appelle|mon nom est|nom\s?:|ich heiße|ich heisse|"
    r'mein name ist|me llamo|mi nombre es|nombre:|mi chiamo|il mio nome è|nome:|mijn naam is|ik heet|naam:|'
    r'nazywam się|chamo-me|o meu nome é|meu nome é|jag heter|mit navn er|nimeni on))'
    '\\s+($_fullName)');
final _capsRun = rx('\\b$_name(?:[ \\t]+(?:$_particle[ \\t]+){0,2}$_name){1,3}\\b');
const _euFirstNames = '''
Lukas Leon Jonas Elias Felix Maximilian Paul Ben Emil Moritz Tobias Florian Sebastian Stefan Jürgen Klaus Uwe
Dieter Wolfgang Helmut Günter Horst Matthias Andreas Thomas Markus Johannes Alexander Hannah Lena Leonie Lea Mia
Emma Sophie Sofia Marie Laura Julia Katharina Ursula Brigitte Sabine Petra Monika Andrea Claudia Susanne Stefanie
Nicole Birgit Heike Karin Gisela Ingrid Renate Jutta
Jean Pierre Jacques Michel Philippe Alain Nicolas François Francois Julien Mathieu Antoine Louis Hugo Théo Lucas
Gabriel Arthur Raphaël Jules Léo Mathis Nathan Clément Baptiste Guillaume Olivier Sébastien Thierry Benoît Yves
Céline Camille Manon Chloé Léa Inès Ines Juliette Louise Zoé Élodie Nathalie Isabelle Sylvie Catherine Françoise
Monique Martine Christine Valérie Sandrine Aurélie Émilie Margaux Amélie
José Jose Antonio Manuel Francisco Javier Carlos Miguel Alejandro Pablo Sergio Jorge Alberto Fernando Rafael Diego
Álvaro Adrián Daniel Raúl Rubén Iván Óscar Jesús Ignacio Gonzalo María Maria Carmen Lucía Ana Isabel Pilar
Dolores Teresa Cristina Marta Elena Raquel Beatriz Silvia Sara Paula Nuria Montserrat Rocío Inmaculada Josefa
Giuseppe Giovanni Francesco Mario Luigi Marco Alessandro Lorenzo Matteo Leonardo Riccardo Davide Stefano Paolo
Roberto Massimo Salvatore Vincenzo Gianluca Federico Simone Fabio Giulia Chiara Francesca Valentina Alessia Martina
Federica Elisa Giorgia Ginevra Beatrice Anna Giuseppina Lucia Angela Paola Roberta Simona
Pieter Hendrik Cornelis Willem Daan Bram Thijs Ruben Sanne Anouk Femke Lotte Eva Lieke Maartje Marieke Annelies
Joost Jeroen Sjoerd Wouter
João Joao Rodrigo Martim Tiago Duarte Gonçalo Afonso Rui Nuno Pedro Luís Joana Mariana Leonor Matilde Carolina
Rita Catarina Margarida Conceição
Piotr Krzysztof Andrzej Tomasz Paweł Michał Marcin Łukasz Lukasz Jakub Kacper Mateusz Wojciech Grzegorz Stanisław
Zbigniew Jerzy Agnieszka Katarzyna Małgorzata Magdalena Joanna Ewa Barbara Krystyna Aleksandra Zofia Zuzanna
Natalia Weronika Dorota Beata Halina
Erik Lars Anders Johan Nils Magnus Mikael Henrik Oskar Björn Sven Gunnar Astrid Sigrid Kerstin Elin Freja Linnéa
Annika Birgitta Mette Søren Jens Mads Aino Eino Juha Jukka Mikko Matti Timo Pekka Tuula Päivi Liisa
Siobhán Niamh Aoife Saoirse Ciara Sinéad Róisín Caoimhe Seán Pádraig Ciarán Oisín Cian Eoin Darragh Conor Declan
Fiona Mairéad
Giorgos Georgios Dimitris Konstantinos Nikolaos Ioannis Panagiotis Vasilis Eleni Aikaterini Vasiliki Despina Athina
Gheorghe Vasile Mihai Andrei Alexandru Ionuț Ioana Mihaela Andreea Florin Bogdan
Jiří Petr Josef Pavel Jaroslav Tomáš Lucie Jana Tereza Hana
László István József Zoltán Gábor Zsófia Erzsébet Katalin Ildikó
Ivan Marko Luka Ivana Mateja
''';
final _firstName = rx(r'(?<!\w)(?:' + byLengthDesc(_euFirstNames.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).toSet()).map(esc).join('|') + r')(?!\w)');
const _leading = {
  'the', 'a', 'an', 'this', 'that', 'these', 'those', 'she', 'he', 'they', 'we', 'our', 'her', 'his',
  'their', 'my', 'your', 'on', 'in', 'at', 'from', 'to', 'for', 'with', 'after', 'before', 'when',
  'dear', 'please', 'today', 'yesterday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday',
  'saturday', 'sunday', 'and', 'but', 'if', 'so', 'also', 'then', 'by', 'of', 'about', 'as',
  'i', 'it', 'there', 'during', 'because', 'while', 'although', 'according',
  'met', 'saw', 'visited', 'called', 'asked', 'told', 'spoke', 'informed', 'referred', 'contacted',
  'interviewed', 'accompanied', 'attended', 'found', 'gave', 'brought', 'took', 'helped', 'supported',
  'thanked', 'thank', 'thanks', 'hello', 'hi', 'ask', 'tell', 'call', 'contact', 'refer', 'remind',
  'der', 'die', 'das', 'dem', 'ein', 'eine', 'und', 'le', 'les', 'un', 'une', 'et', 'el', 'los', 'las',
  'il', 'lo', 'gli', 'una', 'het', 'een', 'en', 'och', 'og', 'bonjour', 'hallo', 'hola',
  'ciao', 'liebe', 'lieber', 'cher', 'chère', 'querida', 'querido', 'caro', 'cara', 'beste',
};
final _token = rx('\\[\\s*(${kinds.keys.join('|')})[ _](\\d+)\\s*\\]|\\b(${kinds.keys.join('|')})_(\\d+)\\b',
    ignoreCase: true);

class Detection {
  final int start, end;
  final String text, kind, source, label;
  bool enabled;
  Detection(this.start, this.end, this.text, this.kind, this.source, {this.enabled = true, this.label = ''});
}

String norm(String v) => v.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).join(' ').toLowerCase();

/// Tokens handed out so far. Saved (encrypted) so replies can be restored later.
class Session {
  final Map<String, String> mapping;
  final _byValue = <String, String>{};
  Session([Map<String, String>? mapping]) : mapping = mapping ?? {} {
    for (final e in this.mapping.entries) {
      _byValue['${e.key.substring(0, e.key.lastIndexOf('_'))}\u0000${norm(e.value)}'] = e.key;
    }
  }

  String tokenFor(String kind, String value) {
    final key = '$kind\u0000${norm(value)}';
    return _byValue.putIfAbsent(key, () {
      final n = 1 + mapping.keys.where((t) => t.substring(0, t.lastIndexOf('_')) == kind).length;
      mapping['${kind}_$n'] = value;
      return '${kind}_$n';
    });
  }
}

class Detector {
  final Set<String> never, patterns;
  final bool suggestNames;
  final known = <String, String>{};
  RegExp? _knownRx;

  Detector({Map<String, String>? known, List<String>? never, Set<String>? patterns, this.suggestNames = true})
      : never = {for (final w in never ?? <String>[]) if (w.trim().isNotEmpty) norm(w)},
        patterns = patterns ?? patternKinds {
    known?.forEach(addKnown);
  }

  void addKnown(String term, String kind) {
    term = term.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).join(' ');
    if (term.length >= 2 && !never.contains(norm(term))) known.putIfAbsent(term, () => kind);
    _knownRx = null;
    // A person's first name or surname on its own ("Hadiza said...") is also hidden.
    if (kind == 'PERSON') {
      for (final part in term.split(' ')) {
        if (part.length >= 3 && !never.contains(norm(part))) known.putIfAbsent(part, () => kind);
      }
    }
  }

  List<Detection> find(String text) {
    final found = <Detection>[];
    if (known.isNotEmpty) {
      _knownRx ??= rx(r'(?<!\w)(' + byLengthDesc(known.keys).map(esc).join('|') + r')(?!\w)', ignoreCase: true);
      final lookup = {for (final e in known.entries) norm(e.key): e.value};
      for (final m in _knownRx!.allMatches(text)) {
        final word = m[0]!, kind = lookup[norm(word)]!;
        // Names such as Blessing or Hope are also ordinary words: only hide them capitalised.
        if (kind == 'PERSON' && !word.contains(' ') && word[0] == word[0].toLowerCase()) continue;
        found.add(Detection(m.start, m.end, word, kind, sourceKnown, label: 'From your records'));
      }
    }
    for (final f in findPatterns(text, patterns)) {
      found.add(Detection(f.start, f.end, f.text, f.kind, sourcePattern, label: f.label));
    }
    if (patterns.contains('SENSITIVE')) {
      for (final f in findSensitive(text)) {
        found.add(Detection(f.start, f.end, f.text, 'SENSITIVE', sourceTopic, enabled: false, label: f.label));
      }
    }
    if (patterns.contains('DESCRIPTION')) {
      for (final f in findClues(text)) {
        found.add(Detection(f.start, f.end, f.text, 'DESCRIPTION', sourceClue, enabled: false, label: f.label));
      }
    }
    if (suggestNames) {
      for (final r in [_honorific, _intro]) {
        for (final m in r.allMatches(text)) {
          final name = m[1]!, start = m.end - name.length;
          found.add(Detection(start, m.end, name, 'PERSON', sourceSuggested, label: 'Name after a title'));
        }
      }
      // Other capitalised runs are listed unticked: staff decide.
      for (final m in _capsRun.allMatches(text)) {
        var start = m.start;
        var words = m[0]!.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).toList();
        while (words.isNotEmpty && _leading.contains(words[0].toLowerCase())) {
          start = words.length > 1 ? text.indexOf(words[1], start + words[0].length) : m.end;
          words = words.sublist(1);
        }
        if (words.length >= 2 && words[0].length >= 3) {
          found.add(Detection(start, m.end, text.substring(start, m.end), 'PERSON', sourceSuggested,
              enabled: false, label: 'Possible name'));
        }
      }
      for (final m in _firstName.allMatches(text)) {
        found.add(Detection(m.start, m.end, m[0]!, 'PERSON', sourceSuggested, enabled: false, label: 'Common first name'));
      }
    }
    return resolveOverlaps([for (final d in found) if (!never.contains(norm(d.text))) d]);
  }
}

/// Keep one detection per stretch of text: best source, then ticked, then the longest.
List<Detection> resolveOverlaps(List<Detection> found) {
  final order = {for (var i = 0; i < found.length; i++) found[i]: i}; // stable, like Python's sort
  final sorted = [...found]..sort((a, b) {
      for (final c in [
        _priority[a.source]! - _priority[b.source]!,
        (a.enabled ? 0 : 1) - (b.enabled ? 0 : 1),
        (b.end - b.start) - (a.end - a.start),
        a.start - b.start,
        order[a]! - order[b]!,
      ]) {
        if (c != 0) return c;
      }
      return 0;
    });
  final taken = <Detection>[];
  for (final d in sorted) {
    if (taken.every((t) => d.end <= t.start || d.start >= t.end)) taken.add(d);
  }
  // One name, one decision: "Hajiya Fatima Bello" is ticked, so "Fatima Bello" in a table must be too.
  final ticked = {for (final d in taken) if (d.enabled) _sameName(d.text)};
  for (final d in taken) {
    d.enabled = d.enabled || ticked.contains(_sameName(d.text));
  }
  return taken..sort((a, b) => a.start - b.start);
}

String _sameName(String v) => norm(v).replaceFirst(_title, '');

/// Replace every enabled detection with its token.
String apply(String text, List<Detection> detections, Session session) {
  final out = StringBuffer();
  var pos = 0;
  for (final d in [...detections]..sort((a, b) => a.start - b.start)) {
    if (!d.enabled) continue;
    out
      ..write(text.substring(pos, d.start))
      ..write('[${session.tokenFor(d.kind, d.text)}]');
    pos = d.end;
  }
  out.write(text.substring(pos));
  return out.toString();
}

/// Put real values back. Accepts "[PERSON_1]", "[Person 1]" and "PERSON_1". Returns (text, count).
(String, int) restore(String text, Map<String, String> mapping) {
  var count = 0;
  final out = text.replaceAllMapped(_token, (m) {
    final kind = m[1] ?? m[3]!, num = m[2] ?? m[4]!;
    final value = mapping['${kind.toUpperCase()}_$num'];
    if (value == null) return m[0]!;
    count++;
    return value;
  });
  return (out, count);
}

String maskText(String text, Detector detector, Session session) =>
    apply(text, [for (final d in detector.find(text)) if (d.enabled) d], session);
