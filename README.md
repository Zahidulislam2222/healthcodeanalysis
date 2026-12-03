<h1 align="center">HealthCode Analysis</h1>

<p align="center">
  A medical-technology editorial publication built on <b>native WordPress + Elementor Free</b>.<br>
  Editable layouts, browser-only educational tools, a grounded site guide, a hardened origin, and documented limits for everything that is not yet measured.
</p>

<p align="center">
  <a href="https://healthcodeanalysis.zahidul-islam.com"><b>Live site</b></a> ·
  <a href="#documentation">Documentation</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/ROADMAP.md">Roadmap</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <a href="https://github.com/Zahidulislam2222/healthcodeanalysis/actions/workflows/ci.yml"><img src="https://github.com/Zahidulislam2222/healthcodeanalysis/actions/workflows/ci.yml/badge.svg" alt="CI workflow status"></a>
  <a href="https://github.com/Zahidulislam2222/healthcodeanalysis/actions/workflows/security-ci.yml"><img src="https://github.com/Zahidulislam2222/healthcodeanalysis/actions/workflows/security-ci.yml/badge.svg" alt="Native security gates workflow status"></a>
  <img src="https://img.shields.io/badge/WordPress-7.1-21759B?style=flat-square&logo=wordpress&logoColor=white" alt="WordPress 7.1">
  <img src="https://img.shields.io/badge/PHP-8.5-777BB4?style=flat-square&logo=php&logoColor=white" alt="PHP 8.5">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

> **Not medical advice.** HealthCode Analysis is an editorial publication about medical technology, not a healthcare service. The imported library articles are awaiting editorial verification and are excluded from search indexing until verified. The tools are educational tools, not clinically validated. The site has no accounts, no health-data collection, no analytics and no ads. See the [medical disclaimer](docs/legal/MEDICAL-DISCLAIMER.md).

## What it is

HealthCode Analysis publishes articles, technology reviews and insights about medical technology and AI in healthcare, together with a small set of educational tools. It runs on native WordPress with Elementor Free, so non-developers can edit every page in the visual editor, while a custom plugin (`healthcode-native`) supplies the design system, browser behaviour, tools and site guide.

Live: **<https://healthcodeanalysis.zahidul-islam.com>**

## Features

| Feature | What it does |
|---|---|
| **Library** | Searchable, filterable collection of articles with category hubs. Search runs in the browser. |
| **Reviews** | Technology reviews without fabricated ratings, authors or credentials. |
| **Insights** | Editorial analysis pages in the "Neural Frontier" design (graphite, mint and copper, an AI-illustrated neural hero and a scroll-controlled film with a pause control and a reduced-motion still). |
| **Six educational tools** | BMI, eGFR (CKD-EPI 2021), AF score, PICO worksheet, prompt studio and image workbench. All run in the browser and store nothing on the server. Educational tools, not clinically validated. |
| **Reading list** | Save articles on this device only (browser storage); nothing is sent to the server. |
| **"Ask the library" site guide** | Deterministic, runs in the browser, links only to pages published on the site. An emergency line (911 US / 112 EU / 988 US) is always visible, and personal medical questions are refused. |
| **Optional "Ask AI"** (live since 4 December 2026) | Offered only after the guide finds matching pages, and sent only when the visitor clicks it, to the same site. Server-side safety gating, limits of 10 questions per hour per client and 300 per day, and a $0.16 daily budget. Answers come from OpenRouter with zero data retention requested, as plain text with same-site sources, labelled "AI answer · may be wrong". See [AI transparency](docs/legal/AI-TRANSPARENCY.md). |
| **Editable layouts** | 66 native pages built from Elementor Free containers and widgets, with **no HTML widgets**; header and footer are editable templates. Elementor Pro is not required. |

## Architecture

```mermaid
flowchart LR
    Reader([Reader's browser]) --> CF[Cloudflare<br/>DNS · TLS · protection]
    Editor([Editor<br/>password + TOTP]) --> CF
    CF --> Caddy[Caddy<br/>TLS edge · HSTS]
    Caddy --> GW[nginx gateway<br/>HTML cache · rate limits · path denial<br/>non-root, read-only]
    GW --> WP[WordPress 7.1 / PHP 8.5<br/>Elementor Free · healthcode-native plugin]
    WP --> DB[(MySQL<br/>internal network only)]
    Reader -.-> B[In-browser search, reading list,<br/>tools and site guide]
    WP -.->|only after an Ask AI click| OR[OpenRouter<br/>model provider]
```

