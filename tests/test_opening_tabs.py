import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.main_window import OpeningsPage
from chessforge.app.opening_sections import endgame_to_html, game_to_html
from chessforge.domain.models import EndgameTopic, ModelGame, Opening, Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService

LINE = ["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5"]
KINGS_FEN = "8/8/8/8/8/8/4P3/4K2k w - - 0 1"


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def make_page(with_sections: bool = True) -> OpeningsPage:
    opening = Opening(name="Italian Game", color="white", eco="C50", idea="idea")
    opening.add_variation(Variation(name="Main", moves=LINE[:5]))
    if with_sections:
        opening.add_endgame(EndgameTopic("Passed pawn", "support it\n\nfrom behind", KINGS_FEN))
        opening.add_endgame(EndgameTopic("Rook endings", "activity first"))
        opening.add_game(
            ModelGame(
                title="Game one",
                white="A",
                black="B",
                moves=LINE,
                result="1/2-1/2",
                summary="short summary",
            )
        )
    service = OpeningService(OpeningRepository())
    service.replace_all([opening], dismiss_names=[])
    return OpeningsPage(service)


def test_tab_titles_show_counts(app):
    page = make_page()
    assert [page._tabs.tabText(i) for i in range(3)] == [
        "Variantlar (1)",
        "Sonluqlar (2)",
        "Nümunə oyunlar (1)",
    ]


def test_variation_is_shown_first(app):
    page = make_page()
    assert page._player.move_count == 5


def test_game_tab_plays_the_game(app):
    page = make_page()
    page._tabs.setCurrentIndex(2)
    assert page._player.move_count == len(LINE)
    text = page._details.toPlainText()
    assert "Game one" in text and "Heç-heçə" in text and "short summary" in text


def test_endgame_tab_shows_position_or_text(app):
    page = make_page()
    page._tabs.setCurrentIndex(1)
    assert page._center.currentWidget() is page._position_board
    assert "from behind" in page._details.toPlainText()
    page._endgames_list.setCurrentRow(1)
    assert page._center.currentWidget() is page._player
    assert "activity first" in page._details.toPlainText()


def test_back_to_variations_restores_overview(app):
    page = make_page()
    page._tabs.setCurrentIndex(2)
    page._tabs.setCurrentIndex(0)
    assert page._center.currentWidget() is page._player
    assert page._player.move_count == 5
    assert "Italian Game" in page._details.toPlainText()


def test_empty_sections_say_so(app):
    page = make_page(with_sections=False)
    page._tabs.setCurrentIndex(2)
    assert "hələ" in page._details.toPlainText()
    assert page._tabs.tabText(2) == "Nümunə oyunlar"


def test_html_helpers():
    assert "Passed" in endgame_to_html(EndgameTopic("Passed", "text"))
    assert "hələ yazılmayıb" in endgame_to_html(EndgameTopic("Empty"))
    game = ModelGame(title="T", white="W", black="B", moves=LINE, result="1-0")
    assert "Ağ qalib gəldi" in game_to_html(game)
