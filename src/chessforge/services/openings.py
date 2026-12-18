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
