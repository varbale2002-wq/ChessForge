import io

import chess
import pytest

from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.tactics_import import (
    TacticImportReport,
    import_file,
    level_from_rating,
    parse_lichess_csv,
    parse_pgn,
    parse_text_lines,
    resolve_level,
    resolve_themes,
)

SCHOLAR = "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"
SCHOLAR_BEFORE = "r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3"

HEADER = "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl,OpeningTags\n"


def row(puzzle_id, fen, moves, rating, themes):
    return f"{puzzle_id},{fen},{moves},{rating},75,90,100,{themes},https://lichess.org/{puzzle_id},\n"


ROWS = (
    row("aaaaa", SCHOLAR_BEFORE, "g8f6 h5f7", 1200, "fork short")
    + row("bbbbb", chess.STARTING_FEN, "e2e4 e7e5 g1f3", 1800, "pin middlegame")
    + row("ccccc", chess.STARTING_FEN, "d2d4 d7d5 c2c4", 1600, "mate mateIn1")
    + row("ddddd", chess.STARTING_FEN, "c2c4 e7e5 g1f3", 2300, "fork endgame")
)

PGN = """[Event "Skolyar"]
[Site "?"]
[SetUp "1"]
[FEN "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"]
[Themes "Vilka, pin"]
[Level "3"]

4. Qxf7# 1-0

[Event "FENsiz"]
[Site "?"]

1. e4 e5 *
"""


# ----- text lines -----


def test_text_line_with_san_solution():
    report = TacticImportReport()
    line = f"{SCHOLAR} | Qxf7# | Vilka, pin | 1 | Skolyar mat"
    [position] = list(parse_text_lines([line], report))
    assert position.solution == ["h5f7"]
    assert position.themes == ["fork", "pin"]
    assert (position.level, position.title) == (1, "Skolyar mat")
    assert report.rejected_count == 0


def test_text_line_with_uci_and_move_numbers():
    report = TacticImportReport()
    lines = [f"{chess.STARTING_FEN} | 1.e4 e5 2.Nf3", f"{chess.STARTING_FEN} | e2e4 e7e5"]
    first, second = parse_text_lines(lines, report)
    assert first.solution == ["e2e4", "e7e5", "g1f3"]
    assert second.solution == ["e2e4", "e7e5"]


def test_text_comments_and_blank_lines_ignored():
    report = TacticImportReport()
    lines = ["# şərh", "", "   ", f"{SCHOLAR} | h5f7"]
    assert len(list(parse_text_lines(lines, report))) == 1
    assert report.rejected_count == 0


def test_text_bad_lines_are_reported_with_line_numbers():
    report = TacticImportReport()
    lines = [
        f"{SCHOLAR} | Qxf7# | yoxdur",
        "bu fen deyil | e4",
        f"{SCHOLAR} | Qh8",
        SCHOLAR,
    ]
    assert list(parse_text_lines(lines, report)) == []
    assert report.rejected_count == 4
    assert report.rejected[0].startswith("Sətir 1")
    assert report.rejected[3].startswith("Sətir 4")


def test_theme_and_level_resolution():
    assert resolve_themes("Fork, Sugsvang") == ["fork", "zugzwang"]
    assert resolve_themes("magnet; Pin") == ["magnet", "pin"]
    assert resolve_themes("") == []
    with pytest.raises(ValueError):
        resolve_themes("yoxdur")
    assert (resolve_level("Asan"), resolve_level("Çətin"), resolve_level("")) == (1, 3, 2)
    assert resolve_level("3") == 3


# ----- lichess csv -----


def test_lichess_rows_become_positions():
    report = TacticImportReport()
    first, second, third = parse_lichess_csv(io.StringIO(HEADER + ROWS), report)
    assert first.fen == SCHOLAR  # the opponent's first move is already played
    assert first.solution == ["h5f7"]
    assert first.themes == ["fork"]
    assert first.level == 1
    assert "aaaaa" in first.title
    assert (second.level, third.level) == (2, 3)
    assert report.filtered == 1  # "mate mateIn1" has no matching theme


