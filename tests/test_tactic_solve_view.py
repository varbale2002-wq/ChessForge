import chess
import pytest
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from chessforge.app.tactic_solve_view import TacticSolveView, format_seconds
from chessforge.domain.tactics import TacticPosition

SCHOLAR = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def positions():
    return [
        TacticPosition(
            fen=chess.STARTING_FEN, solution=["e2e4", "e7e5", "g1f3"], themes=["fork"], level=1
        ),
        TacticPosition(fen=SCHOLAR, solution=["h5f7"], level=3),
    ]


@pytest.fixture
def view(qapp):
    view = TacticSolveView(opponent_delay_ms=0)
    view.start(positions())
    return view


def click(view, uci):
    move = chess.Move.from_uci(uci)
    view.board.click_square(move.from_square)
    view.board.click_square(move.to_square)
    QTest.qWait(30)


def solve_first(view):
    click(view, "e2e4")
    click(view, "g1f3")


def test_format_seconds():
    assert format_seconds(0) == "0:00"
    assert format_seconds(75.4) == "1:15"
    assert format_seconds(3725) == "1:02:05"


def test_start_shows_the_first_position(view):
    assert "1 / 2" in view._title.text()
    assert "Vilka" in view._title.text()
    assert "Asan" in view._title.text()
    assert view.run.solver.user_to_move
    assert not view._next_button.isEnabled()
    assert view._reveal_button.isEnabled()


def test_correct_move_is_followed_by_the_opponent(view):
    start_fen = view.run.solver.fen
    click(view, "e2e4")
    solver = view.run.solver
    assert solver.fen != start_fen
    assert solver.user_to_move  # the opponent has answered 1...e5
    assert solver.points == 1


def test_wrong_move_keeps_the_position(view):
    fen = view.run.solver.fen
    click(view, "d2d4")
    assert view.run.solver.fen == fen
    assert view.run.solver.mistakes == 1
    assert "Səhv" in view.feedback_text()
    assert view.run.solver.user_to_move


def test_finishing_a_position_records_it_and_enables_next(view):
    solve_first(view)
    assert len(view.run.outcomes) == 1
    assert view.run.outcomes[0].clean
    assert view._next_button.isEnabled()
    assert not view._reveal_button.isEnabled()
    assert "Həll olundu" in view.feedback_text()


def test_next_loads_the_second_position(view):
    solve_first(view)
    view._next_button.click()
    assert "2 / 2" in view._title.text()
    assert view.run.solver.position.fen == chess.Board(SCHOLAR).fen()
    assert view._next_button.text() == "Növbəti ▶"


def test_reveal_shows_the_solution_and_scores_nothing(view):
    click(view, "e2e4")
    view._reveal_button.click()
    outcome = view.run.outcomes[0]
    assert outcome.revealed and not outcome.clean
    assert "Nf3" in view.feedback_text()
    assert view._next_button.isEnabled()


def test_whole_run_ends_with_the_summary_and_close(view):
    closed = []
    view.closed.connect(lambda: closed.append(True))
    solve_first(view)
    view._next_button.click()
    click(view, "h5f7")
    assert view._next_button.text() == "Nəticə ▶"
    view._next_button.click()
    assert view.summary_shown
    assert "Xal: 3 / 3" in view.feedback_text()
    assert view._end_button.text() == "Bağla"
    view._end_button.click()
    assert closed == [True]


def test_ending_early_summarises_only_finished_positions(view):
    solve_first(view)
    view._next_button.click()
    view._end_button.click()
    assert view.summary_shown
    assert "Həll edilən mövqe: 1 / 2" in view.feedback_text()


def test_late_opponent_timer_after_ending_does_nothing(qapp):
    view = TacticSolveView(opponent_delay_ms=50)
    view.start(positions())
    move = chess.Move.from_uci("e2e4")
    view.board.click_square(move.from_square)
    view.board.click_square(move.to_square)
    view._end_clicked()  # summary before the opponent answers
    fen = view.run.solver.fen
    QTest.qWait(120)
    assert view.run.solver.fen == fen
