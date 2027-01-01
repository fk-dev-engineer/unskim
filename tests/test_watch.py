"""Offline regression checks for URL routing, privacy and evidence extraction."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts import watch


ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.youtube.com/watch?v=DEMO_ID_001"
REEL = "https://www.instagram.com/reel/DEMO_ID_001/"
SECRET = "synthetic-test-value"
SETTINGS = {"GEMINI_API_KEY": SECRET, "GEMINI_MODEL": "synthetic-model"}


def cli(*args, **settings):
    env = dict(os.environ, GEMINI_API_KEY="", GEMINI_MODEL="")
    env.update(settings)
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts/watch.py"), *map(str, args)],
        capture_output=True, text=True, env=env, timeout=30,
    )


def read(folder, name="manifest.json"):
    return json.loads((folder / name).read_text(encoding="utf-8"))


class TemporaryOutput(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "new evidence"


class RoutingTests(TemporaryOutput):
    def test_route_reports_classification_and_discards_tracking(self):
        cases = [
            (URL + "&si=discard", "youtube", "video", URL),
            ("https://youtu.be/DEMO_ID_001?t=15", "youtube", "video", URL),
            ("https://m.youtube.com/shorts/DEMO_ID_001", "youtube", "short", URL),
            ("https://youtube.com/live/DEMO_ID_001", "youtube", "live", URL),
            (REEL + "?igsh=discard#comment", "instagram", "reel", REEL),
            (REEL.replace("/reel/", "/demo.user/reel/"), "instagram", "reel", REEL),
            (REEL.replace("/reel/", "/reels/"), "instagram", "reel", REEL),
            (REEL.replace("/reel/", "/p/"), "instagram", "post", REEL.replace("/reel/", "/p/")),
            ("https://tiktok.com/@demo/video/1234567891234567899?ref=discard",
             "tiktok", "video", "https://www.tiktok.com/@demo/video/1234567891234567899"),
        ]
        for link, platform, kind, canonical in cases:
            with self.subTest(link=link):
                self.assertEqual(watch.route(link), {
                    "platform": platform, "kind": kind, "url": canonical,
                    "status": "classified_only",
                })
        result = cli("route", REEL + "?igsh=" + SECRET)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["url"], REEL)
        self.assertNotIn(SECRET, result.stdout + result.stderr)

    def test_invalid_or_ambiguous_urls_are_refused(self):
        for link in (
            URL.replace("https", "http"), URL.replace("www.", "name:pw@www."),
            URL.replace(".com", ".com:443"), URL.replace(".com", ".com.example.invalid"),
            URL + "&v=DEMO_ID_002", URL + "&v=", URL + "/extra", URL + "\n",
            REEL + "more", REEL.replace("www.", "bad@www."),
            "https://www.youtube.com/shorts/DEMO_ID_001/extra",
            "https://www.instagram.com/stories/DEMO_ID_001", "file:///demo.mp4",
            "https://example.invalid/private.mp4", "https://youtu.be/short",
        ):
            with self.subTest(link=link), self.assertRaises(ValueError):
                watch.route(link)

    def test_error_does_not_echo_invalid_url(self):
        result = cli("route", "https://example.invalid/?token=" + SECRET)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(SECRET, result.stderr + result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_doctor_and_missing_tools(self):
        result = cli("doctor", PATH="", **SETTINGS)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(SECRET, result.stdout)
        self.assertNotIn(SETTINGS["GEMINI_MODEL"], result.stdout)
        report = json.loads(result.stdout)
        self.assertNotIn("gemini_key_configured", report)
        self.assertFalse(report["ffmpeg"])
        self.assertFalse(report["ffprobe"])
        result = cli("local", "private.mp4", "--out", self.out, PATH="")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.out.exists())

    def test_youtube_alias_only_classifies_youtube(self):
        result = cli("youtube", URL + "&si=" + SECRET)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), watch.route(URL))
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        self.assertNotEqual(cli("youtube", REEL).returncode, 0)

    def test_retired_provider_flags_cannot_create_output(self):
        for args in (["--out", self.out], ["--consent-external"],
                     ["--consent-external", "--out", self.out]):
            with self.subTest(args=args):
                result = cli("youtube", URL + "&si=" + SECRET, *args, **SETTINGS)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(SECRET, result.stdout + result.stderr)
                self.assertFalse(self.out.exists())


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg and ffprobe required")
class LocalTests(TemporaryOutput):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.media = Path(tmp.name) / "fixture with spaces.mkv"
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin",
            "-f", "lavfi", "-i", "color=c=red:size=96x64:rate=8:duration=1",
            "-f", "lavfi", "-i", "color=c=blue:size=96x64:rate=8:duration=1",
            "-f", "lavfi", "-i", "anullsrc=cl=mono:r=8000:d=2",
            "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[out]",
            "-map", "[out]", "-map", "2:a", "-c:v", "ffv1", "-c:a", "pcm_s16le", cls.media,
        ], check=True, timeout=30)
        cls.audio = Path(tmp.name) / "silence.wav"
        with wave.open(str(cls.audio), "wb") as writer:
            writer.setparams((1, 2, 16000, 0, "NONE", "none"))
            writer.writeframes(bytes(32000))

    def test_default_no_transcription_and_actual_scene_colors(self):
        result = cli("local", self.media, "--out", self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = read(self.out)
        self.assertTrue(manifest["audio_present"])
        self.assertEqual(manifest["transcript_status"], "not requested")
        self.assertFalse((self.out / "transcript.json").exists())
        self.assertEqual(manifest["source"], "local")
        self.assertEqual(manifest["scene_extra_count"], 1)
        if os.name == "posix":
            self.assertEqual(self.out.stat().st_mode & 0o077, 0)
        frames = read(self.out, "frames.json")
        self.assertEqual([row["seconds"] for row in frames], [0.0, 1.0])
        for row, dominant in zip(frames, (0, 2)):
            image = (self.out / row["file"]).resolve()
            self.assertTrue(image.is_relative_to(self.out.resolve()))
            self.assertTrue(image.read_bytes().startswith(b"\xff\xd8"))
            rgb = subprocess.check_output([
                "ffmpeg", "-v", "error", "-nostdin", "-i", image, "-vf", "scale=1:1",
                "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1",
            ], timeout=30)
            self.assertEqual(len(rgb), 3)
            self.assertGreater(rgb[dominant], 200)
            self.assertLess(sum(rgb) - rgb[dominant], 50)

    def test_acquire_samples_a_real_scene_cut(self):
        result = cli("acquire", self.media, "--out", self.out, "--max-frames", 5)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        manifest = read(self.out)
        self.assertEqual(manifest["sampling_profile"], "demonstration")
        self.assertEqual(manifest["scene_extra_count"], 1)
        times = [row["seconds"] for row in read(self.out, "frames.json")]
        self.assertIn(1.0, times)
        self.assertLessEqual(len(times), 5)

    def test_frame_cap_includes_scene_changes(self):
        result = cli("local", self.media, "--out", self.out, "--max-frames", 1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(read(self.out)["frame_count"], 1)
        self.assertEqual(len(read(self.out, "frames.json")), 1)

    def test_detail_clamps_interval(self):
        result = cli("detail", self.media, "--start", 1, "--end", 8, "--out", self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(read(self.out)["requested_interval"], [1.0, 2.0])
        self.assertEqual([r["seconds"] for r in read(self.out, "frames.json")], [1.0, 1.5])
        self.assertFalse((self.out / "transcript.json").exists())

    def test_invalid_ranges_and_audio_flags_rejected_before_output(self):
        for command, args in (
            ("local", ["--interval", "nan"]), ("local", ["--max-frames", 0]),
            ("local", ["--max-frames", 1001]), ("local", ["--no-audio", "--whisper-model", "missing"]),
            ("detail", ["--start", 2, "--end", 3]), ("detail", ["--start", 1, "--end", "inf"]),
        ):
            with self.subTest(args=args):
                result = cli(command, self.media, *args, "--out", self.out)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.out.exists())

    def test_existing_evidence_untouched(self):
        self.out.mkdir()
        marker = self.out / "manifest.json"
        marker.write_bytes(b"keep")
        result = cli("local", self.media, "--out", self.out)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(marker.read_bytes(), b"keep")

    def test_corrupt_input_and_local_playlist_refused(self):
        media = self.base / "private.mp4"
        for data in (b"unreadable", b"ffconcat version 1.0\nfile 'missing.mp4'\n"):
            media.write_bytes(data)
            result = cli("local", media, "--out", self.out)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn(media.name, result.stderr)
            self.assertFalse(self.out.exists())

    def test_audio_only_no_useful_evidence_returns_failure(self):
        result = cli("local", self.audio, "--whisper-model", self.base, "--out", self.out)
        self.assertNotEqual(result.returncode, 0)
        manifest = read(self.out)
        self.assertEqual(manifest["status"], "incomplete")
        self.assertEqual(manifest["transcript_status"], "unavailable")
        self.assertTrue(manifest["warnings"])
        self.assertEqual(read(self.out, "frames.json"), [])
        self.assertFalse((self.out / "transcript.json").exists())

    def test_missing_model_preserves_frames(self):
        result = cli("local", self.media, "--whisper-model", self.base, "--out", self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = read(self.out)
        self.assertEqual(manifest["status"], "extracted")
        self.assertEqual(manifest["transcript_status"], "unavailable")
        self.assertTrue(manifest["warnings"])
        self.assertTrue(read(self.out, "frames.json"))

    def test_transcription_output_contract_with_mock_recognizer(self):
        args = SimpleNamespace(mode="local", video=self.audio, out=self.out, interval=8,
                               max_frames=2, no_scenes=False, no_audio=False, whisper_model=self.base)
        rows = [{"start": 0.1, "end": 0.9, "text": "Synthetic words."}]
        with patch.object(watch, "transcribe", return_value=(rows, "en")) as transcribe:
            with contextlib.redirect_stdout(io.StringIO()):
                watch.local(args)
            transcribe.assert_called_once()
        self.assertEqual(read(self.out, "transcript.json"), rows)
        manifest = read(self.out)
        self.assertEqual(manifest["last_speech_end"], 0.9)
        self.assertEqual(manifest["transcript_status"], "generated")

    def test_scene_timeout_keeps_uniform_samples(self):
        args = SimpleNamespace(mode="local", video=self.media, out=self.out, interval=1,
                               max_frames=3, no_scenes=False, no_audio=True, whisper_model=None)
        with patch.object(watch, "scene_times", side_effect=subprocess.TimeoutExpired("ffmpeg", 1)):
            with contextlib.redirect_stdout(io.StringIO()):
                watch.local(args)
        self.assertEqual([r["seconds"] for r in read(self.out, "frames.json")], [0.0, 1.0])
        self.assertTrue(read(self.out)["warnings"])

    def test_missing_tokenizer_refuses_to_start_recognizer(self):
        (self.base / "model.bin").touch()
        with self.assertRaises(ValueError):
            watch.transcribe(self.audio, self.base)
