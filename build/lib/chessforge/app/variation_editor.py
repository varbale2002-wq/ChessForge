"""Variation editor: build lines on the board and write the idea behind every move."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from chessforge.app.board_widget import BoardWidget
from chessforge.app.line_player import moves_to_html
from chessforge.domain.line_editing import LineEditor
from chessforge.domain.models import Opening, Variation
from chessforge.domain.rules import move_label
from chessforge.services.openings import OpeningService


class VariationEditor(QWidget):
    saved = Signal()

    def __init__(self, service: OpeningService) -> None:
        super().__init__()
        self._service = service
        self._opening: Opening | None = None
        self._drafts: list[dict] = []  # {"name": str, "idea": str, "editor": LineEditor}
        self._row = -1

        self._list = QListWidget()
        self._new_button = QPushButton("Yeni variant")
        self._delete_button = QPushButton("Variantı sil")

        self._board = BoardWidget()
        self._first = QPushButton("|◀")
        self._prev = QPushButton("◀")
        self._next = QPushButton("▶")
        self._last = QPushButton("▶|")
        self._delete_move = QPushButton("Gedişi sil")
        self._delete_move.setToolTip("Seçili gedişi və ondan sonrakıları silir")
        self._moves_view = QTextBrowser()
        self._moves_view.setMaximumHeight(90)
        self._note_label = QLabel("")
        self._note = QPlainTextEdit()
        self._note.setMaximumHeight(130)
        self._note.setPlaceholderText("Bu gedişin ideyası, strateji fikir...")
        self._adding_mistake = False
        self._mistake_label = QLabel("")
        self._mistake_list = QListWidget()
        self._mistake_list.setMaximumHeight(80)
        self._add_mistake = QPushButton("Səhv gediş əlavə et")
        self._add_mistake.setToolTip("Bas, sonra taxtada səhv gedişi et (yenidən bassan ləğv olur)")
        self._delete_mistake = QPushButton("Səhv gedişi sil")
        self._mistake_note = QPlainTextEdit()
        self._mistake_note.setMaximumHeight(90)
        self._mistake_note.setPlaceholderText("Bu gediş niyə səhvdir?")

        self._name = QLineEdit()
        self._idea = QPlainTextEdit()
        self._idea.setPlaceholderText("Bu xəttin ümumi planı və strateji fikirləri...")
        self._save_button = QPushButton("Saxla")
        self._status = QLabel("")

        left = QVBoxLayout()
        left.addWidget(QLabel("Variantlar"))
        left.addWidget(self._list, stretch=1)
        left.addWidget(self._new_button)
        left.addWidget(self._delete_button)
        left_widget = QWidget()
        left_widget.setLayout(left)
        left_widget.setFixedWidth(200)

        nav = QHBoxLayout()
        for button in (self._first, self._prev, self._next, self._last, self._delete_move):
            nav.addWidget(button)
        center = QVBoxLayout()
        center.addWidget(self._board, stretch=4)
        center.addLayout(nav)
        center.addWidget(self._moves_view)
        center.addWidget(self._note_label)
        center.addWidget(self._note)
        center.addWidget(self._mistake_label)
        mistake_row = QHBoxLayout()
        mistake_row.addWidget(self._add_mistake)
        mistake_row.addWidget(self._delete_mistake)
        center.addLayout(mistake_row)
        center.addWidget(self._mistake_list)
        center.addWidget(self._mistake_note)

        right = QVBoxLayout()
        right.addWidget(QLabel("Variantın adı"))
        right.addWidget(self._name)
        right.addWidget(QLabel("Variantın əsas fikri"))
        right.addWidget(self._idea, stretch=1)
        right.addWidget(self._save_button)
        right.addWidget(self._status)
        right_widget = QWidget()
        right_widget.setLayout(right)
        right_widget.setFixedWidth(280)

        layout = QHBoxLayout(self)
        layout.addWidget(left_widget)
        layout.addLayout(center, stretch=1)
        layout.addWidget(right_widget)

        self._list.currentRowChanged.connect(self._on_row_changed)
        self._new_button.clicked.connect(self._new_variation)
        self._delete_button.clicked.connect(self._delete_variation)
        self._board.move_made.connect(self._on_move)
        self._first.clicked.connect(lambda: self._go_to(0))
        self._prev.clicked.connect(lambda: self._step(-1))
        self._next.clicked.connect(lambda: self._step(1))
        self._last.clicked.connect(lambda: self._go_to(10_000))
        self._delete_move.clicked.connect(self._delete_current_move)
        self._name.textChanged.connect(self._on_name_changed)
        self._idea.textChanged.connect(self._on_idea_changed)
        self._note.textChanged.connect(self._on_note_changed)
        self._add_mistake.clicked.connect(self._start_adding_mistake)
        self._delete_mistake.clicked.connect(self._delete_selected_mistake)
        self._mistake_list.currentRowChanged.connect(self._on_mistake_selected)
        self._mistake_note.textChanged.connect(self._on_mistake_note_changed)
        self._save_button.clicked.connect(self._save)

        self.set_opening(None)

    # ----- loading -----

    def set_opening(self, opening: Opening | None) -> None:
        self._opening = opening
        self._drafts = []
        if opening is not None:
            self._drafts = [
                {
                    "name": v.name,
                    "idea": v.idea,
                    "editor": LineEditor(v.moves, v.notes, v.mistakes),
                }
                for v in opening.variations
            ]
        self._status.setText("")
        self._fill_list(0 if self._drafts else -1)

    def _fill_list(self, select: int) -> None:
        self._row = -1
        self._list.blockSignals(True)
        self._list.clear()
        self._list.addItems([d["name"] for d in self._drafts])
        self._list.blockSignals(False)
        if select >= 0:
            self._list.setCurrentRow(select)  # triggers _on_row_changed
        else:
            self._load_row(-1)

    def _on_row_changed(self, row: int) -> None:
        self._row = row
        self._load_row(row)

    def _editor(self) -> LineEditor | None:
        if 0 <= self._row < len(self._drafts):
            return self._drafts[self._row]["editor"]
        return None

    def _load_row(self, row: int) -> None:
        has = 0 <= row < len(self._drafts)
        self._row = row if has else -1
        for widget in (self._name, self._idea, self._delete_button, self._save_button):
            widget.setEnabled(has or widget is self._save_button and self._opening is not None)
        self._new_button.setEnabled(self._opening is not None)
        self._adding_mistake = False
        self._board.set_interactive(has)
        self._board.set_flipped(self._opening is not None and self._opening.color == "black")

        for widget in (self._name, self._idea):
            widget.blockSignals(True)
        self._name.setText(self._drafts[row]["name"] if has else "")
        self._idea.setPlainText(self._drafts[row]["idea"] if has else "")
        for widget in (self._name, self._idea):
            widget.blockSignals(False)
        self._refresh()

    def _refresh(self) -> None:
        editor = self._editor()
        if editor is None:
            self._board.set_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
            self._board.set_highlight()
            self._moves_view.setHtml("")
            self._note.blockSignals(True)
            self._note.setPlainText("")
            self._note.blockSignals(False)
            self._note.setEnabled(False)
            self._note_label.setText("Soldan variant seçin və ya yenisini yaradın.")
            for button in (self._first, self._prev, self._next, self._last, self._delete_move):
                button.setEnabled(False)
            self._refresh_mistakes()
            return

        self._board.set_fen(editor.fen)
        last = editor.last_move
        if last is not None:
            self._board.set_highlight(last.from_square, last.to_square)
        else:
            self._board.set_highlight()
        self._moves_view.setHtml(moves_to_html(editor.moves, editor.index))

        has_move = editor.index > 0
        self._note.blockSignals(True)
        self._note.setPlainText(editor.note_at_cursor)
        self._note.blockSignals(False)
        self._note.setEnabled(has_move)
        if has_move:
            label = move_label(editor.index - 1, editor.moves[editor.index - 1])
            self._note_label.setText(f"Fikir: {label}")
        else:
            self._note_label.setText("Taxtada gediş et, sonra onun fikrini yaz.")
        at_start = editor.index == 0
        at_end = editor.index >= len(editor.moves)
        self._first.setDisabled(at_start)
        self._prev.setDisabled(at_start)
        self._next.setDisabled(at_end)
        self._last.setDisabled(at_end)
        self._delete_move.setDisabled(at_start)
        self._refresh_mistakes()

    # ----- editing -----

    def _go_to(self, index: int) -> None:
        editor = self._editor()
        if editor is not None:
            self._adding_mistake = False
            editor.go_to(index)
            self._refresh()

    def _step(self, delta: int) -> None:
        editor = self._editor()
        if editor is not None:
            self._go_to(editor.index + delta)

    def _on_move(self, move) -> None:
        editor = self._editor()
        if editor is None:
            return
        if self._adding_mistake:
            self._adding_mistake = False
            try:
                san = editor.add_mistake(move)
            except ValueError as error:
                self._status.setText(f"Xəta: {error}")
                self._refresh()
                return
            self._status.setText("")
            self._refresh()
            self._select_mistake(san)
            return
        if editor.would_truncate(move):
            answer = QMessageBox.question(
                self,
                "Xətti dəyiş",
                "Bu gedişdən sonrakı gedişlər və onların fikirləri silinəcək. Davam edək?",
            )
            if answer != QMessageBox.StandardButton.Yes:
                self._refresh()
                return
        editor.play(move)
        self._refresh()

    def _delete_current_move(self) -> None:
        editor = self._editor()
        if editor is not None:
            self._adding_mistake = False
            editor.delete_move_at_cursor()
            self._refresh()

    def _on_name_changed(self, text: str) -> None:
        if self._row < 0:
            return
        self._drafts[self._row]["name"] = text
        self._list.blockSignals(True)
        self._list.item(self._row).setText(text)
        self._list.blockSignals(False)

    def _on_idea_changed(self) -> None:
        if self._row >= 0:
            self._drafts[self._row]["idea"] = self._idea.toPlainText()

    def _on_note_changed(self) -> None:
        editor = self._editor()
        if editor is not None and editor.index > 0:
            editor.set_note(editor.index - 1, self._note.toPlainText())

    # ----- wrong moves: "why not this move?" -----

    def _refresh_mistakes(self) -> None:
        editor = self._editor()
        can_add = editor is not None and editor.can_add_mistake
        self._add_mistake.setEnabled(can_add)
        self._mistake_list.blockSignals(True)
        self._mistake_list.clear()
        if editor is not None:
            self._mistake_list.addItems(list(editor.mistakes_at_cursor))
        self._mistake_list.blockSignals(False)

        if self._adding_mistake:
            self._mistake_label.setText("Taxtada səhv gedişi et...")
        elif can_add:
            self._mistake_label.setText(
                f"Bu mövqedə düzgün gediş: {editor.moves[editor.index]}. Səhv alternativlər:"
            )
        else:
            self._mistake_label.setText("Səhv gediş əlavə etmək üçün xəttin ortasına get.")

        self._delete_mistake.setEnabled(False)
        self._set_mistake_note_text("", enabled=False)
        if self._mistake_list.count() > 0:
            self._mistake_list.setCurrentRow(0)

    def _set_mistake_note_text(self, text: str, enabled: bool) -> None:
        self._mistake_note.blockSignals(True)
        self._mistake_note.setPlainText(text)
        self._mistake_note.blockSignals(False)
        self._mistake_note.setEnabled(enabled)

    def _selected_mistake(self) -> str | None:
        item = self._mistake_list.currentItem()
        return item.text() if item is not None else None

    def _on_mistake_selected(self, row: int) -> None:
        editor = self._editor()
        san = self._selected_mistake()
        if editor is None or san is None:
            self._delete_mistake.setEnabled(False)
            self._set_mistake_note_text("", enabled=False)
            return
        self._delete_mistake.setEnabled(True)
        self._set_mistake_note_text(editor.mistakes_at_cursor.get(san, ""), enabled=True)

    def _select_mistake(self, san: str) -> None:
        items = self._mistake_list.findItems(san, Qt.MatchFlag.MatchExactly)
        if items:
            self._mistake_list.setCurrentItem(items[0])
        self._mistake_note.setFocus()

    def _start_adding_mistake(self) -> None:
        editor = self._editor()
        if editor is not None and editor.can_add_mistake:
            self._adding_mistake = not self._adding_mistake
            self._refresh_mistakes()

    def _on_mistake_note_changed(self) -> None:
        editor = self._editor()
        san = self._selected_mistake()
        if editor is not None and san is not None:
            editor.set_mistake_note(san, self._mistake_note.toPlainText())

    def _delete_selected_mistake(self) -> None:
        editor = self._editor()
        san = self._selected_mistake()
        if editor is not None and san is not None:
            editor.delete_mistake(san)
            self._refresh_mistakes()

    def _new_variation(self) -> None:
        if self._opening is None:
            return
        names = {d["name"] for d in self._drafts}
        number = len(self._drafts) + 1
        while f"Yeni variant {number}" in names:
            number += 1
        self._drafts.append(
            {"name": f"Yeni variant {number}", "idea": "", "editor": LineEditor()}
        )
        self._fill_list(len(self._drafts) - 1)
        self._name.setFocus()
        self._name.selectAll()

    def _delete_variation(self) -> None:
        if self._row < 0:
            return
        name = self._drafts[self._row]["name"]
        answer = QMessageBox.question(self, "Variantı sil", f"'{name}' variantı silinsin?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        del self._drafts[self._row]
        self._fill_list(min(self._row, len(self._drafts) - 1) if self._drafts else -1)

    # ----- saving -----

    def commit(self) -> None:
        """Put the edited variations into the opening (no database write).

        Raises ValueError with a readable message if a variation is not valid.
        """
        if self._opening is None:
            return
        variations = []
        for draft in self._drafts:
            name = draft["name"].strip()
            editor = draft["editor"]
            if not name:
                raise ValueError("Variantın adı boş ola bilməz")
            if not editor.moves:
                raise ValueError(f"'{name}' variantında gediş yoxdur")
            mistakes = {}
            for index, wrong in editor.mistakes.items():
                for san, why in wrong.items():
                    if not why.strip():
                        raise ValueError(f"'{name}': {san} səhv gedişi üçün izah yazın")
                mistakes[index] = {san: why.strip() for san, why in wrong.items()}
            variations.append(
                Variation(
                    name=name,
                    moves=list(editor.moves),
                    idea=draft["idea"].strip(),
                    notes=[note.strip() for note in editor.notes],
                    mistakes=mistakes,
                )
            )
        self._opening.variations = variations

    def _save(self) -> None:
        if self._opening is None:
            return
        try:
            self.commit()
            self._service.save_opening(self._opening)
        except ValueError as error:
            self._status.setText(f"Xəta: {error}")
            return
        self._status.setText("Saxlandı.")
        self.saved.emit()
