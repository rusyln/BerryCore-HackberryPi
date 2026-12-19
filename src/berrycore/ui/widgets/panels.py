from PyQt5.QtWidgets import QFrame
from PyQt5.QtGui import QPainter, QPen, QColor
from PyQt5.QtCore import Qt, QRectF
from .. import theme

class HudPanel(QFrame):
    def __init__(self, title='', parent=None):
        super().__init__(parent); self.title=title; self.setMinimumHeight(70)
    def paintEvent(self, event):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r=QRectF(self.rect()).adjusted(.5,.5,-.5,-.5); c=8
        path=__import__('PyQt5.QtGui',fromlist=['QPainterPath']).QPainterPath(); path.moveTo(r.left()+c,r.top()); path.lineTo(r.right()-c,r.top()); path.lineTo(r.right(),r.top()+c); path.lineTo(r.right(),r.bottom()-c); path.lineTo(r.right()-c,r.bottom()); path.lineTo(r.left()+c,r.bottom()); path.lineTo(r.left(),r.bottom()-c); path.lineTo(r.left(),r.top()+c); path.closeSubpath()
        p.setPen(QPen(QColor(theme.BORDER),1)); p.setBrush(QColor(theme.PANEL)); p.drawPath(path)
        if self.title:
            p.setPen(QColor(theme.ACCENT)); p.drawText(12,20,self.title.upper())
        p.end()
