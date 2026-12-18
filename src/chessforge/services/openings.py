"""Application service for working with openings. The UI talks to this, not to the database."""

from chessforge.domain.models import Opening
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import italian_game


class OpeningService:
    def __init__(self, repository: OpeningRepository) -> None:
        self._repository = repository

    def ensure_samples(self) -> None:
        """Put the sample opening in an empty database so the app has something to show."""
        if not self._repository.list_names():
            self._repository.save(italian_game())

    def list_names(self) -> list[str]:
        return self._repository.list_names()

    def get_opening(self, name: str) -> Opening | None:
        return self._repository.get(name)
