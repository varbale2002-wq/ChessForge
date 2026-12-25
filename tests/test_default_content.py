from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService

NAME = "İtalyan oyunu (Italian Game)"


def make_service() -> OpeningService:
    return OpeningService(OpeningRepository())


def test_fresh_install_gets_only_the_italian_game():
    service = make_service()
    service.install_default_content()
    assert service.list_names() == [NAME]
    opening = service.get_opening(NAME)
    assert len(opening.variations) == 18
    assert len(opening.endgames) == 8
    assert len(opening.games) == 8


def test_installing_twice_changes_nothing():
    service = make_service()
    service.install_default_content()
    service.install_default_content()
    opening = service.get_opening(NAME)
    assert len(opening.variations) == 18
    assert len(opening.endgames) == 8
    assert len(opening.games) == 8


def test_update_adds_missing_sections_but_keeps_user_edits():
    service = make_service()
    service.install_default_content()
    opening = service.get_opening(NAME)
    opening.idea = "my own idea"
    del opening.games[3:]
    del opening.endgames[2:]
    service.save_opening(opening)

    report = service.install_default_content()

    updated = service.get_opening(NAME)
    assert updated.idea == "my own idea"
    assert len(updated.games) == 8
    assert len(updated.endgames) == 8
    assert report.added_sections == 11
