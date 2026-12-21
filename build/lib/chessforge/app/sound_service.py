"""Plays the short sounds of the app (QSoundEffect, files from resources/sounds)."""

from pathlib import Path

import chess
from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QSoundEffect

from chessforge.domain.sounds import sound_for_move

SOUNDS_DIR = Path(__file__).resolve().parent.parent / "resources" / "sounds"
NAMES = ("move", "capture", "check", "castle", "wrong", "correct")


class SoundService:
    def __init__(self) -> None:
        self.enabled = True
        self._effects: dict[str, QSoundEffect] = {}
        for name in NAMES:
            path = SOUNDS_DIR / f"{name}.wav"
            if not path.exists():
                continue
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(str(path)))
            effect.setVolume(0.7)
            self._effects[name] = effect

    def play(self, name: str) -> None:
        effect = self._effects.get(name)
        if self.enabled and effect is not None:
            effect.play()


_instance: SoundService | None = None


def get_sound_service() -> SoundService:
    """One shared SoundService for the whole app (created on first use)."""
    global _instance
    if _instance is None:
        _instance = SoundService()
    return _instance


def play_move_sound(fen: str, move: chess.Move) -> None:
    """Play the sound of `move` made in the position `fen` (before the move)."""
    board = chess.Board(fen)
    name = sound_for_move(board, move) if move in board.legal_moves else "move"
    get_sound_service().play(name)
