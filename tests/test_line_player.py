import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.line_player import LinePlayer, explanation_html, moves_to_html
from chessforge.domain.rules import line_to_fen
from chessforge.modules.sample_openings import italian_game


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def player(qapp):
    widget = LinePlayer()
    widget.set_variation(italian_game().variations[0], flipped=False)
    return widget


def test_player_starts_before_first_move(player):
    assert player.current_index == 0
    assert player.move_count == 9


def test_step_forward_and_back(player):
    player.step(1)
    assert player.current_index == 1
    player.step(-1)
    assert player.current_index == 0


def test_cannot_go_outside_the_line(player):
    player.step(-5)
    assert player.current_index == 0
    player.go_to(999)
    assert player.current_index == player.move_count


def test_last_position_matches_variation(player):
    player.go_to(player.move_count)
    assert player.shown_fen == line_to_fen(italian_game().variations[0].moves)


def test_explanation_shows_note_of_current_move():
    variation = italian_game().variations[0]
    html = explanation_html(variation, 5)  # after 3. Bc4
    assert "3. Bc4" in html
    assert "f7" in html


def test_explanation_for_move_without_note():
    from chessforge.domain.models import Variation

    variation = Variation(name="Qeydsiz", moves=["e4", "e5"])
    assert "izah hələ yazılmayıb" in explanation_html(variation, 1)


def test_explanation_before_first_move_shows_plan():
    variation = italian_game().variations[0]
    assert "Plan" in explanation_html(variation, 0)


def test_explanation_without_variation():
    assert "variant seçin" in explanation_html(None, 0)


def test_moves_html_highlights_only_current_move():
    html = moves_to_html(["e4", "e5", "Nf3"], current=2)
    assert html.count("background-color") == 1
    assert "1." in html
    assert "2." in html


def test_explanation_without_note_shows_line_idea():
    from chessforge.domain.models import Variation

    variation = Variation(name="Q", moves=["e4", "e5"], idea="Mərkəz planı")
    html = explanation_html(variation, 1)
    assert "izah hələ yazılmayıb" in html
    assert "Mərkəz planı" in html
