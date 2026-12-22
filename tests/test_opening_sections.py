import json

import pytest

from chessforge.domain.models import EndgameTopic, ModelGame, Opening, Variation
from chessforge.infrastructure.database import OpeningRepository
from chessforge.services.openings import OpeningService
from chessforge.services.repertoire_import import load_openings

LINE = ["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5"]
KINGS_FEN = "8/8/8/8/8/8/4P3/4K2k w - - 0 1"


def make_opening() -> Opening:
    opening = Opening(name="Italian Game", color="white", eco="C50", idea="idea")
    opening.add_variation(Variation(name="Main", moves=LINE[:5]))
    opening.add_endgame(EndgameTopic("Passed pawn", "support it from behind", KINGS_FEN))
    opening.add_game(
        ModelGame(
            title="Game one",
            white="A",
            black="B",
            moves=LINE,
            result="1/2-1/2",
            event="Cup",
            date="2021-04-29",
            summary="short summary",
            notes=["n1", "n2"],
        )
    )
    return opening


def test_model_game_rules():
    game = ModelGame(title="G", white="A", black="B", moves=LINE, notes=["x"])
    assert len(game.notes) == len(LINE)
    variation = game.as_variation()
    assert variation.moves == LINE and variation.notes[0] == "x"
    with pytest.raises(ValueError):
        ModelGame(title="G", white="A", black="B", moves=["e4", "e4"])
    with pytest.raises(ValueError):
        ModelGame(title="G", white="A", black="B", moves=LINE, result="2-0")
    with pytest.raises(ValueError):
        ModelGame(title="  ", white="A", black="B", moves=LINE)


def test_endgame_topic_rules():
    with pytest.raises(ValueError):
        EndgameTopic("")
    with pytest.raises(ValueError):
        EndgameTopic("T", fen="not a fen")
    assert EndgameTopic("T").fen == ""


def test_repository_round_trip():
    repository = OpeningRepository()
    repository.save(make_opening())
    loaded = repository.get("Italian Game")
    assert [t.title for t in loaded.endgames] == ["Passed pawn"]
    assert loaded.endgames[0].fen == KINGS_FEN
    game = loaded.games[0]
    assert (game.white, game.black, game.result, game.event) == ("A", "B", "1/2-1/2", "Cup")
    assert game.moves == LINE and game.notes[:2] == ["n1", "n2"]
    assert game.summary == "short summary" and game.date == "2021-04-29"


def test_delete_removes_sections():
    repository = OpeningRepository()
    repository.save(make_opening())
    repository.clear_all()
    assert repository.list_names() == []


def test_json_import_reads_sections(tmp_path):
    data = {
        "openings": [
            {
                "name": "X",
                "color": "white",
                "variations": [{"name": "v", "moves": ["e4"]}],
                "endgames": [{"title": "T", "text": "body"}],
                "games": [
                    {
                        "title": "G",
                        "white": "A",
                        "black": "B",
                        "result": "1-0",
                        "moves": ["e4", "e5"],
                        "notes": ["", "n"],
                        "summary": "s",
                    }
                ],
            }
        ]
    }
    path = tmp_path / "r.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    opening = load_openings(path)[0]
    assert opening.endgames[0].text == "body"
    assert opening.games[0].notes == ["", "n"] and opening.games[0].result == "1-0"


def test_export_then_load_keeps_sections(tmp_path):
    service = OpeningService(OpeningRepository())
    service.replace_all([make_opening()], dismiss_names=[])
    path = tmp_path / "backup.json"
    assert service.export_all(path) == 1
    loaded = load_openings(path)[0]
    assert len(loaded.endgames) == 1 and len(loaded.games) == 1
    assert loaded.games[0].moves == LINE
