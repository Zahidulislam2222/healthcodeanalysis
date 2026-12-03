# Scripts

This folder mixes **current** build, test and evaluation tooling for [HealthCode Analysis](../README.md) with the **retained** WordPress automation toolkit from the project's first phase. Test suites and results: [tests/README.md](../tests/README.md).

## Current tooling

| Script | Purpose |
|---|---|
| `build_frontend.py` | Builds the Neural Frontier design source (63 routes + a real 404) into the ignored `frontend-preview/` |
| `preview_frontend.py` | Serves the preview locally (host/port from `frontend/site.config.json`) |
| `frontend_settings.py` | Typed configuration loader for the frontend build |
| `import_frontend_content.py` | Refreshes `frontend/data/library.json` from a WordPress export |
| `generate_frontend_media.py` | Offline, one-time media generation (needs a private API key in `.env`; **paid**) |
| `export_static_site.py` | Deterministic WordPress → static export plus a public content index |
| `extract_wpress_assets.py`, `restore_wpress_wp_content.py`, `repair_pages_export.py` | Import and repair helpers for the original `.wpress` archive |
| `run-all-tests.sh` | Runs every committed offline suite (12 suites, including the PHP AI guide endpoint suite) with one summary line each; lists the live-stack suites without running them |
| `run-coverage.sh` | Coverage over both builds and the offline Python suites; floors: V1 toolkit 55%, total ratchet 54% |
| `slo_report.py` | Turns uptime-probe run history into a 30-day success ratio and reports monitoring gaps separately |
| `draft_articles.py` | SEO article drafts for editorial review (**paid**; config `configs/seo-drafts.json`): writes unverified `noindex` drafts to the ignored `drafts/` folder and never publishes. A provider failure stops the run, keeps the summary and counts the reservation; topics beyond `max_drafts_per_run` are listed as `not_attempted`; an empty key file is a clear error |
| `evaluate_ai_guide.py` | Runs a held-out case set against the AI guide endpoint and grades it; accepts loopback or private targets only (**paid** per answered case) |
| `load_probe.py` | Closed-loop load probe; refuses any target other than loopback or private addresses |

The native WordPress build lives in [`../wordpress-native/scripts/`](../wordpress-native/).

## Retained automation toolkit

**Status: Retained.** It was built for the original client brief: clone an Elementor template site per customer on cPanel, and swap photos, text and SEO metadata with one command. It is **not** part of the current public runtime. It needs WordPress application passwords, which the native runtime deliberately disables, so reusing it is a separate activation with its own review.

```bash
python scripts/deploy_customer.py configs/customer-template.json --dry-run   # preview every change
python scripts/deploy_customer.py configs/customer-abc.json                  # apply
python scripts/clone_site.py --source <template-domain> --target <new-domain> --generate-script
```

| Module | Responsibility |
|---|---|
| `config_validator.py` | Validates the customer JSON before any mutation |
| `wp_client.py` | Central WordPress REST client (auth, retries, dry-run) |
| `elementor_parser.py` | Parses and modifies the Elementor JSON tree; fails on ambiguous matches |
| `content_swapper.py` | Orchestrates image upload/swap, heading/text replacement and Rank Math SEO fields |
| `deploy_customer.py` | One-command pipeline: validate → plan → mutate → read back |
| `clone_site.py` | cPanel UAPI: databases, users and migration scripts |
| `healthcode-api-bridge.php` | WordPress plugin exposing Elementor data over REST: header-only API key, per-IP rate limits (60 GET / 20 POST per minute), path whitelist, prepared SQL |
| `hc-auto-activate.php` | mu-plugin: security headers and design-system loader (its CSP still allows the retired AskMe Worker origin; review before any reuse) |
| `healthcode-design-system/` | Dark glassmorphism theme plugin with vanilla JS animations |
| `deploy.sh` | Historical deployment wrapper |

Customer config format: [`configs/customer-template.json`](../configs/customer-template.json); `configs/test-customer-demo.json` is a test customer fixture. Tests: 301 offline checks in [`tests/`](../tests/README.md) (71 + 46 + 58 + 126).

## Known issues

- Resolved: the Pages publishing wrappers `publish-static-site.ps1` and `export-healthcode-pages.ps1`, which contained machine-specific absolute paths, were removed.
- Resolved: the eight legacy Ruff findings (three of them in `export_static_site.py`) are fixed.
