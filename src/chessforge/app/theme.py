"""Modern dark theme (Qt style sheet) for the whole app."""

PALETTE = {
    "BG": "#1e1f22",
    "PANEL": "#2b2d31",
    "PANEL2": "#35373c",
    "BORDER": "#3f4147",
    "TEXT": "#e3e5e8",
    "MUTED": "#9aa0a6",
    "ACCENT": "#739552",  # same green as the dark squares of the board
    "HOVER": "#86a862",
}

_QSS = """
QWidget { background-color: @BG@; color: @TEXT@; font-size: 14px; }
QLabel { background: transparent; }
QLabel#brand { font-size: 20px; font-weight: bold; color: @ACCENT@; padding: 6px 10px; }
QToolTip { background: @PANEL2@; color: @TEXT@; border: 1px solid @BORDER@; padding: 4px; }
QSplitter::handle { background: @BG@; width: 6px; }

QListWidget#sidebar { background: @PANEL@; border: none; border-radius: 12px;
    padding: 8px; font-size: 15px; outline: 0; }
QListWidget#sidebar::item { padding: 12px 14px; border-radius: 8px; margin: 2px 0; }
QListWidget#sidebar::item:hover { background: @PANEL2@; }
QListWidget#sidebar::item:selected { background: @ACCENT@; color: #ffffff; }

QListWidget { background: @PANEL@; border: 1px solid @BORDER@; border-radius: 10px;
    padding: 4px; outline: 0; }
QListWidget::item { padding: 6px 8px; border-radius: 6px; }
QListWidget::item:hover:!selected { background: @PANEL2@; }
QListWidget::item:selected { background: @ACCENT@; color: #ffffff; }

QTextBrowser, QTextEdit, QPlainTextEdit, QLineEdit, QSpinBox, QComboBox {
    background: @PANEL@; border: 1px solid @BORDER@; border-radius: 10px;
    padding: 6px; selection-background-color: @ACCENT@; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border-color: @ACCENT@; }
QComboBox QAbstractItemView { background: @PANEL@; selection-background-color: @ACCENT@; }

QPushButton { background: @PANEL2@; border: 1px solid @BORDER@; border-radius: 10px;
    padding: 8px 16px; }
QPushButton:hover { background: #3f4249; border-color: @ACCENT@; }
QPushButton:pressed { background: @ACCENT@; color: #ffffff; }
QPushButton:disabled { background: @PANEL@; color: @MUTED@; border-color: @PANEL@; }

QCheckBox { spacing: 8px; background: transparent; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 5px;
    border: 1px solid @MUTED@; background: @PANEL@; }
QCheckBox::indicator:checked { background: @ACCENT@; border-color: @ACCENT@; }

QTabWidget::pane { border: 1px solid @BORDER@; border-radius: 10px; top: -1px; }
QTabBar::tab { background: @PANEL@; padding: 8px 18px; border: 1px solid @BORDER@;
    border-top-left-radius: 10px; border-top-right-radius: 10px; margin-right: 2px; }
QTabBar::tab:selected { background: @PANEL2@; color: #ffffff; }
QTabBar::tab:hover:!selected { background: @PANEL2@; }

QGroupBox { border: 1px solid @BORDER@; border-radius: 10px; margin-top: 12px;
    padding-top: 10px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: @MUTED@; }

QProgressBar { background: @PANEL@; border: 1px solid @BORDER@; border-radius: 6px;
    text-align: center; }
QProgressBar::chunk { background: @ACCENT@; border-radius: 5px; }

QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #4a4d55; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: @ACCENT@; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: #4a4d55; border-radius: 4px; min-width: 30px; }
QScrollBar::handle:horizontal:hover { background: @ACCENT@; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
"""


def build_style() -> str:
    style = _QSS
    for key, value in PALETTE.items():
        style = style.replace(f"@{key}@", value)
    return style


APP_STYLE = build_style()
