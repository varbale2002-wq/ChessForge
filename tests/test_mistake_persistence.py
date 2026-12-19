import sqlite3

from chessforge.app.training_page import feedback_html
from chessforge.domain.models import Opening, Variation
from chessforge.domain.training import TrainingResult
from chessforge.infrastructure.database import OpeningRepository


def make_opening():
    opening = Opening("A", "white")
    opening.add_variation(
        Variation(
            "Xətt",
            ["e4", "e5", "Nf3"],
            mistakes={2: {"d4": "Mərkəzi tələsik açır.", "Bc4": "Atın inkişafı vacibdir."}},
        )
    )
    return opening


def test_mistakes_survive_save_and_load():
    repository = OpeningRepository()
    repository.save(make_opening())
    stored = repository.get("A").variations[0]
    assert stored.mistakes == {
        2: {"d4": "Mərkəzi tələsik açır.", "Bc4": "Atın inkişafı vacibdir."}
    }


def test_mistake_keys_are_ints_after_load():
    repository = OpeningRepository()
    repository.save(make_opening())
    assert list(repository.get("A").variations[0].mistakes) == [2]


def test_variation_without_mistakes_roundtrips():
    repository = OpeningRepository()
    opening = Opening("B", "black")
    opening.add_variation(Variation("Xətt", ["e4", "e5"]))
    repository.save(opening)
    assert repository.get("B").variations[0].mistakes == {}


def test_old_database_gets_the_new_column(tmp_path):
    path = tmp_path / "old.db"
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE openings (
            id INTEGER PRIMARY KEY, name VARCHAR(200) UNIQUE NOT NULL,
            color VARCHAR(5) NOT NULL, eco VARCHAR(3), idea TEXT NOT NULL
        );
        CREATE TABLE variations (
            id INTEGER PRIMARY KEY, opening_id INTEGER NOT NULL, position INTEGER NOT NULL,
            name VARCHAR(200) NOT NULL, moves TEXT NOT NULL, idea TEXT NOT NULL,
            notes TEXT NOT NULL
        );
        INSERT INTO openings VALUES (1, 'A', 'white', 'C50', 'plan');
        INSERT INTO variations VALUES (1, 1, 0, 'L', 'e4 e5', 'fikir', '["x", "y"]');
        """
    )
    connection.commit()
    connection.close()

    repository = OpeningRepository(path)
    stored = repository.get("A").variations[0]
    assert stored.notes == ["x", "y"]
    assert stored.mistakes == {}
    repository.save(make_opening())  # the new column is writable
    assert repository.get("A").variations[0].mistakes


def test_feedback_shows_mistake_note():
    variation = Variation("L", ["e4"])
    result = TrainingResult("wrong", "d4", "e4", "", "Mərkəzi tələsik açır.")
    html = feedback_html(result, variation)
    assert "Niyə səhvdir" in html
    assert "Mərkəzi tələsik açır." in html


def test_feedback_without_mistake_note_has_no_why_section():
    variation = Variation("L", ["e4"])
    result = TrainingResult("wrong", "d4", "e4", "")
    assert "Niyə səhvdir" not in feedback_html(result, variation)
