"""Talks to Stockfish through python-chess (UCI)."""

import shutil
from typing import Self

import chess
import chess.engine

from chessforge.domain.analysis import Analysis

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

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def analyse(self, fen: str, seconds: float = 0.5, depth: int | None = None) -> Analysis:
        """Analyse a position. Score is from White's point of view."""
        self.start()
        board = chess.Board(fen)
        if board.is_game_over():
            return Analysis(fen=fen)
        limit = chess.engine.Limit(time=seconds, depth=depth)
        info = self._engine.analyse(board, limit)
        score = info["score"].white()
        pv = info.get("pv", [])[:PV_LENGTH]
        return Analysis(
            fen=fen,
            cp=None if score.is_mate() else score.score(),
            mate=score.mate() if score.is_mate() else None,
            best_move=pv[0] if pv else None,
            pv_san=board.variation_san(pv).split() if pv else [],
            depth=info.get("depth", 0),
        )
