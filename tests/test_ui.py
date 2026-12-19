import pytest
pytest.importorskip('PyQt5')
from PyQt5.QtWidgets import QApplication
from berrycore.ui.main_window import MainWindow

def test_demo_ui_has_five_screens(qtbot):
    window=MainWindow(demo=True)
    qtbot.addWidget(window)
    assert window.pages.count() == 5
    assert [title for title, _ in window.page_labels] == ['HARDWARE', 'NETWORK', 'STORAGE', 'SYSTEM']
    window.close()
