# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Dates are ISO 8601. Git tags have not been used before; releases are identified by date.

## [Unreleased]

### Added
- Public documentation set: architecture, roadmap (10k → 1M readers, 99% SLO), threat model, incident response, backup and disaster recovery, operations runbook, development guide and a documentation index (`docs/`).
- Legal and compliance pack (`docs/legal/`): compliance register (EU, UK, US, Bangladesh), medical disclaimer, cookie and storage inventory, service-provider list, AI transparency, accessibility statement, editorial and copyright policy, and privacy/terms launch templates.
- Community files: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `THIRD-PARTY-NOTICES.md`, issue and pull request templates, `CODEOWNERS`.
- READMEs for `workers/askme`, `scripts`, `tests`, `docker` and `deploy/shared-vps`.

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

## 2026-12-04: Site guide, monitoring, backups and AskMe removal

### Added
- "Ask the library" site guide on the native site: deterministic, runs in the visitor's browser, no language model or external service; links only to pages published on the site and always shows an emergency line (911 US / 112 EU / 988 US). Emergency and personal-medical patterns are best-effort. Development and held-out evaluation sets in `frontend/tests/`; held-out first-run rates are recorded as regression floors, not quality claims. Disable switch: `client.assistant.enabled` in `frontend/site.config.json`.
- Uptime probe workflow (`.github/workflows/uptime.yml`): every 15 minutes from GitHub-hosted runners (one location), checking HTTP 200, a page marker and exactly one HSTS header; opens or updates an "Uptime probe failing" issue on failure. `scripts/slo_report.py` computes the 30-day success ratio and reports monitoring gaps separately. No measurement exists yet.
- Daily VPS backup timer (`deploy/backup/`): database dump and content archive, verified, with `SHA256SUMS` and 7 daily / 4 weekly / 3 monthly retention. First run succeeded; an off-server copy was restored in an isolated database container (68 published pages, 156 valid Elementor layouts).
- Single offline test command: `bash scripts/run-all-tests.sh` (10 suites).
- Regression tests `tests/test_native_hardening.py` and `tests/test_slo_report.py`.
- Gateway limits for anonymous requests that bypass the page cache and reach PHP (for example any query string): 2 per second per client with a burst of 20, and 8 at once across all clients; excess receives HTTP 429. Cached pages, static files (including `?ver=` assets) and signed-in editors are not limited. Values in `wordpress-native/data/delivery.json`. Deployed and verified through Cloudflare and Caddy.
- `scripts/load_probe.py`: closed-loop load probe that refuses any target other than loopback or private IP addresses. Local results (12-core PC, 1-CPU web container): cached pages about 620–720 requests/second with no errors up to 50 workers; uncached pages 4–5 requests/second.
- `scripts/run-coverage.sh`: coverage over both builds and all offline Python suites, with the V1 toolkit's 55% floor kept and a total floor that only rises (53%).

### Changed
- CI workflows run on pushes to `main` and on pull requests, still behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch. All actions pinned to commit SHAs; Node uses the current LTS (`lts/*`). Dependabot resumed (weekly, at most 5 open pull requests per ecosystem, root and `wordpress-native` pip requirements) after CI ran green.
- Pre-commit now runs Gitleaks (staged), Bandit and Semgrep (through a local bridge when installed; CI runs Semgrep).
- Trusted proxy networks moved to the typed deployment variable `TRUSTED_PROXY_CIDRS` (`wordpress-native/.env.example`); production builds pass `--environment <deployment env file>` to `build_native.py`. Only private or loopback ranges no broader than /8 (IPv4) or /48 (IPv6) are accepted.
- Local `docker/docker-compose.yml` ports bind to `127.0.0.1` only.
- The demo WordPress copy on a separate free-tier VM was decommissioned after a verified backup.

### Removed
- AskMe Cloudflare Worker source and its CI deploy job (3 December 2026, owner decision to decommission). The deployed Worker and the legacy `healthcodeanalysis.pages.dev` snapshot remain online until they can be deleted.
- `scripts/publish-static-site.ps1` and `scripts/export-healthcode-pages.ps1` (Pages publishing wrappers with machine-specific paths).

### Fixed
- Duplicate `Strict-Transport-Security` header: the TLS edge (Caddy) is now the single owner. Deployed and verified once per response on HTML, static assets and login.
- The eight legacy Ruff findings.
- Elementor's background lazy-load is disabled by the plugin: it printed a raw inline script that the hash-based CSP blocked (console error) plus CSS that hides later container backgrounds until that script runs. Verified live: no blocked inline scripts on four sampled pages.
- `scripts/clone_site.py` validates every value it writes into generated shell commands (hostnames, database names, users, passwords, config path).
- The CI coverage job measured every script while running only the V1 suites, so it failed after newer scripts were added.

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

## 2026-07-10: Admin demo DNS
### Added
- Optional workflow for demo tunnel DNS (now manual and disabled).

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
