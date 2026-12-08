import pytest

from encryptra.core import masking
from encryptra.core.pii import PATTERN_KINDS


def kinds(text):
    return {(d.text, d.kind) for d in masking.Detector(suggest_names=False).find(text)}


@pytest.mark.parametrize("text, value, kind", [
    ("Card 4111 1111 1111 1111 was used", "4111 1111 1111 1111", "CARD"),
    ("IBAN GB82 WEST 1234 5698 7654 32 please", "GB82 WEST 1234 5698 7654 32", "ACCOUNT"),
    ("Account 0123456789.", "0123456789", "ACCOUNT"),
    ("NIN 12345678901.", "12345678901", "ID"),
    ("Passport A12345678 expired", "A12345678", "ID"),
    ("Licence ABC12345AB12 seen", "ABC12345AB12", "ID"),
    ("UNHCR no: 123-15C00456 registered", "123-15C00456", "ID"),
    ("Case ref: KD/2024/0193 opened", "KD/2024/0193", "ID"),
    ("SSN 123-45-6789", "123-45-6789", "ID"),
    ("NI number AB 12 34 56 C", "AB 12 34 56 C", "ID"),
    ("Lives at No. 12 Adeola Odeku Street, Lagos", "No. 12 Adeola Odeku Street", "PLACE"),
    ("Found at 9.0765, 7.3986 near the camp", "9.0765, 7.3986", "PLACE"),
    ("GPS 12.1700, 6.6600.", "12.1700, 6.6600", "PLACE"),
    ("Post to SW1A 1AA today", "SW1A 1AA", "PLACE"),
    ("Car KJA-456AB parked", "KJA-456AB", "VEHICLE"),
    ("See https://facebook.com/hadiza.i for photos", "https://facebook.com/hadiza.i", "ONLINE"),
    ("Message @hadiza_ib on Instagram", "@hadiza_ib", "ONLINE"),
    ("Logged from 197.210.54.12 yesterday", "197.210.54.12", "ONLINE"),
    ("Phone IMEI 356938035643809 lost", "356938035643809", "ONLINE"),
    ("Born on 3rd March 1990", "3rd March 1990", "DATE"),
    ("She will return on 3 March.", "3 March", "DATE"),
    ("Paid on Jan 21st by transfer", "Jan 21st", "DATE"),
    ("She kept my ration card (card no. RC-55190) for weeks", "RC-55190", "ID"),
    ("Call +234 803 555 1234 now", "+234 803 555 1234", "PHONE"),
])
def test_identifiers(text, value, kind):
    assert (value, kind) in kinds(text)


@pytest.mark.parametrize("text", [
    "Card 4111 1111 1111 1112 is not valid",       # fails Luhn
    "In this case 2024 was hard",                  # a year is not an ID
    "The meeting is at 10:30:45 today",            # a time is not an IP address
    "Email me at the office",                      # no handle
    "She is 34 and has 2 children",
    "She may 5 times a day ask for help",          # "may" without a capital and a year is not a month
    "The report for March 2026 is late",           # a month and year without a day is not a date
])
def test_no_false_alarms(text):
    found = {k for _, k in kinds(text)} - {"SENSITIVE"}
    assert not found, kinds(text)


def test_protected_topics_are_listed_but_not_ticked():
    found = masking.Detector(suggest_names=False).find(
        "She is HIV positive, a Christian, and survived domestic violence. She aids others; tb is lowercase.")
    topics = {d.text: (d.label, d.enabled) for d in found if d.kind == "SENSITIVE"}
    assert topics["HIV positive"] == ("Health", False)
    assert topics["Christian"] == ("Religion or belief", False)
    assert topics["domestic violence"] == ("Violence and abuse", False)
    assert "aids" not in topics and "tb" not in topics      # acronyms only in capitals


def test_every_kind_can_be_switched_off():
    text = "Call 0803 555 1234, NIN 12345678901, HIV."
    assert masking.Detector(patterns=(), suggest_names=False).find(text) == []
    assert set(PATTERN_KINDS) >= {"PHONE", "ID", "SENSITIVE"}


def test_identifying_descriptions_are_listed_for_staff():
    text = ("She is the only blind woman in Camp B. Her husband, the village head, came with "
            "the daughter of the chief imam. The only nurse at Kano Clinic helped.")
    found = {d.text: (d.kind, d.enabled) for d in masking.Detector(suggest_names=False).find(text)}
    assert found["the only blind woman"] == ("DESCRIPTION", False)     # beats the topic "blind" inside it
    assert found["the village head"] == ("DESCRIPTION", False)
    assert found["daughter of the chief imam"] == ("DESCRIPTION", False)
    assert "The only nurse" in found and "Kano Clinic" not in str(found["The only nurse"])
    assert masking.Detector(suggest_names=False).find("Only one child came.") == []   # too vague to flag


