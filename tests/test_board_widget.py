import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.board_widget import BoardWidget, board_cell
from chessforge.modules.sample_openings import italian_game


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_a1_is_bottom_left_for_white():
    assert board_cell(chess.A1, flipped=False) == (0, 7)


def test_h8_is_top_right_for_white():
    assert board_cell(chess.H8, flipped=False) == (7, 0)


def test_flipped_board_rotates_180_degrees():
    for square in chess.SQUARES:
        col, row = board_cell(square, flipped=False)
        assert board_cell(square, flipped=True) == (7 - col, 7 - row)


def test_widget_rejects_invalid_fen(qapp):
    widget = BoardWidget()
    with pytest.raises(ValueError):
        widget.set_fen("this is not a fen")


def test_widget_paints_a_position(qapp):
    widget = BoardWidget()
    widget.resize(400, 400)
    widget.set_fen(italian_game().variations[0].final_fen)
    pixmap = widget.grab()
    assert not pixmap.isNull()
    assert pixmap.width() == 400


def test_widget_accepts_and_clears_highlight(qapp):
    widget = BoardWidget()
    widget.resize(500, 500)
    widget.set_highlight(chess.E2, chess.E4)
    assert not widget.grab().isNull()
    widget.set_highlight()
    assert not widget.grab().isNull()
