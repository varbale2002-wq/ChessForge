"""Tactics page: the 13 motifs with how many positions each one has."""

from html import escape

from PySide6.QtWidgets import QHBoxLayout, QListWidget, QTextBrowser, QWidget

from chessforge.domain.tactics import LEVELS, THEMES
from chessforge.infrastructure.tactics_db import TacticRepository


class TacticsPage(QWidget):
    def __init__(self, repository: TacticRepository) -> None:
        super().__init__()
        self._repository = repository
        self._list = QListWidget()
        self._list.setFixedWidth(300)
        self._details = QTextBrowser()

        layout = QHBoxLayout(self)
        layout.addWidget(self._list)
        layout.addWidget(self._details, stretch=1)

        self._list.currentRowChanged.connect(self._show)
        self.reload()

    def reload(self) -> None:
        """Re-read the counts from the database and keep the selected row."""
        row = max(self._list.currentRow(), 0)
        counts = self._repository.count_by_theme()
        self._list.blockSignals(True)
        self._list.clear()
        self._list.addItem(f"Hamısı ({self._repository.count()})")
        for theme in THEMES:
            self._list.addItem(f"{theme.name} ({counts[theme.key]})")
        self._list.blockSignals(False)
        self._list.setCurrentRow(row)  # shows the details

    def _show(self, row: int) -> None:
        if row <= 0:
            key, title, extra = None, "Bütün mövzular", ""
        else:
            theme = THEMES[row - 1]
            key = theme.key
            title = theme.name
            extra = f"<p><i>{escape(theme.english)}</i></p><p>{escape(theme.description)}</p>"

        total = self._repository.count(theme=key)
        levels = "".join(
            f"<li>{name}: <b>{self._repository.count(theme=key, level=level)}</b></li>"
            for level, name in LEVELS.items()
        )
        hint = ""
        if self._repository.count() == 0:
            hint = "<p><i>Hələ mövqe yoxdur. Mövqelər import mərhələsində əlavə olunacaq.</i></p>"
        self._details.setHtml(
            f"<h2>{escape(title)}</h2>{extra}"
            f"<p>Mövqe sayı: <b>{total}</b></p><ul>{levels}</ul>{hint}"
        )
