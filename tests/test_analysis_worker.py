import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
import pytest
from PySide6.QtCore import QCoreApplication
from PySide6.QtTest import QTest

from chessforge.app.analysis_worker import AnalysisWorker
from chessforge.infrastructure.engine import find_stockfish

pytestmark = pytest.mark.skipif(find_stockfish() is None, reason="Stockfish yoxdur")


@pytest.fixture(scope="module")
def app():
    return QCoreApplication.instance() or QCoreApplication([])


def test_worker_returns_analysis(app):
    worker = AnalysisWorker()
    results, errors = [], []
    worker.finished.connect(lambda result: results.append(result))
    worker.failed.connect(lambda message: errors.append(message))
    try:
        worker.analyse(chess.STARTING_FEN, 0.2)
        for _ in range(50):  # up to 5 seconds
            if results or errors:
                break
            QTest.qWait(100)
        assert not errors, errors
        assert results, "5 saniyədə nəticə gəlmədi"
        assert results[0].best_move is not None
        assert results[0].fen == chess.STARTING_FEN
    finally:
        worker.close()
