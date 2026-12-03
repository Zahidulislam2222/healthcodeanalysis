<h1 align="center">HealthCode Analysis</h1>

<p align="center">
  A medical-technology editorial publication built on <b>native WordPress + Elementor Free</b>.<br>
  Editable layouts, browser-only educational tools, a hardened origin, and documented limits for everything that is not yet proven.
</p>

<p align="center">
  <a href="https://healthcodeanalysis.zahidul-islam.com"><b>Live site</b></a> ·
  <a href="docs/README.md">Documentation</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/ROADMAP.md">Roadmap</a> ·
  <a href="SECURITY.md">Security</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/WordPress-Elementor%20Free-21759B?style=flat-square&logo=wordpress&logoColor=white" alt="WordPress + Elementor Free">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/offline%20checks-427%20passing%20(local)-2ea44f?style=flat-square" alt="427 offline checks passing (local run)">
  <img src="https://img.shields.io/badge/CI-push%20%26%20PR%2C%20guarded-lightgrey?style=flat-square" alt="CI on push and pull requests, behind a kill switch">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT license">
</p>

> **Demonstration notice.** HealthCode Analysis is an editorial and technology demonstration, not a healthcare service. It does not provide medical advice. See the [medical disclaimer](docs/legal/MEDICAL-DISCLAIMER.md).

## What it is

- **A publication:** articles, technology reviews, category hubs and a searchable library, in the "Neural Frontier" design (graphite, mint and copper, with an AI-illustrated neural hero and a scroll-controlled film).
- **Editable by non-developers:** 66 native Elementor Free layouts with **zero HTML widgets**, plus editable header and footer templates. Elementor Pro is not required.
- **Private by design:** library search, the reading list, the "Ask the library" site guide and six educational tools (BMI, eGFR, AF score, PICO worksheet, prompt studio, image workbench) run **in the browser**. There is no analytics, advertising or tracking.
- **A grounded site guide:** "Ask the library" is deterministic and runs in the browser. It links only to pages published on the site, always shows an emergency line, and does not give medical advice. When the guide has found matching pages, an optional "Ask AI" button can request a short AI-written answer based on them; nothing is sent until the visitor clicks it, and the answer is labelled "AI answer · may be wrong" ([AI transparency](docs/legal/AI-TRANSPARENCY.md)).
- **Hardened:** TOTP multi-factor login, rate-limited sign-in, a hash-based Content Security Policy, disabled XML-RPC/application passwords/author enumeration, and an internal-only database.
- **Honest about scale:** 10k–1M concurrent readers and 99% availability are **targets** with a staged plan and exit criteria. They are **not** measured results.

## Status

| Capability | Status |
|---|---|
| Native Elementor publication | **Live and verified:** editor round trip, 13 browser scenarios, 11 motion/accessibility states, 21 HTTP/security checks, MFA, 141-file SHA256 deployment parity ([record](wordpress-native/docs/VERIFICATION.md)) |
| Backup and isolated restore | **Daily scheduled backup running** (first run succeeded, 4 December 2026); an off-server copy restored in an isolated database container (68 pages, 156 valid layouts). Off-site automated copies and encryption are not in place yet |
| Site guide ("Ask the library") | **Live:** deterministic, browser-only; held-out evaluation recorded as regression floors, not quality claims ([tests](tests/README.md)) |
| Site guide AI answers ("Ask AI") | **Deployed 4 December 2026 and verified live:** optional, offered only after the guide finds matching pages, sent only on click; gateway and server-side limits and a $0.16 daily budget; release parity 129/129 files ([AI transparency](docs/legal/AI-TRANSPARENCY.md)) |
| SEO article drafts | **Implemented:** offline generator writes `noindex`, `verified: false` drafts for editorial review; never publishes |
| Origin anonymous HTML cache | **Verified** (HIT/BYPASS behavior checked locally and publicly) |
| Owner visual acceptance | Pending |
| 10k → 1M concurrent readers | **Target:** [staged plan](docs/ROADMAP.md). One paid origin-component load test ran on temporary cloud machines (3 December 2026); it did not include Cloudflare, Caddy or internet latency ([results](docs/SCALABILITY-AND-RELIABILITY.md)) |
| 99% availability SLO | **Target:** [SLO and error budget defined](docs/SCALABILITY-AND-RELIABILITY.md); a single-location uptime probe and SLO report are written, but no measurement exists yet |
| Legal operation for a real business | **Gated:** [compliance register](docs/legal/COMPLIANCE-REGISTER.md); collection features disabled |

## Architecture

```mermaid
flowchart LR
    Reader([Reader]) --> CF[Cloudflare<br/>TLS + protection]
    Editor([Editor<br/>password + TOTP]) --> CF
    CF --> GW[NGINX gateway<br/>HTML cache · rate limit · path denial]
    GW --> WP[WordPress + Elementor Free<br/>scoped HealthCode plugin]
    WP --> DB[(Database<br/>internal network)]
    Reader -.-> B[Browser-only search,<br/>reading list and tools]
    WP -.->|only after an Ask AI click| OR[OpenRouter<br/>model provider]
```

