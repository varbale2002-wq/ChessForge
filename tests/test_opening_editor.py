import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.opening_editor import OpeningEditorPage, apply_form
from chessforge.domain.models import Opening, Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


@pytest.fixture(scope="module", autouse=True)
def qt_app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def service():
    service = OpeningService(OpeningRepository())
    opening = service.create_opening("A", "white", eco="C50", idea="Plan")
    opening.add_variation(Variation("Xətt", ["e4", "e5"], notes=["x", "y"]))
    service.save_opening(opening)
    return service


def test_apply_form_keeps_variations():
    base = Opening("A", "white")
    base.add_variation(Variation("Xətt", ["e4"]))
    updated = apply_form(base, " B ", "black", "c50", " fikir ")
    assert (updated.name, updated.color, updated.eco, updated.idea) == (
        "B", "black", "C50", "fikir",
    )
    assert len(updated.variations) == 1


def test_apply_form_empty_eco_becomes_none():
    assert apply_form(Opening("A", "white"), "A", "white", "", "").eco is None


def test_apply_form_rejects_bad_input():
    base = Opening("A", "white")
    with pytest.raises(ValueError):
        apply_form(base, "", "white", "", "")
    with pytest.raises(ValueError):
        apply_form(base, "A", "white", "Z99", "")


def test_page_saves_edit_and_rename(service):
    page = OpeningEditorPage(service)
    page._name.setText("B")
    page._idea.setPlainText("Yeni fikir")
    page._save()
    assert service.list_names() == ["B"]
    stored = service.get_opening("B")
    assert stored.idea == "Yeni fikir"
    assert len(stored.variations) == 1


def test_page_shows_error_and_keeps_data(service):
    page = OpeningEditorPage(service)
    page._eco.setText("ZZZ")
    page._save()
    assert "Xəta" in page._status.text()
    assert service.get_opening("A").eco == "C50"


def test_page_new_opening(service):
    page = OpeningEditorPage(service)
    page._new_opening()
    assert "Yeni açılış" in service.list_names()
