import chess
import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from chessforge.app.tactics_page import TacticsPage
from chessforge.domain.tactics import TacticPosition
from chessforge.infrastructure.tactics_db import TacticRepository

MOVES = ["e2e4", "d2d4", "c2c4", "g1f3", "b1c3", "b2b3", "a2a3", "h2h3", "g2g3", "f2f3"]


def pos(move, themes=(), level=2):
    return TacticPosition(
        fen=chess.STARTING_FEN, solution=[move], themes=list(themes), level=level
    )


@pytest.fixture
def repo():
    repository = TacticRepository()
    positions = [
        pos(m, ["fork"] if i < 6 else ["pin"], level=1 if i % 2 else 3)
        for i, m in enumerate(MOVES)
    ]
    repository.add_many(positions)
    return repository


def test_find_random_respects_limit_and_filters(repo):
    found = repo.find_random(theme="fork", limit=4)
    assert len(found) == 4
    assert len({p.id for p in found}) == 4
    assert all("fork" in p.themes for p in found)
    assert all(p.level == 3 for p in repo.find_random(level=3))
    assert len(repo.find_random()) == 10


def test_find_random_changes_the_order_between_calls(repo):
    orders = {tuple(p.id for p in repo.find_random(limit=3)) for _ in range(20)}
    assert len(orders) > 1


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_page_random_is_on_by_default_and_picks_from_the_whole_pool(qapp, repo, monkeypatch):
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    page = TacticsPage(repo, opponent_delay_ms=0)
    assert page._random_check.isChecked()
    page._count_spin.setValue(3)
    seen = set()
    for _ in range(25):
        page.start_solving()
        run = page.solve_view.run
        assert run.total == 3
        seen.add(run.solver.position.id)
    assert len(seen) > 3  # more than the first three positions of the database
