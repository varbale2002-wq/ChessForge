"""Which sound belongs to a move."""

import chess


def sound_for_move(board: chess.Board, move: chess.Move) -> str:
    """Return the sound name for `move`. Call it BEFORE the move is pushed on `board`."""
    if board.gives_check(move):
        return "check"
    if board.is_castling(move):
        return "castle"
    if board.is_capture(move):
        return "capture"
    return "move"
