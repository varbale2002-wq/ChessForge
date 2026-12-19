"""Solving tactic positions, without any GUI.

TacticSolver handles one position: the user plays the solver's moves, the opponent's
replies are played automatically. SolveRun handles a series of positions and keeps
the points, mistakes and time of each one.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

import chess

from chessforge.domain.tactics import TacticPosition


@dataclass(frozen=True)
class SolveResult:
    outcome: Literal["correct", "wrong", "solved"]
    played_san: str
    expected_san: str


class TacticSolver:
    """One position. A wrong move does not change the position; the user tries again."""

    def __init__(self, position: TacticPosition) -> None:
        self.position = position
        self._board = chess.Board(position.fen)
        self._moves = [chess.Move.from_uci(uci) for uci in position.solution]
        self._index = 0  # how many moves of the solution are on the board
        self._last_move: chess.Move | None = None
        self._failed_here = False  # a wrong try was made on the current solver move
        self.mistakes = 0
        self.points = 0
        self.revealed = False

    # ----- state -----

    @property
    def fen(self) -> str:
        return self._board.fen()

    @property
    def last_move(self) -> chess.Move | None:
        return self._last_move

    @property
    def max_points(self) -> int:
        return self.position.solver_move_count

    @property
    def finished(self) -> bool:
        return self._index >= len(self._moves)

    @property
    def solved(self) -> bool:
        """Finished by playing the moves, not by looking at the solution."""
        return self.finished and not self.revealed

    @property
    def user_to_move(self) -> bool:
        return not self.finished and self._index % 2 == 0

    @property
    def expected_move(self) -> chess.Move | None:
        return None if self.finished else self._moves[self._index]

    # ----- playing -----

    def _advance(self, move: chess.Move) -> None:
        self._board.push(move)
        self._last_move = move
        self._index += 1

    def play_opponent_move(self) -> str | None:
        """Play the opponent's reply if it is his turn. Returns its SAN, or None."""
        if self.finished or self.user_to_move:
            return None
        move = self._moves[self._index]
        san = self._board.san(move)
        self._advance(move)
        return san

    def _is_alternative_mate(self, move: chess.Move) -> bool:
        """On the last solver move any checkmate is as good as the planned one."""
        if self._index != len(self._moves) - 1:
            return False
        self._board.push(move)
        mate = self._board.is_checkmate()
        self._board.pop()
        return mate

    def submit(self, move: chess.Move) -> SolveResult:
        if not self.user_to_move:
            raise ValueError("It is not the user's turn")
        if move not in self._board.legal_moves:
            raise ValueError(f"Illegal move: {move.uci()}")

        expected = self._moves[self._index]
        expected_san = self._board.san(expected)
        played_san = self._board.san(move)

        if move == expected or self._is_alternative_mate(move):
            self._advance(move)
            if not self._failed_here:
                self.points += 1
            self._failed_here = False
            return SolveResult("solved" if self.finished else "correct", played_san, expected_san)

        self.mistakes += 1
        self._failed_here = True
        return SolveResult("wrong", played_san, expected_san)

    def reveal(self) -> list[str]:
        """Give up: play out the rest of the solution and return it in SAN."""
        shown = []
        while not self.finished:
            move = self._moves[self._index]
            shown.append(self._board.san(move))
            self._advance(move)
        self.revealed = True
        return shown


@dataclass(frozen=True)
class PositionOutcome:
    position_id: int | None
    points: int
    max_points: int
    mistakes: int
    revealed: bool
    seconds: float

    @property
    def clean(self) -> bool:
        """Solved with every move right on the first try."""
        return not self.revealed and self.mistakes == 0


class SolveRun:
    """A series of positions solved one after another."""

    def __init__(self, positions: Iterable[TacticPosition]) -> None:
        self._positions = list(positions)
        self._next = 0
        self.solver: TacticSolver | None = None
        self.outcomes: list[PositionOutcome] = []

    @property
    def total(self) -> int:
        return len(self._positions)

    @property
    def number(self) -> int:
        """1-based number of the position being solved (or of the last one)."""
        return min(self._next, self.total)

    @property
    def has_next(self) -> bool:
        return self._next < self.total

    @property
    def points(self) -> int:
        return sum(o.points for o in self.outcomes)

    @property
    def max_points(self) -> int:
        return sum(o.max_points for o in self.outcomes)

    @property
    def mistakes(self) -> int:
        return sum(o.mistakes for o in self.outcomes)

    @property
    def seconds(self) -> float:
        return sum(o.seconds for o in self.outcomes)

    @property
    def clean_count(self) -> int:
        return sum(1 for o in self.outcomes if o.clean)

    @property
    def accuracy(self) -> int:
        """Percent of the possible points that were earned (100 when nothing was solved)."""
        return round(100 * self.points / self.max_points) if self.max_points else 100

    def start_next(self) -> TacticSolver | None:
        if self.solver is not None:
            raise ValueError("The current position is not finished")
        if not self.has_next:
            return None
        self.solver = TacticSolver(self._positions[self._next])
        self._next += 1
        return self.solver

    def finish_current(self, seconds: float) -> PositionOutcome:
        solver = self.solver
        if solver is None or not solver.finished:
            raise ValueError("There is no finished position to record")
        outcome = PositionOutcome(
            position_id=solver.position.id,
            points=solver.points,
            max_points=solver.max_points,
            mistakes=solver.mistakes,
            revealed=solver.revealed,
            seconds=seconds,
        )
        self.outcomes.append(outcome)
        self.solver = None
        return outcome
