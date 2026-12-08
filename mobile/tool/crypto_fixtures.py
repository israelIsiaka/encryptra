"""Cross-checks between the desktop (Python) and mobile (Dart) encryption. Run by test/crypto_test.dart.

    python3 mobile/tool/crypto_fixtures.py make DIR    a vault and encrypted files made by Python
    python3 mobile/tool/crypto_fixtures.py check DIR   open the vault and file the Dart test wrote
"""
import base64
import pathlib
import secrets
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from encryptra.core import filecrypt, vault  # noqa: E402

PASSWORD = "long enough password"
mode, d = sys.argv[1], pathlib.Path(sys.argv[2])

if mode == "make":
    v = vault.Vault(d / "py.vault")
    v.create(PASSWORD)
    key_id, key = secrets.token_hex(16), filecrypt.new_key()
    v.add(vault.KIND_FILE, "note.txt", entry_id=key_id, secret=base64.b64encode(key).decode())
    v.add(vault.KIND_MASK, "case note", mapping={"PERSON_1": "Musa Bello", "PHONE_1": "0803 555 1234"})
    plain = d / "plain"
    plain.mkdir()
    (plain / "note.txt").write_text("Case note for Musa Bello.\n", encoding="utf-8")
    (plain / "big.bin").write_bytes(bytes(i % 251 for i in range(filecrypt.CHUNK * 2 + 123)))   # 3 records
    (plain / "empty.txt").write_bytes(b"")
    for p in plain.iterdir():
        filecrypt.encrypt_file(p, d, key_id, key)

elif mode == "check":
    v = vault.Vault(d / "dart.vault")
    v.unlock(PASSWORD)
    entry = next(e for e in v.entries if e.kind == vault.KIND_FILE)
    for name in ("dart-note.txt", "dart-big.bin"):
        src = d / (name + filecrypt.SUFFIX)
        assert filecrypt.read_key_id(src) == entry.id
        out = filecrypt.decrypt_file(src, pathlib.Path(tempfile.mkdtemp()), base64.b64decode(entry.secret))
        assert out.name == name, out.name
        assert out.read_bytes() == (d / "dart-plain" / name).read_bytes(), name
    mask = next(e for e in v.entries if e.kind == vault.KIND_MASK)
    assert mask.mapping == {"PERSON_1": "Hadiza Ibrahim"}, mask.mapping
    print("ok")
