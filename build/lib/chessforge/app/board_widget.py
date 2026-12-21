"""Chessboard widget drawn with QPainter. It can also take moves from mouse clicks."""

import chess
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

LIGHT_SQUARE = QColor("#ebecd0")
DARK_SQUARE = QColor("#739552")
LAST_MOVE = QColor(255, 214, 64, 130)
SELECTED = QColor(64, 156, 255, 150)
TARGET_MARK = QColor(0, 0, 0, 90)
FRAME = QColor("#3b3b3b")
WHITE_PIECE = QColor("#ffffff")
BLACK_PIECE = QColor("#222222")
OUTLINE = QColor("#000000")
SHADOW = QColor(0, 0, 0, 70)
MARGIN = 8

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


def cell_to_square(col: int, row: int, flipped: bool) -> int:
    """Inverse of board_cell: which square sits at this screen column and row."""
    if flipped:
        return chess.square(7 - col, row)
    return chess.square(col, 7 - row)


class BoardWidget(QWidget):
    """Shows a position. When interactive, it emits move_made(chess.Move) on a legal move.

    The widget never changes the position by itself: whoever receives the signal
    decides whether the move is accepted and then calls set_fen().
    """

    move_made = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._board = chess.Board()
        self._flipped = False
        self._highlight: tuple[int, ...] = ()
        self._interactive = False
        self._selected: int | None = None
        self.setMinimumSize(400, 400)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    # ----- public API -----

    def set_fen(self, fen: str) -> None:
        """Show a position. Raises ValueError if the FEN is invalid."""
        self._board = chess.Board(fen)
        self._selected = None
        self.update()

    def set_flipped(self, flipped: bool) -> None:
        """Flipped = Black's point of view (Black at the bottom)."""
        self._flipped = flipped
        self.update()

    def set_highlight(self, *squares: int) -> None:
        """Highlight squares (used for the last move). Call with no arguments to clear."""
        self._highlight = squares
        self.update()

    def set_interactive(self, interactive: bool) -> None:
        """Allow or forbid moving pieces with the mouse."""
        self._interactive = interactive
        self._selected = None
        self.update()

    # ----- geometry and clicks -----

    def _geometry(self) -> tuple[float, float, float]:
        """Return (left, top, cell size) of the drawn board."""
        side = min(self.width(), self.height()) - 2 * MARGIN
        return (self.width() - side) / 2, (self.height() - side) / 2, side / 8

    def square_at(self, x: float, y: float) -> int | None:
        """Return the square under a pixel position, or None if it is outside the board."""
        left, top, cell = self._geometry()
        col = int((x - left) // cell)
        row = int((y - top) // cell)
        if not (0 <= col < 8 and 0 <= row < 8):
            return None
        return cell_to_square(col, row, self._flipped)

    def _find_move(self, from_square: int, to_square: int) -> chess.Move | None:
        for move in self._board.legal_moves:
            if (
                move.from_square == from_square
                and move.to_square == to_square
                and move.promotion in (None, chess.QUEEN)  # promotions: always a queen
            ):
                return move
        return None

    def _legal_targets(self) -> set[int]:
        if self._selected is None:
            return set()
        return {
            move.to_square
            for move in self._board.legal_moves
            if move.from_square == self._selected
        }

    def click_square(self, square: int) -> None:
        """Handle a click on a square (mouse clicks end up here)."""
        if not self._interactive:
            return

        if self._selected is not None:
            move = self._find_move(self._selected, square)
            if move is not None:
                self._selected = None
                self.update()
                self.move_made.emit(move)
                return

        piece = self._board.piece_at(square)
        if piece is not None and piece.color == self._board.turn and square != self._selected:
            self._selected = square
        else:
            self._selected = None
        self.update()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            position = event.position()
            square = self.square_at(position.x(), position.y())
            if square is not None:
                self.click_square(square)
        super().mousePressEvent(event)

    # ----- drawing -----

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        left, top, cell = self._geometry()
        side = cell * 8

        piece_font = QFont("DejaVu Sans")
        piece_font.setPixelSize(int(cell * 0.8))
        label_font = QFont()
        label_font.setPixelSize(max(9, int(cell * 0.17)))
        label_font.setBold(True)

        for square in chess.SQUARES:
            col, row = board_cell(square, self._flipped)
            rect = QRectF(left + col * cell, top + row * cell, cell, cell)
            is_light = (chess.square_file(square) + chess.square_rank(square)) % 2 == 1
            painter.fillRect(rect, LIGHT_SQUARE if is_light else DARK_SQUARE)

            if square in self._highlight:
                painter.fillRect(rect, LAST_MOVE)
            if square == self._selected:
                painter.fillRect(rect, SELECTED)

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

        # Frame around the whole board.
        painter.setPen(QPen(FRAME, 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(left - 1, top - 1, side + 2, side + 2))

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

            shadow = QPainterPath(path)
            shadow.translate(cell * 0.02, cell * 0.03)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(SHADOW)
            painter.drawPath(shadow)

            painter.setPen(QPen(OUTLINE, max(1.0, cell * 0.025)))
            painter.setBrush(WHITE_PIECE if piece.color == chess.WHITE else BLACK_PIECE)
            painter.drawPath(path)

        # Marks for the squares the selected piece can go to: a dot, or a ring on captures.
        for square in self._legal_targets():
            col, row = board_cell(square, self._flipped)
            center = QPointF(left + col * cell + cell / 2, top + row * cell + cell / 2)
            if self._board.piece_at(square) is not None:
                painter.setPen(QPen(TARGET_MARK, cell * 0.08))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(center, cell * 0.44, cell * 0.44)
            else:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(TARGET_MARK)
                painter.drawEllipse(center, cell * 0.16, cell * 0.16)

        painter.end()
