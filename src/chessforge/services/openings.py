"""Application service for working with openings. The UI talks to this, not to the database."""

import json
from pathlib import Path

from chessforge.domain.models import Opening
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import all_samples
from chessforge.services.repertoire_import import (
    ImportReport,
    default_repertoire_path,
    import_openings,
    load_openings,
    same_line,
)


class OpeningService:
    def __init__(self, repository: OpeningRepository) -> None:
        self._repository = repository

    def ensure_samples(self) -> None:
        """Add sample openings that are missing, so the app always has something to show."""
        existing = set(self._repository.list_names())
        for opening in all_samples():
            if opening.name not in existing and not self._repository.is_opening_dismissed(
                opening.name
            ):
                self._repository.save(opening)

    def list_names(self) -> list[str]:
        return self._repository.list_names()

    def get_opening(self, name: str) -> Opening | None:
        return self._repository.get(name)

    def import_repertoire(self, path: Path) -> ImportReport:
        """Add openings and lines from a repertoire file; existing work is never overwritten."""
        return import_openings(self._repository, load_openings(path))

    def create_opening(
        self, name: str, color: str, eco: str | None = None, idea: str = ""
    ) -> Opening:
        """Create and store a new empty opening. Raises ValueError if the name is taken."""
        name = name.strip()
        if self._repository.get(name) is not None:
            raise ValueError(f"Bu adda açılış artıq var: {name}")
        opening = Opening(name=name, color=color, eco=eco, idea=idea)
        self._repository.save(opening)
        return opening

    def save_opening(self, opening: Opening, original_name: str | None = None) -> None:
        """Save an edited opening. Pass original_name when the opening was renamed."""
        renamed = original_name is not None and original_name != opening.name
        if renamed and self._repository.get(opening.name) is not None:
            raise ValueError(f"Bu adda açılış artıq var: {opening.name}")
        before = self._repository.get(original_name or opening.name)
        self._repository.save(opening)
        if renamed:
            self._repository.delete(original_name)
            self._repository.dismiss(original_name)
        elif before is not None:
            for old in before.variations:
                if not any(same_line(old.moves, new.moves) for new in opening.variations):
                    self._repository.dismiss(opening.name, old.moves)

    def delete_opening(self, name: str) -> bool:
        deleted = self._repository.delete(name)
        if deleted:
            self._repository.dismiss(name)
        return deleted

    def export_all(self, path: Path) -> int:
        """Write every opening (with notes and mistakes) to a JSON file. Returns the count."""
        items = []
        for name in self._repository.list_names():
            opening = self._repository.get(name)
            items.append(
                {
                    "name": opening.name,
                    "color": opening.color,
                    "eco": opening.eco,
                    "idea": opening.idea,
                    "endgames": [
                        {"title": t.title, "text": t.text, "fen": t.fen}
                        for t in opening.endgames
                    ],
                    "games": [
                        {
                            "title": g.title,
                            "white": g.white,
                            "black": g.black,
                            "event": g.event,
                            "date": g.date,
                            "result": g.result,
                            "summary": g.summary,
                            "moves": g.moves,
                            "notes": g.notes,
                        }
                        for g in opening.games
                    ],
                    "variations": [
                        {
                            "name": v.name,
                            "moves": v.moves,
                            "idea": v.idea,
                            "notes": v.notes,
                            "mistakes": {str(i): n for i, n in v.mistakes.items()},
                        }
                        for v in opening.variations
                    ],
                }
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"source": "backup", "openings": items}
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return len(items)

    def replace_all(self, openings: list[Opening], dismiss_names: list[str]) -> int:
        """Delete everything and store `openings`. Names in `dismiss_names` never come back."""
        self._repository.clear_all()
        for opening in openings:
            self._repository.save(opening)
        keep = {opening.name for opening in openings}
        for name in dismiss_names:
            if name not in keep:
                self._repository.dismiss(name)
        return len(openings)

    def install_default_content(self) -> ImportReport | None:
        """Add the built-in content (the Italian Game) without touching the user's work."""
        path = default_repertoire_path()
        if not path.exists():
            return None
        return self.import_repertoire(path)
