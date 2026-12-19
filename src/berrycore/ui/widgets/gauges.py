from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QPen, QColor, QFont
from PyQt5.QtCore import Qt, QRectF
from .. import theme

class CircularGauge(QWidget):
    def __init__(self, parent=None): super().__init__(parent); self.value=0; self.setMinimumSize(150,150)
    def setValue(self,value): self.value=max(0,min(100,float(value or 0))); self.update()
    def paintEvent(self,e):
        p=QPainter(self); p.setRenderHint(QPainter.Antialiasing); side=min(self.width(),self.height()); r=QRectF((self.width()-side)/2+12,(self.height()-side)/2+12,side-24,side-24)
        p.setPen(QPen(QColor(theme.BORDER),9,Qt.SolidLine,Qt.RoundCap)); p.drawArc(r,0,360*16)
        col=theme.ACTIVE if self.value<80 else (theme.WARNING if self.value<95 else theme.CRITICAL)
        p.setPen(QPen(QColor(col),9,Qt.SolidLine,Qt.RoundCap)); p.drawArc(r,90*16,-int(self.value*3.6*16))
        p.setPen(QColor(theme.TEXT)); f=QFont('DejaVu Sans Mono',25,QFont.Bold); p.setFont(f); p.drawText(self.rect(),Qt.AlignCenter,f'{self.value:.0f}%'); p.end()

class SegmentedProgressBar(QWidget):
    def __init__(self,parent=None): super().__init__(parent); self.value=0; self.setFixedHeight(14)
    def setValue(self,v): self.value=max(0,min(100,float(v or 0))); self.update()
    def paintEvent(self,e):
        p=QPainter(self); n=20; gap=2; w=max(1,(self.width()-gap*(n-1))//n)
        for i in range(n): p.fillRect(i*(w+gap),2,w,self.height()-4,QColor(theme.ACTIVE if (i+1)*100/n<=self.value else theme.DISABLED))
        p.end()
