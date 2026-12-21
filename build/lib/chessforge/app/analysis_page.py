"""Analysis page: a free board with Stockfish evaluation next to it."""

import chess
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.analysis_worker import AnalysisWorker
from chessforge.app.board_widget import BoardWidget
from chessforge.app.eval_bar import EvalBar
from chessforge.app.line_player import moves_to_html
from chessforge.app.sound_service import play_move_sound
from chessforge.domain.analysis import Analysis, bar_fraction, describe_score, format_score
from chessforge.domain.free_game import FreeGame

THINK_SECONDS = 0.6


class AnalysisPage(QWidget):
    def __init__(self, worker_factory=AnalysisWorker, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._game = FreeGame()
        self._flipped = False
        self._worker_factory = worker_factory
        self._worker = None
        self._best: chess.Move | None = None

        self._board = BoardWidget()
        self._bar = EvalBar()
        self._status = QLabel()
        self._status.setStyleSheet("font-size: 16px; font-weight: bold;")
        self._engine_box = QCheckBox("Stockfish işləsin")
        self._score = QLabel("")
        self._score.setStyleSheet("font-size: 22px; font-weight: bold;")
        self._meaning = QLabel("")
        self._best_label = QLabel("")
        self._line_label = QLabel("")
        self._line_label.setWordWrap(True)
        self._moves_view = QTextBrowser()
        self._undo_button = QPushButton("Geri al")
        self._reset_button = QPushButton("Sıfırla")
        self._flip_button = QPushButton("Çevir")
        self._best_button = QPushButton("Ən yaxşını oyna")
        self._best_button.setEnabled(False)

        buttons = QHBoxLayout()
        for button in (self._undo_button, self._reset_button, self._flip_button):
            buttons.addWidget(button)

        side = QVBoxLayout()
        side.addWidget(self._status)
        side.addWidget(self._engine_box)
        side.addWidget(self._score)
        side.addWidget(self._meaning)
        side.addWidget(self._best_label)
        side.addWidget(self._line_label)
        side.addWidget(self._best_button)
        side.addLayout(buttons)
        side.addWidget(QLabel("Gedişlər"))
        side.addWidget(self._moves_view, stretch=1)

        layout = QHBoxLayout(self)
        layout.addWidget(self._bar)
        layout.addWidget(self._board, stretch=4)
        layout.addLayout(side, stretch=1)

        self._board.move_made.connect(self._on_move)
        self._undo_button.clicked.connect(self.undo)
        self._reset_button.clicked.connect(self.reset)
        self._flip_button.clicked.connect(self.flip)
        self._best_button.clicked.connect(self.play_best)
        self._engine_box.toggled.connect(self._engine_toggled)
        self._refresh()

    # ----- small public API (also used by tests) -----

    @property
    def game(self) -> FreeGame:
        return self._game

    @property
    def board(self) -> BoardWidget:
        return self._board

    @property
    def bar(self) -> EvalBar:
        return self._bar

    @property
    def score_text(self) -> str:
        return self._score.text()

    @property
    def engine_on(self) -> bool:
        return self._engine_box.isChecked()

    def set_engine(self, on: bool) -> None:
        self._engine_box.setChecked(on)

    def undo(self) -> None:
        self._game.undo()
        self._refresh()

    def reset(self) -> None:
        self._game.reset()
        self._refresh()

    def flip(self) -> None:
        self._flipped = not self._flipped
        self._board.set_flipped(self._flipped)
        self._bar.set_flipped(self._flipped)

    def play_best(self) -> None:
        if self._best is not None:
            self._on_move(self._best)

    def close_engine(self) -> None:
        """Stop Stockfish. Call it when the main window closes."""
        if self._worker is not None:
            self._worker.close()
            self._worker = None

    # ----- internals -----

    def _engine_toggled(self, on: bool) -> None:
        if on and self._worker is None:
            self._worker = self._worker_factory()
            self._worker.finished.connect(self._on_result)
            self._worker.failed.connect(self._on_failed)
        if not on:
            self._bar.reset()
        self._clear_result()
        self._request()

    def _request(self) -> None:
        if self._game.is_over:
            self._bar.reset()
        if self.engine_on and self._worker is not None and not self._game.is_over:
            self._score.setText("...")
            self._worker.analyse(self._game.fen, THINK_SECONDS)

    def _clear_result(self) -> None:
        self._best = None
        self._best_button.setEnabled(False)
        self._score.setText("")
        self._meaning.setText("")
        self._best_label.setText("")
        self._line_label.setText("")

    def _on_move(self, move: chess.Move) -> None:
        fen_before = self._game.play(move)
        if fen_before is None:
            return
        play_move_sound(fen_before, move)
        self._refresh()

    def _on_result(self, result: Analysis) -> None:
        if not self.engine_on or result.fen != self._game.fen:
            return  # old answer for a position that is no longer on the board
        self._score.setText(format_score(result.cp, result.mate))
        self._bar.set_value(
            bar_fraction(result.cp, result.mate), format_score(result.cp, result.mate)
        )
        self._meaning.setText(describe_score(result.cp, result.mate))
        self._best = result.best_move
        self._best_button.setEnabled(result.best_move is not None)
        if result.best_move is not None:
            san = chess.Board(result.fen).san(result.best_move)
            self._best_label.setText(f"Ən yaxşı gediş: {san}  (dərinlik {result.depth})")
            self._line_label.setText(" ".join(result.pv_san))

    def _on_failed(self, message: str) -> None:
        self._engine_box.blockSignals(True)
        self._engine_box.setChecked(False)
        self._engine_box.blockSignals(False)
        self._bar.reset()
        self._clear_result()
        self._meaning.setText(message)

    def _refresh(self) -> None:
        game = self._game
        self._board.set_fen(game.fen)
        last = game.last_move
        if last is not None:
            self._board.set_highlight(last.from_square, last.to_square)
        else:
            self._board.set_highlight()
        self._board.set_interactive(not game.is_over)
        self._status.setText(game.status_text())
        moves = game.san_moves
        self._moves_view.setHtml(moves_to_html(moves, len(moves)))
        self._undo_button.setEnabled(game.can_undo)
        self._clear_result()
        self._request()
