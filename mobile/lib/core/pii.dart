// Catalogue of personal and protected data the app looks for.
// A port of the desktop app's encryptra/core/pii.py: the patterns are copied verbatim and
// translated by [py] so Python and Dart find the same things. test/detect_test.dart checks this
// against answers produced by the Python code.

final _wordClass = r'\p{L}\p{N}_';   // Python's \w: letters and numbers of every script, and _

/// Translate a Python `re` pattern to a Dart one with the same meaning.
/// Python's \w and \b understand every alphabet; Dart's only understand English letters.
/// Dart's unicode mode also refuses escapes Python allows, such as \" and \'.
String py(String p) {
  final out = StringBuffer();
  var inClass = false;
  // Python's (?i:...) makes part of a pattern ignore case. Dart's engine gets this wrong in some
  // combinations, so letters inside it are spelled out instead: (?i:the) becomes (?:[tT][hH][eE]).
  var ciDepth = 0, depth = 0;
  for (var i = 0; i < p.length; i++) {
    final c = p[i];
    if (!inClass && p.startsWith('(?i:', i)) {
      depth++;
      if (ciDepth == 0) ciDepth = depth;
      out.write('(?:');
      i += 3;
      continue;
    }
    if (!inClass && c == '(' && (i == 0 || p[i - 1] != r'\')) depth++;
    if (!inClass && c == ')' && (i == 0 || p[i - 1] != r'\')) {
      if (depth == ciDepth) ciDepth = 0;
      depth--;
    }
    if (ciDepth > 0 && !inClass && c.toLowerCase() != c.toUpperCase() &&
        (i == 0 || p[i - 1] != r'\') && !(i > 1 && p.startsWith('(?', i - 2))) {
      final u = c.toUpperCase(), l = c.toLowerCase();   // ß has no one-letter capital: leave it
      out.write(u.length == 1 && l.length == 1 ? '[$l$u]' : c);
      continue;
    }
    if (c == r'\' && i + 1 < p.length) {
      final n = p[++i];
      if (n == 'w') {
        out.write(inClass ? _wordClass : '[$_wordClass]');
      } else if (n == 'W' && !inClass) {
        out.write('[^$_wordClass]');
      } else if (n == 'b' && !inClass) {
        out.write('(?:(?<=[$_wordClass])(?![$_wordClass])|(?<![$_wordClass])(?=[$_wordClass]))');
      } else if (RegExp(r'[A-Za-z0-9]').hasMatch(n) || r'^$\.*+?()[]{}|/'.contains(n) || (inClass && n == '-')) {
        out.write('\\$n');
      } else {
        out.write(n); // \" \' \# \  and friends are just the character
      }
      continue;
    }
    if (c == '[' && !inClass) {
      inClass = true;
    } else if (c == ']' && inClass) {
      inClass = false;
    }
    out.write(c);
  }
  return out.toString();
}

RegExp rx(String pattern, {bool ignoreCase = false}) =>
    RegExp(py(pattern), unicode: true, caseSensitive: !ignoreCase);

/// re.escape for word lists.
String esc(String s) => s.replaceAllMapped(RegExp(r'[.*+?^${}()|[\]\\/-]'), (m) => '\\${m[0]}');

const kinds = {
  'PERSON': 'Person',
  'PLACE': 'Place or address',
  'PHONE': 'Phone',
  'EMAIL': 'Email',
  'ID': 'ID number',
  'ACCOUNT': 'Bank account',
  'CARD': 'Payment card',
  'DATE': 'Date',
  'VEHICLE': 'Vehicle plate',
  'ONLINE': 'Online identifier',
  'DESCRIPTION': 'Identifying description',
  'SENSITIVE': 'Protected topic',
  'OTHER': 'Other',
};

const patternKinds = {
  'PHONE', 'EMAIL', 'ID', 'ACCOUNT', 'CARD', 'DATE', 'PLACE', 'VEHICLE', 'ONLINE', 'SENSITIVE', 'DESCRIPTION'
};

bool isDigit(String c) => RegExp(r'\p{Nd}', unicode: true).hasMatch(c);
bool isAlpha(String c) => RegExp(r'\p{L}', unicode: true).hasMatch(c);
String digits(String v) => v.split('').where(isDigit).join();

/// Python's str.isupper(): has cased letters and none of them lowercase.
bool isUpper(String s) => s != s.toLowerCase() && s == s.toUpperCase();

bool _luhn(String value) {
  final d = digits(value).split('').map(int.parse).toList();
  if (d.length < 13 || d.length > 19) return false;
  var total = 0;
  for (var i = 0; i < d.length; i++) {
    var x = d[d.length - 1 - i];
    if (i.isOdd) x = x > 4 ? x * 2 - 9 : x * 2;
    total += x;
  }
  return total % 10 == 0;
}

bool _iban(String value) {
  final s = value.replaceAll(' ', '').toUpperCase();
  if (s.length < 15 || s.length > 34) return false;
  final moved = s.substring(4) + s.substring(0, 4);
  final n = moved.split('').map((c) => int.parse(c, radix: 36).toString()).join();
  return BigInt.parse(n) % BigInt.from(97) == BigInt.one;
}

bool _ip(String value) {
  // Python's ipaddress: IPv4 parts 0-255 with no leading zeros; IPv6 here always has 8 groups (no "::").
  final v4 = RegExp(r'^\d{1,3}(?:\.\d{1,3}){3}$').hasMatch(value);
  if (v4) {
    final parts = value.split('.');
    if (parts.any((p) => int.parse(p) > 255 || (p.length > 1 && p.startsWith('0')))) return false;
    return parts[0] != '127' && value != '0.0.0.0';   // not loopback, not unspecified
  }
  final groups = value.split(':');
  if (groups.length != 8) return false;
  final n = [for (final g in groups) int.parse(g, radix: 16)];
  final zero = n.take(7).every((x) => x == 0);
  return !(zero && (n[7] == 0 || n[7] == 1));
}

bool _mixed(String v) => v.split('').any(isDigit) && v.split('').any(isAlpha);

bool _dni(String value) {
  var s = value.toUpperCase().replaceAll('-', '').replaceAll(' ', '');
  if ('XYZ'.contains(s[0])) s = '${'XYZ'.indexOf(s[0])}${s.substring(1)}';
  return 'TRWAGMYFPDXBNJZSQVHLCKE'[int.parse(s.substring(0, s.length - 1)) % 23] == s[s.length - 1];
}

bool _nir(String value) {
  final s = value.replaceAll(' ', '').toUpperCase().replaceAll('2A', '19').replaceAll('2B', '18');
  if (s.length != 15 || !RegExp(r'^\d+$').hasMatch(s)) return false;
  return 97 - BigInt.parse(s.substring(0, 13)).remainder(BigInt.from(97)).toInt() == int.parse(s.substring(13));
}

bool _nordic(String value) {
  var d = digits(value);
  d = d.substring(d.length > 10 ? d.length - 10 : 0);
  bool date(String day, String month) {
    final m = int.parse(month), dd = int.parse(day) % 60; // Sweden adds 60 to the day for temporary numbers
    return m >= 1 && m <= 12 && dd >= 1 && dd <= 31;
  }

  return date(d.substring(4, 6), d.substring(2, 4)) || date(d.substring(0, 2), d.substring(2, 4));
}

bool _hetu(String v) =>
    '0123456789ABCDEFHJKLMNPRSTUVWXY'[int.parse(v.substring(0, 6) + v.substring(7, 10)) % 31] == v[10].toUpperCase();

bool _ppsn(String value) {
  final s = value.toUpperCase();
  var total = 0;
  for (var i = 0; i < 7; i++) {
    total += int.parse(s[i]) * (8 - i);
  }
  if (s.length == 9 && s[8] != 'W') total += 9 * (s.codeUnitAt(8) - 64);
  return 'WABCDEFGHIJKLMNOPQRSTUV'[total % 23] == s[7];
}

bool _cnp(String v) {
  const w = '279146358279';
  var r = 0;
  for (var i = 0; i < 12; i++) {
    r += int.parse(v[i]) * int.parse(w[i]);
  }
  r %= 11;
  return (r == 10 ? 1 : r) == int.parse(v[12]);
}

bool _belgian(String value) {
  final d = digits(value);
  final body = int.parse(d.substring(0, 9)), check = int.parse(d.substring(9));
  return check == 97 - body % 97 || check == 97 - int.parse('2${d.substring(0, 9)}') % 97;
}

class Pattern {
  final String kind, label;
  final RegExp regex;
  final bool group; // the detail is the last group, which ends where the match ends
  final bool Function(String)? check;
  Pattern(this.kind, this.label, this.regex, {this.group = false, this.check});
}

Pattern _p(String kind, String label, String pattern, {bool i = false, bool group = false, bool Function(String)? check}) =>
    Pattern(kind, label, rx(pattern, ignoreCase: i), group: group, check: check);

const _end = r'(?![\w@])';
const _numEnd = r'(?!\w|\.\d)';
const _months = r'(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|'
    r'Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)';
const _idLabels = r"passport|driver'?s?\s+licen[cs]e|licen[cs]e|voter'?s?\s+card|PVC|VIN|NIN|BVN|TIN|SSN|NHS|"
    r'national\s+ID|ID\s+card|identity\s+card|UNHCR|refugee|asylum|alien|registration|reg|case|file|'
    r'reference|ref|member(?:ship)?|patient|hospital|clinic|MRN|medical\s+record|health\s+plan|'
    r'insurance|policy|student|staff|employee|beneficiary|household|tag|wristband|ration\s+card|'
    r'social\s+security|tax\s+(?:ID|number|code)|VAT|DNI|NIE|NIF|CIF|NUSS|cédula|cedula|carnet|'
    r'pasaporte|passeport|passaporto|paspoort|Reisepass|Personalausweis|Ausweis|Steuer-?ID|Steuernummer|'
    r'Sozialversicherungsnummer|SVNR|AHV|NIR|INSEE|carte\s+vitale|codice\s+fiscale|tessera\s+sanitaria|'
    r'BSN|PESEL|dowód|CPR|personnummer|fødselsnummer|henkilötunnus|HETU|PPSN|PPS|AMKA|EGN|CNP|OIB|'
    r'EMŠO|EMSO|JMBG';
const _euMonths = r'(?:Januar|Jänner|Februar|März|Maerz|Mai|Juni|Juli|Oktober|Dezember'
    r'|janvier|février|fevrier|mars|avril|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre'
    r'|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|noviembre|diciembre'
    r'|gennaio|febbraio|aprile|maggio|giugno|luglio|settembre|ottobre|dicembre'
    r'|januari|februari|maart|mei|augustus'
    r'|janeiro|fevereiro|março|marco|maio|junho|julho|setembro|outubro|dezembro'
    r'|stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia)';
const up = 'A-ZÀ-ÖØ-ÞĀĂĄĆČĎĐĒĖĘĚĞĢĪĮİĶĹĻĽŁŃŅŇŌŐŒŔŘŚŞŠŢŤŪŮŰŲŹŻŽ';
const lo = 'a-zß-öø-ÿāăąćčďđēėęěğģīįıķĺļľłńņňōőœŕřśşšţťūůűųźżž';
const _city = '(?=\\s+[$up][$lo]+)';

final patterns = <Pattern>[
  _p('EMAIL', 'Email address', r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b'),
  _p('PHONE', 'Phone number',
      r'(?<![\w+])(?:'
      r'(?:\+?234[\s.-]?|0)[789][01]\d(?:[\s.-]?\d){7}'
      r'|\+\d{1,3}(?:[\s.-]?\(?\d{1,4}\)?){2,5}'
      r'|\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}'
      r')(?!\w)'),
  _p('ID', 'NIN or BVN', r'(?<![\w.])\d{11}' + _numEnd),
  _p('ID', 'Labelled ID',
      r'\b(?:' + _idLabels + r')\s*(?:no\.?|num(?:ber)?\.?|#|ID)?\s*[:#.\-]?\s*'
          r'([A-Z0-9](?:[A-Z0-9/-]*\d[A-Z0-9/-]*)(?<![/-]))',
      i: true, group: true, check: (v) => v.length >= 4 && !RegExp(r'^(?:19|20)\d\d$').hasMatch(v)),
  _p('ID', 'Passport number', r'\b[A-Z]\d{8}\b'),
  _p('ID', "Driver's licence", r'\b[A-Z]{3}\d{5}[A-Z]{2}\d{2}\b'),
  _p('ID', 'Voter number', r'\b[0-9A-F]{19}\b', check: _mixed),
  _p('ID', 'Tax ID', r'\b\d{8}-\d{4}\b'),
  _p('ID', 'Social Security number', r'\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b'),
  _p('ID', 'National Insurance number', r'\b[A-CEGHJ-PR-TW-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b'),
  _p('ID', 'Refugee or case number', r'\b\d{3}-\d{2}[A-Z]\d{5}\b|\b\d{3}-\d{8}\b'),
  _p('ONLINE', 'Phone IMEI', r'\bIMEI\s*(?:no\.?|number)?\s*[:#]?\s*(\d{15})\b', i: true, group: true),
  _p('CARD', 'Card number', r'(?<![\d-])(?:\d[ -]?){12,18}\d(?![\d-])', check: _luhn),
  _p('ACCOUNT', 'IBAN', r'\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,3})?\b', check: _iban),
  _p('ACCOUNT', 'Bank account (NUBAN)', r'(?<![\w.])\d{10}' + _numEnd),
  _p('DATE', 'Date',
      r'\b(?:\d{1,2}[/.-]\d{1,2}[/.-](?:\d{4}|\d{2})'
      r'|\d{4}-\d{2}-\d{2}'
      '|\\d{1,2}(?:st|nd|rd|th)?\\s+$_months\\.?,?\\s+\\d{4}'
      '|$_months\\.?\\s+\\d{1,2}(?:st|nd|rd|th)?,?\\s+\\d{4})\\b',
      i: true),
  _p('PLACE', 'Street address',
      r"\b(?:No\.?\s*)?\d{1,5}[A-Za-z]?,?\s+(?:[A-Z][\w'’-]+\s+){1,4}"
      r'(?:Street|St|Road|Rd|Avenue|Ave|Close|Crescent|Cres|Lane|Ln|Way|Drive|Dr|Estate|Layout|Quarters|'
      r'Boulevard|Blvd|Court|Ct|Place|Pl|Square|Sq)\b\.?'),
  _p('PLACE', 'GPS coordinates', r'(?<![\d.])-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}(?!\d|\.\d)'),
  _p('PLACE', 'UK postcode', r'\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b'),
  _p('PLACE', 'US ZIP code', r'(?<=\b[A-Z]{2}\s)\d{5}(?:-\d{4})?\b'),
  _p('PLACE', 'Plus code', r'\b[23456789CFGHJMPQRVWX]{4,8}\+[23456789CFGHJMPQRVWX]{2,3}\b'),
  _p('VEHICLE', 'Vehicle plate', r'\b[A-Z]{3}[\s-]?\d{3}[\s-]?[A-Z]{2}\b'),
  _p('ONLINE', 'Web link', r'''\b(?:https?://|www\.)[^\s<>\"']+[^\s<>\"'.,;:!?)\]]'''),
  _p('ONLINE', 'Social media handle', r'(?<![\w@.])@[A-Za-z0-9_](?:[A-Za-z0-9_.]{1,28}[A-Za-z0-9_])?' + _end),
  _p('ONLINE', 'IP address', r'\b(?:\d{1,3}\.){3}\d{1,3}\b|\b(?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{1,4}\b', i: true, check: _ip),
  _p('ONLINE', 'Device MAC address', r'\b(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}\b', i: true),
  _p('ONLINE', 'Crypto wallet', r'\b(?:bc1[02-9ac-hj-np-z]{11,71}|0x[0-9a-fA-F]{40})\b'),
  _p('ID', 'Spanish DNI or NIE', r'\b(?:\d{8}|[XYZ]-?\d{7})-?[A-HJ-NP-TV-Z]\b', i: true, check: _dni),
  _p('ID', 'French social security number',
      r'\b[12]\s?\d{2}\s?(?:0[1-9]|1[0-2]|[2-9]\d)\s?(?:\d{2}|2[AB])\s?\d{3}\s?\d{3}\s?\d{2}\b', check: _nir),
  _p('ID', 'Italian tax code', r'\b[A-Z]{6}\d{2}[ABCDEHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b'),
  _p('ID', 'Nordic personal ID number', r'\b(?:19|20)?\d{6}[-+]\d{4}\b', check: _nordic),
  _p('ID', 'Finnish personal ID', r'\b\d{6}[-+A-FU-Y]\d{3}[0-9A-FHJ-NPR-Y]\b', check: _hetu),
  _p('ID', 'Irish PPS number', r'\b\d{7}[A-W][ABHW]?\b', check: _ppsn),
  _p('ID', 'Romanian personal code', r'\b[1-8]\d{12}\b', check: _cnp),
  _p('ID', 'Belgian national number', r'\b\d{2}\.\d{2}\.\d{2}-\d{3}\.\d{2}\b', check: _belgian),
  _p('ID', 'EU VAT number',
      r'\b(?:ATU\d{8}|BE[01]\d{9}|BG\d{9,10}|CY\d{8}[A-Z]|CZ\d{8,10}|DE\d{9}|DK\d{8}|EE\d{9}|EL\d{9}'
      r'|ES[A-Z0-9]\d{7}[A-Z0-9]|FI\d{8}|FR[A-HJ-NP-Z0-9]{2}\d{9}|HR\d{11}|HU\d{8}|IE\d{7}[A-W][A-I]?'
      r'|IT\d{11}|LT(?:\d{9}|\d{12})|LU\d{8}|LV\d{11}|MT\d{8}|NL\d{9}B\d{2}|PL\d{10}|PT\d{9}|SE\d{10}01'
      r'|SI\d{8}|SK\d{10})\b'),
  _p('ID', 'Passport machine-readable line',
      r'(?<![A-Z0-9<])(?:P[A-Z<][A-Z<]{3}[A-Z<]{39}'
      r'|[A-Z0-9<]{9}\d[A-Z<]{3}\d{7}[MFX<]\d{7}[A-Z0-9<]{14}\d{2})(?![A-Z0-9<])'),
  _p('PHONE', 'Phone number',
      r'(?<![\w+])(?:'
      r'0[1-9](?:[\s.]\d{2}){4}'
      r'|07\d{3}\s\d{6}'
      r'|01[5-7]\d{1,2}[\s/-]\d{6,8}'
      r'|3\d{2}[\s.-]\d{6,7}'
      r'|[6789]\d{2}(?:\s\d{3}\s\d{3}|\s\d{2}\s\d{2}\s\d{2})'
      r')(?!\w)'),
  _p('PLACE', 'Postcode', r'\b(?:\d{5}|[1-9]\d{3}\s?(?!SA|SD|SS)[A-Z]{2}|\d{2}-\d{3}|\d{4}-\d{3})' + _city),
  _p('PLACE', 'Irish Eircode',
      r'\b(?:[AC-FHKNPRTV-Y]\d{2}|D6W)\s?(?=[0-9AC-FHKNPRTV-Y]{0,3}[AC-FHKNPRTV-Y])'
      r'[0-9AC-FHKNPRTV-Y]{4}\b'),
  _p('PLACE', 'Street address',
      '\\b[$up][$lo-]*(?:straße|strasse|str\\.|weg|gasse|platz|allee|damm|ufer|straat|laan|plein|gracht'
      '|singel|vej|gatan|vägen|veien|gata)\\s+\\d{1,4}[a-z]?\\b'
      '|\\b(?:\\d{1,4}(?:\\s?(?:bis|ter))?,?\\s+)?'
      '(?:[Rr]ue|[Aa]venue|[Aa]v\\.|[Bb]oulevard|[Bb]d|Place|[Cc]hemin|[Ii]mpasse|[Aa]llée|[Qq]uai|[Cc]alle'
      '|[Cc]/|[Aa]venida|Plaza|[Pp]aseo|Via|[Vv]iale|[Pp]iazza|Corso|[Vv]icolo|[Rr]ua|Largo|[Tt]ravessa'
      '|[Pp]raça|[Uu]lica|[Uu]l\\.|[Aa]leja)'
      "\\s+(?:(?:de|del|de la|des|du|da|do|dos|di|della|la|le|les|l')\\s*)*[$up][$lo'’-]+"
      "(?:\\s+[$up][$lo'’-]+){0,3}(?:,?\\s+(?:n\\.?\\s?º?\\s?)?\\d{1,4}[a-z]?\\b)?",
      check: (v) => v.split('').any(isDigit)),
  _p('DATE', 'Date', '\\b\\d{1,2}(?:\\.|º|er)?\\s+(?:de\\s+)?(?:$_euMonths|$_months)\\s+(?:de\\s+)?\\d{4}\\b', i: true),
  _p('VEHICLE', 'Vehicle plate',
      r'\b(?:[A-Z]{2}[-\s]?\d{3}[-\s]?[A-Z]{2}|(?!19|20)\d{4}[\s-]?[BCDFGHJKLMNPRSTVWXYZ]{3}'
      r'|[A-ZÄÖÜ]{1,3}-[A-Z]{1,2}\s?\d{1,4}[EH]?|[A-Z]{2}\d{2}\s?[A-Z]{3})\b'),
];

const sensitive = <String, List<String>>{
  'Health': [
    'HIV', 'AIDS', 'HIV positive', 'antiretroviral', 'ARV', 'tuberculosis', 'TB', 'hepatitis', 'cholera',
    'pregnant', 'pregnancy', 'miscarriage', 'abortion', 'stillbirth', 'fistula', 'VVF', 'sickle cell',
    'STI', 'STD', 'syphilis', 'gonorrhoea', 'cancer', 'diabetes', 'epilepsy', 'HIV status', 'diagnosis',
    'diagnosed', 'disability', 'disabled', 'blind', 'deaf', 'amputee', 'wheelchair', 'mental health',
    'depression', 'anxiety', 'PTSD', 'trauma', 'psychiatric', 'psychosis', 'schizophrenia', 'bipolar',
    'suicide', 'suicidal', 'self-harm', 'substance abuse', 'addiction', 'malnourished', 'malnutrition',
    'medication', 'prescription', 'dementia', "Alzheimer's", 'autism', 'autistic', 'ADHD', 'dialysis',
    'chemotherapy', 'transplant', 'infertility', 'IVF', 'hearing impaired', 'visually impaired', 'Down syndrome',
    'cerebral palsy', 'stroke', 'HIV-positive', 'PrEP',
  ],
  'Sexual life or orientation': [
    'gay', 'lesbian', 'bisexual', 'transgender', 'LGBT', 'LGBTQ', 'LGBTQI', 'LGBTQ+', 'queer', 'intersex',
    'homosexual', 'sexual orientation', 'gender identity', 'sex worker', 'sex work', 'non-binary',
    'trans woman', 'trans man', 'same-sex',
  ],
  'Violence and abuse': [
    'rape', 'raped', 'sexual assault', 'sexual abuse', 'sexually abused', 'sexual violence', 'defilement',
    'molested', 'incest', 'FGM', 'female genital mutilation', 'domestic violence', 'GBV',
    'gender-based violence', 'intimate partner violence', 'child marriage', 'forced marriage', 'early marriage',
    'trafficking', 'trafficked', 'child labour', 'abducted', 'kidnapped', 'torture', 'survivor',
  ],
  'Religion or belief': [
    'Muslim', 'Christian', 'Catholic', 'Anglican', 'Pentecostal', 'Islam', 'Islamic', 'Christianity',
    'Ahmadiyya', 'Shia', 'Shiite', 'Sunni', 'atheist', 'traditional religion', 'apostate', 'Jewish', 'Judaism',
    'Protestant', 'Evangelical', 'Lutheran', 'Orthodox', 'Coptic', 'Hindu', 'Buddhist', 'Sikh', "Jehovah's Witness",
    'Mormon', "Baha'i", 'Yazidi', 'Alevi',
  ],
  'Ethnic origin': [
    'Hausa', 'Fulani', 'Yoruba', 'Igbo', 'Kanuri', 'Tiv', 'Ijaw', 'Ibibio', 'Nupe', 'Edo', 'Urhobo', 'Efik',
    'Berom', 'Gwari', 'Shuwa Arab', 'Rohingya', 'ethnicity', 'tribe', 'tribal', 'indigene', 'Roma', 'Romani',
    'Sinti', 'Gypsy', 'Traveller', 'Kurdish', 'Kurd', 'Amazigh', 'Berber', 'Tuareg', 'Uyghur', 'Hazara',
    'racial origin', 'ethnic minority',
  ],
  'Political opinion': [
    'political party', 'party member', 'APC', 'PDP', 'Labour Party', 'NNPP', 'activist', 'protester',
    'IPOB', 'separatist',
  ],
  'Criminal record': [
    'arrested', 'convicted', 'conviction', 'prison', 'prisoner', 'detained', 'detention', 'custody',
    'criminal record', 'charged with', 'on bail', 'parole', 'ex-convict', 'ex-combatant', 'insurgent',
    'Boko Haram', 'ISWAP', 'militant',
  ],
  'Immigration status': [
    'asylum', 'asylum seeker', 'refugee status', 'undocumented', 'deported', 'deportation', 'stateless',
    'visa overstay', 'irregular migrant', 'IDP', 'internally displaced', 'residence permit',
    'subsidiary protection', 'Dublin transfer', 'detention centre', 'rejected asylum', 'sans-papiers',
    'humanitarian protection',
  ],
  'Biometric or genetic': [
    'fingerprint', 'fingerprints', 'biometric', 'biometrics', 'iris scan', 'facial recognition', 'DNA',
    'genetic', 'blood group', 'genotype',
  ],
  'Trade union': ['trade union', 'union member', 'NLC', 'ASUU'],
};

List<String> byLengthDesc(Iterable<String> words) {
  final l = words.toList();
  // Python's sorted(key=len, reverse=True) is stable: equal lengths keep their order.
  final idx = {for (var i = 0; i < l.length; i++) l[i]: i};
  return l..sort((a, b) => b.length != a.length ? b.length - a.length : idx[a]! - idx[b]!);
}

final _sensitiveRx = [
  for (final t in sensitive.entries)
    (t.key, rx(r'(?<![\w-])(?:' + byLengthDesc(t.value).map(esc).join('|') + r')(?![\w-])', ignoreCase: true)),
];
// Short capitalised acronyms (TB, ARV, APC) only count when written in capitals.
final _acronyms = {for (final w in sensitive.values.expand((x) => x)) if (isUpper(w) && w.length <= 5) w};

const _roles = r'village head|ward head|district head|community leader|traditional ruler|chief imam|imam|emir|'
    r'oba|sarki|headmaster|headmistress|head teacher|councillor|chairman|chairwoman|'
    r'youth leader|women leader|camp chairman|camp leader|block leader|zone leader|midwife';
const _words = r"(?:\s+[a-z'’-]+)";
final _clueRx = [
  ('Only one of a kind',
      rx(r'\b(?i:the only|the one (?:who|that)|the (?:woman|man|girl|boy|lady|child|widow) who)' + _words + '{1,5}'), 3),
  ('Role in the community', rx(r'\b(?i:(?:the|our|their|a former)\s+(?:' + _roles + r'))\b'), 2),
  ('Related to someone known',
      rx(r'\b(?i:(?:wife|husband|son|daughter|mother|father|brother|sister|widow|child|niece|nephew)\s+of\s+the)' +
          _words + '{1,3}'), 3),
  ('Age',
      rx(r'(?i:\b(?:aged|age:)\s*\d{1,3}\b'
          r'|\b\d{1,3}[-\s](?:years?|yrs?)[-\s]old\b|\b\d{1,3}\s?(?:y/o|yo)\b'
          r'|\b\d{1,3}\s+(?:ans|Jahre\s+alt|años|anni|jaar\s+oud|anos|lat)\b)'), 1),
];
final _clueTail = rx(r'(?:\s+(?:in|at|on|of|from|to|with|and|or|who|that|the|a|an|is|was|has|had|her|his))+$',
    ignoreCase: true);

typedef Found = ({int start, int end, String text, String kind, String label});

Iterable<Found> findClues(String text) sync* {
  for (final (label, r, fewest) in _clueRx) {
    for (final m in r.allMatches(text)) {
      final value = m[0]!.replaceFirst(_clueTail, '');
      if (value.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).length >= fewest) {
        yield (start: m.start, end: m.start + value.length, text: value, kind: 'DESCRIPTION', label: label);
      }
    }
  }
}

Iterable<Found> findPatterns(String text, Set<String> enabled) sync* {
  for (final p in patterns) {
    if (!enabled.contains(p.kind)) continue;
    for (final m in p.regex.allMatches(text)) {
      final value = p.group ? m[m.groupCount] : m[0];
      if (value == null || value.isEmpty || (p.check != null && !p.check!(value))) continue;
      final start = p.group ? m.end - value.length : m.start;
      yield (start: start, end: start + value.length, text: value, kind: p.kind, label: p.label);
    }
  }
}

Iterable<Found> findSensitive(String text) sync* {
  for (final (topic, r) in _sensitiveRx) {
    for (final m in r.allMatches(text)) {
      final word = m[0]!;
      if (_acronyms.contains(word.toUpperCase()) && !isUpper(word)) continue;
      yield (start: m.start, end: m.end, text: word, kind: 'SENSITIVE', label: topic);
    }
  }
}
