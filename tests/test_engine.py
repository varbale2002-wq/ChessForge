import chess
import pytest

from chessforge.domain.analysis import format_score
from chessforge.infrastructure.engine import StockfishEngine, find_stockfish


def test_format_score():
    assert format_score(35, None) == "+0.35"
    assert format_score(-120, None) == "-1.20"
    assert format_score(None, 3) == "#3"
    assert format_score(None, -2) == "-#2"
    assert format_score(None, None) == "?"


needs_engine = pytest.mark.skipif(find_stockfish() is None, reason="Stockfish yoxdur")


@needs_engine
def test_start_position_is_roughly_equal():
    with StockfishEngine() as engine:
        result = engine.analyse(chess.STARTING_FEN, seconds=0.3)
    assert result.best_move is not None
    assert result.cp is not None and abs(result.cp) < 100


@needs_engine
def test_finds_mate_in_one():
    fen = "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1"  # Ra8#
    with StockfishEngine() as engine:
        result = engine.analyse(fen, seconds=0.3)
    assert result.mate == 1
    assert result.best_move == chess.Move.from_uci("a1a8")


@needs_engine
def test_finished_game_has_no_best_move():
    fen = "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1"  # stalemate
    with StockfishEngine() as engine:
        result = engine.analyse(fen)
    assert result.best_move is None


def test_describe_score():
    from chessforge.domain.analysis import describe_score

    assert describe_score(10, None) == "Mövqe bərabərdir"
    assert describe_score(60, None) == "Ağ bir az üstündür"
    assert describe_score(-150, None) == "Qara üstündür"
    assert describe_score(500, None) == "Ağ qələbəyə yaxındır"
    assert describe_score(None, -2) == "Qara mat edir"


def test_bar_fraction():
    from chessforge.domain.analysis import bar_fraction

    assert bar_fraction(0, None) == 0.5
    assert bar_fraction(None, None) == 0.5
    assert bar_fraction(300, None) > 0.7
    assert bar_fraction(-300, None) < 0.3
    assert abs(bar_fraction(100, None) + bar_fraction(-100, None) - 1) < 1e-9
    assert bar_fraction(None, 3) == 1.0
    assert bar_fraction(None, -1) == 0.0
