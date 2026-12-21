"""Runs Stockfish in a background thread so the window never freezes."""

from PySide6.QtCore import QObject, QThread, Signal, Slot

from chessforge.domain.analysis import Analysis
from chessforge.infrastructure.engine import EngineNotFoundError, StockfishEngine


class _EngineRunner(QObject):
    finished = Signal(object)  # Analysis
    failed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._engine = StockfishEngine()
        self._latest: tuple[str, float] | None = None
        self._busy = False

    @Slot(str, float)
    def request(self, fen: str, seconds: float) -> None:
        """Called through a queued signal. Only the newest request is analysed."""
        self._latest = (fen, seconds)
        if self._busy:
            return
        self._busy = True
        try:
            while self._latest is not None:
                fen, seconds = self._latest
                self._latest = None
                try:
                    self.finished.emit(self._engine.analyse(fen, seconds))
                except EngineNotFoundError as error:
                    self.failed.emit(str(error))
                    return
                except Exception as error:  # noqa: BLE001 (engine crash, bad FEN, ...)
                    self.failed.emit(f"Analiz xətası: {error}")
                    return
        finally:
            self._busy = False

    @Slot()
    def shutdown(self) -> None:
        self._engine.close()


class AnalysisWorker(QObject):
    """Use this from the UI: analyse(fen), then listen to finished / failed."""

    finished = Signal(object)
    failed = Signal(str)
    _requested = Signal(str, float)
    _stop = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._thread = QThread()
        self._runner = _EngineRunner()
        self._runner.moveToThread(self._thread)
        self._requested.connect(self._runner.request)
        self._stop.connect(self._runner.shutdown)
        self._runner.finished.connect(self.finished)
        self._runner.failed.connect(self.failed)
        self._thread.start()

    def analyse(self, fen: str, seconds: float = 0.5) -> None:
        self._requested.emit(fen, seconds)

    def close(self) -> None:
        """Stop the engine and the thread. Call this when the window closes."""
        self._stop.emit()
        self._thread.quit()
        self._thread.wait(3000)

    @staticmethod
    def result_type() -> type[Analysis]:
        return Analysis
