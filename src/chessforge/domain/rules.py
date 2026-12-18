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
