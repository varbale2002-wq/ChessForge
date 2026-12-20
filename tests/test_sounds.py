import chess

from chessforge.domain.sounds import sound_for_move


def test_quiet_move():
    assert sound_for_move(chess.Board(), chess.Move.from_uci("e2e4")) == "move"


def test_capture():
    board = chess.Board()
    for uci in ("e2e4", "d7d5"):
        board.push_uci(uci)
    assert sound_for_move(board, chess.Move.from_uci("e4d5")) == "capture"


def test_en_passant_is_capture():
    board = chess.Board()
    for uci in ("e2e4", "a7a6", "e4e5", "d7d5"):
        board.push_uci(uci)
    assert sound_for_move(board, chess.Move.from_uci("e5d6")) == "capture"


def test_castle():
    board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    assert sound_for_move(board, chess.Move.from_uci("e1g1")) == "castle"


def test_check_beats_capture():
    board = chess.Board("4k3/8/8/8/8/8/4r3/4RK2 w - - 0 1")
    assert sound_for_move(board, chess.Move.from_uci("e1e2")) == "check"
