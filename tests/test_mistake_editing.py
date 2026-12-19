import chess
import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.variation_editor import VariationEditor
from chessforge.domain.line_editing import LineEditor
from chessforge.domain.models import Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


def mv(uci):
    return chess.Move.from_uci(uci)


def test_add_mistake_at_cursor():
    editor = LineEditor(["e4", "e5", "Nf3"])
    editor.go_to(2)
    assert editor.add_mistake(mv("d2d4")) == "d4"
    assert editor.mistakes == {2: {"d4": ""}}
    editor.set_mistake_note("d4", "Tələsik")
    assert editor.mistakes_at_cursor == {"d4": "Tələsik"}


def test_line_move_cannot_be_a_mistake():
    editor = LineEditor(["e4", "e5", "Nf3"])
    editor.go_to(2)
    with pytest.raises(ValueError):
        editor.add_mistake(mv("g1f3"))


def test_no_mistake_at_end_of_line():
    editor = LineEditor(["e4", "e5"])
    assert not editor.can_add_mistake
    with pytest.raises(ValueError):
        editor.add_mistake(mv("g1f3"))


def test_mistakes_kept_when_same_move_is_replayed():
    editor = LineEditor(["e4", "e5", "Nf3"], mistakes={2: {"d4": "x"}})
    editor.go_to(1)
    editor.play(mv("e7e5"))
    assert editor.mistakes == {2: {"d4": "x"}}


def test_truncating_drops_mistakes_from_that_point():
    editor = LineEditor(
        ["e4", "e5", "Nf3"], mistakes={0: {"d4": "a"}, 2: {"d4": "b"}}
    )
    editor.go_to(1)
    editor.play(mv("c7c5"))
    assert editor.mistakes == {0: {"d4": "a"}}


def test_deleting_a_move_drops_its_mistakes():
    editor = LineEditor(
        ["e4", "e5", "Nf3"], mistakes={0: {"d4": "a"}, 2: {"d4": "b"}}
    )
    editor.go_to(3)
    editor.delete_move_at_cursor()
    assert editor.mistakes == {0: {"d4": "a"}}


def test_delete_mistake():
    editor = LineEditor(["e4", "e5", "Nf3"], mistakes={2: {"d4": "b"}})
    editor.go_to(2)
    editor.delete_mistake("d4")
    assert editor.mistakes == {}


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def service():
    service = OpeningService(OpeningRepository())
    opening = service.create_opening("A", "white")
    opening.add_variation(Variation("Xətt", ["e4", "e5", "Nf3"]))
    service.save_opening(opening)
    return service


def make_page(service):
    page = VariationEditor(service)
    page.set_opening(service.get_opening("A"))
    return page


def add_wrong_move(page, from_square, to_square):
    page._add_mistake.click()
    page._board.click_square(from_square)
    page._board.click_square(to_square)


def test_add_and_save_mistake_note(qapp, service):
    page = make_page(service)
    page._go_to(2)
    add_wrong_move(page, chess.D2, chess.D4)
    assert page._mistake_list.count() == 1
    page._mistake_note.setPlainText("Mərkəzi tələsik açır.")
    page._save()
    stored = service.get_opening("A").variations[0]
    assert stored.mistakes == {2: {"d4": "Mərkəzi tələsik açır."}}


def test_save_with_empty_mistake_note_shows_error(qapp, service):
    page = make_page(service)
    page._go_to(2)
    add_wrong_move(page, chess.D2, chess.D4)
    page._save()
    assert "Xəta" in page._status.text()
    assert service.get_opening("A").variations[0].mistakes == {}


def test_line_move_as_mistake_shows_error(qapp, service):
    page = make_page(service)
    page._go_to(2)
    add_wrong_move(page, chess.G1, chess.F3)
    assert "Xəta" in page._status.text()
    assert page._mistake_list.count() == 0


def test_existing_mistakes_survive_a_save(qapp, service):
    opening = service.get_opening("A")
    opening.variations[0] = Variation(
        "Xətt", ["e4", "e5", "Nf3"], mistakes={2: {"d4": "Səbəb"}}
    )
    service.save_opening(opening)
    page = make_page(service)
    page._idea.setPlainText("Yeni plan")
    page._save()
    assert service.get_opening("A").variations[0].mistakes == {2: {"d4": "Səbəb"}}
