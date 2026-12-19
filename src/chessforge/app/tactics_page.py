"""Tactics page: the 13 motifs with how many positions each one has."""

from html import escape
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.domain.tactics import LEVELS, THEMES
from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.tactics_import import TacticImportReport, import_file


class TacticsPage(QWidget):
    def __init__(self, repository: TacticRepository) -> None:
        super().__init__()
        self._repository = repository
        self._list = QListWidget()
        self._list.setFixedWidth(300)
        self._details = QTextBrowser()

        layout = QHBoxLayout(self)
        self._import_button = QPushButton("Import...")
        self._import_button.clicked.connect(self._choose_file)
        left = QWidget()
        left.setFixedWidth(300)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(self._list)
        left_layout.addWidget(self._import_button)
        layout.addWidget(left)
        layout.addWidget(self._details, stretch=1)

        self._list.currentRowChanged.connect(self._show)
        self.reload()

    def import_path(self, path: Path, limit_per_theme: int = 200) -> TacticImportReport:
        """Import a file into the database and refresh the counts."""
        report = import_file(self._repository, path, limit_per_theme=limit_per_theme)
        self.reload()
        return report

    def _choose_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(
            self, "Taktika faylını seç", "", "Taktika faylları (*.pgn *.csv *.txt *.fen)"
        )
        if not name:
            return
        path = Path(name)
        limit = 200
        if path.suffix.lower() == ".csv":
            limit, ok = QInputDialog.getInt(
                self,
                "Lichess CSV",
                "Hər mövzudan maksimum neçə mövqe əlavə olunsun?",
                200,
                1,
                100000,
            )
            if not ok:
                return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            report = self.import_path(path, limit)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Import", f"Xəta: {error}")
            return
        finally:
            QApplication.restoreOverrideCursor()
        QMessageBox.information(self, "Import", report.summary())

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
