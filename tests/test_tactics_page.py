import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import MainWindow
from chessforge.app.tactics_page import TacticsPage
from chessforge.domain.tactics import TacticPosition
from chessforge.infrastructure.database import OpeningRepository
from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.openings import OpeningService


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def names(page):
    return [page._list.item(i).text() for i in range(page._list.count())]


def test_lists_all_and_thirteen_themes(qapp):
    page = TacticsPage(TacticRepository())
    assert page._list.count() == 14
    assert names(page)[0] == "Hamısı (0)"
    assert "Hələ mövqe yoxdur" in page._details.toPlainText()


def test_counts_follow_the_repository(qapp):
    repository = TacticRepository()
    page = TacticsPage(repository)
    repository.add(
        TacticPosition(fen=chess.STARTING_FEN, solution=["e2e4"], themes=["fork"])
    )
    page.reload()
    assert "Vilka (1)" in names(page)
    assert names(page)[0] == "Hamısı (1)"


def test_selecting_a_theme_shows_its_description(qapp):
    page = TacticsPage(TacticRepository())
    page._list.setCurrentRow(6)  # row 0 is "Hamısı", row 6 is the fork
    text = page._details.toPlainText()
    assert "Vilka" in text
    assert "iki və ya daha çox" in text


def test_reload_keeps_the_selected_row(qapp):
    page = TacticsPage(TacticRepository())
    page._list.setCurrentRow(6)
    page.reload()
    assert page._list.currentRow() == 6


def test_main_window_has_a_tactics_section(qapp):
    window = MainWindow(OpeningService(OpeningRepository()))
    items = [window._sidebar.item(i).text() for i in range(window._sidebar.count())]
    assert "Taktika" in items
