import chess
import pytest
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from chessforge.app.training_page import (
    TrainingPage,
    feedback_html,
    pick_variation,
    summary_html,
)
from chessforge.domain.models import Variation
from chessforge.domain.training import TrainingResult, TrainingSession
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import italian_game
from chessforge.services.openings import OpeningService


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def page(qapp):
    service = OpeningService(OpeningRepository())
    service.ensure_samples()
    return TrainingPage(service, opponent_delay_ms=0)


def wait() -> None:
    QTest.qWait(30)


def start(page: TrainingPage, name: str, row: int) -> None:
    page.select_opening(name)
    page.select_line(row)
    page.start_training()
    wait()


def click_move(page: TrainingPage, move: chess.Move) -> None:
    page.board.click_square(move.from_square)
    page.board.click_square(move.to_square)
    wait()


def test_nothing_is_chosen_at_first(page):
    assert not page.can_start
    assert page.session is None


def test_choosing_an_opening_enables_start(page):
    page.select_opening("İtalyan oyunu")
    assert page.can_start


def test_pick_variation_any_or_specific():
    opening = italian_game()

    class First:
        @staticmethod
        def choice(items):
            return items[0]

    assert pick_variation(opening, 0, First()) is opening.variations[0]
    assert pick_variation(opening, 2) is opening.variations[1]


def test_correct_move_then_opponent_answers(page):
    start(page, "İtalyan oyunu", 1)  # row 1 = the first line
    session = page.session
    assert session.user_to_move
    click_move(page, session.expected_move)
    assert session.correct_moves == 1
    assert session.index == 2  # the opponent has answered
    assert session.user_to_move


def test_wrong_move_keeps_the_position(page):
    start(page, "İtalyan oyunu", 1)
    session = page.session
    page.board.click_square(chess.D2)
    page.board.click_square(chess.D4)
    wait()
    assert session.mistakes == 1
    assert session.fen == chess.STARTING_FEN
    assert session.user_to_move
    assert "Səhv" in page.feedback_text()


def test_black_opening_starts_after_whites_move(page):
    start(page, "Fransız müdafiəsi", 1)
    session = page.session
    assert session.index == 1  # white has played 1.e4
    assert session.user_to_move


def test_whole_line_can_be_finished(page):
    start(page, "İtalyan oyunu", 1)
    for _ in range(20):
        if page.session.finished:
            break
        click_move(page, page.session.expected_move)
    session = page.session
    assert session.finished
    assert session.mistakes == 0
    assert session.correct_moves == 5
    assert "Xətt bitdi" in page.feedback_text()


def test_feedback_for_a_correct_move_shows_the_note():
    variation = Variation(name="L", moves=["e4"], notes=["Mərkəzi tut"], idea="Plan")
    result = TrainingResult("correct", "e4", "e4", "Mərkəzi tut")
    html = feedback_html(result, variation)
    assert "Düzgün" in html
    assert "Mərkəzi tut" in html


def test_feedback_for_a_wrong_move_names_both_moves():
    variation = Variation(name="L", moves=["e4"], notes=["Mərkəzi tut"])
    result = TrainingResult("wrong", "d4", "e4", "Mərkəzi tut")
    html = feedback_html(result, variation)
    assert "Səhv" in html
    assert "d4" in html
    assert "e4" in html
    assert "Mərkəzi tut" in html


def test_feedback_falls_back_to_the_line_idea():
    variation = Variation(name="L", moves=["e4"], idea="Ümumi plan")
    result = TrainingResult("wrong", "d4", "e4", "")
    html = feedback_html(result, variation)
    assert "Xəttin ideyası" in html
    assert "Ümumi plan" in html


def test_summary_shows_counts_and_accuracy():
    variation = Variation(name="L", moves=["e4", "e5"])
    session = TrainingSession(variation, "white")
    session.submit(chess.Move.from_uci("d2d4"))
    session.submit(chess.Move.from_uci("e2e4"))
    html = summary_html(session)
    assert "Səhv cəhdlər: <b>1</b>" in html
    assert "50%" in html
