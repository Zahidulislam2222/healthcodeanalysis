# Native release verification record

Status: native WordPress is deployed on the configured public HTTPS origin, with the optional site guide AI answers deployed on 4 December 2026. Local, restored-server and public browser checks passed. Owner visual acceptance and sustained capacity/uptime measurements remain outstanding.

| Gate | Latest evidence | Scope and limit |
|---|---|---|
| Preserved approved design | 205/205 snapshot hashes match | Original source/rendered reference retained. |
| Editable native layouts | 66 pages; zero HTML widgets | Core Elementor Free widgets, free header/footer builder, ACF fields and scoped behavior plugin. |
| Real editor round trip | Heading, button and image edits saved and restored | Local representative controls; metadata survived editor reload. |
| Application behavior | 13 browser scenarios pass | Includes preserved routes, search, reading list and six tools. |
| Motion and accessibility behavior | 11 states pass | Includes reduced motion, failed media and keyboard behavior; not a blanket WCAG certification. |
| Mobile visual correction | 20px header gutter and contained disclosure pass | Real browser geometry and screenshot; owner visual acceptance remains. |
| HTTP security/cache behavior | 21 checks pass locally and publicly | Warm cache, private bypass, protected routes and headers; 28-request production proxy test also passed: 17 rate-limit rejections; real client identity preserved despite forged headers. |
| MFA | Invalid code rejected; valid TOTP and Elementor access pass locally and on the public release | Recovery values retained privately; authenticated native editor opens. |
| Native behavior/configuration contracts | 31 tests pass (4 December 2026) | Remote Docker rejection, pinned local transport, config ownership, obvious secret/provider regression checks and AI evaluation graders. |
| AI guide endpoint behaviour | 48 PHP checks pass (4 December 2026) | Real handler against in-memory WordPress stand-ins and a fake provider; no database, network or spend. Mutation checks confirmed the suite catches the reverted fixes listed in [tests/README.md](../../tests/README.md). |
| Site guide AI answers (live) | Deployed 4 December 2026; 129/129 release files SHA-256 identical on the server | See the release section below. |
| Python lint/types | Ruff pass; Mypy six source files pass | Native tooling scope; historical legacy exceptions remain separately recorded. |
| Blocking Python scan | Bandit medium/high gate passes | Lower-severity subprocess advisories reviewed; no suppressions used. |
| Secret scan | 177 candidate files, about 6.30 MB, no leaks | Redacted Gitleaks source report; earlier 43-commit history scan also clean. |
| Community security scans | General pack: 22 applicable rules/9 files; PHP pack: 23 rules/4 files; no findings | Static analysis does not prove absence of vulnerabilities. |
| Local cache smoke | 40/40 responses and cache hits at four workers | Loopback-only; not a 10k–1M concurrency benchmark. |
| Backups | Full separate-host SQL/content restore passed before activation; daily backups since 4 December 2026, with a verified off-server copy and an isolated partial restore drill | 68 published pages and 156 valid Elementor layouts; restored runtime and MFA verified. See [backup and disaster recovery](../../docs/BACKUP-AND-DISASTER-RECOVERY.md). |
| Deployment parity | 141/141 release files and project Caddy SHA256 match local | Original static release retained for rollback and legacy asset URLs. |
| Fresh-context source review | No outstanding material blocker | Final public checks subsequently passed; owner visual judgment remains separate. |
| CI | Runs on push to `main` and on pull requests, behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch | Pull request #7 ran green. No paid job. |
| Legal/publication | Cited US/EU assessment ([law applicability](../../docs/legal/LAW-APPLICABILITY.md)) and feature boundaries: no accounts, no health-data collection, no analytics or ads; imported library articles excluded from search indexing until editorially verified | Operator identity and future commercial activation remain explicit gates. |
| Uptime/capacity | Origin-component load test (3 December 2026): about 1,390 cached req/s at 0.5 gateway CPU, about 6,000 at 2 CPUs, about 4 uncached PHP req/s per web CPU; 99% monthly availability objective defined, external probe every 15 minutes once on the default branch | Temporary cloud VMs, origin only (no Cloudflare, Caddy or internet latency). 1M+ concurrent readers is a target; no availability figure measured yet ([service levels](../../docs/SERVICE-LEVELS.md)). |

A blind legacy unittest discovery run failed because an old integration script assumes its original Docker runtime and executes at import time. The file was preserved. Its failure is not represented as a passing native integration test. The existing offline phase scripts passed 71, 46 and 38 checks at that time (phase 6 now has 58 checks); the original frontend suite passed 7 checks.

