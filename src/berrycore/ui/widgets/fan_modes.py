"""Compact touch-friendly fan mode buttons with a custom fan glyph."""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QIcon, QPainter, QPixmap, QPolygon
from PyQt5.QtWidgets import QPushButton
from .. import theme

def fan_icon(color=theme.ACTIVE):
    pixmap = QPixmap(48, 48)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(color))
    # Three swept blades around a central hub, drawn as a simple HUD glyph.
    for angle in (0, 120, 240):
        painter.save()
        painter.translate(24, 24)
        painter.rotate(angle)
        painter.drawEllipse(-5, -21, 10, 19)
        painter.restore()
    painter.setBrush(QColor(theme.BG))
    painter.drawEllipse(18, 18, 12, 12)
    painter.setBrush(QColor(color))
    painter.drawEllipse(21, 21, 6, 6)
    painter.end()
    return QIcon(pixmap)

class FanModeButton(QPushButton):
    def __init__(self, mode, parent=None):
        super().__init__(mode, parent)
        self.mode = mode
        self.setIcon(fan_icon())
        self.setIconSize(pixmap_size())
        self.setCheckable(True)
        self.setMinimumSize(100, 64)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet(f"""
            QPushButton {{ background:{theme.PANEL}; color:{theme.MUTED}; border:1px solid {theme.BORDER};
                padding:8px; font-weight:bold; }}
            QPushButton:checked,QPushButton:focus {{ color:{theme.ACTIVE}; border:2px solid {theme.ACTIVE}; }}
            QPushButton:disabled {{ color:{theme.DISABLED}; border:1px solid {theme.BORDER}; }}
        """)

def pixmap_size():
    from PyQt5.QtCore import QSize
    return QSize(32, 32)
