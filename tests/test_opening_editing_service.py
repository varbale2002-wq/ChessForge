import pytest

from chessforge.domain.models import Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService


@pytest.fixture
def service():
    return OpeningService(OpeningRepository())


def test_create_opening_is_stored(service):
    service.create_opening("Mənim açılışım", "white", eco="C50", idea="Plan")
    stored = service.get_opening("Mənim açılışım")
    assert stored is not None
    assert stored.color == "white"
    assert stored.eco == "C50"
    assert stored.idea == "Plan"


def test_create_duplicate_name_rejected(service):
    service.create_opening("A", "white")
    with pytest.raises(ValueError):
        service.create_opening("A", "black")


def test_create_invalid_color_rejected(service):
    with pytest.raises(ValueError):
        service.create_opening("B", "red")


def test_save_opening_keeps_variation_and_notes(service):
    opening = service.create_opening("A", "white")
    opening.add_variation(
        Variation("Xətt 1", ["e4", "e5"], idea="İdeya", notes=["Mərkəz", "Cavab"])
    )
    service.save_opening(opening)
    stored = service.get_opening("A")
    assert stored.variations[0].notes == ["Mərkəz", "Cavab"]
    assert stored.variations[0].idea == "İdeya"


def test_rename_removes_old_name(service):
    opening = service.create_opening("Köhnə", "white")
    opening.name = "Yeni"
    service.save_opening(opening, original_name="Köhnə")
    assert service.list_names() == ["Yeni"]


def test_rename_to_existing_name_rejected(service):
    service.create_opening("A", "white")
    other = service.create_opening("B", "white")
    other.name = "A"
    with pytest.raises(ValueError):
        service.save_opening(other, original_name="B")
    assert sorted(service.list_names()) == ["A", "B"]


def test_delete_opening(service):
    service.create_opening("A", "white")
    assert service.delete_opening("A") is True
    assert service.delete_opening("A") is False
    assert service.list_names() == []
