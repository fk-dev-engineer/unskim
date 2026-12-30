import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WINDOW = Path(__file__).resolve().parents[1] / "scripts" / "window.py"


class WindowTest(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.root = Path(private.name)
        self.index = self.root / "frames.json"
        self.index.write_text(json.dumps([
            {"seconds": n, "file": f"frames/{n:05d}.jpg"} for n in (1, 2, 3)
        ]))
        (self.root / "transcript.json").write_text(json.dumps([
            {"start": n, "end": n + 2, "text": str(n)} for n in range(4)
        ]))

    def select(self, *args, ok=True, start=2, end=3):
        result = subprocess.run([sys.executable, str(WINDOW), "--start", str(start),
                                 "--end", str(end), *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(str(self.root), result.stderr)
        self.assertFalse(result.stdout)

    def test_overlaps_and_boundaries(self):
        output = self.select("--evidence", self.root)
        self.assertEqual([c["start"] for c in output["cues"]], [1, 2])
        self.assertEqual(output["frames"], [{"seconds": 2, "file": "frames/00002.jpg"}])
        empty = self.select("--evidence", self.root, start=5, end=6)
        self.assertEqual(empty["status"], "no_matching_records")

    def test_srt_override(self):
        path = self.root / "offset.srt"
        path.write_bytes(b"1\r\n00:00:01,500 --> 00:00:02,100\r\nA\r\nB\r\n")
        output = self.select("--evidence", self.root, "--captions", path)
        self.assertEqual(output["cues"], [{"start": 1.5, "end": 2.1, "text": "A\nB"}])
        self.assertEqual(len(output["frames"]), 1)

    def test_vtt_note_and_settings(self):
        path = self.root / "lecture.vtt"
        path.write_text("\ufeffWEBVTT\n\nNOTE ignore\n\nid\n00:02.000 --> 00:03.000 align:end\nπ\n",
                        encoding="utf-8")
        output = self.select("--captions", path)
        self.assertEqual(output["cues"][0]["text"], "π")
        self.assertFalse(output["frames"])

    def test_export_points_preserve_unknown_ends(self):
        path = self.root / "watch.txt"
        path.write_text("YouTube transcript\nLanguage: en\n[1:00:02] A\n[60:03] B")
        output = self.select("--captions", path, start=3602, end=3603)
        self.assertEqual(output["cues"], [{"start": 3602, "end": None, "text": "A"}])

        later = self.select("--captions", path, start=3603, end=3604)
        self.assertEqual(later["cues"][0]["start"], 3603)

    def test_invalid_windows_and_records(self):
        for value in ("nan", "inf", "3", "-1"):
            self.select("--evidence", self.root, start=value, ok=False)
        for value in ('[{"seconds":2,"file":"../private.jpg"}]', "null", "{}"):
            self.index.write_text(value)
            self.select("--evidence", self.root, ok=False)

    def test_malformed_file_does_not_leak(self):
        path = self.root / "secrets.srt"
        for row in ("00:00:04,000 --> 00:00:01,000\nprivate", "unknown", ""):
            path.write_text(row)
            self.select("--captions", path, ok=False)

    def test_malformed_arguments_do_not_echo_values(self):
        marker = "synthetic-private-marker"
        for args in (
            ["--start", marker, "--end", "2", "--evidence", str(self.root)],
            ["--start", "0", "--end", "2", "--evid", str(self.root), marker],
            ["--start", "0", "--end", "2", "--evid", str(self.root)],
        ):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, str(WINDOW), *args],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(marker, result.stdout + result.stderr)
                self.assertNotIn(str(self.root), result.stdout + result.stderr)
