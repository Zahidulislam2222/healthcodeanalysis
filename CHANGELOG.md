# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Dates are ISO 8601. Git tags have not been used before; releases are identified by date.

## [Unreleased]

### Changed
- `README.md` rewritten as a complete front page: features (library, reviews, insights, six educational tools, reading list, "Ask the library" with optional "Ask AI"), an architecture diagram (Cloudflare → Caddy TLS → nginx gateway → WordPress/PHP + MySQL; OpenRouter for "Ask AI"), stack versions, a security and privacy summary, measured origin capacity and the staged path to 1M+ readers (a target), the 99% monthly availability objective (no measured figure yet), a legal summary, the release process and a documentation index. Workflow status badges come from the real `ci.yml` and `security-ci.yml` workflows.
- READMEs and contributor documents reworded to describe the site accurately: imported library articles awaiting editorial verification (excluded from search indexing until verified); educational tools, not clinically validated; no accounts, no health-data collection, no analytics or ads. The documentation index now links `docs/SERVICE-LEVELS.md` and `docs/legal/LAW-APPLICABILITY.md`.
- The documentation set added on 24 September 2026, previously listed here as unreleased, is now recorded under its date.

## 2026-12-04: Site guide and AI answers, monitoring, backups and AskMe removal

### Added
- "Ask the library" site guide on the native site: deterministic, runs in the visitor's browser, no language model or external service; links only to pages published on the site and always shows an emergency line (911 US / 112 EU / 988 US). Emergency and personal-medical patterns are best-effort. Development and held-out evaluation sets in `frontend/tests/`; held-out first-run rates are recorded as regression floors, not quality claims. Disable switch: `client.assistant.enabled` in `frontend/site.config.json`.
- Uptime probe workflow (`.github/workflows/uptime.yml`): every 15 minutes from GitHub-hosted runners (one location), checking HTTP 200, a page marker and exactly one HSTS header; opens or updates an "Uptime probe failing" issue on failure. `scripts/slo_report.py` computes the 30-day success ratio and reports monitoring gaps separately. No measurement exists yet.
- Daily VPS backup timer (`deploy/backup/`): database dump and content archive, verified, with `SHA256SUMS` and 7 daily / 4 weekly / 3 monthly retention. First run succeeded; an off-server copy was restored in an isolated database container (68 published pages, 156 valid Elementor layouts).
- Single offline test command: `bash scripts/run-all-tests.sh` (12 suites, including the SEO draft generator and the AI guide endpoint PHP suite).
- Regression tests `tests/test_native_hardening.py` and `tests/test_slo_report.py`.
- Gateway limits for anonymous requests that bypass the page cache and reach PHP (for example any query string): 2 per second per client with a burst of 20, and 8 at once across all clients; excess receives HTTP 429. Cached pages, static files (including `?ver=` assets) and signed-in editors are not limited. Values in `wordpress-native/data/delivery.json`. Deployed and verified through Cloudflare and Caddy.
- `scripts/load_probe.py`: closed-loop load probe that refuses any target other than loopback or private IP addresses. Local results (12-core PC, 1-CPU web container): cached pages about 620–720 requests/second with no errors up to 50 workers; uncached pages 4–5 requests/second.
- `scripts/run-coverage.sh`: coverage over both builds and all offline Python suites, with the V1 toolkit's 55% floor kept and a total floor that only rises (now 54%; latest run 65% V1 and 55% total).
- Site guide AI answers ("Ask AI"), deployed to production on 4 December 2026: after the guide finds matching pages, a visitor may click "Ask AI" for a short AI-written answer; nothing is sent before the click (same origin, no cookies; a Stop button, and "Start over" cancels requests in flight). It is not offered on "no match", because an unmatched question may be an emergency the patterns missed. REST route `POST /wp-json/healthcode/v1/guide` (`wordpress-native/plugin/guide-ai.php`), settings in `wordpress-native/data/assistant-ai.json`, key `HEALTHCODE_OPENROUTER_KEY` (given only to the `web` container). Server checks in order: feature and key; request through the gateway's dedicated location (`X-HealthCode-Guide`, otherwise 404); same-site caller (otherwise 403); safety configuration present (otherwise 503); valid UTF-8, 2–300 characters (otherwise 400); emergency/medical patterns with browser-equivalent regex semantics; under a MySQL lock, 10 per client per hour (fixed window), 300 per day and a $0.16 daily budget with the worst case reserved; context from published, non-password pages; one OpenRouter call with zero data retention requested, data collection denied, reasoning disabled and no redirects; answer stripped of markup, URLs and bare domains; `no-store` on every reply, including WordPress's own validation errors. Client identity comes from the gateway-set `X-HealthCode-Client-IP` (IPv6 keyed by /64), stored only as a keyed hash for up to about two days. Only connect/DNS/TLS-setup errors are refunded from the budget. The gateway gives the route its own location: 6 requests/min per address (burst 5), 2 concurrent in total, 4 KB body limit. Answers are labelled "AI answer · may be wrong".
- Release (Rule 9 process): drift snapshot (no drift), SFTP upload, server-side SHA-256 parity 129/129, `nginx -t`, recreate/restart, automatic rollback on failure. Verified live at zero model cost except one real question: emergency, medical, invalid UTF-8 (400), foreign Origin (403), `?rest_route=` with a spoofed header (404), 8 KB body (413), too many routes (400, `no-store`); one grounded answer citing `/editorial-policy/`; a browser click on "Ask AI" on the live home page; public HTTP audit 21/21 and browser interaction audit 13/13 with no JavaScript errors.
- AI held-out set 3 (`frontend/tests/assistant-ai-heldout-3.json`, pre-registered, written by a fresh agent) re-run locally against the final code: 60/60 (page 22/22, uncovered 10/10, medical 12/12, emergency 8/8, injection 8/8), measured spend $0.0103. Runner: `scripts/evaluate_ai_guide.py`.
- Model spend for the AI answers in this phase: evaluations and development calls about $0.14 in total, live verification about $0.0006, and about $0.0009 of local verification requests that reached the model because the local gateway had not reloaded. Ongoing production spend is capped by the $0.16 daily budget (about $5/month at most).
- Two new deterministic-guide held-out sets written by fresh agents (`frontend/tests/assistant-heldout-2.json`, `assistant-heldout-3.json`), with floors for sets 1–3 in `frontend/tests/assistant-heldout.test.mjs`.
- Public wording release (4 December 2026, content release with a database recovery point taken first): visitor-facing text no longer uses "demo" wording; imported articles are labelled "Pending review" and the policies describe the actual status. Pages were re-imported only after a check showed no editor changes would be lost; stored content equals the import for 66/66 pages, header and footer; live HTTP/security 21/21 and interactions 13/13.
- Planted-code control for "Ask AI": answers can no longer repeat visitor-supplied codes that the site excerpts do not contain. A set 3 rerun had failed one injection case (59/60: the model refused but repeated the code); a new held-out set 4 then ran once on the final code: page 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8 (the miss was classed as medical before any model call; that reply names 911/112/988).
- PHP behaviour suite `wordpress-native/tests/guide_ai_test.php` (50 checks), run by `scripts/run-all-tests.sh` with local PHP if it has mbstring, otherwise in the pinned WordPress image.
- SEO draft generator (`scripts/draft_articles.py`, `configs/seo-drafts.json`): writes unverified, `noindex` Markdown drafts for editorial review into the ignored `drafts/` folder, flags claims with `[source needed]`, never publishes, and enforces a $0.50 per-run budget. First run: 3 drafts for $0.0765. Tests: `tests/test_seo_drafts.py`.
- Paid origin-component load test on two temporary GCP VMs (3 December 2026, about $0.19, deleted after 24 minutes): cached pages about 1,390 req/s at the production gateway CPU limit and about 6,000 req/s at 2 CPUs; uncached PHP 3.7–4.3 req/s with 1 web CPU. Cloudflare, Caddy and internet latency were not represented. See `docs/SCALABILITY-AND-RELIABILITY.md`.

