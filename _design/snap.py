"""Render PocketVideo main window to PNGs for design review (no user interaction)."""
import sys, time
from pathlib import Path
from PySide6 import QtWidgets, QtCore
from pocketvideo.ui.controller import AppController
from pocketvideo.ui.main_window import PocketVideoMainWindow
import pocketvideo.main as m
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
app = QtWidgets.QApplication(sys.argv)

controller = AppController()
w = PocketVideoMainWindow(controller)
w.resize(1280, 820); w.move(-3000, 0); w.show()
for _ in range(30): app.processEvents(); time.sleep(0.05)
w.grab().save(str(out / "main_1280.png"))
# capture each tab if any
tabs = w.findChildren(QtWidgets.QTabWidget)
for ti, t in enumerate(tabs):
    for i in range(t.count()):
        t.setCurrentIndex(i)
        for _ in range(10): app.processEvents(); time.sleep(0.03)
        w.grab().save(str(out / f"tab{ti}_{i}_{t.tabText(i).replace(' ','_')}.png"))
print("saved")
