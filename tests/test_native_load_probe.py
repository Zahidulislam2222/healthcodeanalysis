"""The load probe must only ever target loopback or private addresses."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
load_probe = importlib.import_module("load_probe")


class LoadProbeTargetTests(unittest.TestCase):
    def test_accepts_loopback_and_private_targets(self):
        for base in ["http://127.0.0.1:8890", "http://localhost:8890/", "http://10.128.0.5", "http://[fd00::5]:8080"]:
            self.assertTrue(load_probe.require_private_target(base).startswith("http"), base)

    def test_refuses_public_named_or_malformed_targets(self):
        for base in [
            "https://example.com",
            "http://8.8.8.8",
            "http://169.254.169.254",
            "http://[2001:4860::8888]",
            "ftp://127.0.0.1",
            "http://127.0.0.1/wp-admin",
            "http://127.0.0.1?x=1",
            "127.0.0.1:8890",
        ]:
            with self.assertRaises(ValueError, msg=base):
                load_probe.require_private_target(base)

    def test_percentile_handles_empty_and_small_samples(self):
        self.assertEqual(load_probe.percentile([], 0.95), 0.0)
        self.assertEqual(load_probe.percentile([0.1, 0.2, 0.3], 0.5), 0.2)
        self.assertEqual(load_probe.percentile([0.1, 0.2, 0.3], 0.99), 0.3)


if __name__ == "__main__":
    unittest.main()
