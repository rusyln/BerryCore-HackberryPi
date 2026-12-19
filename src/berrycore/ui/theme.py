"""Central BerryCore palette and typography."""
BG="#080C0A"; PANEL="#101813"; ACCENT="#48A04C"; ACTIVE="#76FF85"; BORDER="#263D2B"
TEXT="#FFFFFF"; MUTED="#829489"; WARNING="#FFB020"; CRITICAL="#FF4545"; GRID="#19271E"; DISABLED="#35423A"
STYLESHEET=f"""
QWidget {{ background:{BG}; color:{TEXT}; font-family:'DejaVu Sans',sans-serif; }}
QLabel {{ background:transparent; }}
QPushButton {{ background:{PANEL}; border:1px solid {BORDER}; color:{MUTED}; padding:8px; font-weight:bold; }}
QPushButton:hover,QPushButton:focus {{ color:{ACTIVE}; border:1px solid {ACTIVE}; }}
QScrollArea {{ border:0; }}
"""
