"""Editing logic for one line of moves, without any GUI.

The editor keeps SAN moves and one note per move. `index` is the cursor:
how many moves of the line are on the board.
"""

import chess


class LineEditor:
    def __init__(self, moves: list[str] | None = None, notes: list[str] | None = None) -> None:
        self.moves: list[str] = list(moves or [])
        padded = list(notes or []) + [""] * len(self.moves)
        self.notes: list[str] = padded[: len(self.moves)]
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
        self.index -= 1
        self._rebuild()

    def set_note(self, move_index: int, text: str) -> None:
        self.notes[move_index] = text
