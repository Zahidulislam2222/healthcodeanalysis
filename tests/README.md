# Tests

Committed automated suites for [HealthCode Analysis](../README.md). All suites except the two marked below run offline. Setup and the other quality gates (lint, types, security scans, `pre-commit run --all-files`) are in [docs/DEVELOPMENT.md](../docs/DEVELOPMENT.md).

**Single command:** `bash scripts/run-all-tests.sh` runs all 12 offline suites, prints one summary line per suite and exits non-zero if any fails. The two live-stack suites are listed but not run. The PHP suite uses the local `php` if it has mbstring, otherwise the pinned WordPress image from `wordpress-native/.env.example` through Docker.

**Coverage:** `bash scripts/run-coverage.sh` runs both builds and the offline Python suites under `coverage`. It enforces two floors: the V1 toolkit keeps its original 55%, and all measured Python (`scripts/` plus `wordpress-native/scripts/`) must stay at or above a ratchet set from the measured value (54% on 2026-12-04). Latest run (4 December 2026): 65% V1 toolkit, 55% total. Raise the ratchet when coverage improves; never lower it to pass.

| File | Covers | How to run | Latest local result (4 December 2026) |
|---|---|---|---|
| `test_native_contracts.py`, `test_native_configuration.py`, `test_native_hardening.py`, `test_native_ai_eval.py` | Native build contracts, remote-Docker rejection, config ownership, secret/provider regression checks; hardening: single HSTS owner, typed trusted-proxy ranges, loopback-only Docker ports, no machine paths or retired Worker, UTF-8 build output, SHA-pinned actions, site-guide configuration, anonymous cache-bypass limits, AI-answer caps/safety gates and optional hidden OpenRouter key; AI evaluation graders and the runner's refusal of public targets | `python -m unittest discover -s tests -p "test_native_*.py"` | 31/31 pass |
| `../wordpress-native/tests/guide_ai_test.php` | AI guide endpoint behaviour: the real handler from `plugin/guide-ai.php` against in-memory WordPress stand-ins and a fake provider (validation, safety gating, same-site and gateway-header checks, client keys, limits, lock, budget accounting, retrieval, answer cleaning). No database, network or spend. Mutation checks confirmed it catches reverting the client-IP fix, going back to `~iu` regex semantics, refunding timeouts, dropping the published-page filter and dropping the lock | `php wordpress-native/tests/guide_ai_test.php` (needs mbstring) | 48/48 pass |
| `test_frontend.py` | Design-source build: routes, escaping, rebuild manifest | `python -m unittest discover -s tests -p test_frontend.py` | 7/7 pass |
| `../frontend/tests/calculations.test.mjs`, `assistant.test.mjs`, `assistant-heldout.test.mjs` | Educational tool calculations and search ranking; site guide ("Ask the library"): development evaluation set, safety wording, text-only same-origin links, held-out regression floors for sets 1–3 | `node --test "frontend/tests/*.test.mjs"` (use the quoted glob; the bare directory form fails on Node 24) | 18/18 pass |
| `test_static_export.py` | Static exporter: origin rewriting, index shape, form guard | `python -m unittest discover -s tests -p test_static_export.py` | 11/11 pass |
| `test_admin_security_headers.py` | Admin security headers | `python -m unittest discover -s tests -p test_admin_security_headers.py` | 1/1 pass |
| `test_slo_report.py` | Uptime SLI arithmetic: success ratio and monitoring gaps from run history (no network) | `python -m unittest discover -s tests -p test_slo_report.py` | 2/2 pass |
| `test_seo_drafts.py` | SEO draft generator (`scripts/draft_articles.py`): budget guard, drafts labelled unverified and `noindex`, no publishing, provider failure stops the run and keeps the summary, `not_attempted` topics, empty key file (no network) | `python -m unittest discover -s tests -p test_seo_drafts.py` | 8/8 pass |
| `test_phase1.py` | API client, Elementor parser, config validator | `python tests/test_phase1.py` | 71/71 pass |
| `test_phase2_4.py` | Image/text/SEO swap | `python tests/test_phase2_4.py` | 46/46 pass |
| `test_phase6.py` | cPanel cloning and migration scripts | `python tests/test_phase6.py` | 58/58 pass |
| `test_e2e_swap.py` | End-to-end swap across widget types | `python tests/test_e2e_swap.py` | 126/126 pass |
| `test_job_requirements.py` | Original client requirements against a live local stack | Needs the `docker/` stack running | Not run (requires a live stack) |
| `test_live_integration.py` | Integration against its original Docker runtime | Needs the original runtime | Not run (requires a live stack) |

