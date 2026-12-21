"""Vertical evaluation bar: White's share is light, Black's share is dark."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget

WHITE_PART = QColor("#f2f2f2")
BLACK_PART = QColor("#2b2b2b")
MARGIN = 8


class EvalBar(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._fraction = 0.5
        self._text = ""
        self._flipped = False
        self.setFixedWidth(34)
        self.setMinimumHeight(200)

    @property
    def fraction(self) -> float:
        return self._fraction

    @property
    def text(self) -> str:
        return self._text

    def set_value(self, fraction: float, text: str) -> None:
        self._fraction = max(0.0, min(1.0, fraction))
        self._text = text
        self.update()

    def reset(self) -> None:
        self.set_value(0.5, "")

    def set_flipped(self, flipped: bool) -> None:
        """Flipped = Black at the bottom, like the board."""
        self._flipped = flipped
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        area = QRectF(self.rect()).adjusted(3, MARGIN, -3, -MARGIN)
        white_height = area.height() * self._fraction
        black_height = area.height() - white_height

        if self._flipped:  # White on top
            white = QRectF(area.left(), area.top(), area.width(), white_height)
            black = QRectF(area.left(), area.top() + white_height, area.width(), black_height)
        else:  # White at the bottom
            black = QRectF(area.left(), area.top(), area.width(), black_height)
            white = QRectF(area.left(), area.top() + black_height, area.width(), white_height)
        painter.fillRect(white, WHITE_PART)
        painter.fillRect(black, BLACK_PART)

        if self._text:
            font = QFont()
            font.setPixelSize(11)
            font.setBold(True)
            painter.setFont(font)
            white_side_bottom = not self._flipped
            white_leads = self._fraction >= 0.5
            at_bottom = white_side_bottom == white_leads  # text sits on the leader's side
            align = Qt.AlignmentFlag.AlignHCenter | (
                Qt.AlignmentFlag.AlignBottom if at_bottom else Qt.AlignmentFlag.AlignTop
            )
            painter.setPen(BLACK_PART if white_leads else WHITE_PART)
            painter.drawText(area.adjusted(0, 3, 0, -3), align, self._text)
        painter.end()
