"""Opening editor page: create, edit and delete openings (variations come next)."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.variation_editor import VariationEditor
from chessforge.domain.models import Opening
from chessforge.services.openings import OpeningService

COLOR_LABELS = (("Ağ", "white"), ("Qara", "black"))


def apply_form(
    opening: Opening, name: str, color: str, eco: str, idea: str
) -> Opening:
    """Return a copy of `opening` with the form values; raises ValueError if invalid."""
    updated = Opening(
        name=name.strip(),
        color=color,
        eco=eco.strip().upper() or None,
        idea=idea.strip(),
    )
    for variation in opening.variations:
        updated.add_variation(variation)
    return updated


class OpeningEditorPage(QWidget):
    opening_changed = Signal()  # emitted after save/create/delete

    def __init__(self, service: OpeningService) -> None:
        super().__init__()
        self._service = service
        self._current: Opening | None = None
        self._original_name: str | None = None

        self._list = QListWidget()
        self._new_button = QPushButton("Yeni açılış")
        self._delete_button = QPushButton("Sil")

        self._name = QLineEdit()
        self._color = QComboBox()
        for label, value in COLOR_LABELS:
            self._color.addItem(label, value)
        self._eco = QLineEdit()
        self._eco.setPlaceholderText("məs. C50 (boş qala bilər)")
        self._eco.setMaxLength(3)
        self._idea = QPlainTextEdit()
        self._idea.setPlaceholderText("Bu açılışı niyə oynayırıq? Əsas plan və strateji fikirlər...")
        self._save_button = QPushButton("Saxla")
        self._status = QLabel("")

        left = QVBoxLayout()
        left.addWidget(QLabel("Açılışlar"))
        left.addWidget(self._list, stretch=1)
        buttons = QHBoxLayout()
        buttons.addWidget(self._new_button)
        buttons.addWidget(self._delete_button)
        left.addLayout(buttons)

        form = QFormLayout()
        form.addRow("Ad", self._name)
        form.addRow("Rəng", self._color)
        form.addRow("ECO", self._eco)
        form.addRow("Əsas ideya", self._idea)

        right = QVBoxLayout()
        right.addLayout(form, stretch=1)
        right.addWidget(self._save_button)
        right.addWidget(self._status)

        layout = QHBoxLayout(self)
        left_widget = QWidget()
        left_widget.setLayout(left)
        left_widget.setFixedWidth(240)
        layout.addWidget(left_widget)
        details = QWidget()
        details.setLayout(right)
        self._variation_editor = VariationEditor(service)
        self._tabs = QTabWidget()
        self._tabs.addTab(details, "Açılış")
        self._tabs.addTab(self._variation_editor, "Variantlar")
        layout.addWidget(self._tabs, stretch=1)

        self._list.currentTextChanged.connect(self._load)
        self._new_button.clicked.connect(self._new_opening)
        self._delete_button.clicked.connect(self._delete_opening)
        self._save_button.clicked.connect(self._save)
        self._variation_editor.saved.connect(self.opening_changed)

        self.refresh()

    # ----- list handling -----

    def refresh(self, select: str | None = None) -> None:
        """Reload the list of names; select `select`, or keep/choose the first one."""
        keep = select or self._original_name
        self._list.blockSignals(True)
        self._list.clear()
        self._list.addItems(self._service.list_names())
        self._list.blockSignals(False)

        names = [self._list.item(i).text() for i in range(self._list.count())]
        if keep in names:
            self._list.setCurrentRow(names.index(keep))
        elif names:
            self._list.setCurrentRow(0)
        else:
            self._load("")
        self._set_enabled()

    def _set_enabled(self) -> None:
        has = self._current is not None
        for widget in (self._name, self._color, self._eco, self._idea,
                       self._save_button, self._delete_button):
            widget.setEnabled(has)

    def _load(self, name: str) -> None:
        self._current = self._service.get_opening(name) if name else None
        self._original_name = self._current.name if self._current else None
        opening = self._current
        self._name.setText(opening.name if opening else "")
        self._color.setCurrentIndex(0 if not opening or opening.color == "white" else 1)
        self._eco.setText(opening.eco or "" if opening else "")
        self._idea.setPlainText(opening.idea if opening else "")
        self._status.setText("")
        self._variation_editor.set_opening(opening)
        self._set_enabled()

    # ----- actions -----

    def _new_opening(self) -> None:
        base = "Yeni açılış"
        existing = set(self._service.list_names())
        name, number = base, 2
        while name in existing:
            name = f"{base} {number}"
            number += 1
        self._service.create_opening(name, "white")
        self.refresh(select=name)
        self._name.setFocus()
        self._name.selectAll()
        self.opening_changed.emit()

    def _save(self) -> None:
        if self._current is None:
            return
        try:
            self._variation_editor.commit()
            updated = apply_form(
                self._current,
                self._name.text(),
                self._color.currentData(),
                self._eco.text(),
                self._idea.toPlainText(),
            )
            self._service.save_opening(updated, original_name=self._original_name)
        except ValueError as error:
            self._status.setText(f"Xəta: {error}")
            return
        self.refresh(select=updated.name)
        self._status.setText("Saxlandı.")
        self.opening_changed.emit()

    def _delete_opening(self) -> None:
        if self._current is None:
            return
        answer = QMessageBox.question(
            self,
            "Açılışı sil",
            f"'{self._current.name}' və bütün variantları silinsin?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._service.delete_opening(self._current.name)
        self._original_name = None
        self.refresh()
        self.opening_changed.emit()
