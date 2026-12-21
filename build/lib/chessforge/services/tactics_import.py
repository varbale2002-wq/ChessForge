"""Import tactic positions from text lines, PGN files and the lichess puzzle CSV."""

import csv
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import TextIO

import chess
import chess.pgn

from chessforge.domain.tactics import LEVELS, THEMES, TacticPosition
from chessforge.infrastructure.tactics_db import TacticRepository

MAX_REPORTED = 50  # how many rejection reasons are kept
BATCH = 1000
SUPPORTED = (".txt", ".fen", ".pgn", ".csv")
UCI_PATTERN = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")
MOVE_NUMBER = re.compile(r"^\d+\.+")

# Lichess puzzle theme -> our theme. Only the clear matches are listed.
LICHESS_THEMES = {
    "fork": "fork",
    "pin": "pin",
    "discoveredAttack": "discovered_attack",
    "promotion": "pawn_promotion",
    "underPromotion": "pawn_promotion",
    "zugzwang": "zugzwang",
    "attraction": "magnet",
    "deflection": "removing_defender",
    "capturingDefender": "removing_defender",
    "clearance": "opening_lines",
    "trappedPiece": "shutting_in",
    "intermezzo": "gain_of_tempo",
}

_THEME_LOOKUP: dict[str, str] = {}
for _theme in THEMES:
    for _alias in (_theme.key, _theme.name, _theme.english):
        _THEME_LOOKUP[_alias.casefold()] = _theme.key


@dataclass
class TacticImportReport:
    added: int = 0
    duplicates: int = 0  # already in the database
    filtered: int = 0  # skipped on purpose (rating range, no matching theme, limit)
    rejected_count: int = 0  # could not be read
    rejected: list[str] = field(default_factory=list)  # the first few reasons

    def reject(self, reason: str) -> None:
        self.rejected_count += 1
        if len(self.rejected) < MAX_REPORTED:
            self.rejected.append(reason)

    def summary(self) -> str:
        lines = [
            f"Əlavə olundu: {self.added}",
            f"Artıq var idi (təkrar): {self.duplicates}",
            f"Süzgəcdən keçmədi: {self.filtered}",
            f"Rədd edildi: {self.rejected_count}",
        ]
        if self.rejected:
            lines += ["", "İlk səhvlər:", *self.rejected[:10]]
        return "\n".join(lines)


def resolve_themes(text: str) -> list[str]:
    """Turn 'Vilka, pin' into theme keys. Raises ValueError for an unknown name."""
    keys = []
    for part in re.split(r"[,;]", text):
        part = part.strip()
        if not part:
            continue
        key = _THEME_LOOKUP.get(part.casefold())
        if key is None:
            raise ValueError(f"Naməlum mövzu: {part!r}")
        keys.append(key)
    return keys


def resolve_level(text: str) -> int:
    """1/2/3 or Asan/Orta/Çətin. Empty means the middle level."""
    text = text.strip()
    if not text:
        return 2
    if text.isdigit():
        return int(text)
    for number, name in LEVELS.items():
        if name.casefold() == text.casefold():
            return number
    raise ValueError(f"Naməlum çətinlik: {text!r}")


def level_from_rating(rating: int) -> int:
    """Lichess rating to our three levels."""
    if rating < 1500:
        return 1
    if rating < 2000:
        return 2
    return 3


def parse_moves(fen: str, text: str) -> list[str]:
    """Read SAN or UCI moves (move numbers allowed) and return them as UCI."""
    try:
        board = chess.Board(fen)
    except ValueError as error:
        raise ValueError(f"Yanlış FEN: {fen!r}") from error
    result = []
    for token in text.split():
        token = MOVE_NUMBER.sub("", token).rstrip("!?")
        if not token:
            continue
        try:
            if UCI_PATTERN.match(token):
                move = board.parse_uci(token)
            else:
                move = board.parse_san(token)
        except ValueError as error:
            raise ValueError(f"Yanlış və ya qeyri-qanuni gediş: {token!r}") from error
        result.append(move.uci())
        board.push(move)
    return result


def _clean(value: str | None) -> str:
    value = (value or "").strip()
    return "" if value == "?" else value


def parse_text_lines(lines: Iterable[str], report: TacticImportReport) -> Iterator[TacticPosition]:
    """Lines of 'FEN | solution | themes | level | title'."""
    for number, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            parts = [part.strip() for part in line.split("|")]
            if len(parts) < 2:
                raise ValueError("FEN və həll lazımdır: FEN | həll | mövzular | çətinlik | ad")
            parts += [""] * (5 - len(parts))
            fen, moves, themes, level, title = parts[:5]
            position = TacticPosition(
                fen=fen,
                solution=parse_moves(fen, moves),
                themes=resolve_themes(themes),
                level=resolve_level(level),
                title=title,
                source="Mətn importu",
            )
        except ValueError as error:
            report.reject(f"Sətir {number}: {error}")
            continue
        yield position


