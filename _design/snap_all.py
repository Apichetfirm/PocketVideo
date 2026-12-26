"""Render every design candidate (dark + light) to PNG for side-by-side review."""
import os, sys, time, tempfile
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
design = sys.argv[2]
os.environ["POCKETVIDEO_DESIGN"] = design
from PySide6 import QtWidgets
from pocketvideo.ui.controller import AppController
from pocketvideo.core.config import SettingsManager
from pocketvideo.ui.main_window import PocketVideoMainWindow
app = QtWidgets.QApplication(sys.argv)
tmp = Path(tempfile.mkdtemp())
ctl = AppController(settings_manager=SettingsManager(tmp / "config"), work_dir=tmp / "work")
w = PocketVideoMainWindow(ctl)
w.resize(1280, 820); w.move(-3000, 0); w.show()
def pump(n=20):
    for _ in range(n): app.processEvents(); time.sleep(0.03)
for theme in ("dark", "light"):
    w.apply_theme(theme); pump()
    w.grab().save(str(out / f"{design}_{theme}.png"))
print("ok", design)
