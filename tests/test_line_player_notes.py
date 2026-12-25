from chessforge.app.line_player import explanation_html
from chessforge.domain.models import Variation


def test_unannotated_move_in_an_annotated_line_is_short():
    variation = Variation(
        name="V", moves=["e4", "e5", "Nf3"], idea="the plan", notes=["first move note"]
    )
    html = explanation_html(variation, 2)
    assert "ayrıca şərh yoxdur" in html
    assert "Xəttin ideyası" not in html
    assert "first move note" in explanation_html(variation, 1)


def test_line_without_any_notes_keeps_the_old_message():
    variation = Variation(name="V", moves=["e4", "e5"], idea="the plan")
    html = explanation_html(variation, 1)
    assert "izah hələ yazılmayıb" in html
    assert "Xəttin ideyası" in html