def test_level_from_rating():
    assert [level_from_rating(r) for r in (1200, 1499, 1500, 1999, 2000)] == [1, 1, 2, 2, 3]


def test_lichess_limit_per_theme():
    report = TacticImportReport()
    rows = parse_lichess_csv(io.StringIO(HEADER + ROWS), report, limit_per_theme=1)
    assert [p.title for p in rows] == ["Lichess aaaaa", "Lichess bbbbb"]
    assert report.filtered == 2


def test_lichess_rating_range():
    report = TacticImportReport()
    rows = list(
        parse_lichess_csv(io.StringIO(HEADER + ROWS), report, min_rating=1500, max_rating=2000)
    )
    assert [p.title for p in rows] == ["Lichess bbbbb"]
    assert report.filtered == 3


def test_lichess_missing_column_rejected():
    with pytest.raises(ValueError):
        list(parse_lichess_csv(io.StringIO("PuzzleId,FEN\n"), TacticImportReport()))


def test_lichess_bad_row_is_reported():
    report = TacticImportReport()
    text = HEADER + row("eeeee", SCHOLAR_BEFORE, "g8f6 h5h8", 1200, "fork")
    assert list(parse_lichess_csv(io.StringIO(text), report)) == []
    assert report.rejected_count == 1


# ----- pgn -----


def test_pgn_with_fen_header_becomes_position():
    report = TacticImportReport()
    [position] = list(parse_pgn(io.StringIO(PGN), report))
    assert position.fen == SCHOLAR
    assert position.solution == ["h5f7"]
    assert position.themes == ["fork", "pin"]
    assert (position.level, position.title) == (3, "Skolyar")
    assert position.source == "PGN importu"
    assert report.rejected_count == 1
    assert report.rejected[0].startswith("PGN #2")


# ----- whole files -----


def test_import_file_text_twice_reports_duplicates(tmp_path):
    path = tmp_path / "t.txt"
    path.write_text(f"{SCHOLAR} | Qxf7# | fork\n{chess.STARTING_FEN} | e4 e5\n", encoding="utf-8")
    repo = TacticRepository()
    first = import_file(repo, path)
    assert (first.added, first.duplicates) == (2, 0)
    second = import_file(repo, path)
    assert (second.added, second.duplicates) == (0, 2)
    assert repo.count() == 2


def test_import_file_unknown_suffix_rejected(tmp_path):
    with pytest.raises(ValueError):
        import_file(TacticRepository(), tmp_path / "x.xyz")


def test_import_file_csv_respects_limit(tmp_path):
    path = tmp_path / "puzzles.csv"
    path.write_text(HEADER + ROWS, encoding="utf-8")
    repo = TacticRepository()
    report = import_file(repo, path, limit_per_theme=1)
    assert report.added == 2
    assert repo.count() == 2
    assert repo.count(theme="fork") == 1


def test_import_file_pgn(tmp_path):
    path = tmp_path / "puzzles.pgn"
    path.write_text(PGN, encoding="utf-8")
    repo = TacticRepository()
    report = import_file(repo, path)
    assert (report.added, report.rejected_count) == (1, 1)
    assert repo.count(theme="pin") == 1


# ----- report -----


def test_report_summary_lists_reasons():
    report = TacticImportReport(added=2, duplicates=1)
    report.reject("Sətir 3: pis")
    text = report.summary()
    assert "Əlavə olundu: 2" in text
    assert "Rədd edildi: 1" in text
    assert "Sətir 3: pis" in text


def test_report_keeps_only_first_reasons():
    report = TacticImportReport()
    for number in range(60):
        report.reject(f"s{number}")
    assert report.rejected_count == 60
    assert len(report.rejected) == 50
