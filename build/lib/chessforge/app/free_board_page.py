"""Free-play board: the user moves both sides. Used on the Dashboard."""

import chess
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.board_widget import BoardWidget
from chessforge.app.line_player import moves_to_html
from chessforge.app.sound_service import play_move_sound
from chessforge.domain.free_game import FreeGame


class FreeBoardPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._game = FreeGame()
        self._flipped = False

        self._board = BoardWidget()
        self._status = QLabel()
        self._status.setStyleSheet("font-size: 16px; font-weight: bold;")
        self._moves_view = QTextBrowser()
        self._undo_button = QPushButton("Geri al")
        self._reset_button = QPushButton("Sıfırla")
        self._flip_button = QPushButton("Çevir")

        buttons = QHBoxLayout()
        for button in (self._undo_button, self._reset_button, self._flip_button):
            buttons.addWidget(button)

        side = QVBoxLayout()
        side.addWidget(self._status)
        side.addLayout(buttons)
        side.addWidget(QLabel("Gedişlər"))
        side.addWidget(self._moves_view, stretch=1)

        layout = QHBoxLayout(self)
        layout.addWidget(self._board, stretch=4)
        layout.addLayout(side, stretch=1)

        self._board.move_made.connect(self._on_move)
        self._undo_button.clicked.connect(self.undo)
        self._reset_button.clicked.connect(self.reset)
        self._flip_button.clicked.connect(self.flip)
        self._refresh()

    # ----- small public API (also used by tests) -----

    @property
    def game(self) -> FreeGame:
        return self._game

    @property
    def board(self) -> BoardWidget:
        return self._board

    def undo(self) -> None:
        self._game.undo()
        self._refresh()

    def reset(self) -> None:
        self._game.reset()
        self._refresh()

    def flip(self) -> None:
        self._flipped = not self._flipped
        self._board.set_flipped(self._flipped)

    # ----- internals -----

    def _on_move(self, move: chess.Move) -> None:
        fen_before = self._game.play(move)
        if fen_before is None:
            return
        play_move_sound(fen_before, move)
        self._refresh()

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