- **Reads** are anonymous and mostly served from the gateway's HTML cache; signed-in editors and private requests bypass it.
- **Anonymous requests that bypass the cache** (for example any query string) are limited at the gateway: 2 per second per client (burst 20) and 8 at once across all clients. The "Ask AI" route has its own gateway location and limits.
- **The database** sits on an internal Docker network with no published port.
- **Docker Compose services:** `db`, `web`, a non-root read-only nginx `gateway`, and a `cli` service in the `tools` profile. Caddy terminates TLS on the host; Cloudflare is in front.

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Repository layout

| Path | Contents |
|---|---|
| [`frontend/`](frontend/README.md) | Design source: Jinja templates, CSS, ES modules, JSON data, fonts and artwork |
| [`wordpress-native/`](wordpress-native/README.md) | Converts the design into Elementor Free layouts and the `healthcode-native` plugin; gateway templates, policy data and the compose file |
| [`scripts/`](scripts/README.md) | Build, preview, test, coverage, evaluation and load-probe tooling, plus the retained V1 automation toolkit |
| [`tests/`](tests/README.md) | Offline test suites and the live-stack integration suites |
| `deploy/backup/` | Daily backup script and systemd timer for the server |
| [`deploy/shared-vps/`](deploy/shared-vps/README.md) | Static rollback container |
| [`docker/`](docker/README.md) | Original local WordPress stack for the V1 automation toolkit (retained) |
| [`docs/`](docs/README.md) | Architecture, operations, security, scalability, service levels and the legal pack |

## Tech stack

| Layer | Technology |
|---|---|
| CMS and runtime | WordPress 7.1 on PHP 8.5 (official `wordpress` image) |
| Page building | Elementor Free 4.2.4, Ultimate Addons for Elementor (header/footer builder), Hello Elementor theme, Advanced Custom Fields |
| Sign-in | Two Factor plugin (TOTP) for administrators |
| Custom code | `healthcode-native` WordPress plugin (design, behaviour, tools, site guide and the "Ask AI" REST route) |
| Design source | Jinja2 templates, CSS, browser ES modules and JSON data, built with Python |
| Database | MySQL (image pinned per deployment) |
| Gateway and edge | nginx (digest-pinned, non-root, read-only), Caddy (TLS), Cloudflare |
| Containers | Docker Compose |
| AI answers (optional) | OpenRouter, server-side only |
| Tooling | Python 3.10+ (CI uses 3.12), Node.js LTS built-in test runner (no npm packages), Ruff, Mypy, Bandit, Semgrep, Gitleaks, pre-commit |

## Security and privacy summary

- **Sign-in:** TOTP multi-factor authentication for administrators and a rate-limited login. XML-RPC, application passwords, author enumeration and file editing are disabled.
- **Browser:** a hash-based Content Security Policy; HSTS sent exactly once by the TLS edge.
- **Origin:** the gateway runs non-root with a read-only filesystem, dropped capabilities and resource limits; the database has no public port.
- **Data:** no accounts, no health-data collection, no analytics and no ads. Search, the reading list, the tools and the deterministic site guide run in the browser.
- **"Ask AI":** questions are sent only on click. The site does not store questions; it keeps a keyed hash of the network address for up to about two days to enforce limits. Zero data retention is requested from the model provider.
- **Supply chain:** CI actions are pinned to commit SHAs; Dependabot is active; pre-commit runs Gitleaks, Bandit, Semgrep and Ruff.

Hardening reduces risk; it does not prove the absence of vulnerabilities. Policy and private reporting: [SECURITY.md](SECURITY.md). Analysis: [threat model](docs/THREAT-MODEL.md) · [incident response](docs/INCIDENT-RESPONSE.md) · [cookie and storage inventory](docs/legal/COOKIES-AND-STORAGE.md) · [service providers](docs/legal/SUBPROCESSORS.md).

## Scalability

