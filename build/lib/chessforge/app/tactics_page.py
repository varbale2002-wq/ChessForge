"""Tactics page: the 13 motifs with position counts, import, and solving."""

from html import escape
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.tactic_solve_view import TacticSolveView
from chessforge.domain.tactics import LEVELS, THEMES
from chessforge.infrastructure.tactics_db import TacticRepository
from chessforge.services.tactics_import import TacticImportReport, import_file

DEFAULT_SET_SIZE = 20


class TacticsPage(QWidget):
    def __init__(self, repository: TacticRepository, opponent_delay_ms: int = 450) -> None:
        super().__init__()
        self._repository = repository
        self._list = QListWidget()
        self._details = QTextBrowser()

        self._import_button = QPushButton("Import...")
        self._level_combo = QComboBox()
        self._level_combo.addItem("Hər səviyyə", None)
        for level, name in LEVELS.items():
            self._level_combo.addItem(name, level)
        self._count_spin = QSpinBox()
        self._count_spin.setRange(1, 5000)
        self._count_spin.setValue(DEFAULT_SET_SIZE)
        self._random_check = QCheckBox("Təsadüfi sıra")
        self._random_check.setChecked(True)
        self._start_button = QPushButton("Həll etməyə başla")
        self._solve_view = TacticSolveView(opponent_delay_ms)

        left = QWidget()
        left.setFixedWidth(300)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(self._list)
        left_layout.addWidget(self._import_button)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Səviyyə"))
        controls.addWidget(self._level_combo)
        controls.addWidget(QLabel("Mövqe sayı"))
        controls.addWidget(self._count_spin)
        controls.addWidget(self._random_check)
        controls.addStretch(1)
        controls.addWidget(self._start_button)
        browse = QWidget()
        browse_layout = QVBoxLayout(browse)
        browse_layout.setContentsMargins(0, 0, 0, 0)
        browse_layout.addWidget(self._details, stretch=1)
        browse_layout.addLayout(controls)

        self._stack = QStackedWidget()
        self._stack.addWidget(browse)
        self._stack.addWidget(self._solve_view)

        layout = QHBoxLayout(self)
        layout.addWidget(left)
        layout.addWidget(self._stack, stretch=1)

        self._list.currentRowChanged.connect(self._show)
        self._import_button.clicked.connect(self._choose_file)
        self._start_button.clicked.connect(self.start_solving)
        self._solve_view.closed.connect(self._back_to_browse)
        self.reload()

    # ----- solving -----

    @property
    def solve_view(self) -> TacticSolveView:
        return self._solve_view

    @property
    def showing_solver(self) -> bool:
        return self._stack.currentWidget() is self._solve_view

    def _selected_theme(self) -> str | None:
        row = self._list.currentRow()
        return None if row <= 0 else THEMES[row - 1].key

    def start_solving(self) -> bool:
        """Solve N positions of the chosen theme and level, random or in database order."""
        repository = self._repository
        find = repository.find_random if self._random_check.isChecked() else repository.find
        positions = find(
            theme=self._selected_theme(),
            level=self._level_combo.currentData(),
            limit=self._count_spin.value(),
        )
        if not positions:
            QMessageBox.information(
                self,
                "Taktika",
                "Bu seçimdə mövqe yoxdur. Əvvəl «Import...» ilə mövqe əlavə et.",
            )
            return False
        self._solve_view.start(positions)
        self._stack.setCurrentWidget(self._solve_view)
        return True

    def _back_to_browse(self) -> None:
        self._stack.setCurrentIndex(0)
        self.reload()

    # ----- import -----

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

    # ----- browsing -----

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
            hint = "<p><i>Hələ mövqe yoxdur. «Import...» ilə mövqe əlavə et.</i></p>"
        self._details.setHtml(
            f"<h2>{escape(title)}</h2>{extra}"
            f"<p>Mövqe sayı: <b>{total}</b></p><ul>{levels}</ul>{hint}"
        )
