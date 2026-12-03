# Tests

Committed automated suites. All suites except the two marked below run offline.

**Single command:** `bash scripts/run-all-tests.sh` runs all 10 offline suites, prints one summary line per suite and exits non-zero if any fails. The two live-stack suites are listed but not run.

**Coverage:** `bash scripts/run-coverage.sh` runs both builds and the offline Python suites under `coverage`. It enforces two floors: the V1 toolkit keeps its original 55%, and all measured Python (`scripts/` plus `wordpress-native/scripts/`) must stay at or above a ratchet set from the measured value (53% on 2026-12-04). Raise the ratchet when coverage improves; never lower it to pass.

| File | Covers | How to run | Latest local result (4 December 2026) |
|---|---|---|---|
| `test_native_contracts.py`, `test_native_configuration.py`, `test_native_hardening.py` | Native build contracts, remote-Docker rejection, config ownership, secret/provider regression checks; hardening: single HSTS owner, typed trusted-proxy ranges, loopback-only Docker ports, no machine paths or retired Worker, UTF-8 build output, SHA-pinned actions, site-guide configuration | `python -m unittest discover -s tests -p "test_native_*.py"` | 18/18 pass |
| `test_frontend.py` | Design-source build: routes, escaping, rebuild manifest | `python -m unittest discover -s tests -p test_frontend.py` | 7/7 pass |
| `../frontend/tests/calculations.test.mjs`, `assistant.test.mjs`, `assistant-heldout.test.mjs` | Educational tool calculations and search ranking; site guide ("Ask the library"): development evaluation set, safety wording, text-only same-origin links, held-out regression floors | `node --test "frontend/tests/*.test.mjs"` (use the quoted glob; the bare directory form fails on Node 24) | 14/14 pass |
| `test_static_export.py` | Static exporter: origin rewriting, index shape, form guard | `python -m unittest discover -s tests -p test_static_export.py` | 11/11 pass |
| `test_admin_security_headers.py` | Admin security headers | `python -m unittest discover -s tests -p test_admin_security_headers.py` | 1/1 pass |
| `test_slo_report.py` | Uptime SLI arithmetic: success ratio and monitoring gaps from run history (no network) | `python -m unittest discover -s tests -p test_slo_report.py` | 2/2 pass |
| `test_phase1.py` | API client, Elementor parser, config validator | `python tests/test_phase1.py` | 71/71 pass |
| `test_phase2_4.py` | Image/text/SEO swap | `python tests/test_phase2_4.py` | 46/46 pass |
| `test_phase6.py` | cPanel cloning and migration scripts | `python tests/test_phase6.py` | 38/38 pass |
| `test_e2e_swap.py` | End-to-end swap across widget types | `python tests/test_e2e_swap.py` | 126/126 pass |
| `test_job_requirements.py` | Original client requirements against a live local stack | Needs the `docker/` stack running | Not run (requires a live stack) |
| `test_live_integration.py` | Integration against its original Docker runtime | Needs the original runtime | Not run (requires a live stack) |

**Offline total:** 334 checks passing. The AskMe Worker test was removed with the Worker source on 3 December 2026 (see `DEFECT-LOG.md`). These tests prove code behavior in the stated scope. They are not load tests and not evidence of production capacity or uptime.

**Site guide evaluation.** `frontend/tests/assistant-eval.json` is the development set; all groups pass. `frontend/tests/assistant-heldout.json` was written by a fresh agent without access to the code. Its first run recognized emergency messages 20/30, personal-medical messages 22/30, answered article questions 28/30, and kept topic searches from being misclassified as emergencies 7/10. Those rates are regression floors, not quality claims; emergency and medical patterns are best-effort, not detection.
