"""Try the interactive board: play moves for both sides. Close the window to quit."""

import sys

import chess
from PySide6.QtWidgets import QApplication

from chessforge.app.board_widget import BoardWidget

app = QApplication(sys.argv)
game = chess.Board()

widget = BoardWidget()
widget.resize(720, 720)
widget.setWindowTitle("ChessForge: taxta sınağı")
widget.set_interactive(True)


def on_move(move: chess.Move) -> None:
    san = game.san(move)
    game.push(move)
    widget.set_fen(game.fen())
    widget.set_highlight(move.from_square, move.to_square)
    print(san)
    if game.is_game_over():
        widget.set_interactive(False)
        print("Oyun bitdi:", game.result())


widget.move_made.connect(on_move)
widget.show()
sys.exit(app.exec())
