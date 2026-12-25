from pathlib import Path

from chessforge.services.repertoire_import import load_openings

PATH = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "chessforge"
    / "resources"
    / "italian_game.json"
)


def test_italian_content_loads():
    openings = load_openings(PATH)
    assert len(openings) == 1
    italian = openings[0]
    assert italian.color == "white" and italian.eco == "C50"
    assert len(italian.variations) >= 15
    assert len(italian.endgames) >= 6
    assert len(italian.games) == 8
    names = [variation.name for variation in italian.variations]
    assert len(names) == len(set(names))
    assert all(sum(1 for note in v.notes if note) >= 3 for v in italian.variations)
    assert all(game.result in ("1-0", "0-1", "1/2-1/2") for game in italian.games)
    assert all(topic.fen for topic in italian.endgames[:4])
