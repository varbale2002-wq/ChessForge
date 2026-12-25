"""Board with step-by-step navigation through one variation, with explanations."""

from html import escape

import chess
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.board_widget import BoardWidget
from chessforge.app.sound_service import get_sound_service
from chessforge.domain.models import Variation
from chessforge.domain.rules import line_moves, move_label, positions_along_line
from chessforge.domain.sounds import sound_for_move

HIGHLIGHT = "background-color:#ffd54f; color:#000000;"


def moves_to_html(moves: list[str], current: int) -> str:
    """Move list with move numbers; the last played move (moves[current - 1]) is highlighted."""
    parts = []
    for index, san in enumerate(moves):
        text = escape(san)
        if index % 2 == 0:
            parts.append(f"{index // 2 + 1}.")
        if index == current - 1:
            text = f'<span style="{HIGHLIGHT}">&nbsp;{text}&nbsp;</span>'
        parts.append(text)
    return " ".join(parts)


def explanation_html(variation: Variation | None, current: int) -> str:
    """Explanation for the position after `current` moves (0 = before the first move)."""
    if variation is None:
        return "<p>Soldan variant seçin.</p>"
    if current == 0:
        return (
            f"<h3>{escape(variation.name)}</h3>"
            f"<p><b>Plan:</b> {escape(variation.idea)}</p>"
            "<p>Başlamaq üçün ▶ düyməsini və ya → oxunu bas.</p>"
        )
    index = current - 1
    label = escape(move_label(index, variation.moves[index]))
    note = variation.notes[index]
    extra = ""
    if note:
        body = escape(note)
    else:
        if any(variation.notes):
            body = "<i>Bu gedişə ayrıca şərh yoxdur.</i>"
        else:
            body = "<i>Bu gediş üçün izah hələ yazılmayıb.</i>"
            if variation.idea:
                extra = f"<p><b>Xəttin ideyası:</b> {escape(variation.idea)}</p>"
    return f"<h3>{label}</h3><p>{body}</p>{extra}"


class LinePlayer(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._variation: Variation | None = None
        self._fens: list[str] = [chess.STARTING_FEN]
        self._line_moves: list[chess.Move] = []
        self._index = 0  # how many moves of the line are on the board

        self._board = BoardWidget()
        self._first = QPushButton("|◀")
        self._prev = QPushButton("◀")
        self._next = QPushButton("▶")
        self._last = QPushButton("▶|")
        self._moves_view = QTextBrowser()
        self._moves_view.setMaximumHeight(90)
        self._note_view = QTextBrowser()

        for button, tip in (
            (self._first, "Başlanğıc (Home)"),
            (self._prev, "Əvvəlki gediş (←)"),
            (self._next, "Növbəti gediş (→)"),
            (self._last, "Sonuncu gediş (End)"),
        ):
            button.setToolTip(tip)

        buttons = QHBoxLayout()
        for button in (self._first, self._prev, self._next, self._last):
            buttons.addWidget(button)

        layout = QVBoxLayout(self)
        layout.addWidget(self._board, stretch=4)
        layout.addLayout(buttons)
        layout.addWidget(self._moves_view)
        layout.addWidget(self._note_view, stretch=1)

        self._first.clicked.connect(lambda: self.go_to(0))
        self._prev.clicked.connect(lambda: self.step(-1))
        self._next.clicked.connect(lambda: self.step(1))
        self._last.clicked.connect(lambda: self.go_to(self.move_count))

        for key, action in (
            ("Left", lambda: self.step(-1)),
            ("Right", lambda: self.step(1)),
            ("Home", lambda: self.go_to(0)),
            ("End", lambda: self.go_to(self.move_count)),
        ):
            QShortcut(QKeySequence(key), self).activated.connect(action)

        self.go_to(0)

    @property
    def move_count(self) -> int:
        return len(self._variation.moves) if self._variation else 0

    @property
    def current_index(self) -> int:
        return self._index

    @property
    def shown_fen(self) -> str:
        return self._fens[self._index]

    def set_variation(self, variation: Variation, flipped: bool) -> None:
        self._variation = variation
        self._fens = positions_along_line(variation.moves)
        self._line_moves = line_moves(variation.moves)
        self._board.set_flipped(flipped)
        self.go_to(0)

    def clear(self) -> None:
        self._variation = None
        self._fens = [chess.STARTING_FEN]
        self._line_moves = []
        self._board.set_flipped(False)
        self.go_to(0)

    def step(self, delta: int) -> None:
        before = self._index
        self.go_to(self._index + delta)
        if delta == 1 and self._index == before + 1:
            self._play_move_sound()

    def _play_move_sound(self) -> None:
        board = chess.Board(self._fens[self._index - 1])
        move = self._line_moves[self._index - 1]
        get_sound_service().play(sound_for_move(board, move))

    def go_to(self, index: int) -> None:
        self._index = max(0, min(index, self.move_count))
        self._board.set_fen(self._fens[self._index])
        if self._index > 0:
            last = self._line_moves[self._index - 1]
            self._board.set_highlight(last.from_square, last.to_square)
        else:
            self._board.set_highlight()
        moves = self._variation.moves if self._variation else []
        self._moves_view.setHtml(moves_to_html(moves, self._index))
        self._note_view.setHtml(explanation_html(self._variation, self._index))

        at_start = self._index == 0
        at_end = self._index >= self.move_count
        self._first.setDisabled(at_start)
        self._prev.setDisabled(at_start)
        self._next.setDisabled(at_end)
        self._last.setDisabled(at_end)
