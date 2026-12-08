from encryptra.core.masking import _TOKEN, AI_NOTE, restore, with_note


def test_ai_note_goes_on_top_and_is_dropped_on_restore():
    assert not _TOKEN.search(AI_NOTE)  # a token in the note would be filled with a real name
    assert with_note("Nothing hidden.") == "Nothing hidden."
    safe = with_note("Call [PERSON_1] today.")
    assert safe.startswith(AI_NOTE)
    assert restore(safe, {"PERSON_1": "Hadiza"}) == ("Call Hadiza today.", 1)