def parse_pgn(handle: TextIO, report: TacticImportReport) -> Iterator[TacticPosition]:
    """Every game with a FEN header is a position; its main line is the solution."""
    number = 0
    while True:
        game = chess.pgn.read_game(handle)
        if game is None:
            break
        number += 1
        headers = game.headers
        try:
            if game.errors:
                raise ValueError(f"PGN oxunmadı: {game.errors[0]}")
            fen = headers.get("FEN")
            if not fen:
                raise ValueError("FEN başlığı yoxdur (həll mövqedən başlamalıdır)")
            position = TacticPosition(
                fen=fen,
                solution=[move.uci() for move in game.mainline_moves()],
                themes=resolve_themes(headers.get("Themes", "")),
                level=resolve_level(headers.get("Level", "")),
                title=_clean(headers.get("Event")),
                source=_clean(headers.get("Site")) or "PGN importu",
            )
        except ValueError as error:
            report.reject(f"PGN #{number}: {error}")
            continue
        yield position


def parse_lichess_csv(
    handle: TextIO,
    report: TacticImportReport,
    limit_per_theme: int | None = None,
    min_rating: int | None = None,
    max_rating: int | None = None,
) -> Iterator[TacticPosition]:
    """Read the lichess puzzle database. Stops early once every theme has enough puzzles."""
    reader = csv.DictReader(handle)
    missing = {"PuzzleId", "FEN", "Moves", "Rating", "Themes"} - set(reader.fieldnames or [])
    if missing:
        raise ValueError("CSV-də sütun yoxdur: " + ", ".join(sorted(missing)))

    taken = dict.fromkeys(set(LICHESS_THEMES.values()), 0)
    for number, row in enumerate(reader, start=2):
        if limit_per_theme is not None and all(c >= limit_per_theme for c in taken.values()):
            break
        try:
            rating = int(row["Rating"])
        except (TypeError, ValueError):
            report.reject(f"CSV sətir {number}: yanlış reytinq")
            continue
        if (min_rating is not None and rating < min_rating) or (
            max_rating is not None and rating > max_rating
        ):
            report.filtered += 1
            continue

        raw_themes = (row.get("Themes") or "").split()
        themes = list(dict.fromkeys(LICHESS_THEMES[t] for t in raw_themes if t in LICHESS_THEMES))
        if not themes or (
            limit_per_theme is not None and all(taken[t] >= limit_per_theme for t in themes)
        ):
            report.filtered += 1
            continue

        try:
            moves = (row.get("Moves") or "").split()
            if len(moves) < 2:
                raise ValueError("həll çox qısadır")
            board = chess.Board(row.get("FEN") or "")
            board.push_uci(moves[0])  # lichess: the first move is the opponent's
            position = TacticPosition(
                fen=board.fen(),
                solution=moves[1:],
                themes=themes,
                level=level_from_rating(rating),
                title=f"Lichess {row['PuzzleId']}",
                source="lichess.org puzzle database",
                comment=f"Reytinq: {rating}",
            )
        except ValueError as error:
            report.reject(f"CSV sətir {number}: {error}")
            continue
        for theme in themes:
            taken[theme] += 1
        yield position


def _flush(repository: TacticRepository, batch: list[TacticPosition], report) -> None:
    if batch:
        added, skipped = repository.add_many(batch)
        report.added += added
        report.duplicates += skipped
        batch.clear()


def import_file(
    repository: TacticRepository,
    path: Path | str,
    limit_per_theme: int | None = None,
    min_rating: int | None = None,
    max_rating: int | None = None,
) -> TacticImportReport:
    """Import a .txt/.fen, .pgn or lichess .csv file. The CSV options only affect .csv."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Dəstəklənməyən format: {suffix or path.name}")

    report = TacticImportReport()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        if suffix == ".pgn":
            positions = parse_pgn(handle, report)
        elif suffix == ".csv":
            positions = parse_lichess_csv(handle, report, limit_per_theme, min_rating, max_rating)
        else:
            positions = parse_text_lines(handle, report)

        batch: list[TacticPosition] = []
        for position in positions:
            batch.append(position)
            if len(batch) >= BATCH:
                _flush(repository, batch, report)
        _flush(repository, batch, report)
    return report