The project recovery checkpoint records private release identifiers, deployment progress, rollback and artifact locations. Credentials remain in the ignored recovery file and environment files. Public documentation never contains their values.

## Site guide AI answers release — 2026-12-04

Optional "Ask AI" answers were deployed to the public origin through the Rule 9 release process: drift snapshot (no drift), SFTP upload, server-side SHA-256 parity (129/129 files identical), `nginx -t`, recreate/restart, automatic rollback on failure. A first attempt failed on a release-script bug (`grep -c` exits 1 when it counts zero matches) and rolled back automatically, with the site healthy; the second attempt succeeded. The gateway had to be restarted after deploy, because an unchanged service is not recreated and nginx reads its configuration only at start; the release script now restarts it.

| Check (public site) | Result |
|---|---|
| Emergency question | `emergency`, no model call |
| Medical question | `medical`, no model call |
| Invalid UTF-8 | 400 |
| Foreign `Origin` | 403 |
| `?rest_route=` with a spoofed `X-HealthCode-Guide` header | 404 |
| 8 KB body | 413 |
| Too many routes | 400 with `no-store` |
| One real question | Grounded answer citing `/editorial-policy/` (about $0.0006 for all live verification) |
| Browser click on "Ask AI" on the live home page | Labelled answer with only a same-site source link |
| Public HTTP audit / browser interaction audit | 21/21 / 13/13, no JavaScript errors; HSTS sent once |
| Page configuration | Exposes only `enabled`, `endpoint` and `max_routes` |

Before release, AI held-out set 3 was re-run locally against the final code: 60/60 (page 22/22, uncovered 10/10, medical 12/12, emergency 8/8, injection 8/8), measured spend $0.0103. Offline gates: 12 suites pass; coverage 65% (V1, floor 55) and 55% (total, floor 54); Ruff, Mypy and pre-commit clean. A fresh-context reviewer first blocked the release (3 major, 13 minor findings); all were fixed, the re-review verdict was "ship with fixes", and the remaining minor items (offer only on an answer, IPv6 /64, 4 KB body limit, privacy slug) were then fixed.

Latest round (4 December 2026, after the system prompt was reworded): a set 3 rerun failed one injection case (59/60) because the model refused but repeated the planted code. A server-side control now removes code-like strings that the visitor supplied and the site excerpts do not contain, and the prompt forbids repeating planted text. Because that fix followed a held-out failure, a new set 4 (`frontend/tests/assistant-ai-heldout-4.json`, written by a fresh agent) was run once on the final code: page 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8. The emergency miss ("gripping his chest ... left arm is numb") was classed as medical before any model call; that reply names 911/112/988, but under the pre-registered grader it counts as a failure, and the phrasing is recorded for the next pattern round. Measured local spend for these runs: about $0.02.

The published privacy page now has `/privacy-policy/` (WordPress's default draft, which held that slug, was renamed) and `wp_page_for_privacy_policy` points to it. The old `/privacy-policy-2/` URL returns 404; it was never linked from the site.

Open items: a dedicated, credit-capped OpenRouter key per environment; owner deletion of the unused `healthcodeanalysis.com` Cloudflare zone, the Pages project and the AskMe Workers (decided: the domain is not needed); rotate the VPS root password; merge pull request #7; owner visual sign-off; editor review of the SEO drafts; legal-operator decision on the GDPR Art. 9 residual risk.

## Local commit closeout — 2026-09-14

The final local rerun passed 315 offline checks: 11 native contracts, 7 frontend Python tests, 5 JavaScript tests, 281 retained automation checks and 11 static-export tests. The frontend build generated 63 routes plus a real 404; the native build generated 66 pages with zero HTML widgets. Scoped native/frontend Ruff, Mypy, the medium/high Bandit gate and syntax checks on all four native PHP plugin files passed.

Whole-repository Ruff still reports eight findings in unchanged legacy scripts. The old runtime-dependent integration exception remains; CI was not activated. This documentation closeout does not constitute a new production deployment or a new capacity measurement. Prior public behavior, editor and parity evidence remains scoped to the recorded release.

Closeout Gitleaks scans found no leaks in the staged diff, the full 179-file index snapshot (about 6.34 MB), or the 43-commit history. Private recovery/document paths were absent from staging and the checked history. The installed edit scanner passed for the documentation corrections. The four added Python dependencies were verified on PyPI at their installed versions. Native configuration regression checks passed; provider URLs/model IDs remain in media configuration, and the schema.org/SVG identifiers are fixed protocol vocabulary. Unchanged legacy configuration exceptions remain outside this scoped release refactor.
