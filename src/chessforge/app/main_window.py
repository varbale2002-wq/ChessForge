"""Main window: a sidebar on the left and the pages on the right."""

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QSplitter,
    QStackedWidget,
    QTextBrowser,
    QWidget,
)

from chessforge.domain.models import Opening
from chessforge.domain.rules import format_moves
from chessforge.services.openings import OpeningService


def opening_to_html(opening: Opening) -> str:
    """Turn an opening into HTML, with the idea shown before the moves."""
    color = "Ağ" if opening.color == "white" else "Qara"
    parts = [
        f"<h2>{escape(opening.name)}</h2>",
        f"<p><b>ECO:</b> {escape(opening.eco or '-')} &nbsp; <b>Rəng:</b> {color}</p>",
        "<h3>Əsas ideya</h3>",
        f"<p>{escape(opening.idea)}</p>",
        "<h3>Variantlar</h3>",
    ]
    for variation in opening.variations:
        parts.append(f"<h4>{escape(variation.name)}</h4>")
        parts.append(f"<p><code>{escape(format_moves(variation.moves))}</code></p>")
        parts.append(f"<p><i>{escape(variation.idea)}</i></p>")
    return "\n".join(parts)


class PlaceholderPage(QLabel):
    """Temporary page for sections we have not built yet."""

    def __init__(self, title: str) -> None:
        super().__init__(f"{title}\n\nTezliklə...")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)


class OpeningsPage(QWidget):
    def __init__(self, service: OpeningService) -> None:
        super().__init__()
        self._service = service

        self._list = QListWidget()
        self._details = QTextBrowser()
        self._list.addItems(service.list_names())
        self._list.currentTextChanged.connect(self._show_opening)

        splitter = QSplitter()
        splitter.addWidget(self._list)
        splitter.addWidget(self._details)
        splitter.setStretchFactor(1, 1)

        layout = QHBoxLayout(self)
        layout.addWidget(splitter)

        if self._list.count() > 0:
            self._list.setCurrentRow(0)

    def _show_opening(self, name: str) -> None:
        opening = self._service.get_opening(name)
        if opening is None:
            self._details.setHtml("<p>Açılış tapılmadı.</p>")
        else:
            self._details.setHtml(opening_to_html(opening))


class MainWindow(QMainWindow):
    def __init__(self, opening_service: OpeningService) -> None:
        super().__init__()
        self.setWindowTitle("ChessForge")
        self.resize(1000, 650)

        self._sidebar = QListWidget()
        self._sidebar.setFixedWidth(180)
        self._pages = QStackedWidget()

        sections: list[tuple[str, QWidget]] = [
            ("Dashboard", PlaceholderPage("Dashboard")),
            ("Açılışlar", OpeningsPage(opening_service)),
            ("Təlim", PlaceholderPage("Təlim")),
            ("Analiz", PlaceholderPage("Analiz")),
        ]
        for title, page in sections:
            self._sidebar.addItem(title)
            self._pages.addWidget(page)

        self._sidebar.currentRowChanged.connect(self._pages.setCurrentIndex)
        self._sidebar.setCurrentRow(1)  # start on "Açılışlar"

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.addWidget(self._sidebar)
        layout.addWidget(self._pages, stretch=1)
        self.setCentralWidget(central)
