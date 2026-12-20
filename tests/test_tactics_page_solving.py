import chess
import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from chessforge.app.tactics_page import TacticsPage
from chessforge.domain.tactics import TacticPosition
from chessforge.infrastructure.tactics_db import TacticRepository


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def pos(move, themes=(), level=2):
    return TacticPosition(
        fen=chess.STARTING_FEN, solution=[move], themes=list(themes), level=level
    )


@pytest.fixture
def messages(monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: shown.append(a[2]))
    return shown


def make_page(*positions):
    repository = TacticRepository()
    repository.add_many(list(positions))
    return TacticsPage(repository, opponent_delay_ms=0)


def test_start_without_positions_shows_a_message(qapp, messages):
    page = make_page()
    assert page.start_solving() is False
    assert not page.showing_solver
    assert "mövqe yoxdur" in messages[0]


def test_start_solves_the_positions_in_database_order(qapp, messages):
    page = make_page(pos("e2e4"), pos("d2d4"), pos("c2c4"))
    page._random_check.setChecked(False)
    assert page.start_solving() is True
    assert page.showing_solver
    run = page.solve_view.run
    assert run.total == 3
    assert run.solver.position.solution == ["e2e4"]


def test_count_spin_limits_the_set(qapp, messages):
    page = make_page(pos("e2e4"), pos("d2d4"), pos("c2c4"))
    page._count_spin.setValue(2)
    page.start_solving()
    assert page.solve_view.run.total == 2


def test_theme_row_filters_the_set(qapp, messages):
    page = make_page(pos("e2e4", ["pin"]), pos("d2d4", ["fork"]), pos("c2c4", ["fork"]))
    page._list.setCurrentRow(6)  # row 6 is the fork
    page.start_solving()
    assert page.solve_view.run.total == 2


def test_level_combo_filters_the_set(qapp, messages):
    page = make_page(pos("e2e4", level=1), pos("d2d4", level=3), pos("c2c4", level=3))
    page._level_combo.setCurrentIndex(3)  # "Hər səviyyə", Asan, Orta, Çətin
    page.start_solving()
    assert page.solve_view.run.total == 2


def test_closing_the_summary_returns_to_the_theme_list(qapp, messages):
    page = make_page(pos("e2e4"))
    page.start_solving()
    page.solve_view._end_clicked()  # summary
    page.solve_view._end_clicked()  # close
    assert not page.showing_solver
    assert page._list.item(0).text() == "Hamısı (1)"
