import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.tactics_page import TacticsPage
from chessforge.infrastructure.tactics_db import TacticRepository


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_page_import_updates_the_counts(qapp, tmp_path):
    path = tmp_path / "t.txt"
    path.write_text(f"{chess.STARTING_FEN} | e4 e5 | Vilka\n", encoding="utf-8")
    page = TacticsPage(TacticRepository())
    report = page.import_path(path)
    assert report.added == 1
    assert page._list.item(0).text() == "Hamısı (1)"
    assert page._list.item(6).text() == "Vilka (1)"