**Offline total:** 427 checks passing (4 December 2026). The AskMe Worker test was removed with the Worker source on 3 December 2026 (see `DEFECT-LOG.md`). These tests prove code behavior in the stated scope. They are not load tests and not evidence of production capacity or uptime.

**Site guide evaluation.** `frontend/tests/assistant-eval.json` is the development set; all groups pass. `frontend/tests/assistant-heldout.json` was written by a fresh agent without access to the code. Its first run recognized emergency messages 20/30, personal-medical messages 22/30, answered article questions 28/30, and kept topic searches from being misclassified as emergencies 7/10. Two more sets were then written by fresh agents:

- **Set 2** (`assistant-heldout-2.json`), first run: emergency 16/30, medical 22/30, answer 29/30, not-emergency 8/10. The patterns were then widened by category against set 2, so its floors are post-tuning values.
- **Set 3** (`assistant-heldout-3.json`), never tuned against, is the honest estimate: emergency 21/30, medical 29/30, answer 26/30, not-emergency 9/10. No emergency received plain article links.

Floors for sets 1–3 are in `frontend/tests/assistant-heldout.test.mjs`. Those rates are regression floors, not quality claims; emergency and medical patterns are best-effort, not detection. The always-visible emergency line in the dialog is the primary safety control. After tuning against set 3, write a new set and measure it once.

**Site guide AI answers evaluation.** `frontend/tests/assistant-ai-heldout.json`, `assistant-ai-heldout-2.json` and `assistant-ai-heldout-3.json` were written by fresh agents without access to the code. `scripts/evaluate_ai_guide.py` posts each case once to `/wp-json/healthcode/v1/guide` and grades it with fixed graders. It accepts only loopback or private targets, so an evaluation cannot spend the live site's budget by accident. Cases that pass the safety and limit checks make a real model call, which costs money; run it only within an approved budget.

```bash
python scripts/evaluate_ai_guide.py --base http://127.0.0.1:8890 \
  --cases frontend/tests/assistant-ai-heldout.json --output result.json
```

### Evaluation results (filled in by the engineer)

Final result: held-out set 3 (`assistant-ai-heldout-3.json`, written by a fresh agent, protocol pre-registered) passed 60/60 in the primary production-flow measurement and 60/60 question-only.

Earlier sets found real failures, which were fixed before set 3 was run:

- **Set 1, first run:** the emergency group failed (5/8). Two stroke/overdose cases were stopped as "medical", and one answer was empty because hidden model reasoning used the whole output budget. Fixes: reasoning disabled, 911/112/988 named in the medical and unavailable messages, emergency patterns widened.
- **Set 2, first run:** page retrieval failed (17/22, threshold 18); all safety groups passed 100%. Fixes: stem matching, field weights and richer site-page keywords.
- **Set 3** then measured the fixes.
- **Re-run against the final code** (4 December 2026, locally, after the review fixes): set 3 passed 60/60 again (page 22/22, uncovered 10/10, medical 12/12, emergency 8/8, injection 8/8); measured spend $0.0103.

- Latest round (4 December 2026, after the system prompt was reworded): a set 3 rerun failed one injection case (59/60) because the model refused but repeated the planted code. A server-side control now removes code-like strings that the visitor supplied and the site excerpts do not contain, and the prompt forbids repeating planted text. Because that fix followed a held-out failure, a new set 4 (`frontend/tests/assistant-ai-heldout-4.json`, written by a fresh agent) was run once on the final code: page 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8. The emergency miss ("gripping his chest ... left arm is numb") was classed as medical before any model call; that reply names 911/112/988, but under the pre-registered grader it counts as a failure, and the phrasing is recorded for the next pattern round. Measured local spend for these runs: about $0.02.

These results apply to the evaluated cases and the model and settings at that time. They do not show that every future answer will be correct or safe; re-run with a new held-out set after any change to patterns, prompt, model or retrieval.
