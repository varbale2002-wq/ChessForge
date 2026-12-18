import pytest

from chessforge.domain.models import Variation
from chessforge.domain.rules import IllegalMoveError, line_to_fen, play_line


def test_start_position_after_no_moves():
    board = play_line([])
    assert board.fen() == "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


def test_fen_after_e4_e5():
    fen = line_to_fen(["e4", "e5"])
    assert fen == "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2"


def test_italian_game_line_is_legal():
    variation = Variation(
        name="Giuoco Piano",
        moves=["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5"],
    )
    board = play_line(variation.moves)
    assert board.fullmove_number == 4


def test_illegal_move_reports_position():
    with pytest.raises(IllegalMoveError) as error:
        play_line(["e4", "e5", "Ke3"])
    assert error.value.move == "Ke3"
    assert error.value.move_number == 3


def test_garbage_move_rejected():
    with pytest.raises(IllegalMoveError):
        play_line(["e4", "hello"])


def test_castling_works():
    board = play_line(["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5", "O-O"])
    assert board.piece_at(6) is not None  # g1 now holds the king


def test_format_moves_adds_move_numbers():
    from chessforge.domain.rules import format_moves

    assert format_moves(["e4", "e5", "Nf3"]) == "1. e4 e5 2. Nf3"
    assert format_moves([]) == ""
