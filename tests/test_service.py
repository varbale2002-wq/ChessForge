from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


def test_empty_database_gets_sample_openings():
    service = OpeningService(OpeningRepository())
    assert service.list_names() == []
    service.ensure_samples()
    assert service.list_names() == ["Fransız müdafiəsi", "İtalyan oyunu"]


def test_ensure_samples_does_not_duplicate():
    service = OpeningService(OpeningRepository())
    service.ensure_samples()
    service.ensure_samples()
    assert len(service.list_names()) == 2


def test_get_opening_returns_none_for_unknown_name():
    service = OpeningService(OpeningRepository())
    assert service.get_opening("Yoxdur") is None
