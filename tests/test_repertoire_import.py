from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService
from chessforge.services.repertoire_import import (
    builtin_repertoire_path,
    import_openings,
    load_openings,
)


def test_builtin_file_has_20_openings_and_60_lines():
    openings = load_openings(builtin_repertoire_path())
    assert len(openings) == 20
    assert sum(len(o.variations) for o in openings) == 60
    assert sum(o.color == "white" for o in openings) == 10


def test_import_into_empty_database():
    repo = OpeningRepository()
    report = import_openings(repo, load_openings(builtin_repertoire_path()))
    assert len(report.added_openings) == 20
    assert report.added_variations == 60
    assert "İtalyan oyunu" in repo.list_names()
    assert "İtalyan açılışı" not in repo.list_names()


def test_import_keeps_existing_italian_and_french_work():
    repo = OpeningRepository()
    service = OpeningService(repo)
    service.ensure_samples()

    report = service.import_repertoire(builtin_repertoire_path())

    assert len(report.added_openings) == 18
    assert report.skipped_variations == 4  # 3 Italian lines + the French Advance line
    assert len(repo.list_names()) == 20

    italian = repo.get("İtalyan oyunu")
    assert len(italian.variations) == 3
    assert "f7" in italian.variations[0].notes[4]  # hand-written note is still there

    french = repo.get("Fransız müdafiəsi")
    names = [v.name for v in french.variations]
    assert "Advance variantı" in names
    assert "Advance: 6.a3 c4 xətti" in names
    assert "Mübadilə variantı" in names
    assert "Tarrasch variantı" in names


def test_importing_twice_changes_nothing():
    repo = OpeningRepository()
    service = OpeningService(repo)
    service.ensure_samples()
    service.import_repertoire(builtin_repertoire_path())
    second = service.import_repertoire(builtin_repertoire_path())
    assert second.added_openings == []
    assert second.added_variations == 0
