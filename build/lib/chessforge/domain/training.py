"""Opening trainer logic, without any GUI.

The user plays one side of a variation; the other side is played automatically.
A move that differs from the line is a mistake: the session stays on the same
position and reports the correct move with its explanation.
"""

from dataclasses import dataclass
from typing import Literal

import chess

from chessforge.domain.models import Color, Variation
from chessforge.domain.rules import line_moves


@dataclass(frozen=True)
class TrainingResult:
    outcome: Literal["correct", "wrong"]
    played_san: str
    correct_san: str
    explanation: str  # the note of the correct move (may be empty)
    mistake_note: str = ""  # why the played move is wrong, if known


class TrainingSession:
    def __init__(self, variation: Variation, user_color: Color) -> None:
        self._variation = variation
        self._user_is_white = user_color == "white"
        self._moves = line_moves(variation.moves)
        self._board = chess.Board()
        self._index = 0  # how many moves of the line are on the board
        self._last_move: chess.Move | None = None
        self.mistakes = 0
        self.correct_moves = 0

    @property
    def index(self) -> int:
        return self._index

    @property
    def fen(self) -> str:
        return self._board.fen()

    @property
    def last_move(self) -> chess.Move | None:
        """The last move played on the board, or None at the start."""
        return self._last_move

    @property
    def expected_move(self) -> chess.Move | None:
        """The move the line wants next, or None when the line is over."""
        return None if self.finished else self._moves[self._index]

    @property
    def finished(self) -> bool:
        return self._index >= len(self._moves)

    @property
    def user_to_move(self) -> bool:
        if self.finished:
            return False
        return (self._index % 2 == 0) == self._user_is_white

    @property
    def user_move_total(self) -> int:
        """How many moves the user has to play in the whole line."""
        return sum(
            1 for i in range(len(self._moves)) if (i % 2 == 0) == self._user_is_white
        )

    def _advance(self) -> str:
        san = self._variation.moves[self._index]
        self._last_move = self._moves[self._index]
        self._board.push(self._last_move)
        self._index += 1
        return san

    def play_opponent_moves(self) -> list[str]:
        """Play the opponent's moves until it is the user's turn or the line ends.

        Returns the SAN of the moves that were played.
        """
        played = []
        while not self.finished and not self.user_to_move:
            played.append(self._advance())
        return played

    def submit(self, move: chess.Move) -> TrainingResult:
        """Check the user's move. A wrong move does not change the position."""
        if not self.user_to_move:
            raise ValueError("It is not the user's turn")
        if move not in self._board.legal_moves:
            raise ValueError(f"Illegal move: {move.uci()}")

        correct_san = self._variation.moves[self._index]
        explanation = self._variation.notes[self._index]

        if move == self._moves[self._index]:
            self._advance()
            self.correct_moves += 1
            return TrainingResult("correct", correct_san, correct_san, explanation)

        self.mistakes += 1
        played_san = self._board.san(move)
        known = self._variation.mistakes.get(self._index, {})
        mistake_note = known.get(played_san, "")
        return TrainingResult(
            "wrong", played_san, correct_san, explanation, mistake_note
        )
