"""Qt integration for the mixed-media import and persistent output settings."""
from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
import warnings

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from pocketvideo.core.config import SettingsManager
from pocketvideo.core.models import (
    AfterExportAction, CompatibilityMode, ImagePreset, MediaMetadata, OutputPolicy,
    PresetId, VideoStreamInfo,
)
from pocketvideo.ui.controller import AppController
from pocketvideo.ui.main_window import PYSIDE6_AVAILABLE

if PYSIDE6_AVAILABLE:
    from PySide6 import QtCore, QtGui, QtWidgets
    from PySide6.QtCore import Qt
    from pocketvideo.ui.main_window import PocketVideoMainWindow


@unittest.skipUnless(PYSIDE6_AVAILABLE, "PySide6 not installed")
class MixedMediaUITests(unittest.TestCase):
    def test_photo_gallery_and_output_settings_persist(self) -> None:
        from PIL import Image
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        with tempfile.TemporaryDirectory(prefix="pv_ui_mixed_") as d:
            root = Path(d)
            img = root / "ทดสอบ_ภาพมือถือ.jpg"
            Image.new("RGB", (96, 64), (120, 80, 30)).save(img, "JPEG")
            controller = AppController(settings_manager=SettingsManager(root / "settings"))
            added, errors = controller.add_files([img])
            self.assertFalse(errors, errors)
            self.assertEqual(len(added), 1)
            self.assertEqual(added[0].media_kind, "image")

            window = PocketVideoMainWindow(controller)
            try:
                window.resize(1366, 768)
                window.show()
                app.processEvents()
                window._refresh_selection_summary()
                self.assertEqual(window.creator_credit_label.text(), "Created by Firm Impulse")
                self.assertEqual(window.file_table.rowCount(), 1)
                self.assertIn("96×64", window.file_table.cellWidget(0, 1).meta_label.text())
                self.assertEqual(window.file_table.cellWidget(0, 2).name_label.text(), "—")
                self.assertEqual(window.batch_estimate_label.text(), "—")
                self.assertTrue(img.exists())
                window.suffix_edit.setText("_ใหม่")
                window.image_format_combo.setCurrentIndex(
                    window.image_format_combo.findData("heic")
                )
                window.image_preset_combo.setCurrentIndex(
                    window.image_preset_combo.findData(ImagePreset.SMALLEST.value)
                )
                window.output_policy_combo.setCurrentIndex(
                    window.output_policy_combo.findData(OutputPolicy.KEEP_BOTH.value)
                )
                window.after_action_combo.setCurrentIndex(
                    window.after_action_combo.findData(AfterExportAction.NONE.value)
                )
                self.assertTrue(window._on_output_preferences_changed())
                controller2 = AppController(
                    settings_manager=SettingsManager(root / "settings")
                )
                self.assertEqual(controller2.filename_suffix, "_ใหม่")
                self.assertEqual(controller2.image_output_format, "heic")
                self.assertEqual(controller2.image_preset, ImagePreset.SMALLEST)
                self.assertEqual(controller2.output_policy, OutputPolicy.KEEP_BOTH)
                self.assertEqual(controller2.settings.after_export_action, "none")

                # Removes the file *only* from selection, never from disk.
                window._remove_imported_file(img)
                self.assertEqual(len(controller.selected_files), 0)
                self.assertTrue(img.exists())
            finally:
                window.close()
                app.processEvents()

    def test_video_estimates_follow_preset_and_operation(self) -> None:
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        with tempfile.TemporaryDirectory(prefix="pv_ui_estimates_") as d:
            root = Path(d)
            controller = AppController(settings_manager=SettingsManager(root / "settings"))
            video = VideoStreamInfo(
                index=0, codec_name="h264", codec_long_name="H.264", profile="High",
                width=1920, height=1080, fps=30, avg_frame_rate_raw="30/1",
                r_frame_rate_raw="30/1", is_vfr=False, bit_rate=8_388_608,
                pix_fmt="yuv420p", bit_depth=8, rotation=0,
            )
            controller.selected_files = [
                MediaMetadata(root / f"source-{index}.mp4", "mp4", 100, 100 * 1024**2,
                              8_388_608, video_streams=[video])
                for index in range(24)
            ]
            window = PocketVideoMainWindow(controller)
            try:
                window.resize(1366, 768)
                window.show()
                app.processEvents()
                estimate = window.file_table.cellWidget(0, 2).name_label
                self.assertEqual(estimate.text(), "≈ 45.0 MB")
                window.preset_rows[PresetId.MAX_SPACE_SAVING].button.click()
                window.chk_max_two_pass.setChecked(True)
                self.assertEqual(estimate.text(), "≈ 51.0 MB")
                window.preset_rows[PresetId.CUSTOM_SIZE].button.click()
                window.target_size_spin.setValue(25)
                self.assertEqual(estimate.text(), "≈ 25.0 MB")
                window.compat_buttons[CompatibilityMode.MAX_COMPATIBILITY].click()
                self.assertEqual(controller.compatibility_mode, CompatibilityMode.MAX_COMPATIBILITY)
                window.operation_buttons["convert"].click()
                self.assertEqual(estimate.text(), "≈ 100.0 MB")
                window.operation_buttons["compress"].click()
                self.assertEqual(estimate.text(), "≈ 25.0 MB")
                window._remove_imported_file(controller.selected_files[0].file_path)
                controller.selected_files[0].duration_seconds = 0
                window._refresh_selection_summary()
                self.assertEqual(window.batch_estimate_label.text(), "—")

                scroll = window.file_table.verticalScrollBar()
                self.assertGreater(scroll.maximum(), 0)
                start = window.btn_start_compress
                y = start.mapTo(window, QtCore.QPoint(0, start.height())).y()
                scroll.setValue(scroll.maximum())
                app.processEvents()
                self.assertEqual(start.mapTo(window, QtCore.QPoint(0, start.height())).y(), y)
                self.assertLess(y, window.height())

                # A local drop over the populated table viewport reaches the card.
                dropped = []
                window.drop_zone.files_dropped.connect(dropped.append)
                mime = QtCore.QMimeData()
                mime.setUrls([QtCore.QUrl.fromLocalFile(str(root))])
                point = QtCore.QPoint(8, 8)
                # The QPoint overload also supports the project's Qt 6.6 minimum.
                with warnings.catch_warnings(action="ignore", category=DeprecationWarning):
                    enter = QtGui.QDragEnterEvent(
                        point, Qt.DropAction.CopyAction, mime,
                        Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                    )
                drop = QtGui.QDropEvent(QtCore.QPointF(point), Qt.DropAction.CopyAction, mime,
                                       Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
                window.drop_zone.files_dropped.disconnect(window._on_paths_dropped)
                app.sendEvent(window.file_table.viewport(), enter)
                app.sendEvent(window.file_table.viewport(), drop)
                self.assertEqual(dropped, [[root.as_posix()]])
            finally:
                window.close()
                app.processEvents()


if __name__ == "__main__":
    unittest.main(verbosity=2)
