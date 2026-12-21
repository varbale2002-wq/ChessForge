"""A free game: both sides are moved by the user. Supports undo and reset."""

import chess


class FreeGame:
    def __init__(self, fen: str = chess.STARTING_FEN) -> None:
        self._start_fen = fen
        self._board = chess.Board(fen)

    @property
    def fen(self) -> str:
        return self._board.fen()

    @property
    def last_move(self) -> chess.Move | None:
        return self._board.peek() if self._board.move_stack else None

    @property
    def can_undo(self) -> bool:
        return bool(self._board.move_stack)

    @property
    def is_over(self) -> bool:
        return self._board.is_game_over()

    @property
    def san_moves(self) -> list[str]:
        """Moves played so far in SAN (e4, Nf3, ...)."""
        replay = chess.Board(self._start_fen)
        result = []
        for move in self._board.move_stack:
            result.append(replay.san(move))
            replay.push(move)
        return result

    def play(self, move: chess.Move) -> str | None:
        """Play a legal move and return the sound-relevant fen BEFORE it; None if illegal."""
        if move not in self._board.legal_moves:
            return None
        fen_before = self._board.fen()
        self._board.push(move)
        return fen_before

    def undo(self) -> None:
        if self._board.move_stack:
            self._board.pop()

    def reset(self, fen: str | None = None) -> None:
        if fen is not None:
            self._start_fen = fen
        self._board = chess.Board(self._start_fen)

    def status_text(self) -> str:
        """Short Azerbaijani status: whose turn, check, mate, draw."""
        board = self._board
        if board.is_checkmate():
            winner = "Qara" if board.turn == chess.WHITE else "Ağ"
            return f"Mat! {winner} qalib gəldi."
        if board.is_stalemate():
            return "Pat. Heç-heçə."
        if board.is_insufficient_material():
            return "Material çatmır. Heç-heçə."
        side = "Ağ" if board.turn == chess.WHITE else "Qara"
        return f"{side} gedişi" + (" (şah!)" if board.is_check() else "")
