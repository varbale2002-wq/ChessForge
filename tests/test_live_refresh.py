import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import MainWindow, OpeningsPage
from chessforge.app.training_page import TrainingPage
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def service():
    service = OpeningService(OpeningRepository())
    service.ensure_samples()
    return service


def names(list_widget):
    return [list_widget.item(i).text() for i in range(list_widget.count())]


def test_training_reload_shows_new_opening(qapp, service):
    page = TrainingPage(service)
    service.create_opening("Yeni", "white")
    page.reload()
    assert "Yeni" in names(page._openings_list)


def test_training_reload_keeps_selection(qapp, service):
    page = TrainingPage(service)
    page.select_opening("İtalyan oyunu")
    page.select_line(2)
    service.create_opening("Yeni", "white")
    page.reload()
    assert page._openings_list.currentItem().text() == "İtalyan oyunu"
    assert page._lines_list.currentRow() == 2


def test_training_reload_does_not_touch_running_session(qapp, service):
    page = TrainingPage(service, opponent_delay_ms=0)
    page.select_opening("İtalyan oyunu")
    page.select_line(1)
    page.start_training()
    session = page.session
    index = session.index
    service.create_opening("Yeni", "white")
    page.reload()
    assert page.session is session
    assert session.index == index


def test_training_reload_after_selected_opening_deleted(qapp, service):
    page = TrainingPage(service)
    page.select_opening("İtalyan oyunu")
    service.delete_opening("İtalyan oyunu")
    page.reload()
    assert not page.can_start
    assert page._lines_list.count() == 0


def test_openings_reload_shows_new_and_keeps_selection(qapp, service):
    page = OpeningsPage(service)
    before = page._opening.name
    service.create_opening("Zzz", "white")
    page.reload()
    assert "Zzz" in names(page._openings_list)
    assert page._opening.name == before


def test_openings_reload_after_delete_selects_first(qapp, service):
    page = OpeningsPage(service)
    service.delete_opening(page._opening.name)
    page.reload()
    assert page._opening.name == service.list_names()[0]


def test_editor_changes_refresh_other_pages(qapp, service):
    window = MainWindow(service)
    window._editor_page._new_opening()
    assert "Yeni açılış" in names(window._openings_page._openings_list)
    assert "Yeni açılış" in names(window._training_page._openings_list)


def test_variation_save_signal_reaches_editor_signal(qapp, service):
    window = MainWindow(service)
    calls = []
    window._editor_page.opening_changed.connect(lambda: calls.append(1))
    window._editor_page._variation_editor.saved.emit()
    assert calls == [1]