| Layer | Where |
|---|---|
| **Frontend (live):** Elementor layouts, scoped plugin, browser modules | [`wordpress-native/`](wordpress-native/README.md) |
| **Frontend (design source and rollback):** Neural Frontier templates, styles, data | [`frontend/`](frontend/README.md) |
| **Backend:** WordPress runtime, NGINX gateway, policy data, compose | [`wordpress-native/`](wordpress-native/README.md) |
| **Retained services:** automation toolkit, legacy Docker stack, static rollback container, VPS backup timer | [`scripts/`](scripts/README.md), [`docker/`](docker/README.md), [`deploy/shared-vps/`](deploy/shared-vps/README.md), `deploy/backup/` |
| **Being decommissioned:** the AskMe Worker source was removed on 3 December 2026; the deployed Worker and the legacy `healthcodeanalysis.pages.dev` snapshot stay online until they can be deleted | [Roadmap](docs/ROADMAP.md) |

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Quick start

```bash
git clone https://github.com/Zahidulislam2222/healthcodeanalysis.git
cd healthcodeanalysis
python -m pip install -r requirements-dev.txt

# Preview the design source
python scripts/build_frontend.py && python scripts/preview_frontend.py

# Build the native Elementor layouts
python wordpress-native/scripts/build_native.py

# Run every offline suite
bash scripts/run-all-tests.sh
```

The full local WordPress setup and every quality gate are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Scaling to 1M readers and 99% uptime

Reader traffic is read-only, so the scaling path is to push anonymous HTML and media to the CDN edge, then add redundant stateless origins and a replicated database for cache misses and editors. At the illustrative model's assumptions, one million concurrent readers means about **266,667 edge requests/second, but only ~2,667 origin requests/second**.

| Phase | Goal | Status |
|---|---|---|
| 0 Foundation | Native build, security, cache, restore | Done |
| 1 Observability | External probes, 30-day SLO measurement, restore drills | Started: probe, SLO report and daily backups written; no measurement window yet |
| 2 Edge delivery | CDN HTML caching; 10k–100k qualified by load test | Planned |
| 3 Redundancy | Origin pool, database HA, failure drills | Planned |
| 4 Qualification | Staged load tests up to 1M | Planned |

Each phase has exit criteria and needs cost approval before any paid infrastructure is provisioned. See [ROADMAP.md](docs/ROADMAP.md) and [SCALABILITY-AND-RELIABILITY.md](docs/SCALABILITY-AND-RELIABILITY.md).

## Security, privacy and law

- **Security:** [policy and private reporting](SECURITY.md) · [threat model](docs/THREAT-MODEL.md) · [incident response](docs/INCIDENT-RESPONSE.md)
- **Privacy:** no analytics or tracking; [cookie and storage inventory](docs/legal/COOKIES-AND-STORAGE.md); [service providers](docs/legal/SUBPROCESSORS.md)
- **Law:** [compliance register](docs/legal/COMPLIANCE-REGISTER.md) covering GDPR/UK GDPR, ePrivacy, the EU AI Act, MDR, HIPAA, FTC rules, US state health-data laws, CCPA, COPPA, ADA/WCAG and Bangladesh's PDPA; [AI transparency](docs/legal/AI-TRANSPARENCY.md); [accessibility](docs/legal/ACCESSIBILITY.md)
- **Operations:** [runbook](docs/OPERATIONS-RUNBOOK.md) · [backup and disaster recovery](docs/BACKUP-AND-DISASTER-RECOVERY.md)

The legal documents are engineering-prepared registers and templates, **not legal advice**. A real operator must complete them and have them reviewed.

## Testing

**427 offline checks pass locally** (4 December 2026, `bash scripts/run-all-tests.sh`, 12 suites): 31 native contract/configuration/hardening/AI-evaluation, 7 frontend build, 11 static export, 1 admin header, 2 SLO report, 8 SEO draft generator, 18 JavaScript (calculations and site guide), 48 AI guide endpoint (PHP) and 301 retained automation checks. Two integration suites need a live local stack and are listed but not run. Full table: [tests/README.md](tests/README.md).

CI workflows run on pushes to `main` and on pull requests, behind the `HEALTHCODE_ACTIONS_ENABLED` repository variable as a kill switch. Pull request #7 ran green.

## Project history

The project began as a **WordPress Elementor automation engine**: clone a template site per customer on cPanel, and swap photos, text and SEO metadata with one command (281 offline checks). It then added a static Cloudflare Pages publication with the AskMe chatbot (Worker source removed on 3 December 2026), and became today's native Elementor publication. The automation toolkit is retained and documented in [scripts/README.md](scripts/README.md). See [CHANGELOG.md](CHANGELOG.md).

## Contributing and support

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SUPPORT.md](SUPPORT.md)

## License

Source code: [MIT](LICENSE). Fonts, platforms and dependencies: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
