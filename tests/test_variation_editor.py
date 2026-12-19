import chess
import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from chessforge.app.variation_editor import VariationEditor
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def service():
    service = OpeningService(OpeningRepository())
    service.create_opening("A", "white")
    return service


def play(page, from_square, to_square):
    page._board.click_square(from_square)
    page._board.click_square(to_square)


def make_page(qapp, service):
    page = VariationEditor(service)
    page.set_opening(service.get_opening("A"))
    page._new_variation()
    return page


def test_build_and_save_variation(qapp, service):
    page = make_page(qapp, service)
    play(page, chess.E2, chess.E4)
    play(page, chess.E7, chess.E5)
    page._note.setPlainText("Qara mərkəzi tutur")
    page._idea.setPlainText("Plan")
    page._save()
    stored = service.get_opening("A").variations[0]
    assert stored.moves == ["e4", "e5"]
    assert stored.notes == ["", "Qara mərkəzi tutur"]
    assert stored.idea == "Plan"


def test_save_without_moves_shows_error(qapp, service):
    page = make_page(qapp, service)
    page._save()
    assert "Xəta" in page._status.text()
    assert service.get_opening("A").variations == []


def test_changing_middle_move_declined_keeps_line(qapp, service, monkeypatch):
    monkeypatch.setattr(
        QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No
    )
    page = make_page(qapp, service)
    play(page, chess.E2, chess.E4)
    play(page, chess.E7, chess.E5)
    page._go_to(1)
    play(page, chess.D7, chess.D5)
    assert page._editor().moves == ["e4", "e5"]


def test_changing_middle_move_accepted_replaces_rest(qapp, service, monkeypatch):
    monkeypatch.setattr(
        QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes
    )
    page = make_page(qapp, service)
    play(page, chess.E2, chess.E4)
    play(page, chess.E7, chess.E5)
    page._go_to(1)
    play(page, chess.D7, chess.D5)
    assert page._editor().moves == ["e4", "d5"]
