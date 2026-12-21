"""Training page: pick an opening and a line, play the moves on the board, get feedback."""

import random
from html import escape

import chess
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QSplitter,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.board_widget import BoardWidget
from chessforge.app.sound_service import get_sound_service, play_move_sound
from chessforge.domain.models import Color, Opening, Variation
from chessforge.domain.training import TrainingResult, TrainingSession
from chessforge.services.openings import OpeningService

ALL_LINES = "Hamısı (təsadüfi variant)"


def pick_variation(opening: Opening, row: int, rng=random) -> Variation:
    """Row 0 of the line list means 'any line'; the next rows are the lines in order."""
    if row <= 0:
        return rng.choice(opening.variations)
    return opening.variations[row - 1]


def feedback_html(result: TrainingResult, variation: Variation) -> str:
    """Message shown after a move. Uses the move's note, or the line's idea if there is none."""
    if result.explanation:
        detail_label, detail = "Düzgün gedişin ideyası", result.explanation
    else:
        detail_label, detail = "Xəttin ideyası", variation.idea
    detail_html = f"<p><b>{detail_label}:</b> {escape(detail)}</p>" if detail else ""
    mistake_html = (
        f"<p><b>Niyə səhvdir:</b> {escape(result.mistake_note)}</p>"
        if result.mistake_note
        else ""
    )

    if result.outcome == "correct":
        return (
            f'<h3 style="color:#2e7d32">Düzgün: {escape(result.correct_san)}</h3>' + detail_html
        )
    return (
        f'<h3 style="color:#c62828">Səhv: {escape(result.played_san)}</h3>'
        f"{mistake_html}"
        f"<p>Bu xəttdə düzgün gediş: <b>{escape(result.correct_san)}</b> "
        "(taxtada sarı ilə göstərilib).</p>"
        + detail_html
        + "<p><i>Düzgün gedişi taxtada et və davam et.</i></p>"
    )


def summary_html(session: TrainingSession) -> str:
    attempts = session.correct_moves + session.mistakes
    accuracy = round(100 * session.correct_moves / attempts) if attempts else 100
    return (
        "<hr><h3>Xətt bitdi</h3>"
        f"<p>Düzgün gedişlər: <b>{session.correct_moves}</b> / {session.user_move_total}<br>"
        f"Səhv cəhdlər: <b>{session.mistakes}</b><br>"
        f"Dəqiqlik: {accuracy}%</p>"
    )


