import chess
import pytest

from chessforge.domain.tactics import TacticPosition
from chessforge.infrastructure.tactics_db import TacticRepository

SCHOLAR = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"


def pos(move, themes=(), level=2):
    return TacticPosition(
        fen=chess.STARTING_FEN, solution=[move], themes=list(themes), level=level
    )


@pytest.fixture
def repo():
    return TacticRepository()


def test_add_and_get_roundtrip(repo):
    position = TacticPosition(
        fen=SCHOLAR,
        solution=["h5f7"],
        themes=["fork", "pin"],
        level=3,
        title="Skolyar",
        source="test",
        comment="şərh",
    )
    assert repo.add(position) is True
    assert position.id is not None
    assert repo.get(position.id) == position
    assert repo.get(9999) is None


def test_add_duplicate_returns_false(repo):
    assert repo.add(pos("e2e4")) is True
    assert repo.add(pos("e2e4")) is False
    assert repo.count() == 1


def test_add_many_counts_added_and_skipped(repo):
    assert repo.add_many([pos("e2e4"), pos("d2d4"), pos("e2e4")]) == (2, 1)
    assert repo.add_many([pos("d2d4"), pos("c2c4")]) == (1, 1)
    assert repo.count() == 3


def test_find_filters_by_theme(repo):
    repo.add_many([pos("e2e4", ["fork"]), pos("d2d4", ["pin"]), pos("c2c4", ["fork", "pin"])])
    assert [p.solution for p in repo.find(theme="fork")] == [["e2e4"], ["c2c4"]]
    assert repo.count(theme="pin") == 2
    assert repo.count(theme="zugzwang") == 0


def test_find_filters_by_level(repo):
    repo.add_many([pos("e2e4", level=1), pos("d2d4", level=3), pos("c2c4", level=3)])
    assert len(repo.find(level=3)) == 2
    assert repo.count(level=1) == 1
    assert repo.count(theme="fork", level=1) == 0


def test_find_limit_and_offset(repo):
    repo.add_many([pos("e2e4"), pos("d2d4"), pos("c2c4"), pos("g1f3")])
    page = repo.find(limit=2, offset=1)
    assert [p.solution for p in page] == [["d2d4"], ["c2c4"]]
    assert len(repo.find(offset=3)) == 1


def test_count_by_theme(repo):
    repo.add_many([pos("e2e4", ["fork"]), pos("d2d4", ["fork", "pin"])])
    counts = repo.count_by_theme()
    assert len(counts) == 13
    assert counts["fork"] == 2
    assert counts["pin"] == 1
    assert counts["zugzwang"] == 0


def test_update_changes_fields(repo):
    position = pos("e2e4", ["fork"])
    repo.add(position)
    position.themes = ["pin"]
    position.title = "Yeni"
    position.level = 3
    assert repo.update(position) is True
    stored = repo.get(position.id)
    assert (stored.themes, stored.title, stored.level) == (["pin"], "Yeni", 3)


def test_update_to_existing_position_rejected(repo):
    first, second = pos("e2e4"), pos("d2d4")
    repo.add_many([first, second])
    second.solution = ["e2e4"]
    with pytest.raises(ValueError):
        repo.update(second)
    assert repo.get(second.id).solution == ["d2d4"]


def test_delete(repo):
    position = pos("e2e4")
    repo.add(position)
    assert repo.delete(position.id) is True
    assert repo.delete(position.id) is False
    assert repo.count() == 0


def test_ids_follow_filters(repo):
    repo.add_many([pos("e2e4", ["fork"]), pos("d2d4", ["pin"]), pos("c2c4", ["fork"])])
    assert len(repo.ids()) == 3
    assert repo.ids(theme="fork") == [1, 3]


def test_position_without_themes_works(repo):
    position = pos("e2e4")
    repo.add(position)
    assert repo.get(position.id).themes == []
    assert repo.count(theme="fork") == 0


def test_positions_survive_reopening_the_file(tmp_path):
    path = tmp_path / "tactics.db"
    TacticRepository(path).add(pos("e2e4", ["fork"]))
    reopened = TacticRepository(path)
    assert reopened.count() == 1
    assert reopened.get(1).themes == ["fork"]
