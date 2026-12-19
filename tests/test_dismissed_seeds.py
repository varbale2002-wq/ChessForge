import pytest

from chessforge.domain.models import Opening, Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import all_samples
from chessforge.services.openings import OpeningService
from chessforge.services.repertoire_import import import_openings


def seed():
    opening = Opening("Test", "white")
    opening.add_variation(Variation("Bir", ["e4", "e5", "Nf3"]))
    opening.add_variation(Variation("İki", ["d4", "d5", "c4"]))
    return opening


@pytest.fixture
def setup():
    repository = OpeningRepository()
    service = OpeningService(repository)
    import_openings(repository, [seed()])
    return repository, service


def lines(service, name="Test"):
    return [v.moves for v in service.get_opening(name).variations]


def test_deleted_opening_not_restored(setup):
    repository, service = setup
    service.delete_opening("Test")
    import_openings(repository, [seed()])
    assert service.get_opening("Test") is None


def test_renamed_opening_old_name_not_restored(setup):
    repository, service = setup
    opening = service.get_opening("Test")
    opening.name = "Mənim"
    service.save_opening(opening, original_name="Test")
    import_openings(repository, [seed()])
    assert service.list_names() == ["Mənim"]


def test_deleted_variation_not_restored(setup):
    repository, service = setup
    opening = service.get_opening("Test")
    opening.variations = opening.variations[1:]
    service.save_opening(opening)
    import_openings(repository, [seed()])
    assert lines(service) == [["d4", "d5", "c4"]]


def test_diverged_variation_old_line_not_restored(setup):
    repository, service = setup
    opening = service.get_opening("Test")
    opening.variations[0] = Variation("Bir", ["e4", "c5", "Nf3"])
    service.save_opening(opening)
    import_openings(repository, [seed()])
    assert lines(service) == [["e4", "c5", "Nf3"], ["d4", "d5", "c4"]]


def test_extended_variation_is_not_duplicated(setup):
    repository, service = setup
    opening = service.get_opening("Test")
    opening.variations[0] = Variation("Bir", ["e4", "e5", "Nf3", "Nc6"])
    service.save_opening(opening)
    import_openings(repository, [seed()])
    assert len(lines(service)) == 2


def test_deleted_sample_not_restored():
    service = OpeningService(OpeningRepository())
    service.ensure_samples()
    name = all_samples()[0].name
    service.delete_opening(name)
    service.ensure_samples()
    assert name not in service.list_names()


def test_recreated_opening_is_left_alone(setup):
    repository, service = setup
    service.delete_opening("Test")
    service.create_opening("Test", "black")
    import_openings(repository, [seed()])
    assert service.get_opening("Test").variations == []
