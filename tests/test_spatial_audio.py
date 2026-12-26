"""iPhone spatial audio (APAC): FFmpeg lists the track but cannot decode it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from pocketvideo.core.i18n import Translator
from pocketvideo.core.models import (
    AudioStreamInfo,
    EncodingJobSpec,
    JobStatus,
    OperationMode,
    PresetId,
)
from pocketvideo.media.binaries import resolve_binaries
from pocketvideo.media.encoder import EncodingValidationError, build_encode_plan
from pocketvideo.media.probe import inspect_media
from pocketvideo.queue.manager import QueueManager


class SpatialAudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.binaries = resolve_binaries()
        cls.root = Path(tempfile.mkdtemp(prefix="pv_spatial_"))
        cls.addClassCleanup(shutil.rmtree, cls.root, ignore_errors=True)
        cls.source = cls.root / "iphone.mov"
        # Two real tracks; the tests relabel the second one as APAC, since
        # FFmpeg cannot create APAC audio.
        subprocess.run(
            [
                str(cls.binaries.ffmpeg), "-v", "error", "-y",
                "-f", "lavfi", "-i", "testsrc=size=320x180:rate=30:duration=1",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                "-map", "0:v", "-map", "1:a", "-map", "1:a",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(cls.source),
            ],
            check=True,
        )
        cls.plain = inspect_media(cls.source, cls.binaries)
        aac, second = cls.plain.audio_streams
        cls.aac = aac
        cls.apac = AudioStreamInfo(second.index, "apple_apac", 4, 48000, 320_000)
        cls.iphone = replace(cls.plain, audio_streams=[aac, cls.apac])

    def spec(self, name: str, **kw) -> EncodingJobSpec:
        kw.setdefault("preset_id", PresetId.MAX_SPACE_SAVING)
        return EncodingJobSpec(input_path=self.source, output_path=self.root / name, **kw)

    def plan(self, media, spec):
        return build_encode_plan(spec, media, self.binaries, self.root / "work")

    @staticmethod
    def maps(cmd: list[str]) -> list[str]:
        return [cmd[i + 1] for i, a in enumerate(cmd) if a == "-map"]

    def test_only_decodable_audio_is_mapped_and_copied(self) -> None:
        plan = self.plan(self.iphone, self.spec("a.mp4"))
        self.assertEqual(self.maps(plan.passes[-1]), ["0:v:0", f"0:{self.aac.index}"])
        self.assertEqual(plan.audio_encoder, "copy")
        self.assertTrue(any("apple_apac" in w for w in plan.warnings))

    def test_normal_files_keep_all_audio_without_warning(self) -> None:
        plan = self.plan(self.plain, self.spec("b.mp4"))
        self.assertEqual(self.maps(plan.passes[-1]), ["0:v:0", "0:a?"])
        self.assertFalse(any("Unsupported audio" in w for w in plan.warnings))

    def test_target_size_and_conversion_skip_the_track(self) -> None:
        sized = self.plan(
            self.iphone, self.spec("c.mp4", preset_id=PresetId.CUSTOM_SIZE, target_size_mb=1)
        )
        self.assertNotIn(f"0:{self.apac.index}", self.maps(sized.passes[-1]))
        converted = self.plan(
            self.iphone, self.spec("d.mp4", operation_mode=OperationMode.CONVERT_TRANSCODE)
        )
        self.assertEqual(converted.effective_mode, OperationMode.SMART_REMUX)
        self.assertEqual(self.maps(converted.passes[0]), ["0:v:0", f"0:{self.aac.index}"])

    def test_never_exports_silent_video_when_only_apac_exists(self) -> None:
        with self.assertRaisesRegex(EncodingValidationError, "lose its sound"):
            self.plan(replace(self.plain, audio_streams=[self.apac]), self.spec("e.mp4"))

    def test_queue_exports_one_audio_track(self) -> None:
        spec = self.spec("f.mp4")
        queue = QueueManager(self.binaries, work_dir=self.root / "work")
        item = queue.enqueue(spec, input_metadata=self.iphone)
        self.assertTrue(queue.wait_for_all(timeout=60))
        self.assertEqual(item.status, JobStatus.COMPLETED, item.error_message)
        self.assertEqual(len(inspect_media(spec.output_path, self.binaries).audio_streams), 1)

    def test_warning_text_exists_in_both_languages(self) -> None:
        for lang in ("th", "en"):
            tr = Translator()
            tr.set_language(lang)
            self.assertIn("iPhone", tr.t("warn_spatial_audio"))


if __name__ == "__main__":
    unittest.main()