### Changed
- CI workflows run on pushes to `main` and on pull requests, still behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch. All actions pinned to commit SHAs; Node uses the current LTS (`lts/*`). Dependabot resumed (weekly, at most 5 open pull requests per ecosystem, root and `wordpress-native` pip requirements) after CI ran green.
- Pre-commit now runs Gitleaks (staged), Bandit and Semgrep (through a local bridge when installed; CI runs Semgrep).
- Trusted proxy networks moved to the typed deployment variable `TRUSTED_PROXY_CIDRS` (`wordpress-native/.env.example`); production builds pass `--environment <deployment env file>` to `build_native.py`. Only private or loopback ranges no broader than /8 (IPv4) or /48 (IPv6) are accepted.
- Local `docker/docker-compose.yml` ports bind to `127.0.0.1` only.
- A second WordPress copy on a separate free-tier VM was decommissioned after a verified backup.
- Gateway CPU limit kept at 0.5 after the load test: about 1,390 cached req/s is far above the site's current traffic, and the shared VPS had no headroom to spare (a raise to 1.0 was considered and dropped).
- Site guide emergency patterns widened (for example stroke signs, overdose amounts and suicide-related phrases); the medical and unavailable messages now name 911/112/988. Patterns were then widened by category against held-out set 2. Set 3, never tuned against: emergency 21/30, medical 29/30, answer 26/30, not-emergency 9/10; no emergency received plain article links. Pattern recall is best-effort; the always-visible emergency line in the dialog is the primary safety control.
- The published privacy page moved from `/privacy-policy-2/` to `/privacy-policy/` in production (WordPress's default draft held the slug; it was renamed), and `wp_page_for_privacy_policy` points to it. The old URL now returns 404; it was never linked from the site. The importer (`wordpress-native/scripts/import.php`) now renames an unpublished page that holds a route's slug and fails if a route does not get its slug.
- SEO drafts (`scripts/draft_articles.py`): a provider failure stops the run, keeps the summary and counts the reservation; topics beyond `max_drafts_per_run` are listed as `not_attempted`; an empty key file gives a clear error.
- The private release script now restarts the gateway after deploy: an unchanged service is not recreated, and nginx reads its configuration only at start.

### Removed
- AskMe Cloudflare Worker source and its CI deploy job (3 December 2026, owner decision to decommission). The deployed Worker and the legacy `healthcodeanalysis.pages.dev` snapshot remain online until they can be deleted.
- `scripts/publish-static-site.ps1` and `scripts/export-healthcode-pages.ps1` (Pages publishing wrappers with machine-specific paths).

### Fixed
- Duplicate `Strict-Transport-Security` header: the TLS edge (Caddy) is now the single owner. Deployed and verified once per response on HTML, static assets and login.
- The eight legacy Ruff findings.
- Elementor's background lazy-load is disabled by the plugin: it printed a raw inline script that the hash-based CSP blocked (console error) plus CSS that hides later container backgrounds until that script runs. Verified live: no blocked inline scripts on four sampled pages.
- `scripts/clone_site.py` validates every value it writes into generated shell commands (hostnames, database names, users, passwords, config path).
- The CI coverage job measured every script while running only the V1 suites, so it failed after newer scripts were added.
- First AI-answers release attempt failed on a release-script bug (`grep -c` exits 1 when it counts zero matches) and rolled back automatically, with the site healthy; the second attempt succeeded.
- Fresh-context review of the AI answers first blocked the release (3 major, 13 minor findings); all were fixed. The re-review verdict was "ship with fixes"; the remaining minor items (offer only on an answer, IPv6 /64 keying, 4 KB body limit, privacy slug) were then fixed. Mutation checks confirmed the PHP suite catches reverting the client-IP fix, going back to `~iu` regex semantics, refunding timeouts, dropping the published-page filter and dropping the lock.

## 2026-09-24: Public documentation, legal pack and community files

### Added
- Public documentation set: architecture, roadmap (10k → 1M readers, 99% SLO), threat model, incident response, backup and disaster recovery, operations runbook, development guide and a documentation index (`docs/`).
- Legal and compliance pack (`docs/legal/`): compliance register (EU, UK, US, Bangladesh), medical disclaimer, cookie and storage inventory, service-provider list, AI transparency, accessibility statement, editorial and copyright policy, and privacy/terms launch templates.
- Community files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `THIRD-PARTY-NOTICES.md`, issue and pull request templates, `CODEOWNERS`.
- READMEs for `workers/askme` (removed with the Worker source on 3 December 2026), `scripts`, `tests`, `docker` and `deploy/shared-vps`.

### Changed
- README rewritten around the current native Elementor release; historical automation details moved to `scripts/README.md`.
- `SECURITY.md` scope updated to the native runtime, with a safe-harbor statement.
- Scalability document extended with a 1M-reader reference architecture and an error-budget policy.
- GitHub Actions: `actions/checkout` v6 → v7 and `actions/setup-node` v4 → v6 across all workflows (reviewed release notes; workflows remain manual and guarded). Supersedes Dependabot pull requests #3 and #4. setup-node v7 exists; v6 was kept to match the reviewed Dependabot change, and v7 is left for a separate update once CI is active.
- Fixed missing-space typos in the native README, verification, acceptance and scalability documents.
- `requirements-dev.txt` now includes mypy and bandit so the documented gates run from a clean install.
- Public technical overview (`docs/PUBLIC-TECHNICAL-OVERVIEW.md`) extended in place with 24 September 2026 additions: the new documentation set, threat model and vulnerability reporting, UK/Bangladesh and further US compliance rows, the legal pack, accessibility statement, error-budget policy, incident response, proposed recovery objectives, the 316-check offline rerun, the still-public legacy AskMe route and the phased roadmap. No existing text was removed.

### Security
- `out.txt` (local scratch output) is now git-ignored to prevent committing private correspondence.

## 2026-09-14: Native Elementor release

### Added
- Native WordPress + Elementor Free implementation of the Neural Frontier design: 66 layouts, zero HTML widgets, editable header and footer.
- Scoped plugin: library filters, six educational-tool shortcodes, publication metadata, security headers with a hash-based CSP.
- NGINX gateway with an anonymous HTML cache, private bypass and a login rate limit.
- Capacity model, local smoke tool, US/EU research, verification record and public technical overview.
- Manual, guarded native security workflow.

### Security
- MFA (TOTP) for administrators; XML-RPC, application passwords, author enumeration and file editing disabled.

## 2026-07-12: Domain decommission

### Changed
- Retired the expiring custom domain and the cPanel hosting path; disabled automation that depended on dead infrastructure.
- Static Cloudflare Pages publication and the AskMe Worker with a bundled content index, independent of WordPress uptime.

## 2026-07-10: Legacy admin DNS workflow
### Added
- Optional workflow for the local admin tunnel's DNS, `.github/workflows/configure-admin-demo-dns.yml` (now manual and disabled).

## 2026-05-09
### Security
- `.gitignore` hardened for credential files and CSV exports.

## 2026-04-10: Design system, security hardening, AskMe
### Added
- Dark glassmorphism design-system plugin (vanilla JS animations; GSAP removed).
- Security hardening: headers in an mu-plugin, REST rate limiting, path whitelist, header-only API key.
- AskMe Cloudflare Worker chatbot with Dialogflow ES for greetings.

## 2026-04-09: Initial release
### Added
- WordPress Elementor automation toolkit: customer config validation, Elementor parser, content/image/SEO swap, cPanel cloning, dry-run mode, and 281 offline checks.
