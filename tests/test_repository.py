from chessforge.domain.models import Opening, Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.modules.sample_openings import italian_game


def test_save_and_load_roundtrip():
    repo = OpeningRepository()
    original = italian_game()
    repo.save(original)
    assert repo.get("İtalyan oyunu") == original


def test_get_missing_returns_none():
    assert OpeningRepository().get("Yoxdur") is None


def test_saving_same_name_replaces():
    repo = OpeningRepository()
    repo.save(italian_game())
    smaller = Opening(name="İtalyan oyunu", color="white", eco="C50", idea="Yeni ideya")
    smaller.add_variation(Variation(name="Yalnız bir xətt", moves=["e4", "e5"]))
    repo.save(smaller)

    assert repo.list_names() == ["İtalyan oyunu"]
    loaded = repo.get("İtalyan oyunu")
    assert loaded.idea == "Yeni ideya"
    assert len(loaded.variations) == 1


def test_data_survives_new_repository(tmp_path):
    db_file = tmp_path / "sub" / "test.db"
    OpeningRepository(db_file).save(italian_game())
    assert OpeningRepository(db_file).get("İtalyan oyunu") is not None


def test_delete():
    repo = OpeningRepository()
    repo.save(italian_game())
    assert repo.delete("İtalyan oyunu") is True
    assert repo.get("İtalyan oyunu") is None
    assert repo.delete("İtalyan oyunu") is False


def test_list_names_sorted():
    repo = OpeningRepository()
    repo.save(italian_game())
    repo.save(Opening(name="Sicilian Defense", color="black", eco="B20"))
    assert repo.list_names() == ["Sicilian Defense", "İtalyan oyunu"]


def test_move_notes_survive_save_and_load():
    repo = OpeningRepository()
    repo.save(italian_game())
    loaded = repo.get("İtalyan oyunu")
    first_line = loaded.variations[0]
    assert len(first_line.notes) == len(first_line.moves)
    assert "f7" in first_line.notes[4]  # the Bc4 explanation
