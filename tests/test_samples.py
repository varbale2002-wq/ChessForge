from chessforge.modules.sample_openings import all_samples


def test_every_sample_move_has_an_explanation():
    for opening in all_samples():
        for variation in opening.variations:
            assert all(variation.notes), f"{opening.name} / {variation.name} has empty notes"


def test_sample_opening_names_are_unique():
    names = [opening.name for opening in all_samples()]
    assert len(names) == len(set(names))


def test_french_defense_is_a_black_opening():
    french = next(o for o in all_samples() if o.name == "Fransız müdafiəsi")
    assert french.color == "black"
    assert len(french.variations) == 3


def test_french_keeps_both_advance_lines():
    french = next(o for o in all_samples() if o.name == "Fransız müdafiəsi")
    names = [variation.name for variation in french.variations]
    assert "Advance variantı" in names
    assert "Advance: 6.a3 c4 xətti" in names
