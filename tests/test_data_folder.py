from pathlib import Path

from encryptra.app import move_old_data


def _old(root: Path) -> Path:
    old = root / "Startbench" / "Encryptra"
    old.mkdir(parents=True)
    (old / "keys.vault").write_bytes(b"keys")
    (old / "keys.previous").write_bytes(b"older keys")
    return old


def test_keys_move_out_of_the_startbench_folder(tmp_path: Path):
    old, new = _old(tmp_path), tmp_path / "Encryptra"
    assert move_old_data(old, new) == new
    assert (new / "keys.vault").read_bytes() == b"keys" and (new / "keys.previous").exists()
    assert not (tmp_path / "Startbench").exists()


def test_nothing_to_move(tmp_path: Path):
    assert move_old_data(tmp_path / "Startbench" / "Encryptra", tmp_path / "Encryptra") == tmp_path / "Encryptra"


def test_already_moved_keys_win(tmp_path: Path):
    old, new = _old(tmp_path), tmp_path / "Encryptra"
    new.mkdir()
    (new / "keys.vault").write_bytes(b"new keys")
    assert move_old_data(old, new) == new
    assert (old / "keys.vault").exists()   # left alone, not deleted


def test_a_blocked_move_keeps_the_old_folder(tmp_path: Path):
    old, new = _old(tmp_path), tmp_path / "Encryptra"
    new.mkdir()
    (new / "something else").write_text("x")   # not empty, so the move must not happen
    assert move_old_data(old, new) == old
    assert (old / "keys.vault").read_bytes() == b"keys"
