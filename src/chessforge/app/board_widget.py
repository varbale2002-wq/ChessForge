"""Chessboard widget drawn with QPainter."""

import chess
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

LIGHT_SQUARE = QColor("#f0d9b5")
DARK_SQUARE = QColor("#b58863")
WHITE_PIECE = QColor("#ffffff")
BLACK_PIECE = QColor("#1a1a1a")
OUTLINE = QColor("#000000")

# Filled glyphs for both colors; the color comes from how we paint them.
GLYPHS = {
    chess.PAWN: "\u265f",
    chess.KNIGHT: "\u265e",
    chess.BISHOP: "\u265d",
    chess.ROOK: "\u265c",
    chess.QUEEN: "\u265b",
    chess.KING: "\u265a",
}


def board_cell(square: int, flipped: bool) -> tuple[int, int]:
    """Return (column, row) of a square on screen. Row 0 is the top row."""
    file = chess.square_file(square)
    rank = chess.square_rank(square)
    if flipped:
        return 7 - file, rank
    return file, 7 - rank


class BoardWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._board = chess.Board()
        self._flipped = False
        self.setMinimumSize(280, 280)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_fen(self, fen: str) -> None:
        """Show a position. Raises ValueError if the FEN is invalid."""
        self._board = chess.Board(fen)
        self.update()

    def set_flipped(self, flipped: bool) -> None:
        """Flipped = Black's point of view (Black at the bottom)."""
        self._flipped = flipped
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        cell = side / 8
        left = (self.width() - side) / 2
        top = (self.height() - side) / 2

        piece_font = QFont("DejaVu Sans")
        piece_font.setPixelSize(int(cell * 0.75))
        label_font = QFont()
        label_font.setPixelSize(max(9, int(cell * 0.16)))
        label_font.setBold(True)

        for square in chess.SQUARES:
            col, row = board_cell(square, self._flipped)
            rect = QRectF(left + col * cell, top + row * cell, cell, cell)
            is_light = (chess.square_file(square) + chess.square_rank(square)) % 2 == 1
            painter.fillRect(rect, LIGHT_SQUARE if is_light else DARK_SQUARE)

            # Coordinates: ranks on the left column, files on the bottom row.
            painter.setFont(label_font)
            painter.setPen(DARK_SQUARE if is_light else LIGHT_SQUARE)
            if col == 0:
                painter.drawText(
                    rect.adjusted(3, 2, -3, -2),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                    str(chess.square_rank(square) + 1),
                )
            if row == 7:
                painter.drawText(
                    rect.adjusted(3, 2, -3, -2),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
                    chess.FILE_NAMES[chess.square_file(square)],
                )

        for square, piece in self._board.piece_map().items():
            col, row = board_cell(square, self._flipped)
            rect = QRectF(left + col * cell, top + row * cell, cell, cell)

            path = QPainterPath()
            path.addText(0, 0, piece_font, GLYPHS[piece.piece_type])
            bounds = path.boundingRect()
            path.translate(
                rect.center().x() - bounds.center().x(),
                rect.center().y() - bounds.center().y(),
            )
            painter.setPen(QPen(OUTLINE, max(1.0, cell * 0.025)))
            painter.setBrush(WHITE_PIECE if piece.color == chess.WHITE else BLACK_PIECE)
            painter.drawPath(path)

        painter.end()
