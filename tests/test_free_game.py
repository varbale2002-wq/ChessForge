import chess

from chessforge.domain.free_game import FreeGame


def test_play_and_undo():
    game = FreeGame()
    assert game.play(chess.Move.from_uci("e2e4")) == chess.STARTING_FEN
    assert game.san_moves == ["e4"]
    assert game.can_undo
    game.undo()
    assert game.fen == chess.STARTING_FEN
    assert not game.can_undo


def test_illegal_move_is_refused():
    game = FreeGame()
    assert game.play(chess.Move.from_uci("e2e5")) is None
    assert game.fen == chess.STARTING_FEN


def test_last_move_and_reset():
    game = FreeGame()
    game.play(chess.Move.from_uci("g1f3"))
    assert game.last_move == chess.Move.from_uci("g1f3")
    game.reset()
    assert game.last_move is None
    assert game.san_moves == []


def test_status_mate():
    game = FreeGame()
    for uci in ("f2f3", "e7e5", "g2g4", "d8h4"):
        game.play(chess.Move.from_uci(uci))
    assert game.is_over
    assert game.status_text() == "Mat! Qara qalib gəldi."


def test_status_turn_and_custom_start():
    game = FreeGame()
    assert game.status_text() == "Ağ gedişi"
    game.reset("4k3/8/8/8/8/8/8/4K2R w - - 0 1")
    game.play(chess.Move.from_uci("h1h8"))
    assert game.status_text() == "Qara gedişi (şah!)"
    assert game.san_moves == ["Rh8+"]