Reader traffic is read-only, so the path to large audiences is to serve anonymous HTML and media from caches, then add redundant stateless origins and a replicated database for cache misses and editors.

**Measured** (temporary cloud VMs, 3 December 2026, origin components only; Cloudflare, Caddy and internet latency not included):

| Path | Result |
|---|---|
| Cached pages | about 1,390 requests/second at the production gateway limit of 0.5 CPU; about 6,000 at 2 CPUs |
| Uncached PHP pages | about 4 requests/second per web CPU |

**Target, not measured:** 1M+ concurrent readers. At the model's illustrative assumptions this is about 266,667 edge requests/second but only about 2,667 origin requests/second, which is why edge caching comes first.

| Stage | Goal | Status |
|---|---|---|
| 0 Foundation | Native build, hardening, gateway cache, restore | Done |
| 1 Observability | External probe, 30-day availability window, restore drills | Started |
| 2 Edge delivery | CDN HTML caching; qualify 10k–100k readers by load test | Planned |
| 3 Redundancy | Origin pool, database high availability, failure drills | Planned |
| 4 Qualification | Staged load tests up to 1M readers | Planned |

Each stage has exit criteria and needs cost approval before any paid infrastructure is provisioned. Details: [SCALABILITY-AND-RELIABILITY.md](docs/SCALABILITY-AND-RELIABILITY.md) · [ROADMAP.md](docs/ROADMAP.md).

## Availability

- **Objective:** 99% monthly availability for the public site.
- **Measurement:** an external probe ([`uptime.yml`](.github/workflows/uptime.yml)) checks the home page every 15 minutes once it runs on the default branch; `scripts/slo_report.py` turns its history into a success ratio and reports monitoring gaps separately.
- **Current figure:** none yet. Measurement is starting now; no availability has been achieved or claimed.

Definitions, error budget and response policy: [docs/SERVICE-LEVELS.md](docs/SERVICE-LEVELS.md).

## Backups and recovery

Daily backups (database dump and content archive, checksummed, with daily/weekly/monthly retention) run on the server. An off-server copy has been verified, and an isolated partial restore drill succeeded. See [BACKUP-AND-DISASTER-RECOVERY.md](docs/BACKUP-AND-DISASTER-RECOVERY.md).

## Legal summary

The [legal pack](docs/legal/README.md) contains a [compliance register](docs/legal/COMPLIANCE-REGISTER.md) and a law-by-law [applicability assessment](docs/legal/LAW-APPLICABILITY.md) for a US/EU health-technology publication (including GDPR, the EU AI Act, MDR, HIPAA, FTC rules and US state health-data laws), plus the [medical disclaimer](docs/legal/MEDICAL-DISCLAIMER.md), [AI transparency](docs/legal/AI-TRANSPARENCY.md), [accessibility statement](docs/legal/ACCESSIBILITY.md) and [editorial and copyright policy](docs/legal/EDITORIAL-AND-COPYRIGHT-POLICY.md).

These are engineering-prepared assessments and templates, **not legal advice**. Features that would collect data (accounts, forms, analytics, ads) stay disabled until the gates in the compliance register are met and a named operator has had the documents reviewed.

## Quick start (local)

```bash
git clone https://github.com/Zahidulislam2222/healthcodeanalysis.git
cd healthcodeanalysis
python -m pip install -r requirements-dev.txt
pre-commit install

# Preview the design source
python scripts/build_frontend.py && python scripts/preview_frontend.py

# Build the native Elementor layouts and the plugin
python wordpress-native/scripts/build_native.py

# Start the local WordPress stack (copy and fill in the example environment first)
cp wordpress-native/.env.example wordpress-native/.env
docker compose -p healthcode-elementor --env-file wordpress-native/.env \
  -f wordpress-native/compose.yaml up -d
```

Installing WordPress, the plugins and the layouts is described step by step in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). "Ask AI" stays off locally unless you set your own credit-capped `HEALTHCODE_OPENROUTER_KEY`.

## Testing

```bash
bash scripts/run-all-tests.sh     # 12 offline suites, 427 checks
bash scripts/run-coverage.sh      # coverage floors: V1 toolkit 55% (65% measured), total 54% (55% measured)
pre-commit run --all-files        # Gitleaks, Bandit, Semgrep, Ruff and hygiene hooks
```

