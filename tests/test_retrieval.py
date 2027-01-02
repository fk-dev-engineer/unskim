"""Offline host-decision contracts. These tests do not open players or grade prose."""
import subprocess
import sys
import unittest

from scripts import watch


class Retrieval(unittest.TestCase):
    def test_prefer_compatible_native_then_player(self):
        available = ["player", "native", "official"]
        self.assertEqual(watch.plan(available)["action"], "native")
        self.assertEqual(watch.plan(available, ["native"])["action"], "player")

    def test_optional_prompt_only_once(self):
        self.assertEqual(watch.plan(barrier="optional")["action"], "dismiss")
        blocked = watch.plan(["frames"], ["dismiss"], barrier="optional")
        self.assertEqual(blocked["action"], "stop")
        self.assertEqual(blocked["scope"], "status_only")

    def test_gate_beats_all_fallbacks(self):
        for gate in ("age", "login", "private", "removed", "denied", "challenge", "device_limit"):
            with self.subTest(gate=gate):
                state = watch.plan(watch.ROUTES, ["dismiss"], barrier=gate)
                self.assertEqual((state["action"], state["reason"]), ("stop", gate))

    def test_no_tool_is_not_a_platform_refusal(self):
        self.assertEqual(watch.plan()["reason"], "no_tool")
        for reason in ("unsupported", "unavailable"):
            self.assertEqual(watch.plan(barrier=reason)["reason"], reason)
            self.assertEqual(watch.plan(["player"], barrier=reason)["action"], "player")

    def test_wrong_item_discards_all_observations(self):
        for tried, expected in (([], "reselect"), (["reselect"], "stop")):
            result = watch.plan(["audio"], tried, ["frames"], "wrong", sufficient=True)
            self.assertEqual(result["action"], expected)
            self.assertEqual(result["inspected"], [])
            self.assertEqual(result["scope"], "status_only")

    def test_unknown_target_cannot_support_an_answer(self):
        result = watch.plan(["frames", "official"], observed=["audio"], sufficient=True)
        self.assertEqual(result["scope"], "status_only")
        self.assertEqual(result["action"], "official")

    def test_missing_audio_preserves_visuals(self):
        result = watch.plan(["audio", "frames", "captions"], ["audio"], ["frames"], "yes")
        self.assertEqual(result["action"], "captions")
        self.assertEqual(result["scope"], "partial")
        self.assertEqual(result["inspected"], ["frames"])

    def test_missing_captions_continue_without_them(self):
        result = watch.plan(["captions", "audio"], ["captions"], ["frames"], "yes")
        self.assertEqual(result["action"], "audio")
        self.assertEqual(watch.plan(observed=["frames"], match="yes",
                                    sufficient=True)["scope"], "answer")

    def test_metadata_never_unlocks_content(self):
        for match in ("yes", "unknown"):
            result = watch.plan(observed=["metadata"], match=match, sufficient=True)
            self.assertEqual(result["scope"], "status_only")
            self.assertEqual(result["reason"], "metadata_only")

    def test_partial_cannot_answer_visual_question_from_transcript(self):
        result = watch.plan(observed=["transcript"], match="yes", sufficient=True,
                            needs=["frames"])
        self.assertEqual(result["scope"], "partial")
        self.assertEqual(result["reason"], "incomplete")

    def test_retry_is_bounded_then_official_source(self):
        self.assertEqual(watch.plan(barrier="temporary")["action"], "retry")
        result = watch.plan(["player", "official"], ["player", "retry"], barrier="temporary")
        self.assertEqual(result["action"], "official")
        self.assertEqual(watch.plan(tried=["retry"], barrier="temporary")["action"], "stop")

    def test_transcript_precedes_stalled_visual_sampling(self):
        result = watch.plan(["transcript", "frames", "audio"], ["player"], match="yes")
        self.assertEqual(result["action"], "transcript")
        self.assertEqual(result["scope"], "status_only")

    def test_gate_preserves_only_already_inspected_observations(self):
        result = watch.plan(["official"], observed=["metadata", "frames"],
                            match="yes", barrier="device_limit")
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["scope"], "partial")
        self.assertEqual(result["inspected"], ["frames"])

    def test_reject_unknown_labels_without_leaking_them(self):
        proc = subprocess.run([sys.executable, "-B", watch.__file__, "plan",
                               "--observed", "secret-string"], capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("secret-string", proc.stdout + proc.stderr)


class LinkCapabilityTests(unittest.TestCase):
    URL = "https://www.youtube.com/watch?v=Example_123"

    def test_browser_route_does_not_require_external_video_backend(self):
        result = watch.link_check(self.URL, ["browser", "file_video"])
        self.assertEqual(result["next_action"], "player")
        self.assertIn("transcript", result["candidate_routes"])
        self.assertFalse(result["retrieval_verified"])

    def test_file_only_tool_does_not_accept_social_links(self):
        result = watch.link_check(self.URL, ["file_video"])
        self.assertEqual(result["diagnosis"], "file_tool_only")
        self.assertEqual(result["next_action"], "stop")

    def test_public_publisher_text_fallback(self):
        result = watch.link_check(self.URL, ["web_text"])
        self.assertEqual(result["candidate_routes"], ["official"])
        self.assertFalse(result["retrieval_verified"])

    def test_native_url_support_is_distinct_from_file_support(self):
        result = watch.link_check(self.URL, ["url_video", "browser"])
        self.assertEqual(result["next_action"], "native")

    def test_no_host_is_not_a_platform_denial(self):
        result = watch.link_check(self.URL)
        self.assertEqual(result["diagnosis"], "no_compatible_link_tool")
        self.assertFalse(result["retrieval_verified"])

    def test_cli_reports_candidate_routes(self):
        import json
        proc = subprocess.run([sys.executable, "-B", watch.__file__, "link-check",
                               self.URL, "--host", "browser"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["next_action"], "player")
