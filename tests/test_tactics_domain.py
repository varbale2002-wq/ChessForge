import chess
import pytest

from chessforge.domain.tactics import THEMES, TacticPosition

SCHOLAR = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"
AFTER_E4 = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"


def make(**changes):
    data = {"fen": SCHOLAR, "solution": ["h5f7"], "themes": ["fork"], "level": 1}
    data.update(changes)
    return TacticPosition(**data)


def test_thirteen_unique_themes():
    keys = [theme.key for theme in THEMES]
    assert len(keys) == 13
    assert len(set(keys)) == 13
    assert all(theme.name and theme.english and theme.description for theme in THEMES)


def test_valid_position_is_accepted():
    position = make(title="Skolyar mat")
    assert position.themes == ["fork"]
    assert position.id is None


def test_solver_moves_and_count():
    position = make(fen=chess.STARTING_FEN, solution=["e2e4", "e7e5", "g1f3"])
    assert position.solver_move_indexes == [0, 2]
    assert position.solver_move_count == 2


def test_solver_color_follows_the_fen():
    assert make().solver_color == "white"
    assert make(fen=AFTER_E4, solution=["e7e5"]).solver_color == "black"


def test_solution_san():
    line = make(fen=chess.STARTING_FEN, solution=["e2e4", "e7e5", "g1f3"])
    assert line.solution_san() == ["e4", "e5", "Nf3"]
    assert make().solution_san() == ["Qxf7#"]


def test_invalid_fen_rejected():
    with pytest.raises(ValueError):
        make(fen="bu fen deyil")


def test_illegal_solution_move_rejected():
    with pytest.raises(ValueError):
        make(solution=["h5h8"])


def test_garbage_move_rejected():
    with pytest.raises(ValueError):
        make(solution=["zz"])


def test_empty_solution_rejected():
    with pytest.raises(ValueError):
        make(solution=[])


def test_unknown_theme_rejected():
    with pytest.raises(ValueError):
        make(themes=["yoxdur"])


def test_level_out_of_range_rejected():
    with pytest.raises(ValueError):
        make(level=7)


def test_duplicate_themes_removed():
    assert make(themes=["fork", "pin", "fork"]).themes == ["fork", "pin"]
