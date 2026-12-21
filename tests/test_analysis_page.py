import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
import pytest
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from chessforge.app.analysis_page import AnalysisPage
from chessforge.domain.analysis import Analysis


class FakeWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self.requests = []
        self.closed = False

    def analyse(self, fen, seconds=0.5):
        self.requests.append(fen)

    def close(self):
        self.closed = True


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def make_page():
    holder = {}

    def factory():
        holder["worker"] = FakeWorker()
        return holder["worker"]

    return AnalysisPage(worker_factory=factory), holder


def test_engine_off_by_default_makes_no_worker(app):
    page, holder = make_page()
    page.board.click_square(chess.E2)
    page.board.click_square(chess.E4)
    assert "worker" not in holder


def test_result_is_shown_and_stale_result_ignored(app):
    page, holder = make_page()
    page.set_engine(True)
    worker = holder["worker"]
    assert worker.requests == [chess.STARTING_FEN]

    page.board.click_square(chess.E2)
    page.board.click_square(chess.E4)
    new_fen = page.game.fen
    assert worker.requests[-1] == new_fen

    worker.finished.emit(Analysis(fen=chess.STARTING_FEN, cp=500))  # old position
    assert page.score_text == "..."

    best = chess.Move.from_uci("e7e5")
    worker.finished.emit(Analysis(fen=new_fen, cp=-25, best_move=best, pv_san=["e5"], depth=12))
    assert page.score_text == "-0.25"
    page.play_best()
    assert page.game.san_moves == ["e4", "e5"]


def test_failure_turns_engine_off(app):
    page, holder = make_page()
    page.set_engine(True)
    holder["worker"].failed.emit("Stockfish tapılmadı")
    assert not page.engine_on


def test_close_engine(app):
    page, holder = make_page()
    page.set_engine(True)
    page.close_engine()
    assert holder["worker"].closed


def test_eval_bar_follows_result(app):
    page, holder = make_page()
    page.set_engine(True)
    fen = page.game.fen
    holder["worker"].finished.emit(
        Analysis(fen=fen, cp=300, best_move=chess.Move.from_uci("e2e4"))
    )
    assert page.bar.fraction > 0.7
    assert page.bar.text == "+3.00"
    page.set_engine(False)
    assert page.bar.fraction == 0.5
