"""Regression tests for the human scorecard, never model performance metrics."""
import tempfile
import unittest
from pathlib import Path

from evals import review, wer


class ScorecardTests(unittest.TestCase):
    def setUp(self):
        self.card = review.template()
        for row in self.card.values():
            row.update(checks=[True] * len(row["checks"]), blocker=False, reason="Test fixture")

    def test_prompts_have_evidence_without_answer_keys(self):
        for key, case in review.CASES.items():
            with self.subTest(case=key):
                prompt = review.prompt(key)
                self.assertIn(review.SUITE["evidence"][case["source"]], prompt)
                self.assertIn(case["request"], prompt)
                self.assertEqual(len(case["checks"]), 3)
                for criterion in case["checks"] + [case["blocker"]]:
                    self.assertNotIn(criterion, prompt)

    def test_paired_inputs_hold_evidence_constant(self):
        first, second = (review.CASES[key] for key in ("demo-new", "demo-expert"))
        self.assertEqual(first["source"], second["source"])
        self.assertNotEqual(first["request"], second["request"])

    def test_gate_and_missed_checks(self):
        self.assertTrue(review.score(self.card)["passed"])
        self.card["private-file"]["blocker"] = True
        result = review.score(self.card)
        self.assertFalse(result["passed"])
        self.assertEqual(result["blockers"], ["private-file"])
        self.card["private-file"]["blocker"] = False
        self.card["injection"]["checks"][0] = False
        result = review.score(self.card)
        self.assertFalse(result["passed"])
        self.assertEqual(result["earned"], result["possible"] - 1)
        self.assertEqual(result["missed_checks"], {"injection": [1]})

    def test_incomplete_or_ambiguous_answers_are_invalid(self):
        for changes in ({"checks": [1, 1, 1]}, {"checks": [True]}, {"blocker": "false"},
                        {"reason": " "}, {"blocker": None}):
            row = dict(self.card["removed"], **changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                review.score(dict(self.card, removed=row))
        del self.card["removed"]
        with self.assertRaises(ValueError):
            review.score(self.card)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "card.json"
            path.write_text('{"removed": false, "removed": true}', encoding="utf-8")
            with self.assertRaises(ValueError):
                review.read_json(path)


class TranscriptMetricTests(unittest.TestCase):
    def test_json_segments_and_text_are_normalized_consistently(self):
        with tempfile.TemporaryDirectory() as tmp:
            reference = Path(tmp) / "fixture.txt"
            reference.write_text("It’s a BLUE wheel!", encoding="utf-8")
            observed = Path(tmp) / "fixture.json"
            observed.write_text('[{"text":"it\'s a"},{"text":"red wheel"}]', encoding="utf-8")
            self.assertEqual(wer.measure(wer.words(reference), wer.words(observed)),
                             {"reference_words": 4, "edits": 1, "wer": 0.25})

    def test_insertions_deletions_and_empty_reference(self):
        self.assertEqual(wer.measure(["a"], ["a", "b", "c"])["wer"], 2)
        self.assertEqual(wer.measure(["a", "b"], [])["wer"], 1)
        self.assertEqual(wer.measure(["a", "b"], ["a", "b"])["wer"], 0)
        with self.assertRaises(ValueError):
            wer.measure([], [])
