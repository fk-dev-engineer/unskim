"""Acquisition contracts and portable offline regressions."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import socket
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import acquire, watch, window


VIDEO = "https://www.youtube.com/shorts/DEMO_ID_001"
REEL = "https://www.instagram.com/reel/DEMO_REEL/"
TIKTOK = "https://www.tiktok.com/@example/video/1234567890123456789"


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        temp = self.enter_temp()
        self.root = Path(temp)
        self.args = SimpleNamespace(target=VIDEO, out=self.root / "result", via="host",
                                    handoff=self.root / "receipt.json", track=None, media_id=None,
                                    api_version=None, max_frames=20, speech_seconds=600,
                                    whisper_model=None)

    def enter_temp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return directory.name

    def run_adapter(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = acquire.execute(self.args, watch.route, watch.local, watch.GATES)
        return code, json.loads(stream.getvalue())

    def receipt(self, **overrides):
        data = dict(schema=1, source=self.args.target, adapter="youtube-player", status="authorized")
        data.update(overrides)
        acquire.dump(self.args.handoff, data)

    def test_public_social_auto_needs_host(self):
        self.args.via, self.args.handoff = "auto", None
        for url, adapter in ((VIDEO, "youtube-player"), (REEL, "instagram-player"), (TIKTOK, "tiktok-player")):
            with self.subTest(adapter=adapter):
                self.args.target = url
                code, result = self.run_adapter()
                self.assertEqual((code, result["status"], result["adapter"]), (1, "host_required", adapter))
                self.assertFalse(self.args.out.exists())

    def test_approved_transcript_is_indexed_and_reused(self):
        (self.root / "cues.txt").write_text("[0:03] First step\n[0:11] Second step\n", encoding="utf-8")
        self.receipt(source="https://youtu.be/DEMO_ID_001", captions="cues.txt")
        code, result = self.run_adapter()
        self.assertEqual((code, result["channels"]), (0, ["timed_text"]))
        first = window.select(self.args.out, None, 0, 5)
        second = window.select(self.args.out, None, 10, 12)
        self.assertEqual(first["text_source"], "aligned_captions")
        self.assertEqual(first["cues"][0]["text"], "First step")
        self.assertEqual(second["cues"][0]["text"], "Second step")
        self.assertNotIn("DEMO_ID_001", (self.args.out / "manifest.json").read_text())

    def test_a_gate_ignores_a_caption_claim_in_receipt(self):
        for status in ("device_limit", "age", "login", "private"):
            self.receipt(status=status, captions="cues.txt")
            self.assertEqual(self.run_adapter()[1]["reason"], status)
            self.assertFalse(self.args.out.exists())

    def test_wrong_media_identity_and_metadata_only_fail_closed(self):
        self.receipt(source="https://youtu.be/OTHER_ID_01")
        self.assertEqual(self.run_adapter()[1]["reason"], "unverified_or_wrong_host_item")
        self.receipt(title="A convincing title")
        self.assertEqual(self.run_adapter()[1]["reason"], "no_usable_media_or_timed_evidence")
        self.assertFalse(self.args.out.exists())

    def test_player_receipt_rejects_direct_media_and_external_paths(self):
        self.receipt(captions="../other.txt")
        self.assertEqual(self.run_adapter()[1]["reason"], "invalid_handoff_path")
        (self.root / "hidden.mp4").touch()
        self.receipt(media="hidden.mp4")
        self.assertEqual(self.run_adapter()[1]["reason"], "player_adapter_requires_rendered_evidence")

    def test_failed_media_extraction_preserves_host_captions(self):
        (self.root / "cues.txt").write_text("[0:01] Visible caption\n", encoding="utf-8")
        (self.root / "unreadable.mp4").write_bytes(b"not a video")
        self.receipt(adapter="native", media="unreadable.mp4", captions="cues.txt")
        self.assertEqual(self.run_adapter()[0], 0)
        self.assertEqual(window.select(self.args.out, None, 0, 2)["cues"][0]["text"], "Visible caption")

    def test_bad_captions_leave_copied_host_frame(self):
        (self.root / "cues.txt").write_text("No timestamp", encoding="utf-8")
        # Test the receipt/copy contract without claiming that this header stub is decodable.
        (self.root / "sample.jpg").write_bytes(b"\xff\xd8\xff")
        self.receipt(captions="cues.txt", frames=[{"seconds": 3, "file": "sample.jpg"}])
        code, result = self.run_adapter()
        self.assertEqual((code, result["channels"]), (0, ["frames"]))
        manifest = json.loads((self.args.out / "manifest.json").read_text())
        self.assertIn("Caption parsing failed", manifest["warnings"][0])

    def test_direct_rejects_platform_and_local_destinations(self):
        for url in (VIDEO, "https://edge.googlevideo.com/videoplayback"):
            with self.assertRaisesRegex(acquire.AcquisitionError, "platform_adapter"):
                acquire.direct_url(url)
        for ip in ("127.0.0.1", "169.254.169.254", "224.0.0.1", "::1", "10.0.0.1"):
            with self.subTest(ip=ip), patch.object(
                acquire.socket, "getaddrinfo",
                return_value=[(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))],
            ):
                with self.assertRaisesRegex(acquire.AcquisitionError, "non_public"):
                    acquire.public_addresses("example.com")

    def test_transfer_limits_and_no_redirects(self):
        dest = self.root / "body"
        url = "https://example.com/media"
        for status, headers, chunks, reason in (
            (302, {}, [], "redirect_requires_host_resolution"),
            (200, {"Content-Type": "text/html"}, [], "response_is_not_expected_media_or_captions"),
            (200, {"Content-Type": "video/mp4", "Content-Length": "22"}, [], "response_size_limit"),
            (200, {"Content-Type": "video/mp4", "Content-Length": "3"}, [b"x", b""], "empty_or_incomplete_transfer"),
        ):
            with self.subTest(reason=reason), patch.object(acquire, "PublicHTTPS") as transport:
                conn = transport.return_value
                response = conn.getresponse.return_value
                response.status = status
                response.getheader.side_effect = lambda name, default=None: headers.get(name, default)
                response.read1.side_effect = chunks
                with self.assertRaisesRegex(acquire.AcquisitionError, reason):
                    acquire.fetch(url, dest, acquire.MEDIA_TYPES, 10)
                self.assertEqual(conn.request.call_count, 1)
                conn.close.assert_called_once()
                if dest.exists():
                    dest.unlink()

    def test_youtube_api_verifies_track_association_and_indexes_srt(self):
        self.args.via, self.args.handoff, self.args.track = "youtube-api", None, "caption_track"

        def api(url, dest, types, limit, bearer):
            self.assertEqual(bearer, "test_token_only")
            if "videoId=" in url:
                acquire.dump(dest, {"items": [{"id": "caption_track", "snippet": {"videoId": "DEMO_ID_001"}}]})
            else:
                self.assertTrue(url.endswith("/caption_track?tfmt=srt"))
                dest.write_text("1\n00:00:01,000 --> 00:00:03,000\nCaption text\n", encoding="utf-8")

        with patch.dict(acquire.os.environ, {"UNSKIM_YOUTUBE_TOKEN": "test_token_only"}), patch.object(
            acquire, "fetch", side_effect=api
        ):
            self.assertEqual(self.run_adapter()[0], 0)
        bundle = window.select(self.args.out, None, 0, 3)
        self.assertEqual(bundle["cues"][0]["start"], 1)

    def test_instagram_attachment_fetch_does_not_forward_bearer(self):
        scratch = self.root
        key = "instagram:DEMO_REEL"
        metadata = {"id": "1234567890", "permalink": REEL, "media_type": "VIDEO",
                    "media_url": "https://example.com/media.mp4"}

        def api(url, dest, types, limit, bearer=None):
            if "graph.instagram.com" in url:
                self.assertEqual(bearer, "test_token_only")
                acquire.dump(dest, metadata)
            else:
                self.assertIsNone(bearer)
                dest.write_bytes(b"media")

        with patch.dict(acquire.os.environ, {"UNSKIM_INSTAGRAM_TOKEN": "test_token_only"}), patch.object(
            acquire, "fetch", side_effect=api
        ) as fetch:
            media = acquire.instagram_media(key, "1234567890", "v27.0", scratch, watch.route)
            self.assertEqual(media.read_bytes(), b"media")
            metadata["permalink"] = REEL.replace("DEMO_REEL", "WRONG_REEL")
            with self.assertRaisesRegex(acquire.AcquisitionError, "different_media"):
                acquire.instagram_media(key, "1234567890", "v27.0", scratch, watch.route)
            self.assertEqual(fetch.call_count, 3)


if __name__ == "__main__":
    unittest.main()
