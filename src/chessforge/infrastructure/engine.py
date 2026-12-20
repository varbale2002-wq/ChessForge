"""Talks to Stockfish through python-chess (UCI)."""

import shutil

import chess
import chess.engine

PV_LENGTH = 8


class EngineNotFoundError(RuntimeError):
    pass


def find_stockfish() -> str | None:
    """Path of the stockfish program, or None if it is not installed."""
    return shutil.which("stockfish")


class StockfishEngine:
    def __init__(self, path: str | None = None) -> None:
        self._path = path or find_stockfish()
        self._engine: chess.engine.SimpleEngine | None = None

    def start(self) -> None:
        if self._engine is not None:
            return
        if not self._path:
            raise EngineNotFoundError("Stockfish tapılmadı: sudo dnf install stockfish")
        self._engine = chess.engine.SimpleEngine.popen_uci(self._path)

    def close(self) -> None:
        if self._engine is not None:
            self._engine.quit()
            self._engine = None

    def __enter__(self) -> "StockfishEngine":
        self.start()
        return self

    def __exit__(self, *exc) -> None:
        self.close()
