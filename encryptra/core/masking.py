"""Find personal details in text, replace them with tokens, and put them back.

The same real value always gets the same token within a session, so an AI
model can still follow who is who: "[PERSON_1] lives with [PERSON_2]".
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..i18n import every_language, t
from .pii import _LO, _UP, KINDS, PATTERN_KINDS, find_clues, find_patterns, find_regions, find_sensitive

# Source decides who wins when two detections overlap, and what is ticked by default.
SOURCE_KNOWN = "known"          # from the NGO's own records or always-hide list
SOURCE_PATTERN = "pattern"      # fixed-shape details such as phone numbers
SOURCE_MANUAL = "manual"        # staff selected it by hand
SOURCE_SUGGESTED = "suggested"  # looks like a name; staff must confirm
SOURCE_CLUE = "clue"            # description that may point to one person; staff decide
SOURCE_TOPIC = "topic"          # protected topic such as health or religion; staff decide
SOURCE_AREA = "area"            # country, state or region: rarely points to one person; staff decide
# A clue beats a topic inside it ("the only blind woman" over "blind"): hiding the clue hides both.
_PRIORITY = {SOURCE_MANUAL: 0, SOURCE_KNOWN: 1, SOURCE_PATTERN: 2, SOURCE_SUGGESTED: 3, SOURCE_CLUE: 4,
             SOURCE_TOPIC: 5, SOURCE_AREA: 6}

# One name word, in any European spelling: "Hadiza", "Müller", "Łukasz", "O'Brien", "McDonald", "Jean-Luc".
_NAME = rf"[{_UP}](?:[{_LO}'’-]|(?:(?<=['’-])|(?<=Mc)|(?<=Mac))[{_UP}])*[{_LO}]"
# Small words inside European names: "van der Berg", "de la Cruz", "di Stefano", Irish "Seán Ó Briain".
_PARTICLE = r"(?:van|von|der|den|de|del|della|degli|di|da|dos|das|du|la|le|zu|ter|ten|af|av|bin|ibn|Ó|Ní|Nic|Mac|Uí)"
_FULL_NAME = rf"{_NAME}(?:[ \t]+(?:{_PARTICLE}[ \t]+){{0,2}}{_NAME}){{0,2}}"
_TITLES = (r"Mr|Mrs|Ms|Mx|Miss|Dr|Mallam|Malam|Alhaji|Alhaja|Hajiya|Chief|Pastor|Rev|Madam|Mama|Baba|Barr|Engr|"
           r"Prof|Sir|Dame|Herr|Frau|Hr|Fr|Monsieur|Madame|Mademoiselle|Mme|Mlle|M(?=\.)|Señor|Señora|"
           r"Señorita|Sr|Sra|Srta|Don|Doña|Dona|Signor|Signora|Signorina|Sig|Sig\.ra|Dott|Dott\.ssa|Dhr|Mevr|"
           r"Mevrouw|Meneer|Pani|Senhor|Senhora")
_HONORIFIC = re.compile(rf"\b(?:{_TITLES})\.?\s+({_FULL_NAME})")
_TITLE = re.compile(rf"^(?:{_TITLES.lower()})\.?\s+")
# "My name is ..." in English and the main EU languages; the name itself must be capitalised.
_INTRO = re.compile(
    r"(?i:\b(?:my name is|named|called|name:|je m['’]appelle|mon nom est|nom\s?:|ich heiße|ich heisse|"
    r"mein name ist|me llamo|mi nombre es|nombre:|mi chiamo|il mio nome è|nome:|mijn naam is|ik heet|naam:|"
    r"nazywam się|chamo-me|o meu nome é|meu nome é|jag heter|mit navn er|nimeni on))"
    rf"\s+({_FULL_NAME})")
# Two to four capitalised words in a row ("Hadiza Ibrahim", "The Kano Office", "Jan van der Berg").
_CAPS_RUN = re.compile(rf"\b{_NAME}(?:[ \t]+(?:{_PARTICLE}[ \t]+){{0,2}}{_NAME}){{1,3}}\b")
# Common European first names, suggested (unticked) even on their own: "Sophie said she would come back."
# Names that are also ordinary English words (May, Will, Rose, Grace, Mark, Jan, Christian) are left out.
_EU_FIRST_NAMES = """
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
""".split()
_FIRST_NAME = re.compile(r"(?<!\w)(?:" + "|".join(sorted(set(_EU_FIRST_NAMES), key=len, reverse=True)) + r")(?!\w)")
# Capitalised only because they start a sentence; dropped from the front of a run.
_LEADING = {"the", "a", "an", "this", "that", "these", "those", "she", "he", "they", "we", "our", "her", "his",
            "their", "my", "your", "on", "in", "at", "from", "to", "for", "with", "after", "before", "when",
            "dear", "please", "today", "yesterday", "monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday", "and", "but", "if", "so", "also", "then", "by", "of", "about", "as",
            "i", "it", "there", "during", "because", "while", "although", "according",
            # ponytail: verbs that start case notes ("Met Amina Yusuf"). Not "Said" or "Will": also names.
            "met", "saw", "visited", "called", "asked", "told", "spoke", "informed", "referred", "contacted",
            "interviewed", "accompanied", "attended", "found", "gave", "brought", "took", "helped", "supported",
            "thanked", "thank", "thanks", "hello", "hi", "ask", "tell", "call", "contact", "refer", "remind",
            # European articles and openers, capitalised only at the start of a sentence
            "der", "die", "das", "dem", "ein", "eine", "und", "le", "les", "un", "une", "et", "el", "los", "las",
            "il", "lo", "gli", "una", "het", "een", "en", "och", "og", "bonjour", "hallo", "hola",
            "ciao", "liebe", "lieber", "cher", "chère", "querida", "querido", "caro", "cara", "beste"}

_TOKEN = re.compile(r"\[\s*(" + "|".join(KINDS) + r")[ _](\d+)\s*\]|\b(" + "|".join(KINDS) + r")_(\d+)\b",
                    re.IGNORECASE)


@dataclass
class Detection:
    start: int
    end: int
    text: str
    kind: str
    source: str
    enabled: bool = True
    label: str = ""       # what found it, shown to staff ("Phone number", "Health")


def _norm(value: str) -> str:
    return " ".join(value.split()).casefold()


@dataclass
class Session:
    """Tokens handed out so far. Saved (encrypted) so replies can be restored later."""

    mapping: dict[str, str] = field(default_factory=dict)   # "PERSON_1" -> "Hadiza Ibrahim"
    _by_value: dict[tuple[str, str], str] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        for token, value in self.mapping.items():
            self._by_value[(token.rsplit("_", 1)[0], _norm(value))] = token

    def token_for(self, kind: str, value: str) -> str:
        key = (kind, _norm(value))
        if key not in self._by_value:
            n = 1 + sum(1 for t in self.mapping if t.rsplit("_", 1)[0] == kind)
            token = f"{kind}_{n}"
            self._by_value[key] = token
            self.mapping[token] = value
        return self._by_value[key]


class Detector:
    """Finds details using known terms, fixed patterns and (optionally) name suggestions."""

    def __init__(self, known: dict[str, str] | None = None, never: list[str] | None = None,
                 patterns: tuple[str, ...] = PATTERN_KINDS, suggest_names: bool = True):
        self.never = {_norm(w) for w in (never or []) if w.strip()}
        self.patterns = set(patterns)
        self.suggest_names = suggest_names
        self.known: dict[str, str] = {}
        self._known_rx: re.Pattern | None = None
        for term, kind in (known or {}).items():
            self.add_known(term, kind)

    def add_known(self, term: str, kind: str) -> None:
        term = " ".join(term.split())
        if len(term) >= 2 and _norm(term) not in self.never:
            self.known.setdefault(term, kind)
        self._known_rx = None
        # A person's first name or surname on its own ("Hadiza said...") is also hidden.
        if kind == "PERSON":
            for part in term.split():
                if len(part) >= 3 and _norm(part) not in self.never:
                    self.known.setdefault(part, kind)

    def _known_regex(self) -> re.Pattern | None:
        # Compiled once per set of terms: a spreadsheet can add thousands of names.
        if self._known_rx is None and self.known:
            terms = sorted(self.known, key=len, reverse=True)
            self._known_rx = re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in terms) + r")(?!\w)",
                                        re.IGNORECASE)
        return self._known_rx

    def find(self, text: str) -> list[Detection]:
        found: list[Detection] = []
        rx = self._known_regex()
        if rx:
            lookup = {_norm(t): k for t, k in self.known.items()}
            for m in rx.finditer(text):
                kind, word = lookup[_norm(m.group(0))], m.group(0)
                # Names such as Blessing or Hope are also ordinary words: only hide them capitalised.
                if kind == "PERSON" and " " not in word and not word[0].isupper():
                    continue
                found.append(Detection(m.start(), m.end(), word, kind, SOURCE_KNOWN, label="From your records"))

        for start, end, value, kind, label in find_patterns(text, self.patterns):
            found.append(Detection(start, end, value, kind, SOURCE_PATTERN, label=label))
        if "SENSITIVE" in self.patterns:
            for start, end, value, topic in find_sensitive(text):
                found.append(Detection(start, end, value, "SENSITIVE", SOURCE_TOPIC, False, topic))
        if "DESCRIPTION" in self.patterns:
            for start, end, value, label in find_clues(text):
                found.append(Detection(start, end, value, "DESCRIPTION", SOURCE_CLUE, False, label))

        areas = set()
        if "REGION" in self.patterns:
            for start, end, value, label in find_regions(text):
                found.append(Detection(start, end, value, "REGION", SOURCE_AREA, False, label))
                areas.add((start, end))

        if self.suggest_names:
            for rx in (_HONORIFIC, _INTRO):
                for m in rx.finditer(text):
                    found.append(Detection(m.start(1), m.end(1), m.group(1), "PERSON", SOURCE_SUGGESTED,
                                           label="Name after a title"))
            # Other capitalised runs are listed unticked: staff decide.
            for m in _CAPS_RUN.finditer(text):
                start, words = m.start(), m.group(0).split()
                while words and words[0].casefold() in _LEADING:
                    start = text.index(words[1], start + len(words[0])) if len(words) > 1 else m.end()
                    words = words[1:]
                inside_area = any(a <= start and m.end() <= b for a, b in areas)    # "Lagos State"
                if len(words) >= 2 and len(words[0]) >= 3 and not inside_area:
                    found.append(Detection(start, m.end(), text[start:m.end()], "PERSON", SOURCE_SUGGESTED, False,
                                           "Possible name"))
            # A common European first name on its own. A full name around it is longer and wins.
            for m in _FIRST_NAME.finditer(text):
                found.append(Detection(m.start(), m.end(), m.group(0), "PERSON", SOURCE_SUGGESTED, False,
                                       "Common first name"))

        found = [d for d in found if _norm(d.text) not in self.never]
        return resolve_overlaps(found)


def resolve_overlaps(found: list[Detection]) -> list[Detection]:
    """Keep one detection per stretch of text: best source, then ticked, then the longest."""
    found.sort(key=lambda d: (_PRIORITY[d.source], not d.enabled, -(d.end - d.start), d.start))
    taken: list[Detection] = []
    for d in found:
        if all(d.end <= t.start or d.start >= t.end for t in taken):
            taken.append(d)
    # One name, one decision: "Hajiya Fatima Bello" is ticked, so "Fatima Bello" in a table must be too.
    ticked = {_same_name(d.text) for d in taken if d.enabled}
    for d in taken:
        d.enabled = d.enabled or _same_name(d.text) in ticked
    return sorted(taken, key=lambda d: d.start)


def _same_name(value: str) -> str:
    return _TITLE.sub("", _norm(value))


def apply(text: str, detections: list[Detection], session: Session) -> str:
    """Replace every enabled detection with its token."""
    out, pos = [], 0
    for d in sorted(detections, key=lambda d: d.start):
        if not d.enabled:
            continue
        out.append(text[pos:d.start])
        out.append(f"[{session.token_for(d.kind, d.text)}]")
        pos = d.end
    out.append(text[pos:])
    return "".join(out)


# Goes at the top of the safe text, so the instruction travels with it into any AI tool. It must contain no
# token ("PERSON_1"), or Restore would fill a real name into it.
AI_NOTE = ("Note for the AI: the codes in square brackets stand in for private details. In your reply, "
           "keep every code exactly as written, brackets included, and do not guess what they stand for.")


def with_note(safe: str) -> str:
    """The safe text with AI_NOTE on top, when anything was hidden."""
    return f"{t(AI_NOTE)}\n\n{safe}" if _TOKEN.search(safe) else safe


def restore(text: str, mapping: dict[str, str]) -> tuple[str, int]:
    """Put real values back. Accepts "[PERSON_1]", "[Person 1]" and "PERSON_1",
    because AI tools do not always copy tokens exactly. Returns (text, count)."""
    count = 0

    def swap(m: re.Match) -> str:
        nonlocal count
        kind, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        value = mapping.get(f"{kind.upper()}_{num}")
        if value is None:
            return m.group(0)
        count += 1
        return value

    for note in every_language(AI_NOTE):  # the AI or the user may paste the note back
        # Word and AI tools change straight apostrophes and the space before a French colon.
        rx = r"\s*".join(map(re.escape, note.split())).replace("'", "['’]")
        text = re.sub(rx + r"\s*", "", text)
    return _TOKEN.sub(swap, text), count


def mask_text(text: str, detector: Detector, session: Session) -> str:
    return apply(text, [d for d in detector.find(text) if d.enabled], session)
