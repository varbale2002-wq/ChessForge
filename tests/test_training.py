import chess
import pytest

from chessforge.domain.models import Variation
from chessforge.domain.rules import line_moves
from chessforge.domain.training import TrainingSession
from chessforge.modules.sample_openings import french_defense, italian_game


def move(uci: str) -> chess.Move:
    return chess.Move.from_uci(uci)


@pytest.fixture
def giuoco():
    return italian_game().variations[0]  # 9 moves, white opening


@pytest.fixture
def french_advance():
    return french_defense().variations[0]  # black opening


def test_white_user_moves_first(giuoco):
    session = TrainingSession(giuoco, "white")
    assert session.play_opponent_moves() == []
    assert session.user_to_move


def test_black_user_waits_for_white(french_advance):
    session = TrainingSession(french_advance, "black")
    assert not session.user_to_move
    assert session.play_opponent_moves() == ["e4"]
    assert session.user_to_move


def test_correct_move_advances_the_line(giuoco):
    session = TrainingSession(giuoco, "white")
    result = session.submit(move("e2e4"))
    assert result.outcome == "correct"
    assert session.correct_moves == 1
    assert session.play_opponent_moves() == ["e5"]
    assert session.user_to_move


def test_wrong_move_stops_and_reports_correct_move(giuoco):
    session = TrainingSession(giuoco, "white")
    result = session.submit(move("d2d4"))
    assert result.outcome == "wrong"
    assert result.played_san == "d4"
    assert result.correct_san == "e4"
    assert "Mərkəzə" in result.explanation
    assert session.mistakes == 1
    assert session.fen == chess.STARTING_FEN  # position did not change
    assert session.user_to_move  # still waiting for the correct move


def test_after_a_mistake_the_correct_move_still_works(giuoco):
    session = TrainingSession(giuoco, "white")
    session.submit(move("d2d4"))
    result = session.submit(move("e2e4"))
    assert result.outcome == "correct"
    assert session.mistakes == 1
    assert session.correct_moves == 1


def test_illegal_move_raises(giuoco):
    session = TrainingSession(giuoco, "white")
    with pytest.raises(ValueError):
        session.submit(move("e2e5"))


def test_submitting_on_opponents_turn_raises(french_advance):
    session = TrainingSession(french_advance, "black")
    with pytest.raises(ValueError):
        session.submit(move("e7e6"))


def test_user_move_total(giuoco, french_advance):
    assert TrainingSession(giuoco, "white").user_move_total == 5
    assert TrainingSession(french_advance, "black").user_move_total == 5


def test_playing_the_whole_line_finishes_the_session(giuoco):
    session = TrainingSession(giuoco, "white")
    moves = line_moves(giuoco.moves)
    session.play_opponent_moves()
    while not session.finished:
        result = session.submit(moves[session.index])
        assert result.outcome == "correct"
        session.play_opponent_moves()
    assert session.mistakes == 0
    assert session.correct_moves == 5
    assert not session.user_to_move


def test_line_ending_on_opponents_move_finishes_after_auto_play():
    variation = Variation(name="Short", moves=["e4", "e5"])
    session = TrainingSession(variation, "white")
    session.submit(move("e2e4"))
    assert not session.finished
    assert session.play_opponent_moves() == ["e5"]
    assert session.finished


def test_last_move_and_expected_move(giuoco):
    session = TrainingSession(giuoco, "white")
    assert session.last_move is None
    assert session.expected_move.uci() == "e2e4"
    session.submit(move("e2e4"))
    assert session.last_move.uci() == "e2e4"
    assert session.expected_move.uci() == "e7e5"


def test_expected_move_is_none_when_the_line_is_over():
    variation = Variation(name="One", moves=["e4"])
    session = TrainingSession(variation, "white")
    session.submit(move("e2e4"))
    assert session.finished
    assert session.expected_move is None
