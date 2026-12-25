"""Import openings from a JSON repertoire file without overwriting existing work.

Existing openings keep everything they have (including hand-written move notes).
Only lines that are not already there are added.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from chessforge.domain.models import EndgameTopic, ModelGame, Opening, Variation
from chessforge.infrastructure.database import OpeningRepository

# Names used in the PDF that already exist in the app under another name.
ALIASES = {"İtalyan açılışı": "İtalyan oyunu"}


@dataclass
class ImportReport:
    added_openings: list[str] = field(default_factory=list)
    added_variations: int = 0
    skipped_variations: int = 0
    added_sections: int = 0


def default_repertoire_path() -> Path:
    """The content every fresh install starts with."""
    return Path(__file__).resolve().parent.parent / "resources" / "italian_game.json"


def builtin_repertoire_path() -> Path:
    return Path(__file__).resolve().parent.parent / "resources" / "repertoire_20.json"


def load_openings(path: Path) -> list[Opening]:
    """Read a repertoire file. Every line is validated with python-chess on creation."""
    data = json.loads(path.read_text(encoding="utf-8"))
    openings = []
    for item in data["openings"]:
        opening = Opening(
            name=item["name"],
            color=item["color"],
            eco=item.get("eco"),
            idea=item.get("idea", ""),
        )
        for line in item["variations"]:
            extra = {}
            if "notes" in line:
                extra["notes"] = line["notes"]
            if "mistakes" in line:
                extra["mistakes"] = {int(i): n for i, n in line["mistakes"].items()}
            opening.add_variation(
                Variation(
                    name=line["name"], moves=line["moves"], idea=line.get("idea", ""), **extra
                )
            )
        for topic in item.get("endgames", []):
            opening.add_endgame(
                EndgameTopic(
                    title=topic["title"], text=topic.get("text", ""), fen=topic.get("fen", "")
                )
            )
        for game in item.get("games", []):
            opening.add_game(
                ModelGame(
                    title=game["title"],
                    white=game.get("white", ""),
                    black=game.get("black", ""),
                    moves=game["moves"],
                    result=game.get("result", "*"),
                    event=game.get("event", ""),
                    date=game.get("date", ""),
                    summary=game.get("summary", ""),
                    notes=game.get("notes", []),
                )
            )
        openings.append(opening)
    return openings


def same_line(a: list[str], b: list[str]) -> bool:
    """True if one line is the beginning of the other (or they are equal)."""
    shared = min(len(a), len(b))
    return a[:shared] == b[:shared]


def import_openings(repository: OpeningRepository, openings: list[Opening]) -> ImportReport:
    report = ImportReport()
    for incoming in openings:
        name = ALIASES.get(incoming.name, incoming.name)
        if repository.is_opening_dismissed(name):
            report.skipped_variations += len(incoming.variations)
            continue
        dismissed = repository.dismissed_lines(name)
        existing = repository.get(name)

        if existing is None:
            incoming.name = name
            repository.save(incoming)
            report.added_openings.append(name)
            report.added_variations += len(incoming.variations)
            continue

        changed = False
        for variation in incoming.variations:
            if any(same_line(old, variation.moves) for old in dismissed) or any(
                same_line(old.moves, variation.moves) for old in existing.variations
            ):
                report.skipped_variations += 1
                continue
            existing.add_variation(variation)
            report.added_variations += 1
            changed = True
        if not existing.idea and incoming.idea:
            existing.idea = incoming.idea
            changed = True
        known_topics = {topic.title for topic in existing.endgames}
        for topic in incoming.endgames:
            if topic.title not in known_topics:
                existing.add_endgame(topic)
                report.added_sections += 1
                changed = True
        known_games = {game.title for game in existing.games}
        for game in incoming.games:
            if game.title not in known_games:
                existing.add_game(game)
                report.added_sections += 1
                changed = True
        if changed:
            repository.save(existing)
    return report
