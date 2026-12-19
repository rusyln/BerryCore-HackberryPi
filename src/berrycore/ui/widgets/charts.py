from collections import deque
from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QPen, QColor
from PyQt5.QtCore import Qt, QPointF
from .. import theme
class SparklineChart(QWidget):
    def __init__(self,parent=None): super().__init__(parent); self.values=deque(maxlen=60); self.setMinimumHeight(35)
    def setValues(self,values): self.values=deque(values,maxlen=60); self.update()
    def paintEvent(self,e):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setPen(QPen(QColor(theme.ACCENT),2))
        if len(self.values)>1:
            mx=max(100,max(self.values)); pts=[QPointF(i*self.width()/(len(self.values)-1),self.height()-v/mx*self.height()) for i,v in enumerate(self.values)]
            for a,b in zip(pts,pts[1:]): p.drawLine(a,b)
        p.end()
