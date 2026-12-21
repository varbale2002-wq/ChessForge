import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from chessforge.app.icons import ICON_FOR_SECTION, SHAPES, section_icon


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_every_section_has_a_known_shape():
    assert all(shape in SHAPES for shape in ICON_FOR_SECTION.values())


def test_section_icon(app):
    for title in ICON_FOR_SECTION:
        assert not section_icon(title).isNull()
    assert section_icon("Naməlum").isNull()
