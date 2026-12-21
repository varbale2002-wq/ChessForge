"""Solving view: play the moves of tactic positions on the board, one after another."""

import time
from html import escape

import chess
from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.board_widget import BoardWidget
from chessforge.app.sound_service import get_sound_service, play_move_sound
from chessforge.domain.tactic_solving import SolveRun
from chessforge.domain.tactics import LEVELS, THEME_BY_KEY, TacticPosition


def format_seconds(seconds: float) -> str:
    total = round(seconds)
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def summary_html(run: SolveRun) -> str:
    done = len(run.outcomes)
    average = run.seconds / done if done else 0
    return (
        "<h3>Nəticə</h3>"
        f"<p>Həll edilən mövqe: <b>{done}</b> / {run.total}<br>"
        f"Xal: <b>{run.points}</b> / {run.max_points} ({run.accuracy}%)<br>"
        f"Heç səhvsiz həll: <b>{run.clean_count}</b><br>"
        f"Səhv cəhdlər: <b>{run.mistakes}</b><br>"
        f"Ümumi vaxt: <b>{format_seconds(run.seconds)}</b> "
        f"(orta: {format_seconds(average)})</p>"
    )


class TacticSolveView(QWidget):
    closed = Signal()  # the user left the view after the summary

    def __init__(self, opponent_delay_ms: int = 450, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._delay = opponent_delay_ms
        self._run: SolveRun | None = None
        self._started_at = 0.0
        self._stopped_at: float | None = None
        self._token = 0  # changes with every position, so late timers do nothing
        self._summary_shown = False

        self._title = QLabel("")
        self._title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self._clock = QLabel("0:00")
        self._clock.setStyleSheet("font-size: 16px;")
        self._status = QLabel("")
        self._status.setWordWrap(True)
        self._board = BoardWidget()
        self._feedback = QTextBrowser()
        self._feedback.setMaximumHeight(200)
        self._reveal_button = QPushButton("Həllə bax")
        self._next_button = QPushButton("Növbəti ▶")
        self._end_button = QPushButton("Bitir")

        top = QHBoxLayout()
        top.addWidget(self._title, stretch=1)
        top.addWidget(self._clock)
        buttons = QHBoxLayout()
        buttons.addWidget(self._reveal_button)
        buttons.addStretch(1)
        buttons.addWidget(self._next_button)
        buttons.addWidget(self._end_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self._status)
        layout.addWidget(self._board, stretch=1)
        layout.addLayout(buttons)
        layout.addWidget(self._feedback)

        self._ticker = QTimer(self)
        self._ticker.setInterval(500)
        self._ticker.timeout.connect(self._tick)
        self._board.move_made.connect(self._on_move)
        self._reveal_button.clicked.connect(self._reveal)
        self._next_button.clicked.connect(self._load_next)
        self._end_button.clicked.connect(self._end_clicked)

    # ----- small public API (also used by tests) -----

    @property
    def run(self) -> SolveRun | None:
        return self._run

    @property
    def board(self) -> BoardWidget:
        return self._board

    @property
    def summary_shown(self) -> bool:
        return self._summary_shown

    def feedback_text(self) -> str:
        return self._feedback.toPlainText()

    def start(self, positions: list[TacticPosition]) -> None:
        self._run = SolveRun(positions)
        self._summary_shown = False
        self._end_button.setText("Bitir")
        self._ticker.start()
        self._load_next()

    # ----- clock -----

    def _elapsed(self) -> float:
        end = self._stopped_at if self._stopped_at is not None else time.monotonic()
        return end - self._started_at

    def _tick(self) -> None:
        if self._stopped_at is None and not self._summary_shown:
            self._clock.setText(format_seconds(self._elapsed()))

    # ----- flow -----

    def _load_next(self) -> None:
        run = self._run
        if run is None:
            return
        solver = run.start_next()
        if solver is None:
            self._show_summary()
            return
        self._token += 1
        position = solver.position
        parts = [f"{run.number} / {run.total}"]
        names = ", ".join(THEME_BY_KEY[key].name for key in position.themes)
        if names:
            parts.append(names)
        parts.append(LEVELS[position.level])
        self._title.setText(" · ".join(parts))
        self._feedback.clear()
        self._board.set_flipped(position.solver_color == "black")
        self._refresh_board()
        self._started_at = time.monotonic()
        self._stopped_at = None
        self._clock.setText("0:00")
        self._reveal_button.setEnabled(True)
        self._next_button.setEnabled(False)
        self._ask()

    def _refresh_board(self) -> None:
        solver = self._run.solver
        self._board.set_fen(solver.fen)
        last = solver.last_move
        if last is not None:
            self._board.set_highlight(last.from_square, last.to_square)
        else:
            self._board.set_highlight()

    def _ask(self) -> None:
        solver = self._run.solver
        side = "Ağ" if solver.position.solver_color == "white" else "Qara"
        self._board.set_interactive(True)
        self._status.setText(
            f"{side} gedişi sənindir. Ən yaxşı gedişi tap. "
            f"Xal: {solver.points} / {solver.max_points}."
        )

    def _on_move(self, move: chess.Move) -> None:
        solver = self._run.solver if self._run else None
        if solver is None or not solver.user_to_move:
            return
        fen_before = solver.fen
        result = solver.submit(move)
        if result.outcome == "wrong":
            get_sound_service().play("wrong")
        elif solver.finished:
            get_sound_service().play("correct")
        else:
            play_move_sound(fen_before, move)
        self._refresh_board()

        if result.outcome == "wrong":
            self._feedback.setHtml(
                f'<h3 style="color:#c62828">Səhv: {escape(result.played_san)}</h3>'
                "<p>Mövqe dəyişmədi, yenə cəhd et.</p>"
            )
            self._ask()
            return

        if solver.finished:
            self._position_done()
            return
        self._board.set_interactive(False)
        self._status.setText("Rəqib gediş edir...")
        token = self._token
        QTimer.singleShot(self._delay, lambda: self._opponent_reply(token))

    def _opponent_reply(self, token: int) -> None:
        solver = self._run.solver if self._run else None
        if token != self._token or solver is None or solver.finished:
            return
        fen_before = solver.fen
        fen_before = solver.fen
        solver.play_opponent_move()
        if solver.last_move is not None:
            play_move_sound(fen_before, solver.last_move)
        if solver.last_move is not None:
            play_move_sound(fen_before, solver.last_move)
        self._refresh_board()
        if solver.finished:
            self._position_done()
        else:
            self._ask()

    def _reveal(self) -> None:
        solver = self._run.solver if self._run else None
        if solver is None or solver.finished:
            return
        shown = solver.reveal()
        self._refresh_board()
        self._feedback.setHtml(
            '<h3 style="color:#c62828">Həll</h3>'
            f"<p><code>{escape(' '.join(shown))}</code></p>"
        )
        self._position_done()

    def _position_done(self) -> None:
        run = self._run
        solver = run.solver
        self._stopped_at = time.monotonic()
        seconds = self._elapsed()
        run.finish_current(seconds)

        self._board.set_interactive(False)
        self._reveal_button.setEnabled(False)
        self._clock.setText(format_seconds(seconds))
        self._next_button.setText("Növbəti ▶" if run.has_next else "Nəticə ▶")
        self._next_button.setEnabled(True)
        if solver.revealed:
            self._status.setText("Həll göstərildi. Bu mövqe üçün xal yoxdur.")
        else:
            self._status.setText(
                f"Həll olundu! Xal: {solver.points} / {solver.max_points}. "
                f"Səhv cəhd: {solver.mistakes}. Vaxt: {format_seconds(seconds)}."
            )
            self._feedback.setHtml('<h3 style="color:#2e7d32">Həll olundu</h3>')

    def _show_summary(self) -> None:
        self._summary_shown = True
        self._token += 1
        self._ticker.stop()
        self._board.set_interactive(False)
        self._reveal_button.setEnabled(False)
        self._next_button.setEnabled(False)
        self._end_button.setText("Bağla")
        self._title.setText("Nəticə")
        self._status.setText("Seans bitdi.")
        self._feedback.setHtml(summary_html(self._run))

    def _end_clicked(self) -> None:
        if self._summary_shown:
            self.closed.emit()
        else:
            self._show_summary()
