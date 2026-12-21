"""Main window: a sidebar on the left and the pages on the right."""

from html import escape

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QSplitter,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.analysis_page import AnalysisPage
from chessforge.app.free_board_page import FreeBoardPage
from chessforge.app.icons import section_icon
from chessforge.app.line_player import LinePlayer
from chessforge.app.opening_editor import OpeningEditorPage
from chessforge.app.tactics_page import TacticsPage
from chessforge.app.theme import APP_STYLE
from chessforge.app.training_page import TrainingPage
from chessforge.domain.models import Opening
from chessforge.domain.rules import format_moves
from chessforge.infrastructure.tactics_db import TacticRepository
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
        self._opening: Opening | None = None

        self._openings_list = QListWidget()
        self._variations_list = QListWidget()
        self._player = LinePlayer()
        self._details = QTextBrowser()

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(QLabel("Açılışlar"))
        left_layout.addWidget(self._openings_list, stretch=1)
        left_layout.addWidget(QLabel("Variantlar"))
        left_layout.addWidget(self._variations_list, stretch=1)

        splitter = QSplitter()
        splitter.addWidget(left)
        splitter.addWidget(self._player)
        splitter.addWidget(self._details)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 6)
        splitter.setStretchFactor(2, 2)
        splitter.setSizes([200, 850, 300])

        layout = QHBoxLayout(self)
        layout.addWidget(splitter)

        self._openings_list.currentTextChanged.connect(self._show_opening)
        self._variations_list.currentRowChanged.connect(self._show_variation)

        self._openings_list.addItems(service.list_names())
        if self._openings_list.count() > 0:
            self._openings_list.setCurrentRow(0)

    def reload(self) -> None:
        """Re-read the openings from the database and keep the current selection."""
        name = self._opening.name if self._opening else None
        row = self._variations_list.currentRow()
        self._openings_list.blockSignals(True)
        self._openings_list.clear()
        self._openings_list.addItems(self._service.list_names())
        self._openings_list.blockSignals(False)

        names = [self._openings_list.item(i).text() for i in range(self._openings_list.count())]
        if not names:
            self._show_opening("")
            return
        self._openings_list.setCurrentRow(names.index(name) if name in names else 0)
        if 0 <= row < self._variations_list.count():
            self._variations_list.setCurrentRow(row)

    def _show_opening(self, name: str) -> None:
        self._opening = self._service.get_opening(name)
        self._variations_list.clear()
        self._player.clear()

        if self._opening is None:
            self._details.setHtml("<p>Açılış tapılmadı.</p>")
            return

        self._details.setHtml(opening_to_html(self._opening))
        self._variations_list.addItems([v.name for v in self._opening.variations])
        if self._variations_list.count() > 0:
            self._variations_list.setCurrentRow(0)

    def _show_variation(self, row: int) -> None:
        if self._opening is None or not 0 <= row < len(self._opening.variations):
            return
        self._player.set_variation(
            self._opening.variations[row],
            flipped=self._opening.color == "black",
        )


class MainWindow(QMainWindow):
    def __init__(
        self,
        opening_service: OpeningService,
        tactic_repository: TacticRepository | None = None,
    ) -> None:
        super().__init__()
        self.setWindowTitle("ChessForge")
        self.resize(1500, 850)
        self.setStyleSheet(APP_STYLE)

        self._sidebar = QListWidget()
        self._sidebar.setObjectName("sidebar")
        self._sidebar.setFixedWidth(200)
        self._sidebar.setIconSize(QSize(22, 22))
        self._pages = QStackedWidget()

        self._openings_page = OpeningsPage(opening_service)
        self._editor_page = OpeningEditorPage(opening_service)
        self._training_page = TrainingPage(opening_service)
        self._tactics_page = TacticsPage(tactic_repository or TacticRepository())
        self._free_board_page = FreeBoardPage()
        self._analysis_page = AnalysisPage()
        self._editor_page.opening_changed.connect(self._openings_page.reload)
        self._editor_page.opening_changed.connect(self._training_page.reload)

        sections: list[tuple[str, QWidget]] = [
            ("Dashboard", self._free_board_page),
            ("Açılışlar", self._openings_page),
            ("Redaktor", self._editor_page),
            ("Təlim", self._training_page),
            ("Taktika", self._tactics_page),
            ("Analiz", self._analysis_page),
        ]
        for title, page in sections:
            self._sidebar.addItem(QListWidgetItem(section_icon(title), title))
            self._pages.addWidget(page)

        self._sidebar.currentRowChanged.connect(self._pages.setCurrentIndex)
        self._sidebar.setCurrentRow(1)  # start on "Açılışlar"

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        side = QWidget()
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(0, 0, 0, 0)
        side_layout.setSpacing(10)
        brand = QLabel("ChessForge")
        brand.setObjectName("brand")
        side_layout.addWidget(brand)
        side_layout.addWidget(self._sidebar, stretch=1)
        layout.addWidget(side)
        layout.addWidget(self._pages, stretch=1)
        self.setCentralWidget(central)

    def closeEvent(self, event) -> None:
        self._analysis_page.close_engine()
        super().closeEvent(event)
