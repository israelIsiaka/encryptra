"""Make encryptra/core/places.py: every country, state and region in the world, from ISO 3166.

    python packaging/make_places.py <folder with iso3166-1.json and iso3166-2.json>

The two files come from the pycountry package (pypi.org/project/pycountry, LGPL 2.1): unpack its wheel
and take pycountry/databases/. Made from pycountry 26.2.16. macOS's /usr/share/dict/words marks names
that are also ordinary English words.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from encryptra.core.masking import _EU_FIRST_NAMES  # noqa: E402

# Other names people use. Nigeria's geopolitical zones are not in ISO 3166.
EXTRA = {
    "Ivory Coast": "Country", "DR Congo": "Country", "DRC": "Country", "Turkey": "Country",
    "Czech Republic": "Country", "Swaziland": "Country", "East Timor": "Country", "Burma": "Country",
    "UK": "Country", "Britain": "Country", "Great Britain": "Country", "USA": "Country", "U.S.A.": "Country",
    "America": "Country", "Holland": "Country", "Palestine": "Country", "The Gambia": "Country",
    "Niger Delta": "Region in Nigeria",
    "FCT": "Territory in Nigeria", "Abuja": "Territory in Nigeria", "Federal Capital Territory": "Territory in Nigeria",
    **{z: "Geopolitical zone in Nigeria" for z in (
        "North Central", "North East", "North West", "South East", "South South", "South West",
        "North-Central", "North-East", "North-West", "South-East", "South-South", "South-West")},
}
# Ordinary words or names the word list misses.
RISKY_EXTRA = {"Cher", "Georgia",
               "Jordan", "Chad", "Jersey", "Victoria", "Turkey", "China", "Guinea", "Niger", "America",
               "Holland", "Florida", "Carolina", "Virginia", "Alexandria", "Lucia", "Montana", "Sofia", "Valencia",
               "Bristol", "Wales", "Washington", "Kent", "Devon", "Lincoln", "Chester", "Durham", "Essex", "Hampshire",
               # Generic words in other languages, and first names or surnames.
               "Centre", "Center", "Nord", "Norte", "Sud", "Sur", "Est", "Ouest", "Oeste", "Leste", "Isla", "Valle",
               "Sahel", "Volta", "Mayo", "Lima", "Roma", "Como", "Maine", "Capital", "Littoral", "Plateaux",
               "Lara", "Lola", "Amara", "Ngozi", "Mary", "Rivera", "Toledo", "Tata", "Bono", "Kara", "Mara", "Sila",
               "Tori", "Saba"}

# Look like ordinary words but are clear enough on their own.
NOT_RISKY = {"Ivory Coast", "Cross River", "South South", "South-South", "Niger Delta", "Edo", "Imo", "Oyo",
             "Federal Capital Territory"}
# A name of several words is risky only if every word is one of these ("North East", "Central River").
GENERIC = {"north", "south", "east", "west", "central", "upper", "lower", "middle", "northern", "southern", "eastern",
           "western", "centre", "center", "capital", "coast", "coastal", "island", "islands", "lake", "lakes", "river",
           "rivers", "mountain", "mountains", "valley", "highlands", "lowlands", "plains", "plateau", "delta", "region",
           "and", "the", "of", "great", "grand", "new", "old", "sea"}


def clean(name: str) -> list[str]:
    """ISO writes some names oddly: "Bristol, City of", "Cardiff [Caerdydd GB-CRD]", "Sofia (stolitsa)"."""
    out = []
    for part in name.split(" / "):
        bracket = re.search(r"\[([^\]]+)\]", part)
        if bracket:
            other = re.sub(r"\s*\b[A-Z]{2}-[A-Z0-9]+$", "", bracket.group(1)).strip()   # drop "GB-CRD", "SE-01"
            out.append(other)
            part = part[:bracket.start()]
        part = re.sub(r"\s*\([^)]*\)", "", part).split(",")[0].strip()
        out.append(part)
    return [n for n in dict.fromkeys(out) if len(n) >= 3 and n[0].isupper()]


def main(folder: Path) -> None:
    countries = json.loads((folder / "iso3166-1.json").read_text(encoding="utf-8"))["3166-1"]
    subdivisions = json.loads((folder / "iso3166-2.json").read_text(encoding="utf-8"))["3166-2"]
    country_of = {c["alpha_2"]: c.get("common_name") or c["name"].split(",")[0] for c in countries}

    places: dict[str, str] = {}
    for c in countries:
        for name in {c.get("common_name") or c["name"], c["name"]}:
            for n in clean(name):
                places[n] = "Country"
    for s in subdivisions:
        label = f"{s['type']} in {country_of[s['code'][:2]]}"
        for n in clean(s["name"]):
            old = places.get(n)
            if old is None or old == label:
                places[n] = label
            elif old == "Country":
                places[n] = f"Country, or {label[0].lower()}{label[1:]}"     # Niger, Georgia
            elif old.startswith("Country, or") or old.endswith("in Nigeria"):
                pass                                                          # Nigeria's meaning first
            elif label.endswith("in Nigeria"):
                places[n] = label
            else:
                places[n] = "Region in several countries"
    places.update(EXTRA)

    words = {w.strip() for w in Path("/usr/share/dict/words").read_text().split() if w.strip().islower()}
    first = set(_EU_FIRST_NAMES)

    def risky(name: str) -> bool:
        parts = name.replace("-", " ").split()
        if name in NOT_RISKY:
            return False
        if name in RISKY_EXTRA or name in first or len(name) <= 3 and name.upper() != name:
            return True
        if len(parts) > 1:
            return all(p.casefold() in GENERIC for p in parts)
        # Countries are rarely written as ordinary words ("brazil" and "japan" are in the word list).
        return places[name] != "Country" and (name.casefold() in words or name.casefold().rstrip("s") in words)

    lines = ['"""Every country, state and region in the world, for Hide Details. Made by packaging/make_places.py',
             "from ISO 3166 (pycountry 26.2.16). Do not edit by hand: change the script and run it again.",
             "",
             "PLACES maps a name to what it is. RISKY names are also ordinary words or first names, so they only",
             'count next to a word like "State" or after "from" or "in"."""',
             "",
             "PLACES = {"]
    lines += [f"    {n!r}: {places[n]!r}," for n in sorted(places)]
    lines += ["}", "", "RISKY = frozenset({"]
    lines += [f"    {n!r}," for n in sorted(n for n in places if risky(n))]
    lines += ["})", ""]
    (ROOT / "encryptra" / "core" / "places.py").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(places)} places, {sum(risky(n) for n in places)} risky")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
