"""Score how well Hide Details finds personal details, on hand-labelled case notes (notes.jsonl).

    python tests/benchmark/score.py           # the table
    python tests/benchmark/score.py --show    # also every miss and every false alarm

Two settings are scored:
  auto    what is ticked without staff doing anything (what leaves if they just click Copy)
  review  everything highlighted for staff, ticked or not

A labelled detail counts as found only if every letter of it is covered (hidden is hidden, whatever kind
the app called it). A highlight counts as correct if it touches any labelled detail. Protected topics,
identifying descriptions, and countries, states and regions are separate features (staff decide each one, and
the labels below do not treat them as personal details), so they are not scored here.
Pasted text only: a spreadsheet's own columns of names and places are not used, so names are harder here
than when a table is opened.

How the notes are labelled. The labels were written before the app was run on them, except that place labels
  were cut down once afterwards to the identifying words, as the PLACE rule below says:
  PERSON   every mention of a person's name, full or partial, without the title (Mrs, Alhaji, Dr)
  PLACE    where a person lives, stays, comes from or is treated, smaller than a city: street addresses,
           camps, villages, wards, named hospitals, postcodes, GPS. Only the identifying words ("Kuchingoro",
           not "Kuchingoro camp"). Countries, states and cities on their own are not labelled.
  DATE     calendar dates, with or without a year. Not weekdays, months or years alone.
  PHONE, EMAIL, ID (including case, file and household numbers), ACCOUNT, CARD, VEHICLE, ONLINE
  Ages, protected topics and descriptions are not labelled.
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from encryptra.core.masking import Detector  # noqa: E402

NOTES = Path(__file__).with_name("notes.jsonl")
NOT_SCORED = {"SENSITIVE", "DESCRIPTION", "REGION"}


def load() -> list[dict]:
    return [json.loads(line) for line in NOTES.read_text(encoding="utf-8").splitlines() if line.strip()]


def gold_spans(note: dict) -> list[tuple[int, int, str]]:
    """Every occurrence of every label; a short label inside a longer one ("Joy" in "Joy Nnamdi") is dropped."""
    spans = []
    for value, kind in note["labels"]:
        hits = [(m.start(), m.end(), kind) for m in re.finditer(rf"(?<!\w){re.escape(value)}(?!\w)", note["text"])]
        if not hits:
            raise ValueError(f"label {value!r} is not in: {note['text']}")
        spans += hits
    return [s for s in spans if not any(o != s and o[0] <= s[0] and s[1] <= o[1] for o in spans)]


def score(show: bool = False) -> dict:
    detector = Detector()
    result = {}
    for mode in ("auto", "review"):
        gold, found, flagged, correct = Counter(), Counter(), Counter(), Counter()
        for note in load():
            text = note["text"]
            dets = [d for d in detector.find(text) if d.kind not in NOT_SCORED and (d.enabled or mode == "review")]
            covered = set()
            for d in dets:
                covered.update(range(d.start, d.end))
            spans = gold_spans(note)
            for s, e, kind in spans:
                gold[kind] += 1
                hit = all(i in covered for i in range(s, e) if not text[i].isspace())
                found[kind] += hit
                if show and not hit:
                    print(f"  {mode} MISSED  {kind:8} {text[s:e]!r}")
            for d in dets:
                flagged[d.kind] += 1
                ok = any(d.start < e and s < d.end for s, e, _ in spans)
                correct[d.kind] += ok
                if show and not ok:
                    print(f"  {mode} FALSE   {d.kind:8} {d.text!r}  ({d.label})")
        result[mode] = {k: (gold[k], found[k], flagged[k], correct[k]) for k in sorted(gold | flagged)}
        result[mode]["ALL"] = tuple(sum(c.values()) for c in (gold, found, flagged, correct))
    return result


def metrics(gold: int, found: int, flagged: int, correct: int) -> tuple[float, float, float, float]:
    recall = found / gold if gold else 1.0
    precision = correct / flagged if flagged else 1.0
    f = lambda b: (1 + b * b) * precision * recall / (b * b * precision + recall) if precision + recall else 0.0  # noqa: E731
    return precision, recall, f(1), f(2)


def wilson(k: int, n: int) -> tuple[float, float]:
    """95% confidence interval for k out of n (Wilson score): how far the true rate could be from k/n."""
    if not n:
        return 0.0, 1.0
    z, p = 1.96, k / n
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


if __name__ == "__main__":
    notes = load()
    res = score(show="--show" in sys.argv)
    print(f"{len(notes)} notes, {res['auto']['ALL'][0]} labelled details\n")
    for mode, rows in res.items():
        print(f"{mode:8} {'details':>7} {'found':>5} {'flagged':>7} {'precision':>9} {'recall':>6} {'F1':>5} {'F2':>5}")
        for kind, (g, fo, fl, c) in rows.items():
            p, r, f1, f2 = metrics(g, fo, fl, c)
            print(f"  {kind:8} {g:5} {fo:5} {fl:7} {p:9.0%} {r:6.0%} {f1:5.2f} {f2:5.2f}")
        g, fo, fl, c = rows["ALL"]
        (rl, rh), (pl, ph) = wilson(fo, g), wilson(c, fl)
        print(f"  95% range: precision {pl:.0%}-{ph:.0%}, recall {rl:.0%}-{rh:.0%}\n")
