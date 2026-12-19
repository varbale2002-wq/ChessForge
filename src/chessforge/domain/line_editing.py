"""Editing logic for one line of moves, without any GUI.

The editor keeps SAN moves and one note per move. `index` is the cursor:
how many moves of the line are on the board.
"""

import chess


class LineEditor:
    def __init__(
        self,
        moves: list[str] | None = None,
        notes: list[str] | None = None,
        mistakes: dict[int, dict[str, str]] | None = None,
    ) -> None:
        self.moves: list[str] = list(moves or [])
        padded = list(notes or []) + [""] * len(self.moves)
        self.notes: list[str] = padded[: len(self.moves)]
        # mistakes[i][san] = why `san` is wrong instead of moves[i]
        self.mistakes: dict[int, dict[str, str]] = {
            index: dict(wrong) for index, wrong in (mistakes or {}).items()
        }
        board = chess.Board()
        for san in self.moves:
            board.push_san(san)  # ValueError if a move is illegal
        self.index = len(self.moves)
        self._board = board

    def _rebuild(self) -> None:
        board = chess.Board()
        for san in self.moves[: self.index]:
            board.push_san(san)
        self._board = board

    @property
    def fen(self) -> str:
        return self._board.fen()

    @property
    def last_move(self) -> chess.Move | None:
        return self._board.move_stack[-1] if self._board.move_stack else None

    @property
    def note_at_cursor(self) -> str:
        """The note of the move that was just played (empty at the start)."""
        return self.notes[self.index - 1] if self.index > 0 else ""

    def go_to(self, index: int) -> None:
        self.index = max(0, min(index, len(self.moves)))
        self._rebuild()

    def would_truncate(self, move: chess.Move) -> bool:
        """True if playing `move` would throw away moves that are already in the line."""
        if self.index >= len(self.moves):
            return False
        return self._board.san(move) != self.moves[self.index]

    def play(self, move: chess.Move) -> None:
        """Play a move at the cursor. A different move replaces the rest of the line."""
        san = self._board.san(move)  # ValueError if illegal
        if self.index < len(self.moves) and self.moves[self.index] == san:
            self.index += 1
        else:
            del self.moves[self.index :]
            del self.notes[self.index :]
            self._drop_mistakes_from(self.index)
            self.moves.append(san)
            self.notes.append("")
            self.index += 1
        self._rebuild()

    def delete_move_at_cursor(self) -> None:
        """Delete the move just played and everything after it."""
        if self.index == 0:
            return
        del self.moves[self.index - 1 :]
        del self.notes[self.index - 1 :]
        self._drop_mistakes_from(self.index - 1)
        self.index -= 1
        self._rebuild()

    def _drop_mistakes_from(self, move_index: int) -> None:
        for key in [k for k in self.mistakes if k >= move_index]:
            del self.mistakes[key]

    @property
    def can_add_mistake(self) -> bool:
        return self.index < len(self.moves)

    @property
    def mistakes_at_cursor(self) -> dict[str, str]:
        """Wrong alternatives to the next line move (empty at the end of the line)."""
        return self.mistakes.get(self.index, {}) if self.can_add_mistake else {}

    def add_mistake(self, move: chess.Move) -> str:
        """Mark `move` as a wrong alternative to the next line move; returns its SAN."""
        if not self.can_add_mistake:
            raise ValueError("Bu mövqedə xəttin növbəti gedişi yoxdur")
        san = self._board.san(move)  # ValueError if illegal
        if san == self.moves[self.index]:
            raise ValueError("Bu xəttin düzgün gedişidir, səhv ola bilməz")
        self.mistakes.setdefault(self.index, {}).setdefault(san, "")
        return san

    def set_mistake_note(self, san: str, text: str) -> None:
        if san in self.mistakes_at_cursor:
            self.mistakes[self.index][san] = text

    def delete_mistake(self, san: str) -> None:
        bucket = self.mistakes.get(self.index, {})
        bucket.pop(san, None)
        if not bucket:
            self.mistakes.pop(self.index, None)

    def set_note(self, move_index: int, text: str) -> None:
        self.notes[move_index] = text