# ---- Europe -------------------------------------------------------------------------------------
@pytest.mark.parametrize("text, value, kind", [
    ("DNI 12345678Z en el expediente", "12345678Z", "ID"),
    ("Su NIE es X1234567L.", "X1234567L", "ID"),
    ("Numéro 1 85 05 78 006 084 91 sur la carte", "1 85 05 78 006 084 91", "ID"),
    ("Codice fiscale RSSMRA85T10A562S allegato", "RSSMRA85T10A562S", "ID"),
    ("Personnummer 850709-9805 i ärendet", "850709-9805", "ID"),
    ("Henkilötunnus 131052-308T on tallessa", "131052-308T", "ID"),
    ("PPS 1234567T on the form", "1234567T", "ID"),
    ("CNP 1960823412348 in dosar", "1960823412348", "ID"),
    ("Rijksregister 85.07.30-033.28 genoteerd", "85.07.30-033.28", "ID"),
    ("Invoice to DE123456789 last week", "DE123456789", "ID"),
    ("P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<", "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<", "ID"),
    ("Donation from 0x52908400098527886E0F7030069857D2E4169EE7 received",
     "0x52908400098527886E0F7030069857D2E4169EE7", "ONLINE"),
    ("Appelez le 06 12 34 56 78 demain", "06 12 34 56 78", "PHONE"),
    ("Ring 07700 900123 after six", "07700 900123", "PHONE"),
    ("Handy 0151 23456789 bitte", "0151 23456789", "PHONE"),
    ("Chiamare 333 1234567 domani", "333 1234567", "PHONE"),
    ("Llamar al 612 345 678 hoy", "612 345 678", "PHONE"),
    ("Adresse: 10115 Berlin", "10115", "PLACE"),
    ("Post to D02 X285 Dublin", "D02 X285", "PLACE"),
    ("Wohnt in der Hauptstraße 12 seit Mai", "Hauptstraße 12", "PLACE"),
    ("Elle habite 12 rue de Rivoli à Paris", "12 rue de Rivoli", "PLACE"),
    ("Abita in Via Roma 10 a Milano", "Via Roma 10", "PLACE"),
    ("Geboren am 12. März 2024 in Köln", "12. März 2024", "DATE"),
    ("Nació el 3 de mayo de 1990", "3 de mayo de 1990", "DATE"),
    ("Voiture AB-123-CD garée", "AB-123-CD", "VEHICLE"),
    ("Coche 1234 BCD aparcado", "1234 BCD", "VEHICLE"),
])
def test_european_identifiers(text, value, kind):
    assert (value, kind) in kinds(text), kinds(text)


@pytest.mark.parametrize("text", [
    "El número 12345678A no es válido",            # wrong check letter
    "Numéro 1 85 05 78 006 084 92 faux",            # wrong NIR key
    "Numărul 1960823412349 greșit",                # wrong CNP check digit
    "Number 1234567A is a typo",                   # wrong PPSN letter
    "Order 123456-7890 is not a date",             # not a Nordic ID
])
def test_european_ids_need_a_valid_check(text):
    """Unlabelled numbers count only with the right check digit. (After a label such as DNI, any
    number is hidden, which the labelled-ID rule already covers.)"""
    assert "ID" not in {k for _, k in kinds(text)}, kinds(text)


@pytest.mark.parametrize("text", [
    "The meeting took place Monday 12 May",
    "As shown by Okafor et al. Smith 2020 found the same",
    "In 2024 MSF reported more cases",
    "The 3rd Brigade 3 unit moved on",
])
def test_no_european_false_alarms(text):
    found = {k for _, k in kinds(text)} - {"SENSITIVE", "DESCRIPTION", "DATE"}
    assert not found, kinds(text)


def test_ages_are_listed_for_staff():
    found = {d.text: (d.kind, d.enabled, d.label) for d in masking.Detector(suggest_names=False).find(
        "She is aged 34. Her son, a 7-year-old, and her mother (82 años) came too. She is 34.")}
    assert found["aged 34"] == ("DESCRIPTION", False, "Age")
    assert found["7-year-old"] == ("DESCRIPTION", False, "Age")
    assert found["82 años"] == ("DESCRIPTION", False, "Age")
    assert "34" not in found


def test_countries_states_and_regions_are_listed_for_staff():
    from encryptra.core.masking import Detector
    found = {d.text: (d.kind, d.enabled) for d in Detector().find(
        "She fled from Borno to Lagos State, then Abuja. Her brother lives in Camden, UK, and later Texas.")}
    for place in ("Borno", "Lagos State", "Abuja", "Camden", "UK", "Texas"):
        assert found[place] == ("REGION", False), place   # listed, unticked: staff decide


def test_place_names_that_are_ordinary_words_need_context():
    from encryptra.core.masking import Detector
    kinds = lambda text: [(d.text, d.kind) for d in Detector().find(text)]  # noqa: E731
    assert all(k != "REGION" for _, k in kinds("The delta and the plateau were dry. Ngozi came early."))
    assert ("Delta State", "REGION") in kinds("Born in Delta State.")
    assert ("Rivers", "REGION") in kinds("He came from Rivers.")
    assert ("North East zone", "REGION") in kinds("North East zone has floods.")


def test_a_name_wins_over_a_place():
    from encryptra.core.masking import Detector
    found = [(d.text, d.kind) for d in Detector().find("Mrs Georgia Okafor visited Georgia Street.")]
    assert ("Georgia Okafor", "PERSON") in found
