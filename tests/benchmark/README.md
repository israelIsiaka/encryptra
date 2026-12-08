# How well Encryptra finds personal details

We wrote 50 made-up case notes, like the ones NGO staff write every day, and marked every personal detail in them by hand: 142 in total. Then we checked what Encryptra found.

| | Result |
|---|---|
| Details hidden or highlighted for staff to check | **111 of 142 (78%)** |
| Highlights that really were personal details | **112 of 118 (95%)** |
| Phone numbers, emails, IDs, bank and card numbers, dates | **48 of 48 (100%)** |

**What it misses:** mostly first names written on their own ("Ngozi", "Emeka") and small local places ("Kuchingoro", "Ward 4"). That's why staff see every highlight before copying. Opening your own spreadsheet of names fixes most of the name misses. This test doesn't use one.

**Keep in mind:** 50 notes is a small test, and we wrote them ourselves, so real results may differ by a few points.

Measured on 8 December 2026.

---

*For technical readers:* `notes.jsonl` holds the notes and labels, and `score.py` scores them (`python tests/benchmark/score.py --show`). Highlighted for review: precision 95%, recall 78%, F1 0.86. Hidden automatically: precision 100%, recall 51%.
