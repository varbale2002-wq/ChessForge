import chess
import pytest

from chessforge.domain.line_editing import LineEditor


def mv(uci):
    return chess.Move.from_uci(uci)


def test_play_builds_line():
    editor = LineEditor()
    editor.play(mv("e2e4"))
    editor.play(mv("e7e5"))
    assert editor.moves == ["e4", "e5"]
    assert editor.notes == ["", ""]
    assert editor.index == 2


def test_illegal_move_rejected():
    with pytest.raises(ValueError):
        LineEditor().play(mv("e2e5"))


def test_same_move_in_middle_keeps_rest_and_notes():
    editor = LineEditor(["e4", "e5", "Nf3"], ["a", "b", "c"])
    editor.go_to(1)
    assert not editor.would_truncate(mv("e7e5"))
    editor.play(mv("e7e5"))
    assert editor.moves == ["e4", "e5", "Nf3"]
    assert editor.notes == ["a", "b", "c"]
    assert editor.index == 2


def test_different_move_in_middle_truncates():
    editor = LineEditor(["e4", "e5", "Nf3"], ["a", "b", "c"])
    editor.go_to(1)
    assert editor.would_truncate(mv("c7c5"))
    editor.play(mv("c7c5"))
    assert editor.moves == ["e4", "c5"]
    assert editor.notes == ["a", ""]


def test_delete_move_at_cursor():
    editor = LineEditor(["e4", "e5", "Nf3"])
    editor.go_to(2)
    editor.delete_move_at_cursor()
    assert editor.moves == ["e4"]
    assert editor.index == 1
    editor.go_to(0)
    editor.delete_move_at_cursor()
    assert editor.moves == ["e4"]


def test_set_note_and_note_at_cursor():
    editor = LineEditor(["e4", "e5"])
    editor.set_note(1, "Qara cavab verir")
    assert editor.note_at_cursor == "Qara cavab verir"
    editor.go_to(0)
    assert editor.note_at_cursor == ""


def test_invalid_initial_moves_rejected():
    with pytest.raises(ValueError):
        LineEditor(["e4", "Qh8"])


def test_cursor_starts_at_end_and_is_clamped():
    editor = LineEditor(["e4", "e5"])
    assert editor.index == 2
    editor.go_to(99)
    assert editor.index == 2
    editor.go_to(-5)
    assert editor.index == 0
    assert editor.fen == chess.STARTING_FEN
