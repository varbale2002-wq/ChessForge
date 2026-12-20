import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.free_board_page import FreeBoardPage


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_click_moves_both_sides(app):
    page = FreeBoardPage()
    board = page.board
    for start, target in ((chess.E2, chess.E4), (chess.E7, chess.E5)):
        board.click_square(start)
        board.click_square(target)
    assert page.game.san_moves == ["e4", "e5"]


def test_undo_and_reset(app):
    page = FreeBoardPage()
    page.board.click_square(chess.E2)
    page.board.click_square(chess.E4)
    page.undo()
    assert page.game.san_moves == []
    page.board.click_square(chess.D2)
    page.board.click_square(chess.D4)
    page.reset()
    assert page.game.fen == chess.STARTING_FEN
