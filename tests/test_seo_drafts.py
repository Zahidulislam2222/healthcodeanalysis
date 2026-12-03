"""Offline tests for scripts/draft_articles.py: budget guard, draft labelling, no publishing."""

from __future__ import annotations

import importlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
drafts = importlib.import_module("draft_articles")


def fake_post(cost=0.03, text="# Title\nMeta description: x\n## Draft\nBody [source needed]"):
    calls = []

    def post(endpoint, headers, payload, timeout):
        calls.append({"endpoint": endpoint, "payload": payload, "auth": headers["Authorization"].startswith("Bearer ")})
        return {"choices": [{"message": {"content": text}}], "usage": {"cost": cost}}

    return post, calls


class DraftArticleTests(unittest.TestCase):
    def setUp(self):
        self.config = drafts.load_config()
        self.topics = self.config["topics"]

    def test_config_is_safe_by_construction(self):
        prompt = " ".join(self.config["system_prompt"])
        for phrase in ["never publish", "Never invent sources", "[source needed]", "No medical advice"]:
            self.assertIn(phrase, prompt)
        self.assertIs(self.config["provider"]["zdr"], True)
        self.assertLessEqual(self.config["run_budget_usd"], 1.0)

    def test_drafts_are_labelled_unverified_and_noindex(self):
        post, calls = fake_post()
        with tempfile.TemporaryDirectory() as folder:
            result = drafts.generate(self.config, self.topics[:1], "sk-or-test", Path(folder), post, today="2026-12-04")
            text = Path(result["written"][0]["file"]).read_text(encoding="utf-8")
        for line in ["status: draft", "noindex: true", "review_required: true", "verified: false"]:
            self.assertIn(line, text)
        self.assertNotIn("sk-or-test", text)
        self.assertEqual(calls[0]["payload"]["provider"], self.config["provider"])
        self.assertEqual(calls[0]["payload"]["reasoning"], self.config["reasoning"])
        self.assertNotIn("temperature", calls[0]["payload"])

    def test_budget_stops_before_overspending(self):
        config = dict(self.config, run_budget_usd=0.06)
        post, calls = fake_post(cost=0.05)
        with tempfile.TemporaryDirectory() as folder:
            result = drafts.generate(config, self.topics, "sk-or-test", Path(folder), post, today="2026-12-04")
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(result["skipped_for_budget_or_empty"]), len(self.topics) - 1)
        self.assertLessEqual(result["spent_usd"], config["run_budget_usd"])

    def test_empty_answer_writes_nothing(self):
        post, _ = fake_post(text="   ")
        with tempfile.TemporaryDirectory() as folder:
            result = drafts.generate(self.config, self.topics[:1], "sk-or-test", Path(folder), post, today="2026-12-04")
            self.assertEqual(list(Path(folder).iterdir()), [])
        self.assertEqual(result["written"], [])

    def test_cost_falls_back_to_token_prices(self):
        usage = {"prompt_tokens": 1000, "completion_tokens": 2000}
        price = self.config["price_per_million_usd"]
        expected = (1000 * price["input"] + 2000 * price["output"]) / 1_000_000
        self.assertAlmostEqual(drafts.actual_cost(self.config, usage, 9.9), expected)
        self.assertEqual(drafts.actual_cost(self.config, {}, 0.42), 0.42)

    def test_provider_failure_keeps_the_summary_and_counts_the_reservation(self):
        replies = iter(["ok", "fail"])

        def post(endpoint, headers, payload, timeout):
            if next(replies) == "fail":
                raise drafts.ProviderError("OpenRouter returned HTTP 402: credits")
            return {"choices": [{"message": {"content": "# Draft"}}], "usage": {"cost": 0.01}}

        config = dict(self.config, max_drafts_per_run=3)
        topics = [dict(self.topics[0], slug=f"topic-{n}") for n in range(5)]
        with tempfile.TemporaryDirectory() as folder:
            result = drafts.generate(config, topics, "sk-or-test", Path(folder), post, today="2026-12-04")
        self.assertEqual(len(result["written"]), 1)
        self.assertIn("topic-1", result["error"])
        self.assertEqual(result["not_attempted"], ["topic-2", "topic-3", "topic-4"])
        self.assertGreater(result["spent_usd"], 0.01)

    def test_topics_beyond_the_run_limit_are_reported(self):
        post, calls = fake_post()
        config = dict(self.config, max_drafts_per_run=1)
        with tempfile.TemporaryDirectory() as folder:
            result = drafts.generate(config, self.topics[:2], "sk-or-test", Path(folder), post, today="2026-12-04")
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["not_attempted"], [self.topics[1]["slug"]])

    def test_empty_key_file_is_a_clear_error(self):
        with tempfile.TemporaryDirectory() as folder:
            empty = Path(folder) / "key.txt"
            empty.write_text("\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"HEALTHCODE_OPENROUTER_KEY": ""}), self.assertRaises(SystemExit):
                drafts.read_key(str(empty))


if __name__ == "__main__":
    unittest.main()
