"""Answers from the desktop (Python) code for the mobile app's tests to match.

Run from the repository root:  python3 mobile/tool/golden.py
Collects every sentence-like string from the desktop tests and records what the Python
detector finds in each, so test/detect_test.dart can require the Dart port to find the same.
"""
import ast
import json
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from encryptra.core import masking  # noqa: E402

texts: list[str] = []
for f in sorted((root / "tests").glob("test_*.py")):
    for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and " " in node.value and len(node.value) >= 8:
            if node.value not in texts:
                texts.append(node.value)

cases = []
for t in texts:
    session = masking.Session()
    found = masking.Detector().find(t)
    cases.append({
        "text": t,
        "found": [[d.text, d.kind, d.source, d.enabled, d.label] for d in found],
        "masked": masking.apply(t, found, session),
        "mapping": session.mapping,
    })
out = root / "mobile/test/fixtures/detect.json"
out.write_text(json.dumps(cases, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(cases), "cases ->", out.relative_to(root))
