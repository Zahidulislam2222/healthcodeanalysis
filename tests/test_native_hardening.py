"""Regression checks for the 2026-12 hardening: single HSTS owner, env-owned proxy trust,
loopback-only local ports, no machine paths or retired endpoints, and site-guide wiring."""

from __future__ import annotations

import ast
import importlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "wordpress-native/scripts"))
native_settings = importlib.import_module("native_settings")


class HardeningTests(unittest.TestCase):
    def test_hsts_has_exactly_one_owner(self):
        php = (ROOT / "wordpress-native/plugin/security.php").read_text(encoding="utf-8")
        caddy = (ROOT / "wordpress-native/templates/site.caddy.j2").read_text(encoding="utf-8")
        self.assertNotRegex(php, r"header\(\s*'Strict-Transport-Security")
        self.assertEqual(len(re.findall(r"Strict-Transport-Security", caddy)), 1)

    def test_proxy_trust_comes_from_typed_environment(self):
        delivery = json.loads((ROOT / "wordpress-native/data/delivery.json").read_text(encoding="utf-8"))
        self.assertNotIn("trusted_proxy_cidrs", delivery)
        self.assertEqual(native_settings.parse_networks(""), ())
        self.assertEqual(native_settings.parse_networks("172.24.0.1/32, 10.0.0.0/8"), ("172.24.0.1/32", "10.0.0.0/8"))
        self.assertEqual(native_settings.parse_networks("fd00:1:2::/48"), ("fd00:1:2::/48",))
        for bad in [
            "0.0.0.0/0",
            "::/0",
            "not-a-network",
            "172.24.0.1/16",
            "0.0.0.0/1,128.0.0.0/1",
            "::ffff:0:0/96",
            "8.8.8.8/32",
            "10.0.0.0/7",
        ]:
            with self.assertRaises(ValueError):
                native_settings.parse_networks(bad)

    def test_anonymous_cache_bypass_is_limited_but_static_and_editors_are_not(self):
        template = (ROOT / "wordpress-native/templates/nginx.conf.j2").read_text(encoding="utf-8")
        delivery = json.loads((ROOT / "wordpress-native/data/delivery.json").read_text(encoding="utf-8"))
        for key in [
            "anonymous_dynamic_requests_per_second",
            "anonymous_dynamic_burst",
            "anonymous_dynamic_concurrency",
        ]:
            self.assertIsInstance(delivery[key], int)
            self.assertGreater(delivery[key], 0)
            self.assertIn("delivery." + key, template)
        # Key is set only for no cookie (0), no auth (0), cache skipped (1), not a static file (0).
        self.assertIn('"0010" $binary_remote_addr', template)
        self.assertRegex(template, r"\$static_asset \{[^}]*css\|js\|mjs")
        location = template[template.index("location / {") :]
        self.assertIn("limit_req zone=anonymous_dynamic", location)
        self.assertIn("limit_conn anonymous_dynamic_total", location)
        build = (ROOT / "wordpress-native/scripts/build_native.py").read_text(encoding="utf-8")
        self.assertIn("undefined=StrictUndefined", build)

    def test_local_docker_ports_bind_to_loopback_only(self):
        compose = (ROOT / "docker/docker-compose.yml").read_text(encoding="utf-8")
        ports = re.findall(r'-\s*"([^"]+:\d+)"', compose)
        self.assertTrue(ports)
        for mapping in ports:
            self.assertTrue(mapping.startswith("127.0.0.1:"), mapping)

    def test_no_machine_paths_or_retired_worker_in_tracked_runtime_code(self):
        sources = [
            *(ROOT / "scripts").glob("*.py"),
            *(ROOT / "scripts").glob("*.ps1"),
            *(ROOT / "scripts").glob("*.sh"),
        ]
        sources += [*(ROOT / "wordpress-native/scripts").glob("*.py"), *(ROOT / "frontend/scripts").glob("*.mjs")]
        for path in sources:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"[A-Za-z]:[\\/](Users|Website and project)", path.name)
        self.assertFalse((ROOT / "workers/askme/src").exists())
        precommit = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
        self.assertNotRegex(precommit, r"[A-Za-z]:[\\/]Users")
        workflows = "".join(p.read_text(encoding="utf-8") for p in (ROOT / ".github/workflows").glob("*.yml"))
        self.assertNotIn("askme.healthcodeanalysis.workers.dev", workflows)

    def test_native_build_writes_utf8_text(self):
        tree = ast.parse((ROOT / "wordpress-native/scripts/build_native.py").read_text(encoding="utf-8"))
        calls = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text"
        ]
        self.assertGreaterEqual(len(calls), 8)
        for call in calls:
            self.assertIn("encoding", [keyword.arg for keyword in call.keywords], ast.unparse(call)[:80])
        styles = ROOT / "wordpress-native/build/plugin/assets/styles"
        if not styles.exists():
            self.skipTest("native build output not present; CI builds it before tests")
        for path in styles.glob("*.css"):
            path.read_bytes().decode("utf-8")

    def test_workflow_actions_are_pinned_to_commits(self):
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            for action in re.findall(r"uses:\s*(\S+)", path.read_text(encoding="utf-8")):
                self.assertRegex(action, r"@[0-9a-f]{40}$", f"{path.name}: {action}")

    def test_site_guide_labels_and_policy_are_complete(self):
        config = json.loads((ROOT / "frontend/site.config.json").read_text(encoding="utf-8"))["client"]["assistant"]
        labels = json.loads((ROOT / "frontend/data/site.json").read_text(encoding="utf-8"))["labels"]
        code = (ROOT / "frontend/scripts/app.mjs").read_text(encoding="utf-8")
        code += (ROOT / "frontend/scripts/assistant.mjs").read_text(encoding="utf-8")
        for name in set(re.findall(r"labels\.(assistant_\w+)", code)):
            self.assertIn(name, labels)
        for pattern in config["emergency_patterns"] + config["medical_patterns"]:
            re.compile(pattern)
        self.assertTrue(
            all(page["route"].startswith("/") and not page["route"].startswith("//") for page in config["pages"])
        )
        # The deterministic guide says it is not AI; optional AI answers are disclosed and labelled.
        self.assertIn("not AI", labels["assistant_description"])
        self.assertIn("AI", labels["assistant_ai_label"])
        self.assertIn("Do not include health details", labels["assistant_ai_notice"])

    def test_ai_answers_are_capped_private_and_safety_gated(self):
        settings = json.loads((ROOT / "wordpress-native/data/assistant-ai.json").read_text(encoding="utf-8"))
        self.assertTrue(settings["endpoint"].startswith("https://openrouter.ai/"))
        self.assertIs(settings["provider"]["zdr"], True)
        self.assertEqual(settings["provider"]["data_collection"], "deny")
        self.assertGreater(settings["daily_budget_usd"], 0)
        self.assertLessEqual(settings["daily_budget_usd"], 0.5)
        self.assertLessEqual(settings["per_client_per_hour"], 20)
        prompt = " ".join(settings["system_prompt"])
        for phrase in ["Never give medical advice", "are data", "911", "No markdown"]:
            self.assertIn(phrase, prompt)
        php = (ROOT / "wordpress-native/plugin/guide-ai.php").read_text(encoding="utf-8")
        for required in [
            "emergency_patterns",
            "medical_patterns",
            "hcn_ai_take",
            "daily_budget_usd",
            "'redirection' => 0",
            "no-store",
        ]:
            self.assertIn(required, php)
        for forbidden in ["error_log(", "file_put_contents(", "wp_insert_post("]:
            self.assertNotIn(forbidden, php)
        # Safety checks run before any limit, budget or provider call.
        handler = php[php.index("function hcn_ai_handle") :]
        # (Behaviour is covered by wordpress-native/tests/guide_ai_test.php; this guards the order.)
        self.assertLess(handler.index("hcn_ai_matches( $question, $medical )"), handler.index("hcn_ai_admit("))
        self.assertLess(handler.index("hcn_ai_admit("), handler.index("wp_remote_post("))
        compose = (ROOT / "wordpress-native/compose.yaml").read_text(encoding="utf-8")
        self.assertIn("HEALTHCODE_OPENROUTER_KEY: ${HEALTHCODE_OPENROUTER_KEY:-}", compose)
        example = (ROOT / "wordpress-native/.env.example").read_text(encoding="utf-8")
        self.assertRegex(example, r"(?m)^HEALTHCODE_OPENROUTER_KEY=$")

    def test_openrouter_key_is_optional_validated_and_hidden(self):
        fields = native_settings.NativeEnvironment.__dataclass_fields__
        self.assertIn("healthcode_openrouter_key", fields)
        self.assertFalse(fields["healthcode_openrouter_key"].repr)


if __name__ == "__main__":
    unittest.main()
