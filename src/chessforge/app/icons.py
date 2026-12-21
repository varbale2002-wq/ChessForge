"""Simple line icons (SVG drawn from code) for the sidebar."""

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

SIZE = 24
SCALE = 2  # draw at 2x so the icons stay sharp on HiDPI screens

SHAPES = {
    "grid": (
        '<rect x="3" y="3" width="7" height="7" rx="2"/>'
        '<rect x="14" y="3" width="7" height="7" rx="2"/>'
        '<rect x="3" y="14" width="7" height="7" rx="2"/>'
        '<rect x="14" y="14" width="7" height="7" rx="2"/>'
    ),
    "book": '<path d="M5 4h14v16H7a2 2 0 0 1-2-2z"/><path d="M9 8h6M9 12h6"/>',
    "pencil": '<path d="M4 20l1-5L16 4l4 4L9 19z"/><path d="M14 6l4 4"/>',
    "target": (
        '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>'
        '<circle cx="12" cy="12" r="1.2"/>'
    ),
    "bolt": '<path d="M13 2L5 14h6l-1 8 8-12h-6z"/>',
    "chart": '<path d="M3 21h18"/><path d="M6 21V12M12 21V5M18 21v-6"/>',
}

ICON_FOR_SECTION = {
    "Dashboard": "grid",
    "Açılışlar": "book",
    "Redaktor": "pencil",
    "Təlim": "target",
    "Taktika": "bolt",
    "Analiz": "chart",
}


def _pixmap(shape: str, color: str) -> QPixmap:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{SHAPES[shape]}</svg>'
    )
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pixmap = QPixmap(SIZE * SCALE, SIZE * SCALE)
    pixmap.setDevicePixelRatio(SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter, QRectF(0, 0, SIZE, SIZE))
    painter.end()
    return pixmap


def section_icon(title: str, normal: str = "#9aa0a6", selected: str = "#ffffff") -> QIcon:
    """Icon of a sidebar section: grey normally, white when the item is selected."""
    shape = ICON_FOR_SECTION.get(title)
    if shape is None:
        return QIcon()
    icon = QIcon()
    icon.addPixmap(_pixmap(shape, normal), QIcon.Mode.Normal)
    icon.addPixmap(_pixmap(shape, selected), QIcon.Mode.Selected)
    return icon
