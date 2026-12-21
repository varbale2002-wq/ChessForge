"""Chess rule checks, built on top of python-chess."""

import chess


class IllegalMoveError(ValueError):
    """Raised when a move in a line cannot be played."""

    def __init__(self, move: str, move_number: int, fen: str) -> None:
        self.move = move
        self.move_number = move_number
        self.fen = fen
        super().__init__(f"Illegal move #{move_number}: {move!r} in position {fen}")


def play_line(moves: list[str], start_fen: str | None = None) -> chess.Board:
    """Play SAN moves one by one and return the final board.

    Raises IllegalMoveError at the first move that cannot be played.
    """
    board = chess.Board(start_fen) if start_fen else chess.Board()
    for number, san in enumerate(moves, start=1):
        try:
            board.push_san(san)
        except ValueError as exc:
            raise IllegalMoveError(san, number, board.fen()) from exc
    return board


def line_to_fen(moves: list[str], start_fen: str | None = None) -> str:
    """Return the FEN of the position after the given line."""
    return play_line(moves, start_fen).fen()


def format_moves(moves: list[str]) -> str:
    """Format SAN moves with move numbers: ['e4', 'e5', 'Nf3'] -> '1. e4 e5 2. Nf3'."""
    parts = []
    for index, san in enumerate(moves):
        if index % 2 == 0:
            parts.append(f"{index // 2 + 1}. {san}")
        else:
            parts.append(san)
    return " ".join(parts)


def positions_along_line(moves: list[str], start_fen: str | None = None) -> list[str]:
    """Return FENs for every step of a line: the start position, then after each move.

    The result has len(moves) + 1 items. Raises IllegalMoveError on the first bad move.
    """
    board = chess.Board(start_fen) if start_fen else chess.Board()
    fens = [board.fen()]
    for number, san in enumerate(moves, start=1):
        try:
            board.push_san(san)
        except ValueError as exc:
            raise IllegalMoveError(san, number, board.fen()) from exc
        fens.append(board.fen())
    return fens


def move_label(index: int, san: str) -> str:
    """Label a move by its 0-based index: 0 -> '1. e4', 1 -> '1... e5'."""
    number = index // 2 + 1
    return f"{number}. {san}" if index % 2 == 0 else f"{number}... {san}"


def line_moves(moves: list[str], start_fen: str | None = None) -> list[chess.Move]:
    """Return the real chess.Move objects of a line (they know their from/to squares)."""
    board = chess.Board(start_fen) if start_fen else chess.Board()
    result = []
    for number, san in enumerate(moves, start=1):
        try:
            result.append(board.push_san(san))
        except ValueError as exc:
            raise IllegalMoveError(san, number, board.fen()) from exc
    return result
