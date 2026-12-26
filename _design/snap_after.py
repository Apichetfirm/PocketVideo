import os, sys, time, tempfile
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
from PySide6 import QtWidgets
from pocketvideo.ui.controller import AppController
from pocketvideo.core.config import SettingsManager
from pocketvideo.core.models import MediaMetadata, PresetId, VideoStreamInfo
from pocketvideo.ui.main_window import PocketVideoMainWindow
app = QtWidgets.QApplication(sys.argv)
tmp = Path(tempfile.mkdtemp())
ctl = AppController(settings_manager=SettingsManager(tmp / "config"), work_dir=tmp / "work")
w = PocketVideoMainWindow(ctl)
w.resize(1366, 768); w.move(-3000, 0); w.show()
def pump(n=20):
    for _ in range(n): app.processEvents(); time.sleep(0.03)

def save(name, widget=w):
    pump()
    if not widget.grab().save(str(out / f"{name}.png")):
        raise RuntimeError(f"Could not save {name}.png")

def sample(name, size, duration, width, height):
    video = VideoStreamInfo(
        index=0, codec_name="h264", codec_long_name="H.264", profile="High",
        width=width, height=height, fps=30, avg_frame_rate_raw="30/1",
        r_frame_rate_raw="30/1", is_vfr=False, bit_rate=None, pix_fmt="yuv420p",
        bit_depth=8, rotation=0,
    )
    return MediaMetadata(Path(name), "mp4", duration, size, 0, video_streams=[video])

# Metadata fixtures exercise the list without reading any existing media files.
files = [
    sample("IMG_2041.MOV", round(1.84 * 1024**3), 102, 3840, 2160),
    sample("งานแต่ง_พี่บอล.mp4", round(2.10 * 1024**3), 725, 1920, 1080),
    sample("screen-record.mp4", 610 * 1024**2, 200, 2560, 1440),
]
assert app.platformName() != "offscreen"
for theme in ("dark", "light"):
    w.apply_theme(theme)
    w.lang_combo.setCurrentIndex(w.lang_combo.findData("th"))
    w._on_preset_selected(PresetId.BEST_BALANCE)
    ctl.selected_files.clear()
    w._refresh_selection_summary()
    w._switch_page(0)
    save(f"{theme}_dashboard_empty")
    ctl.selected_files.extend(files)
    w._refresh_selection_summary()
    for i, name in ((0, "dashboard"), (2, "queue"), (3, "history"), (4, "settings")):
        w._switch_page(i)
        save(f"{theme}_{name}")
    w._switch_page(0)
    save(f"{theme}_dashboard_full", w.pages.widget(0))
    w.lang_combo.setCurrentIndex(w.lang_combo.findData("en"))
    w._on_preset_selected(PresetId.CUSTOM_SIZE)
    w.target_size_spin.setValue(250)
    save(f"{theme}_dashboard_custom_en")
    w.btn_toggle_export_options.click()
    save(f"{theme}_dashboard_advanced_en", w.advanced_dialog)
    w.advanced_dialog.accept()
print("ok")
