import pytest

from chessforge.domain.models import Game, Opening, Player, Variation


def test_player_strips_name():
    assert Player(name="  Magnus  ").name == "Magnus"


def test_player_empty_name_rejected():
    with pytest.raises(ValueError):
        Player(name="   ")


@pytest.mark.parametrize("rating", [-1, 4001])
def test_player_rating_out_of_range(rating):
    with pytest.raises(ValueError):
        Player(name="Test", rating=rating)


def test_game_default_result_is_ongoing():
    game = Game(white=Player("A"), black=Player("B"))
    assert game.result == "*"


def test_game_invalid_result_rejected():
    with pytest.raises(ValueError):
        Game(white=Player("A"), black=Player("B"), result="2-0")


def test_opening_invalid_color_rejected():
    with pytest.raises(ValueError):
        Opening(name="Italian Game", color="red")


@pytest.mark.parametrize("eco", ["Z99", "C5", "c50", "C500"])
def test_opening_invalid_eco_rejected(eco):
    with pytest.raises(ValueError):
        Opening(name="Italian Game", color="white", eco=eco)


def test_opening_keeps_idea_and_variations():
    opening = Opening(
        name="Italian Game",
        color="white",
        eco="C50",
        idea="Develop quickly and aim at f7.",
    )
    opening.add_variation(
        Variation(
            name="Giuoco Piano",
            moves=["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5"],
            idea="Both sides develop; White prepares c3 and d4.",
        )
    )
    assert len(opening.variations) == 1
    assert opening.variations[0].idea.startswith("Both sides")


def test_variation_needs_moves():
    with pytest.raises(ValueError):
        Variation(name="Empty", moves=[])


def test_variation_with_illegal_move_rejected():
    with pytest.raises(ValueError):
        Variation(name="Broken", moves=["e4", "e5", "Qh9"])


def test_variation_knows_final_position():
    variation = Variation(name="Open Game", moves=["e4", "e5"])
    assert variation.final_fen == (
        "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2"
    )


def test_variation_notes_are_padded_to_move_count():
    variation = Variation(name="Short", moves=["e4", "e5", "Nf3"], notes=["Mərkəz"])
    assert variation.notes == ["Mərkəz", "", ""]


def test_variation_without_notes_gets_empty_notes():
    variation = Variation(name="Plain", moves=["e4", "e5"])
    assert variation.notes == ["", ""]


def test_variation_with_too_many_notes_rejected():
    with pytest.raises(ValueError):
        Variation(name="Bad", moves=["e4"], notes=["a", "b"])
