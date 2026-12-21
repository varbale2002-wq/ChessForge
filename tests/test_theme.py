import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import qInstallMessageHandler
from PySide6.QtWidgets import QApplication

from chessforge.app.theme import APP_STYLE


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_all_placeholders_are_replaced():
    assert "@" not in APP_STYLE
    assert "#739552" in APP_STYLE


def test_stylesheet_parses_without_warnings(app):
    messages = []
    previous = qInstallMessageHandler(lambda mode, context, text: messages.append(text))
    try:
        app.setStyleSheet(APP_STYLE)
    finally:
        qInstallMessageHandler(previous)
        app.setStyleSheet("")
    assert not [m for m in messages if "parse" in m.lower()], messages
