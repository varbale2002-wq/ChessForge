import chess
import pytest

from chessforge.domain.tactic_solving import SolveRun, TacticSolver
from chessforge.domain.tactics import TacticPosition

SCHOLAR = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"
TWO_MATES = "6k1/5ppp/8/8/8/8/8/R3R1K1 w - - 0 1"  # Ra8# and Re8# both mate


def mv(uci):
    return chess.Move.from_uci(uci)


def line():
    return TacticPosition(fen=chess.STARTING_FEN, solution=["e2e4", "e7e5", "g1f3"], id=7)


def test_user_moves_first_and_opponent_answers():
    solver = TacticSolver(line())
    assert solver.user_to_move
    assert solver.play_opponent_move() is None
    assert solver.submit(mv("e2e4")).outcome == "correct"
    assert not solver.user_to_move
    assert solver.play_opponent_move() == "e5"
    assert solver.user_to_move


def test_whole_line_without_mistakes_scores_full_points():
    solver = TacticSolver(line())
    solver.submit(mv("e2e4"))
    solver.play_opponent_move()
    result = solver.submit(mv("g1f3"))
    assert result.outcome == "solved"
    assert solver.finished and solver.solved
    assert (solver.points, solver.max_points, solver.mistakes) == (2, 2, 0)


def test_wrong_move_keeps_position_and_costs_the_point():
    solver = TacticSolver(line())
    fen = solver.fen
    result = solver.submit(mv("d2d4"))
    assert (result.outcome, result.played_san, result.expected_san) == ("wrong", "d4", "e4")
    assert solver.fen == fen
    assert solver.mistakes == 1
    solver.submit(mv("e2e4"))  # right on the second try: no point for this move
    solver.play_opponent_move()
    solver.submit(mv("g1f3"))
    assert solver.points == 1 and solver.mistakes == 1


def test_repeated_wrong_moves_count_each_time():
    solver = TacticSolver(line())
    solver.submit(mv("d2d4"))
    solver.submit(mv("c2c4"))
    assert solver.mistakes == 2


def test_illegal_move_and_wrong_turn_raise():
    solver = TacticSolver(line())
    with pytest.raises(ValueError):
        solver.submit(mv("e2e5"))
    solver.submit(mv("e2e4"))
    with pytest.raises(ValueError):
        solver.submit(mv("g1f3"))  # opponent's turn


def test_alternative_mate_is_accepted_on_the_last_move():
    position = TacticPosition(fen=TWO_MATES, solution=["a1a8"])
    solver = TacticSolver(position)
    result = solver.submit(mv("e1e8"))
    assert result.outcome == "solved"
    assert solver.points == 1


def test_non_mating_alternative_is_wrong():
    position = TacticPosition(fen=TWO_MATES, solution=["a1a8"])
    assert TacticSolver(position).submit(mv("g1f1")).outcome == "wrong"


def test_reveal_plays_out_the_solution():
    solver = TacticSolver(line())
    solver.submit(mv("e2e4"))
    shown = solver.reveal()
    assert shown == ["e5", "Nf3"]
    assert solver.finished and solver.revealed and not solver.solved
    assert solver.last_move == mv("g1f3")


def test_black_solver_starts_after_the_given_position():
    position = TacticPosition(
        fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
        solution=["e7e5", "g1f3"],
    )
    solver = TacticSolver(position)
    assert solver.user_to_move
    assert solver.submit(mv("e7e5")).outcome == "correct"
    assert solver.play_opponent_move() == "Nf3"
    assert solver.finished


def test_run_collects_outcomes():
    first = TacticPosition(fen=SCHOLAR, solution=["h5f7"], id=1)
    run = SolveRun([first, line()])
    assert (run.total, run.number, run.has_next) == (2, 0, True)

    solver = run.start_next()
    solver.submit(mv("h5f7"))
    outcome = run.finish_current(4.5)
    assert outcome.clean and outcome.position_id == 1 and outcome.seconds == 4.5

    solver = run.start_next()
    assert run.number == 2 and not run.has_next
    solver.submit(mv("d2d4"))
    solver.reveal()
    run.finish_current(10.0)

    assert (run.points, run.max_points, run.mistakes) == (1, 3, 1)
    assert run.seconds == 14.5
    assert run.clean_count == 1
    assert run.accuracy == 33
    assert run.start_next() is None


def test_run_guards():
    run = SolveRun([line()])
    with pytest.raises(ValueError):
        run.finish_current(1.0)
    run.start_next()
    with pytest.raises(ValueError):
        run.start_next()
    with pytest.raises(ValueError):
        run.finish_current(1.0)  # not finished yet


def test_empty_run_has_full_accuracy():
    run = SolveRun([])
    assert run.accuracy == 100
    assert run.start_next() is None