- The offline suites include a 50-check PHP behaviour suite for the "Ask AI" endpoint (`wordpress-native/tests/guide_ai_test.php`). Two integration suites need a running stack and are listed but not run.
- **"Ask AI" evaluation:** held-out set 3 60/60 at release; on the final code, fresh set 4: page 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8 (the miss was stopped before any AI call with 911/112/988 shown). See [tests/README.md](tests/README.md).
- **Deterministic guide, held-out set 3 (never tuned against):** emergency 21/30, medical 29/30, answers 26/30. Pattern detection is best-effort; the always-visible emergency line is the primary safety control.

These results cover the stated cases only; they are not load tests or proof of correct answers. Full table: [tests/README.md](tests/README.md).

CI runs on pushes to `main` and on pull requests, behind the `HEALTHCODE_ACTIONS_ENABLED` repository variable as a kill switch.

## Release process

Local code is the source of truth. Every production release follows the same sequence:

1. Snapshot the live files and check them for drift against local.
2. Upload the release.
3. Verify server-side SHA-256 parity for every file (129/129 in the 4 December 2026 release).
4. Test the configuration (`nginx -t`), then restart the services.
5. Run live checks: HTTP and security audit (21/21) and browser interaction audit (13/13).
6. Roll back automatically if any step fails.

The release scripts hold private host details and are kept outside the repository. Operations: [OPERATIONS-RUNBOOK.md](docs/OPERATIONS-RUNBOOK.md).

## Roadmap

Current phase, open items and the staged path to 1M+ readers: [docs/ROADMAP.md](docs/ROADMAP.md). Project history (from the original V1 automation toolkit to today's native publication): [CHANGELOG.md](CHANGELOG.md).

## Documentation

| Document | Contents |
|---|---|
| [docs/README.md](docs/README.md) | Documentation index by audience |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data flows, request lifecycle, design decisions |
| [SCALABILITY-AND-RELIABILITY.md](docs/SCALABILITY-AND-RELIABILITY.md) | Capability register, load-test results, capacity model, 1M-reader reference architecture |
| [SERVICE-LEVELS.md](docs/SERVICE-LEVELS.md) | Availability objective, measurement and error budget |
| [ROADMAP.md](docs/ROADMAP.md) | Phases, exit criteria, legal and quality tracks |
| [DEVELOPMENT.md](docs/DEVELOPMENT.md) | Setup, repository map, quality gates, configuration rules |
| [OPERATIONS-RUNBOOK.md](docs/OPERATIONS-RUNBOOK.md) | Release, rollback, cache, monitoring and "Ask AI" operations |
| [BACKUP-AND-DISASTER-RECOVERY.md](docs/BACKUP-AND-DISASTER-RECOVERY.md) | Backups, restores, recovery objectives, drills |
| [THREAT-MODEL.md](docs/THREAT-MODEL.md) · [INCIDENT-RESPONSE.md](docs/INCIDENT-RESPONSE.md) · [SECURITY.md](SECURITY.md) | Threats and controls, incident handling, vulnerability reporting |
| [docs/legal/](docs/legal/README.md) · [LAW-APPLICABILITY.md](docs/legal/LAW-APPLICABILITY.md) | Legal pack and law-by-law applicability |
| [PUBLIC-TECHNICAL-OVERVIEW.md](docs/PUBLIC-TECHNICAL-OVERVIEW.md) | Long-form release narrative and evidence |
| [tests/README.md](tests/README.md) | Every test suite, how to run it and its latest result |
| [wordpress-native/README.md](wordpress-native/README.md) · [frontend/README.md](frontend/README.md) | Component documentation |
| [CHANGELOG.md](CHANGELOG.md) · [DEFECT-LOG.md](DEFECT-LOG.md) | Changes and escaped defects |

## Contributing

Issues and focused pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) first. Report security issues privately as described in [SECURITY.md](SECURITY.md).

## Licence

Source code: [MIT](LICENSE). Fonts, platforms and dependencies keep their own licences: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Support

See [SUPPORT.md](SUPPORT.md). This is a single-maintainer project with best-effort responses. Do not send medical questions or patient information.
