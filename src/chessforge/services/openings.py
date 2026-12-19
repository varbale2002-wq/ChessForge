"""Application service for working with openings. The UI talks to this, not to the database."""

from pathlib import Path

from chessforge.domain.models import Opening
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import all_samples
from chessforge.services.repertoire_import import ImportReport, import_openings, load_openings


class OpeningService:
    def __init__(self, repository: OpeningRepository) -> None:
        self._repository = repository

    def ensure_samples(self) -> None:
        """Add sample openings that are missing, so the app always has something to show."""
        existing = set(self._repository.list_names())
        for opening in all_samples():
            if opening.name not in existing:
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
        if original_name is not None and original_name != opening.name:
            if self._repository.get(opening.name) is not None:
                raise ValueError(f"Bu adda açılış artıq var: {opening.name}")
            self._repository.save(opening)
            self._repository.delete(original_name)
        else:
            self._repository.save(opening)

    def delete_opening(self, name: str) -> bool:
        return self._repository.delete(name)
