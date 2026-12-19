import chess
import pytest

from chessforge.domain.models import Variation
from chessforge.domain.training import TrainingSession

LINE = ["e4", "e5", "Nf3", "Nc6", "Bc4"]


def make(mistakes):
    return Variation("Test", LINE, mistakes=mistakes)


def test_variation_without_mistakes_still_works():
    assert make({}).mistakes == {}


def test_valid_mistake_is_accepted():
    assert make({4: {"d4": "Mərkəzi tələsik açır."}}).mistakes[4]["d4"]


def test_index_out_of_range_rejected():
    with pytest.raises(ValueError):
        make({9: {"d4": "x"}})


def test_line_move_as_mistake_rejected():
    with pytest.raises(ValueError):
        make({4: {"Bc4": "x"}})


def test_illegal_san_rejected():
    with pytest.raises(ValueError):
        make({4: {"Qh8": "x"}})


def test_empty_note_rejected():
    with pytest.raises(ValueError):
        make({4: {"d4": "  "}})


def _play_to_last_move():
    session = TrainingSession(make({4: {"d4": "Mərkəzi tələsik açır."}}), "white")
    session.play_opponent_moves()
    for uci in ("e2e4", "g1f3"):
        assert session.submit(chess.Move.from_uci(uci)).outcome == "correct"
        session.play_opponent_moves()
    return session


def test_known_mistake_returns_note():
    result = _play_to_last_move().submit(chess.Move.from_uci("d2d4"))
    assert result.outcome == "wrong"
    assert result.played_san == "d4"
    assert result.mistake_note == "Mərkəzi tələsik açır."


def test_unknown_mistake_has_empty_note():
    result = _play_to_last_move().submit(chess.Move.from_uci("f1b5"))
    assert result.outcome == "wrong"
    assert result.mistake_note == ""