class TrainingPage(QWidget):
    def __init__(
        self, service: OpeningService, opponent_delay_ms: int = 450, rng=random
    ) -> None:
        super().__init__()
        self._service = service
        self._delay = opponent_delay_ms
        self._rng = rng
        self._opening: Opening | None = None  # chosen in the list
        self._variation: Variation | None = None  # the line being trained
        self._color: Color = "white"
        self._session: TrainingSession | None = None

        self._openings_list = QListWidget()
        self._lines_list = QListWidget()
        self._start_button = QPushButton("Başla")
        self._start_button.setEnabled(False)

        self._title = QLabel("Təlim")
        self._title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self._status = QLabel("Soldan açılış seç, sonra «Başla» düyməsini bas.")
        self._status.setWordWrap(True)
        self._board = BoardWidget()
        self._feedback = QTextBrowser()
        self._feedback.setMaximumHeight(220)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(QLabel("1. Açılışı seç"))
        left_layout.addWidget(self._openings_list, stretch=3)
        left_layout.addWidget(QLabel("2. Variantı seç"))
        left_layout.addWidget(self._lines_list, stretch=2)
        left_layout.addWidget(self._start_button)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(self._title)
        right_layout.addWidget(self._status)
        right_layout.addWidget(self._board, stretch=1)
        right_layout.addWidget(self._feedback)

        splitter = QSplitter()
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setSizes([260, 900])

        layout = QHBoxLayout(self)
        layout.addWidget(splitter)

        self._openings_list.addItems(service.list_names())  # nothing is selected
        self._openings_list.currentTextChanged.connect(self._opening_chosen)
        self._start_button.clicked.connect(self.start_training)
        self._board.move_made.connect(self._on_user_move)

    # ----- small public API (also used by tests) -----

    @property
    def session(self) -> TrainingSession | None:
        return self._session

    @property
    def board(self) -> BoardWidget:
        return self._board

    @property
    def can_start(self) -> bool:
        return self._start_button.isEnabled()

    def feedback_text(self) -> str:
        return self._feedback.toPlainText()

    def select_opening(self, name: str) -> None:
        items = self._openings_list.findItems(name, Qt.MatchFlag.MatchExactly)
        if items:
            self._openings_list.setCurrentItem(items[0])

    def select_line(self, row: int) -> None:
        self._lines_list.setCurrentRow(row)

    def reload(self) -> None:
        """Re-read the openings after an edit. A running training is not touched."""
        name = self._opening.name if self._opening else None
        row = self._lines_list.currentRow()
        self._openings_list.blockSignals(True)
        self._openings_list.clear()
        self._openings_list.addItems(self._service.list_names())
        self._openings_list.blockSignals(False)

        names = [self._openings_list.item(i).text() for i in range(self._openings_list.count())]
        if name in names:
            self._openings_list.setCurrentRow(names.index(name))  # rebuilds the lines list
            if 0 <= row < self._lines_list.count():
                self._lines_list.setCurrentRow(row)
        else:
            self._opening_chosen("")

    # ----- choosing -----

    def _opening_chosen(self, name: str) -> None:
        self._opening = self._service.get_opening(name) if name else None
        self._lines_list.clear()
        if self._opening is None or not self._opening.variations:
            self._start_button.setEnabled(False)
            return
        self._lines_list.addItem(ALL_LINES)
        self._lines_list.addItems([variation.name for variation in self._opening.variations])
        self._lines_list.setCurrentRow(0)
        self._start_button.setEnabled(True)

    # ----- training flow -----

    def start_training(self) -> None:
        if self._opening is None or not self._opening.variations:
            return
        self._variation = pick_variation(self._opening, self._lines_list.currentRow(), self._rng)
        self._color = self._opening.color
        self._session = TrainingSession(self._variation, self._color)

        self._title.setText(f"{self._opening.name}: {self._variation.name}")
        self._feedback.clear()
        self._board.set_flipped(self._color == "black")
        self._refresh_board()
        self._opponent_turn()

    def _refresh_board(self) -> None:
        session = self._session
        self._board.set_fen(session.fen)
        if session.last_move is not None:
            self._board.set_highlight(session.last_move.from_square, session.last_move.to_square)
        else:
            self._board.set_highlight()

    def _opponent_turn(self) -> None:
        session = self._session
        if session.finished:
            self._finish()
        elif session.user_to_move:
            self._ask_user()
        else:
            self._board.set_interactive(False)
            self._status.setText("Rəqib gediş edir...")
            QTimer.singleShot(self._delay, self._play_opponent)

    def _play_opponent(self) -> None:
        session = self._session
        if session is None:
            return
        fen_before = session.fen
        session.play_opponent_moves()
        if session.last_move is not None:
            play_move_sound(fen_before, session.last_move)
        self._refresh_board()
        if session.finished:
            self._finish()
        else:
            self._ask_user()

    def _ask_user(self) -> None:
        session = self._session
        side = "Ağ" if self._color == "white" else "Qara"
        self._board.set_interactive(True)
        self._status.setText(
            f"{side} gedişi sənindir. "
            f"Düzgün: {session.correct_moves} / {session.user_move_total}. "
            f"Səhv: {session.mistakes}."
        )

    def _on_user_move(self, move: chess.Move) -> None:
        session = self._session
        if session is None or not session.user_to_move:
            return
        fen_before = session.fen
        result = session.submit(move)
        if result.outcome == "wrong":
            get_sound_service().play("wrong")
        else:
            play_move_sound(fen_before, move)
        self._feedback.setHtml(feedback_html(result, self._variation))

        if result.outcome == "wrong":
            expected = session.expected_move
            self._board.set_highlight(expected.from_square, expected.to_square)
            self._ask_user()
            return

        self._refresh_board()
        self._opponent_turn()

    def _finish(self) -> None:
        session = self._session
        self._board.set_interactive(False)
        self._status.setText("Xətt bitdi. Yenidən məşq üçün «Başla» düyməsini bas.")
        self._feedback.append(summary_html(session))
