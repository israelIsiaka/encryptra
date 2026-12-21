"""Catalogue of personal and protected data the app looks for.

Two groups:

* Identifiers: details that point to one person (names are handled in
  masking.py). Found by pattern, and checked where a check exists (card
  numbers by the Luhn check, IBANs by mod-97, IP addresses by range).
* Protected (special category) data: topics the law treats as sensitive
  under the Nigeria Data Protection Act 2023 (s. 30), GDPR Art. 9 and 10, and
  safeguarding practice. These are listed for staff to decide on, because the
  AI often needs the topic ("needs legal aid for an asylum case") once the
  person is hidden.

The README section "What counts as personal and protected data" mirrors this file.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Callable
from dataclasses import dataclass

# Kinds of detail, in the order they are shown to staff.
KINDS = {
    "PERSON": "Person",
    "PLACE": "Place or address",
    "REGION": "Country, state or region",
    "PHONE": "Phone",
    "EMAIL": "Email",
    "ID": "ID number",
    "ACCOUNT": "Bank account",
    "CARD": "Payment card",
    "DATE": "Date",
    "VEHICLE": "Vehicle plate",
    "ONLINE": "Online identifier",
    "DESCRIPTION": "Identifying description",
    "SENSITIVE": "Protected topic",
    "OTHER": "Other",
}

# Pattern groups staff can switch on or off in Settings, by kind.
PATTERN_KINDS = ("PHONE", "EMAIL", "ID", "ACCOUNT", "CARD", "DATE", "PLACE", "REGION", "VEHICLE", "ONLINE",
                 "SENSITIVE", "DESCRIPTION")


def _luhn(value: str) -> bool:
    digits = [int(c) for c in value if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def _iban(value: str) -> bool:
    s = value.replace(" ", "").upper()
    if not 15 <= len(s) <= 34:
        return False
    moved = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in moved)) % 97 == 1


def _ip(value: str) -> bool:
    try:
        addr = ipaddress.ip_address(value)
    except ValueError:
        return False
    return not (addr.is_loopback or addr.is_unspecified)


def _mixed(value: str) -> bool:
    """Long codes count only if they mix letters and digits (avoids ordinary words)."""
    return any(c.isdigit() for c in value) and any(c.isalpha() for c in value)


def _digits(value: str) -> str:
    return "".join(c for c in value if c.isdigit())


# ---- European national ID checks: each number carries its own check digit or letter ---------
def _dni(value: str) -> bool:
    """Spanish DNI (12345678Z) and NIE (X1234567L): the letter is the number mod 23."""
    s = value.upper().replace("-", "").replace(" ", "")
    if s[0] in "XYZ":
        s = str("XYZ".index(s[0])) + s[1:]
    return "TRWAGMYFPDXBNJZSQVHLCKE"[int(s[:-1]) % 23] == s[-1]


def _nir(value: str) -> bool:
    """French social security number (NIR): the last two digits are 97 minus the rest mod 97."""
    s = value.replace(" ", "").upper().replace("2A", "19").replace("2B", "18")   # Corsica
    return len(s) == 15 and s.isdigit() and 97 - int(s[:13]) % 97 == int(s[13:])


def _nordic(value: str) -> bool:
    """Swedish personnummer and Danish CPR (YYMMDD-NNNN / DDMMYY-NNNN): the first six digits are a date."""
    d = _digits(value)[-10:]

    def date(day: str, month: str) -> bool:
        return 1 <= int(month) <= 12 and 1 <= int(day) % 60 <= 31   # Sweden adds 60 to the day for temporary numbers

    return date(d[4:6], d[2:4]) or date(d[0:2], d[2:4])


def _hetu(value: str) -> bool:
    """Finnish personal identity code: the last character is DDMMYYNNN mod 31."""
    return "0123456789ABCDEFHJKLMNPRSTUVWXY"[int(value[:6] + value[7:10]) % 31] == value[10].upper()


def _ppsn(value: str) -> bool:
    """Irish PPS number: weighted digit sum (plus the second letter) mod 23 gives the check letter."""
    s = value.upper()
    total = sum(int(d) * (8 - i) for i, d in enumerate(s[:7]))
    if len(s) == 9 and s[8] != "W":
        total += 9 * (ord(s[8]) - 64)
    return "WABCDEFGHIJKLMNOPQRSTUV"[total % 23] == s[7]


def _cnp(value: str) -> bool:
    """Romanian personal numeric code (CNP): weighted sum mod 11 (10 counts as 1)."""
    r = sum(int(a) * int(b) for a, b in zip(value[:12], "279146358279", strict=True)) % 11
    return (1 if r == 10 else r) == int(value[12])


def _belgian(value: str) -> bool:
    """Belgian national number (85.07.30-033.28): 97 minus the first nine digits mod 97 (with a 2 in front
    for people born from 2000)."""
    d = _digits(value)
    body, check = int(d[:9]), int(d[9:])
    return check in (97 - body % 97, 97 - int("2" + d[:9]) % 97)


@dataclass(frozen=True)
class Pattern:
    kind: str
    label: str            # shown to staff as "Found by"
    regex: re.Pattern
    group: int = 0        # which group holds the detail itself
    check: Callable[[str], bool] | None = None


def _p(kind, label, pattern, flags=0, group=0, check=None) -> Pattern:
    return Pattern(kind, label, re.compile(pattern, flags), group, check)


_END = r"(?![\w@])"          # not followed by a word character
_NUM_END = r"(?!\w|\.\d)"    # a number may end a sentence
_MONTHS = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|"
           r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
_ID_LABELS = (r"passport|driver'?s?\s+licen[cs]e|licen[cs]e|voter'?s?\s+card|PVC|VIN|NIN|BVN|TIN|SSN|NHS|"
              r"national\s+ID|ID\s+card|identity\s+card|UNHCR|refugee|asylum|alien|registration|reg|case|file|"
              r"reference|ref|member(?:ship)?|patient|hospital|clinic|MRN|medical\s+record|health\s+plan|"
              r"insurance|policy|student|staff|employee|beneficiary|household|tag|wristband|ration\s+card|"
              # European ID documents and numbers, in their own languages
              r"social\s+security|tax\s+(?:ID|number|code)|VAT|DNI|NIE|NIF|CIF|NUSS|cédula|cedula|carnet|"
              r"pasaporte|passeport|passaporto|paspoort|Reisepass|Personalausweis|Ausweis|Steuer-?ID|Steuernummer|"
              r"Sozialversicherungsnummer|SVNR|AHV|NIR|INSEE|carte\s+vitale|codice\s+fiscale|tessera\s+sanitaria|"
              r"BSN|PESEL|dowód|CPR|personnummer|fødselsnummer|henkilötunnus|HETU|PPSN|PPS|AMKA|EGN|CNP|OIB|"
              r"EMŠO|EMSO|JMBG")
_EU_MONTHS = (
    r"(?:Januar|Jänner|Februar|März|Maerz|Mai|Juni|Juli|Oktober|Dezember"                           # German
    r"|janvier|février|fevrier|mars|avril|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre"
    r"|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|noviembre|diciembre"
    r"|gennaio|febbraio|aprile|maggio|giugno|luglio|settembre|ottobre|dicembre"                        # Italian
    r"|januari|februari|maart|mei|augustus"                                                            # Dutch
    r"|janeiro|fevereiro|março|marco|maio|junho|julho|setembro|outubro|dezembro"                       # Portuguese
    r"|stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia)")
# EU letters for addresses and cities: "Müller", "Łódź", "Évora".
_UP = "A-ZÀ-ÖØ-ÞĀĂĄĆČĎĐĒĖĘĚĞĢĪĮİĶĹĻĽŁŃŅŇŌŐŒŔŘŚŞŠŢŤŪŮŰŲŹŻŽ"
_LO = "a-zß-öø-ÿāăąćčďđēėęěğģīįıķĺļľłńņňōőœŕřśşšţťūůűųźżž"
_CITY = rf"(?=\s+[{_UP}][{_LO}]+)"   # a postcode is only counted when a town name follows it

PATTERNS: list[Pattern] = [
    # ---- contact --------------------------------------------------------------
    _p("EMAIL", "Email address", r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    _p("PHONE", "Phone number",
       r"(?<![\w+])(?:"
       r"(?:\+?234[\s.-]?|0)[789][01]\d(?:[\s.-]?\d){7}"        # Nigerian mobile
       r"|\+\d{1,3}(?:[\s.-]?\(?\d{1,4}\)?){2,5}"               # international
       r"|\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}"                    # 555-123-4567
       r")(?!\w)"),

    # ---- government and organisation IDs -----------------------------------------
    _p("ID", "NIN or BVN", r"(?<![\w.])\d{11}" + _NUM_END),
    # One extra word or a bracket may sit between the label and "no.": "ration card (card no. RC-55190)".
    _p("ID", "Labelled ID", r"\b(?:" + _ID_LABELS + r")\s*\(?\s*(?:(?:[a-z]+\s+)?(?:no\.?|num(?:ber)?\.?|#|ID))?"
       r"\s*[:#.\-]?\s*"
       r"([A-Z0-9](?:[A-Z0-9/-]*\d[A-Z0-9/-]*)(?<![/-]))", re.IGNORECASE, group=1,
       check=lambda v: len(v) >= 4 and not re.fullmatch(r"(?:19|20)\d\d", v)),   # "case 2024" is a year
    _p("ID", "Passport number", r"\b[A-Z]\d{8}\b"),                                   # Nigerian passport
    _p("ID", "Driver's licence", r"\b[A-Z]{3}\d{5}[A-Z]{2}\d{2}\b"),                  # Nigerian licence
    _p("ID", "Voter number", r"\b[0-9A-F]{19}\b", check=_mixed),                       # Nigerian VIN
    _p("ID", "Tax ID", r"\b\d{8}-\d{4}\b"),                                           # Nigerian TIN
    _p("ID", "Social Security number", r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"),
    _p("ID", "National Insurance number", r"\b[A-CEGHJ-PR-TW-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b"),
    _p("ID", "Refugee or case number", r"\b\d{3}-\d{2}[A-Z]\d{5}\b|\b\d{3}-\d{8}\b"),    # UNHCR proGres styles

    # IMEIs pass the card check too, so the labelled form is listed first and wins.
    _p("ONLINE", "Phone IMEI", r"\bIMEI\s*(?:no\.?|number)?\s*[:#]?\s*(\d{15})\b", re.IGNORECASE, group=1),

    # ---- money -----------------------------------------------------------------
    _p("CARD", "Card number", r"(?<![\d-])(?:\d[ -]?){12,18}\d(?![\d-])", check=_luhn),
    _p("ACCOUNT", "IBAN", r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,3})?\b", check=_iban),
    _p("ACCOUNT", "Bank account (NUBAN)", r"(?<![\w.])\d{10}" + _NUM_END),

    # ---- dates -------------------------------------------------------------------
    _p("DATE", "Date",
       r"\b(?:\d{1,2}[/.-]\d{1,2}[/.-](?:\d{4}|\d{2})"
       r"|\d{4}-\d{2}-\d{2}"
       rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+{_MONTHS}\.?,?\s+\d{{4}}"
       rf"|{_MONTHS}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}"
       # No year ("on 3 March", "Jan 21st"): the month must be capitalised, so "she may 5 times" is not a date.
       rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+(?-i:(?=[A-Z])){_MONTHS}"
       rf"|(?-i:(?=[A-Z])){_MONTHS}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?)\b", re.IGNORECASE),

    # ---- places ------------------------------------------------------------------
    _p("PLACE", "Street address",
       r"\b(?:No\.?\s*)?\d{1,5}[A-Za-z]?,?\s+(?:[A-Z][\w'’-]+\s+){1,4}"
       r"(?:Street|St|Road|Rd|Avenue|Ave|Close|Crescent|Cres|Lane|Ln|Way|Drive|Dr|Estate|Layout|Quarters|"
       r"Boulevard|Blvd|Court|Ct|Place|Pl|Square|Sq)\b\.?"),
    _p("PLACE", "GPS coordinates", r"(?<![\d.])-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}(?!\d|\.\d)"),
    _p("PLACE", "UK postcode", r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b"),
    _p("PLACE", "US ZIP code", r"(?<=\b[A-Z]{2}\s)\d{5}(?:-\d{4})?\b"),
    _p("PLACE", "Plus code", r"\b[23456789CFGHJMPQRVWX]{4,8}\+[23456789CFGHJMPQRVWX]{2,3}\b"),

    # ---- vehicles ----------------------------------------------------------------
    _p("VEHICLE", "Vehicle plate", r"\b[A-Z]{3}[\s-]?\d{3}[\s-]?[A-Z]{2}\b"),          # Nigerian plate

    # ---- online ------------------------------------------------------------------
    _p("ONLINE", "Web link", r"\b(?:https?://|www\.)[^\s<>\"']+[^\s<>\"'.,;:!?)\]]"),
    _p("ONLINE", "Social media handle", r"(?<![\w@.])@[A-Za-z0-9_](?:[A-Za-z0-9_.]{1,28}[A-Za-z0-9_])?" + _END),
    _p("ONLINE", "IP address", r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b(?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{1,4}\b",
       re.IGNORECASE, check=_ip),
    _p("ONLINE", "Device MAC address", r"\b(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}\b", re.IGNORECASE),
    _p("ONLINE", "Crypto wallet", r"\b(?:bc1[02-9ac-hj-np-z]{11,71}|0x[0-9a-fA-F]{40})\b"),

    # ---- Europe ----------------------------------------------------------------------------
    # National ID numbers. Where the number has a check digit or letter, it must be right.
    _p("ID", "Spanish DNI or NIE", r"\b(?:\d{8}|[XYZ]-?\d{7})-?[A-HJ-NP-TV-Z]\b", re.IGNORECASE, check=_dni),
    _p("ID", "French social security number",
       r"\b[12]\s?\d{2}\s?(?:0[1-9]|1[0-2]|[2-9]\d)\s?(?:\d{2}|2[AB])\s?\d{3}\s?\d{3}\s?\d{2}\b", check=_nir),
    _p("ID", "Italian tax code", r"\b[A-Z]{6}\d{2}[ABCDEHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b"),
    _p("ID", "Nordic personal ID number", r"\b(?:19|20)?\d{6}[-+]\d{4}\b", check=_nordic),
    _p("ID", "Finnish personal ID", r"\b\d{6}[-+A-FU-Y]\d{3}[0-9A-FHJ-NPR-Y]\b", check=_hetu),
    _p("ID", "Irish PPS number", r"\b\d{7}[A-W][ABHW]?\b", check=_ppsn),
    _p("ID", "Romanian personal code", r"\b[1-8]\d{12}\b", check=_cnp),
    _p("ID", "Belgian national number", r"\b\d{2}\.\d{2}\.\d{2}-\d{3}\.\d{2}\b", check=_belgian),
    _p("ID", "EU VAT number",
       r"\b(?:ATU\d{8}|BE[01]\d{9}|BG\d{9,10}|CY\d{8}[A-Z]|CZ\d{8,10}|DE\d{9}|DK\d{8}|EE\d{9}|EL\d{9}"
       r"|ES[A-Z0-9]\d{7}[A-Z0-9]|FI\d{8}|FR[A-HJ-NP-Z0-9]{2}\d{9}|HR\d{11}|HU\d{8}|IE\d{7}[A-W][A-I]?"
       r"|IT\d{11}|LT(?:\d{9}|\d{12})|LU\d{8}|LV\d{11}|MT\d{8}|NL\d{9}B\d{2}|PL\d{10}|PT\d{9}|SE\d{10}01"
       r"|SI\d{8}|SK\d{10})\b"),
    _p("ID", "Passport machine-readable line",
       r"(?<![A-Z0-9<])(?:P[A-Z<][A-Z<]{3}[A-Z<]{39}"
       r"|[A-Z0-9<]{9}\d[A-Z<]{3}\d{7}[MFX<]\d{7}[A-Z0-9<]{14}\d{2})(?![A-Z0-9<])"),

    # Phone numbers written the local way (with spaces or dots, so plain long numbers stay accounts).
    _p("PHONE", "Phone number",
       r"(?<![\w+])(?:"
       r"0[1-9](?:[\s.]\d{2}){4}"                       # France: 06 12 34 56 78
       r"|07\d{3}\s\d{6}"                               # UK mobile: 07700 900123
       r"|01[5-7]\d{1,2}[\s/-]\d{6,8}"                  # Germany and Austria mobile: 0151 23456789
       r"|3\d{2}[\s.-]\d{6,7}"                          # Italy mobile: 333 1234567
       r"|[6789]\d{2}(?:\s\d{3}\s\d{3}|\s\d{2}\s\d{2}\s\d{2})"   # Spain: 612 345 678
       r")(?!\w)"),

    # Postcodes, counted only with the town after them: "10115 Berlin", "1012 AB Amsterdam", "00-950 Warszawa".
    _p("PLACE", "Postcode", r"\b(?:\d{5}|[1-9]\d{3}\s?(?!SA|SD|SS)[A-Z]{2}|\d{2}-\d{3}|\d{4}-\d{3})" + _CITY),
    _p("PLACE", "Irish Eircode", r"\b(?:[AC-FHKNPRTV-Y]\d{2}|D6W)\s?(?=[0-9AC-FHKNPRTV-Y]{0,3}[AC-FHKNPRTV-Y])"
       r"[0-9AC-FHKNPRTV-Y]{4}\b"),
    # Street addresses with a house number: "Hauptstraße 12", "12 rue de Rivoli", "Calle Mayor 5", "Via Roma 10".
    _p("PLACE", "Street address",
       rf"\b[{_UP}][{_LO}-]*(?:straße|strasse|str\.|weg|gasse|platz|allee|damm|ufer|straat|laan|plein|gracht"
       rf"|singel|vej|gatan|vägen|veien|gata)\s+\d{{1,4}}[a-z]?\b"
       rf"|\b(?:\d{{1,4}}(?:\s?(?:bis|ter))?,?\s+)?"
       # Words that are also English ("place", "via", "plaza", "corso", "largo") must be capitalised.
       rf"(?:[Rr]ue|[Aa]venue|[Aa]v\.|[Bb]oulevard|[Bb]d|Place|[Cc]hemin|[Ii]mpasse|[Aa]llée|[Qq]uai|[Cc]alle"
       rf"|[Cc]/|[Aa]venida|Plaza|[Pp]aseo|Via|[Vv]iale|[Pp]iazza|Corso|[Vv]icolo|[Rr]ua|Largo|[Tt]ravessa"
       rf"|[Pp]raça|[Uu]lica|[Uu]l\.|[Aa]leja)"
       rf"\s+(?:(?:de|del|de la|des|du|da|do|dos|di|della|la|le|les|l')\s*)*[{_UP}][{_LO}'’-]+"
       rf"(?:\s+[{_UP}][{_LO}'’-]+){{0,3}}(?:,?\s+(?:n\.?\s?º?\s?)?\d{{1,4}}[a-z]?\b)?",
       check=lambda v: any(c.isdigit() for c in v)),   # "Place Bellecour" without a house number is not an address

    # Dates in European languages: "12. März 2024", "3 de mayo de 1990", "1er janvier 2020", "12. April 2024".
    _p("DATE", "Date", rf"\b\d{{1,2}}(?:\.|º|er)?\s+(?:de\s+)?(?:{_EU_MONTHS}|{_MONTHS})\s+(?:de\s+)?\d{{4}}\b",
       re.IGNORECASE),

    # Number plates: French and Italian (AB-123-CD), Spanish (1234 BCD), German (B-AB 1234), UK (AB12 CDE).
    _p("VEHICLE", "Vehicle plate",
       r"\b(?:[A-Z]{2}[-\s]?\d{3}[-\s]?[A-Z]{2}|(?!19|20)\d{4}[\s-]?[BCDFGHJKLMNPRSTVWXYZ]{3}"   # not "2024 MSF"
       r"|[A-ZÄÖÜ]{1,3}-[A-Z]{1,2}\s?\d{1,4}[EH]?|[A-Z]{2}\d{2}\s?[A-Z]{3})\b"),
]

# Protected topics. Matched as whole words or phrases, case-insensitive.
SENSITIVE: dict[str, list[str]] = {
    "Health": [
        "HIV", "AIDS", "HIV positive", "antiretroviral", "ARV", "tuberculosis", "TB", "hepatitis", "cholera",
        "pregnant", "pregnancy", "miscarriage", "abortion", "stillbirth", "fistula", "VVF", "sickle cell",
        "STI", "STD", "syphilis", "gonorrhoea", "cancer", "diabetes", "epilepsy", "HIV status", "diagnosis",
        "diagnosed", "disability", "disabled", "blind", "deaf", "amputee", "wheelchair", "mental health",
        "depression", "anxiety", "PTSD", "trauma", "psychiatric", "psychosis", "schizophrenia", "bipolar",
        "suicide", "suicidal", "self-harm", "substance abuse", "addiction", "malnourished", "malnutrition",
        "medication", "prescription", "dementia", "Alzheimer's", "autism", "autistic", "ADHD", "dialysis",
        "chemotherapy", "transplant", "infertility", "IVF", "hearing impaired", "visually impaired", "Down syndrome",
        "cerebral palsy", "stroke", "HIV-positive", "PrEP",
    ],
    "Sexual life or orientation": [
        "gay", "lesbian", "bisexual", "transgender", "LGBT", "LGBTQ", "LGBTQI", "LGBTQ+", "queer", "intersex",
        "homosexual", "sexual orientation", "gender identity", "sex worker", "sex work", "non-binary",
        "trans woman", "trans man", "same-sex",
    ],
    "Violence and abuse": [
        "rape", "raped", "sexual assault", "sexual abuse", "sexually abused", "sexual violence", "defilement",
        "molested", "incest", "FGM", "female genital mutilation", "domestic violence", "GBV",
        "gender-based violence", "intimate partner violence", "child marriage", "forced marriage", "early marriage",
        "trafficking", "trafficked", "child labour", "abducted", "kidnapped", "torture", "survivor",
    ],
    "Religion or belief": [
        "Muslim", "Christian", "Catholic", "Anglican", "Pentecostal", "Islam", "Islamic", "Christianity",
        "Ahmadiyya", "Shia", "Shiite", "Sunni", "atheist", "traditional religion", "apostate", "Jewish", "Judaism",
        "Protestant", "Evangelical", "Lutheran", "Orthodox", "Coptic", "Hindu", "Buddhist", "Sikh", "Jehovah's Witness",
        "Mormon", "Baha'i", "Yazidi", "Alevi",
    ],
    "Ethnic origin": [
        "Hausa", "Fulani", "Yoruba", "Igbo", "Kanuri", "Tiv", "Ijaw", "Ibibio", "Nupe", "Edo", "Urhobo", "Efik",
        "Berom", "Gwari", "Shuwa Arab", "Rohingya", "ethnicity", "tribe", "tribal", "indigene", "Roma", "Romani",
        "Sinti", "Gypsy", "Traveller", "Kurdish", "Kurd", "Amazigh", "Berber", "Tuareg", "Uyghur", "Hazara",
        "racial origin", "ethnic minority",
    ],
    "Political opinion": [
        "political party", "party member", "APC", "PDP", "Labour Party", "NNPP", "activist", "protester",
        "IPOB", "separatist",
    ],
    "Criminal record": [
        "arrested", "convicted", "conviction", "prison", "prisoner", "detained", "detention", "custody",
        "criminal record", "charged with", "on bail", "parole", "ex-convict", "ex-combatant", "insurgent",
        "Boko Haram", "ISWAP", "militant",
    ],
    "Immigration status": [
        "asylum", "asylum seeker", "refugee status", "undocumented", "deported", "deportation", "stateless",
        "visa overstay", "irregular migrant", "IDP", "internally displaced", "residence permit",
        "subsidiary protection", "Dublin transfer", "detention centre", "rejected asylum", "sans-papiers",
        "humanitarian protection",
    ],
    "Biometric or genetic": [
        "fingerprint", "fingerprints", "biometric", "biometrics", "iris scan", "facial recognition", "DNA",
        "genetic", "blood group", "genotype",
    ],
    "Trade union": ["trade union", "union member", "NLC", "ASUU"],
}

# The same topics in French, for francophone case notes (Benin, Togo, Senegal, Cameroon, Côte d'Ivoire, France).
# Feminine and plural forms are listed: French words change with the person.
SENSITIVE_FR: dict[str, list[str]] = {
    "Health": [
        "VIH", "SIDA", "séropositif", "séropositive", "séropositifs", "antirétroviral", "antirétroviraux",
        "tuberculose", "hépatite", "choléra", "paludisme grave", "enceinte", "grossesse", "fausse couche",
        "avortement", "mort-né", "fistule obstétricale", "drépanocytose", "drépanocytaire", "IST", "syphilis",
        "gonorrhée", "cancer", "diabète", "diabétique", "épilepsie", "épileptique", "diagnostiqué",
        "diagnostiquée", "handicap", "handicapé", "handicapée", "aveugle", "aveugles", "malvoyant", "malvoyante",
        "sourd", "sourde", "malentendant", "malentendante", "amputé", "amputée", "fauteuil roulant",
        "santé mentale", "dépression", "dépressive", "dépressif", "anxiété", "stress post-traumatique",
        "traumatisme", "psychiatrique", "psychose", "schizophrénie", "schizophrène", "bipolaire", "suicide",
        "suicidaire", "tentative de suicide", "automutilation", "toxicomanie", "addiction",
        "malnutrition", "malnutri", "malnutrie", "démence", "autisme", "autiste", "dialyse", "chimiothérapie",
        "infertilité", "stérilité", "trisomie", "infirmité motrice cérébrale", "AVC",
    ],
    "Sexual life or orientation": [
        "gay", "gays", "lesbienne", "lesbiennes", "bisexuel", "bisexuelle", "transgenre", "homosexuel",
        "homosexuelle", "homosexuels", "orientation sexuelle", "identité de genre", "travailleuse du sexe",
        "travailleur du sexe", "travail du sexe", "prostitution", "prostituée", "non binaire", "non-binaire",
        "femme trans", "homme trans", "même sexe", "intersexe",
    ],
    "Violence and abuse": [
        "viol", "violée", "violé", "agression sexuelle", "abus sexuel", "abus sexuels",
        "violences sexuelles", "violence sexuelle", "attouchements", "inceste", "MGF", "excision", "excisée",
        "mutilation génitale", "mutilations génitales", "violence conjugale", "violences conjugales",
        "violence domestique", "violences domestiques", "VBG", "violences basées sur le genre",
        "violence basée sur le genre", "mariage forcé", "mariage précoce", "mariage d'enfants",
        "traite des êtres humains",
        "victime de traite", "travail des enfants", "a été enlevée", "a été enlevé", "enlèvement",
        "kidnappée", "kidnappé", "torture",
        "torturé", "torturée", "survivante", "maltraitance",
    ],
    "Religion or belief": [
        "musulman", "musulmane", "musulmans", "chrétien", "chrétienne", "chrétiens", "catholique", "protestant",
        "protestante", "pentecôtiste", "évangélique", "islam", "islamique", "christianisme", "chiite", "sunnite",
        "athée", "religion traditionnelle", "vaudou", "vodoun", "apostat", "apostate", "juif", "juive",
        "judaïsme", "orthodoxe", "copte", "hindou", "hindoue", "bouddhiste", "témoin de Jéhovah",
    ],
    "Ethnic origin": [
        "Peul", "Peule", "Peuls", "Peulh", "Haoussa", "Yorouba", "Fon", "Adja", "Bariba", "Dendi", "Goun",
        "Ewé", "Wolof", "Sérère", "Diola", "Toucouleur", "Bambara", "Malinké", "Soninké", "Mossi", "Touareg",
        "Kanouri", "Bamiléké", "Béti", "Baoulé", "Dioula", "ethnie", "ethnique", "tribu", "tribal",
        "Roms", "Tsigane", "gitan", "gitane", "Kurde", "Amazigh", "Berbère", "Ouïghour", "minorité ethnique",
        "origine ethnique",
    ],
    "Political opinion": [
        "parti politique", "membre du parti", "militant", "militante", "manifestant", "manifestante",
        "opposant", "opposante", "séparatiste",
    ],
    "Criminal record": [
        "a été arrêtée", "a été arrêté", "ont été arrêtés", "condamné à", "condamnée à", "condamnation",
        "en prison", "prisonnier",
        "prisonnière", "détenu", "détenue", "détention", "garde à vue", "casier judiciaire", "inculpé",
        "inculpée", "liberté conditionnelle", "libéré sous caution", "ex-détenu", "ex-combattant", "djihadiste",
        "jihadiste",
    ],
    "Immigration status": [
        "asile", "demandeur d'asile", "demandeuse d'asile", "demandeurs d'asile", "statut de réfugié",
        "sans papiers", "sans-papiers", "apatride",
        "migrant irrégulier", "migrante irrégulière", "déplacé interne", "déplacée interne", "déplacés internes",
        "titre de séjour", "protection subsidiaire", "transfert Dublin", "centre de rétention", "débouté",
        "déboutée", "OQTF",
    ],
    "Biometric or genetic": [
        "empreintes digitales", "empreinte digitale", "biométrique", "biométriques", "scan de l'iris",
        "reconnaissance faciale", "ADN", "génétique", "groupe sanguin", "génotype",
    ],
    "Trade union": ["syndicat", "syndicaliste", "syndiqué", "syndiquée"],
}

# Typed without accents too: "seropositive" for "séropositive".
_BARE = {"à": "a", "â": "a", "ç": "c", "é": "e", "è": "e", "ê": "e", "ë": "e", "î": "i", "ï": "i", "ô": "o",
         "û": "u", "ù": "u", "ü": "u", "œ": "oe"}


# Without its accent these are other words: "viole" (breaks a rule), "diagnostique" (a test), English "ewe".
_KEEP_ACCENT = {"violé", "diagnostiqué", "Ewé"}


def _fold(pattern: str) -> str:
    """Let a regex written with French accents also match the same word typed without them."""
    for accented, bare in _BARE.items():
        pattern = pattern.replace(accented, f"(?:{accented}|{bare})")
    return pattern


def _loose(word: str) -> str:
    out = re.escape(word).replace("'", "['’]")
    return out if word in _KEEP_ACCENT else _fold(out)


_SENSITIVE_RX = [
    (topic, re.compile(r"(?<![\w-])(?:" + "|".join(_loose(w) for w in sorted(words, key=len, reverse=True))
                       + r")(?![\w-])", re.IGNORECASE))
    for topic, words in ((t, SENSITIVE[t] + SENSITIVE_FR.get(t, [])) for t in SENSITIVE)
]
# Short capitalised acronyms (TB, ARV, APC) only count when written in capitals.
# French writes "sida" and "vih" in lowercase too.
_ACRONYMS = {w for table in (SENSITIVE, SENSITIVE_FR) for words in table.values() for w in words
             if w.isupper() and len(w) <= 5} - {"SIDA", "VIH"}
# "l'enceinte du camp" is the camp's compound, not a pregnancy.
_NOT_AFTER = {"enceinte": re.compile(r"\bl['’]\s*$", re.IGNORECASE)}


# Descriptions that can point to one person even with the name hidden: "the only blind woman in the camp",
# "the village head", "wife of the imam". Someone who knows the community can tell who it is.
# ponytail: a word list, not a model. It cannot judge how rare a description is, so staff decide each one.
_ROLES = (r"village head|ward head|district head|community leader|traditional ruler|chief imam|imam|emir|"
          r"oba|sarki|headmaster|headmistress|head teacher|councillor|chairman|chairwoman|"
          r"youth leader|women leader|camp chairman|camp leader|block leader|zone leader|midwife")
# Trigger words in any case; the words after them lowercase only, so a following name ("Kano Clinic")
# is left to the name finder instead of being swallowed into the description.
_WORDS = r"(?:\s+[a-zà-öø-ÿœ'’-]+)"
_NOUN_FR = r"[a-zà-öø-ÿœ-]+"
_ROLES_FR = (r"chef du village|chef de village|chef de quartier|chef de canton|chef traditionnel|chef de la communauté|"
             r"roi|imam|pasteur|prêtre|curé|directeur de l['’]école|directrice de l['’]école|sage-femme|"
             r"président du camp|présidente du camp|responsable du camp|délégué du camp|déléguée du camp|"
             r"présidente des femmes|président des jeunes|conseiller municipal|conseillère municipale|maire")
_CLUE_RX = [   # (label, pattern, fewest words that still say something)
    ("Only one of a kind", re.compile(
        r"\b(?i:the only|the one (?:who|that)|the (?:woman|man|girl|boy|lady|child|widow) who)"
        + _WORDS + "{1,5}"), 3),
    ("Role in the community", re.compile(r"\b(?i:(?:the|our|their|a former)\s+(?:" + _ROLES + r"))\b"), 2),
    ("Related to someone known", re.compile(
        r"\b(?i:(?:wife|husband|son|daughter|mother|father|brother|sister|widow|child|niece|nephew)\s+of\s+the)"
        + _WORDS + "{1,3}"), 3),
    ("Only one of a kind", re.compile(
        r"\b(?i:la seule|le seul|l['’]unique|la (?:femme|fille|veuve|dame) qui"
        r"|l['’](?:homme|enfant) qui|le (?:garçon) qui)" + _WORDS + "{1,5}"), 3),
    ("Role in the community", re.compile(_fold(
        r"(?<![\w'’])(?i:(?:(?:le|la|notre|leur|un ancien|une ancienne)\s+|l['’])(?:" + _ROLES_FR
        + r"))(?![\w-])")), 1),
    ("Related to someone known", re.compile(
        _fold(r"\b(?i:(?:épouse|mari|fils|mère|père|frère|sœur|veuve|enfant|nièce|neveu)")
        + r"\s+(?:du|des|de\s+la|de\s+l['’]|d['’]))\s*" + _NOUN_FR + r"(?:\s+(?:du|des|de\s+la|de\s+l['’]|d['’]"
        + r"|de\s(?!\s*(?:moins|plus)\b))\s*" + _NOUN_FR + ")?"), 3),   # "épouse du chef du village"
    # "femme" and "fille" also mean any woman or girl ("une femme du village"), so only before a role.
    ("Related to someone known", re.compile(_fold(
        r"\b(?i:(?:femme|fille)\s+(?:du|de\s+la|de\s+l['’]|d['’])\s*(?:" + _ROLES_FR + r"|chef))(?![\w-])")), 3),
    # An age narrows down who someone is (HIPAA counts ages over 89 as identifiers). "She is 34" is left alone.
    ("Age", re.compile(r"(?i:\b(?:aged|age:)\s*\d{1,3}\b"                                 # aged 34, age: 34
                       r"|\b\d{1,3}[-\s](?:years?|yrs?)[-\s]old\b|\b\d{1,3}\s?(?:y/o|yo)\b"     # 34-year-old
                       r"|\b\d{1,3}\s+(?:ans|Jahre\s+alt|años|anni|jaar\s+oud|anos|lat)\b)"), 1),   # 34 ans, 34 años
]
# Small words a description should not end on: "the only blind woman in" stops before "in".
_CLUE_TAIL = re.compile(r"(?:\s+(?:in|at|on|of|from|to|with|and|or|who|that|the|a|an|is|was|has|had|her|his"
                        r"|du|de|des|la|le|les|à|au|aux|dans|et|ou|qui|que|est|a|son|sa|ses|un|une))+$",
                        re.IGNORECASE)


def find_clues(text: str):
    """Yield (start, end, text, label) for descriptions that may identify one person."""
    for label, rx, fewest in _CLUE_RX:
        for m in rx.finditer(text):
            value = _CLUE_TAIL.sub("", m.group(0))
            if len(value.split()) >= fewest:
                yield m.start(), m.start() + len(value), value, label


# Words after a place name that make it clearly a place ("Delta State", "Plateau Zone").
_AREA_WORDS = {"State", "Region", "Province", "County", "District", "Department", "Governorate", "Prefecture",
               "Territory", "Zone", "Council", "Municipality", "Oblast", "Canton", "Emirate", "Parish", "Division",
               "LGA", "Borough", "Island", "Islands"}
_PLACE_WORD = re.compile(r"[^\W\d_][\w'’.\-]*")


def find_regions(text: str):
    """Yield (start, end, text, label) for countries, states and regions anywhere in the world.
    Names must be capitalised as usual. Names that are also ordinary words or first names ("Delta",
    "Georgia") count only before a word like "State" or after "from", "in", "du" or "dans le"."""
    from .places import PLACES, RISKY  # 5,000 names: loaded on first use
    words = list(_PLACE_WORD.finditer(text))
    i = 0
    while i < len(words):
        if not words[i].group(0)[0].isupper():
            i += 1
            continue
        for j in range(min(len(words), i + 8), i, -1):   # longest name first
            if any(text[words[k].end():words[k + 1].start()] not in (" ", "-") for k in range(i, j - 1)):
                continue                                  # a name never runs across punctuation or a new line
            name = text[words[i].start():words[j - 1].end()].rstrip(".")
            if name not in PLACES:
                continue
            end = words[i].start() + len(name)
            nxt = words[j].group(0).rstrip(".") if j < len(words) and text[end:words[j].start()] == " " else ""
            nxt = nxt if nxt in _AREA_WORDS else nxt.capitalize()   # "Delta state", "North East zone"
            before = words[i - 1].group(0).casefold() if i else ""
            french = before == "du" or (before == "le" and i > 1 and words[i - 2].group(0).casefold() == "dans")
            if name in ("Centre", "Plateau", "Lac") and nxt and words[j].group(0)[0].islower():
                french = False   # "du Centre de santé", "du Plateau technique"
            if name in RISKY and nxt not in _AREA_WORDS and before not in ("from", "in") and not french:
                continue
            if nxt in _AREA_WORDS:
                end = words[j].end() - (words[j].group(0).endswith("."))
            yield words[i].start(), end, text[words[i].start():end], PLACES[name]
            i = j - 1
            break
        i += 1


def find_patterns(text: str, enabled: set[str]):
    """Yield (start, end, text, kind, label) for every identifier found."""
    for p in PATTERNS:
        if p.kind not in enabled:
            continue
        for m in p.regex.finditer(text):
            value = m.group(p.group)
            if value and (p.check is None or p.check(value)):
                yield m.start(p.group), m.end(p.group), value, p.kind, p.label


def find_sensitive(text: str):
    """Yield (start, end, text, topic) for protected topics."""
    for topic, rx in _SENSITIVE_RX:
        for m in rx.finditer(text):
            word = m.group(0)
            if word.upper() in _ACRONYMS and not word.isupper():
                continue
            after = _NOT_AFTER.get(word.lower())
            if after and after.search(text, 0, m.start()):
                continue
            yield m.start(), m.end(), word, topic
