import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.board_widget import BoardWidget, board_cell, cell_to_square


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def board(qapp):
    widget = BoardWidget()
    widget.resize(480, 480)
    widget.set_interactive(True)
    moves: list[chess.Move] = []
    widget.move_made.connect(moves.append)
    return widget, moves


def test_cell_to_square_is_the_inverse_of_board_cell():
    for flipped in (False, True):
        for square in chess.SQUARES:
            col, row = board_cell(square, flipped)
            assert cell_to_square(col, row, flipped) == square


def test_click_piece_then_target_emits_move(board):
    widget, moves = board
    widget.click_square(chess.E2)
    widget.click_square(chess.E4)
    assert [move.uci() for move in moves] == ["e2e4"]


def test_clicking_an_empty_square_does_nothing(board):
    widget, moves = board
    widget.click_square(chess.E4)
    widget.click_square(chess.E5)
    assert moves == []


def test_cannot_select_the_opponents_piece(board):
    widget, moves = board
    widget.click_square(chess.E7)
    widget.click_square(chess.E5)
    assert moves == []


def test_not_interactive_ignores_clicks(board):
    widget, moves = board
    widget.set_interactive(False)
    widget.click_square(chess.E2)
    widget.click_square(chess.E4)
    assert moves == []


def test_can_change_the_selected_piece(board):
    widget, moves = board
    widget.click_square(chess.E2)
    widget.click_square(chess.D2)
    widget.click_square(chess.D4)
    assert [move.uci() for move in moves] == ["d2d4"]


def test_clicking_the_selected_piece_again_deselects_it(board):
    widget, moves = board
    widget.click_square(chess.E2)
    widget.click_square(chess.E2)
    widget.click_square(chess.E4)
    assert moves == []


def test_illegal_target_clears_the_selection(board):
    widget, moves = board
    widget.click_square(chess.E2)
    widget.click_square(chess.E5)  # a pawn cannot jump three squares
    widget.click_square(chess.E4)  # nothing is selected any more
    assert moves == []


def test_set_fen_clears_the_selection(board):
    widget, moves = board
    widget.click_square(chess.E2)
    widget.set_fen(chess.STARTING_FEN)
    widget.click_square(chess.E4)
    assert moves == []


def test_pawn_reaching_the_last_rank_promotes_to_a_queen(board):
    widget, moves = board
    widget.set_fen("8/P7/8/8/8/8/8/k6K w - - 0 1")
    widget.click_square(chess.A7)
    widget.click_square(chess.A8)
    assert len(moves) == 1
    assert moves[0].promotion == chess.QUEEN


def test_castling_by_clicking_the_king_and_its_target(board):
    widget, moves = board
    widget.set_fen("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
    widget.click_square(chess.E1)
    widget.click_square(chess.G1)
    assert [move.uci() for move in moves] == ["e1g1"]


def test_square_at_converts_pixels_to_squares(board):
    widget, _ = board
    # 480 px widget, 8 px margin: the board is 464 px wide, one cell is 58 px.
    assert widget.square_at(37, 443) == chess.A1
    assert widget.square_at(443, 37) == chess.H8
    assert widget.square_at(2, 2) is None


def test_widget_paints_with_a_selection(board):
    widget, _ = board
    widget.click_square(chess.E2)
    assert not widget.grab().isNull()
