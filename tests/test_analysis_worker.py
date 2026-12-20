import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
import pytest
from PySide6.QtCore import QCoreApplication
from PySide6.QtTest import QSignalSpy

from chessforge.app.analysis_worker import AnalysisWorker
from chessforge.infrastructure.engine import find_stockfish

pytestmark = pytest.mark.skipif(find_stockfish() is None, reason="Stockfish yoxdur")


@pytest.fixture(scope="module")
def app():
    return QCoreApplication.instance() or QCoreApplication([])


def test_worker_returns_analysis(app):
    worker = AnalysisWorker()
    try:
        spy = QSignalSpy(worker.finished)
        worker.analyse(chess.STARTING_FEN, 0.2)
        assert spy.wait(5000)
        result = spy.at(0)[0]
        assert result.best_move is not None
    finally:
        worker.close()
