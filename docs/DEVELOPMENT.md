# Development guide

How to set up, build and test [HealthCode Analysis](../README.md) locally. Architecture: [ARCHITECTURE.md](ARCHITECTURE.md). Every suite and its latest result: [tests/README.md](../tests/README.md).

## Prerequisites

| Tool | Used for |
|---|---|
| Python 3.10+ (CI uses 3.12) | Frontend build, native migration compiler, automation toolkit, tests |
| Node.js (current LTS) | Frontend calculation and site-guide tests (built-in test runner; no npm packages) |
| Docker with Compose | Local native WordPress stack |
| PHP with mbstring (optional) | AI guide endpoint tests; without it, `scripts/run-all-tests.sh` runs them in the pinned WordPress image through Docker |
| Git + pre-commit | Hooks: Gitleaks (staged diff), Bandit, Semgrep (through a local bridge when installed; CI runs Semgrep), Ruff, JSON/YAML checks, private-key detection |

```bash
git clone https://github.com/Zahidulislam2222/healthcodeanalysis.git
cd healthcodeanalysis
python -m pip install -r requirements-dev.txt   # includes ruff, mypy, bandit, pre-commit
pre-commit install
# Gitleaks is a separate binary: https://github.com/gitleaks/gitleaks
```

## Repository map

| Path | What it is |
|---|---|
| `wordpress-native/` | **Current product.** Native Elementor migration compiler, scoped plugin, gateway templates, policy data, compose file. |
| `frontend/` | Preserved Neural Frontier design source (templates, styles, scripts, data, fonts). |
| `scripts/` | Frontend build/preview, static exporter and the retained automation toolkit ([scripts/README.md](../scripts/README.md)). |
| `deploy/shared-vps/` | Static rollback container definition ([README](../deploy/shared-vps/README.md)). |
| `deploy/backup/` | Daily backup script, systemd service/timer and an example environment file for the server ([backup and DR](BACKUP-AND-DISASTER-RECOVERY.md)). |
| `docker/` | Original local WordPress stack for the automation toolkit ([README](../docker/README.md)). |
| `configs/` | Customer configuration template and a test customer fixture (`test-customer-demo.json`) for the V1 automation toolkit (legacy), and `seo-drafts.json` for the SEO draft generator (current). |
| `tests/` | Committed automated test suites ([tests/README.md](../tests/README.md)). |
| `docs/` | Public documentation ([index](README.md)). |

## Common tasks

### Preview the original design

```bash
python scripts/build_frontend.py
python scripts/preview_frontend.py   # prints the local URL (configured in frontend/site.config.json)
```

### Build and run native WordPress locally

Image pins live in `wordpress-native/.env` (`WP_IMAGE`, `DB_IMAGE`, `CLI_IMAGE`, `EDGE_IMAGE`), not in the compose file. Run the build first: the compose file mounts `wordpress-native/build/plugin` and `wordpress-native/build/import` into the containers.

```bash
# 1. Environment: copy the example and fill in local-only values
cp wordpress-native/.env.example wordpress-native/.env

# 2. Build the layouts and the plugin
python wordpress-native/scripts/build_native.py

# 3. Start the stack
docker compose -p healthcode-elementor --env-file wordpress-native/.env \
  -f wordpress-native/compose.yaml up -d

# 4. Install WordPress with the cli service (tools profile; its entrypoint is `wp`)
DC="docker compose -p healthcode-elementor --env-file wordpress-native/.env -f wordpress-native/compose.yaml"
$DC run --rm cli core install --url=<SITE_URL> --title="HealthCode Analysis" \
  --admin_user=<ADMIN_USER> --admin_password=<ADMIN_PASSWORD> --admin_email=<ADMIN_EMAIL>

# 5. Plugins and theme from the official directory, then the project plugin
$DC run --rm cli plugin install elementor advanced-custom-fields header-footer-elementor two-factor --activate
$DC run --rm cli theme install hello-elementor --activate
$DC run --rm cli plugin activate healthcode-native

# 6. Import the native layouts with the cache-safe importer
python wordpress-native/scripts/import_local.py \
  --docker docker --environment wordpress-native/.env \
  --compose wordpress-native/compose.yaml --project healthcode-elementor \
  --timeout 240 --replace-native-layouts
```

Use the values from your local `.env` for the placeholders. The four plugin/theme zip files sometimes found in `wordpress-native/build/import/` (Elementor, ACF, Header Footer Elementor, Hello Elementor) are **not** produced by the build. Install from the official directory as shown above.

AI answers stay off locally unless `HEALTHCODE_OPENROUTER_KEY` is set in `.env`; only the `web` container receives it. Each answered question costs money, so leave it empty unless you have an approved budget, and use a separate, credit-capped key for each environment. The route accepts requests only through the gateway (`http://127.0.0.1:<WP_PORT>`), and the gateway reads its configuration only at start: restart it after rebuilding, or requests can reach the model under the old configuration.

Production builds must pass the deployment environment file so the gateway trusts the right proxy networks: `python wordpress-native/scripts/build_native.py --environment <deployment env file>` (reads `TRUSTED_PROXY_CIDRS`; see `wordpress-native/.env.example`).

`--replace-native-layouts` overwrites local Elementor content. Export any editor changes you want to keep first. Details: [wordpress-native/README.md](../wordpress-native/README.md).

### SEO article drafts (paid; needs an approved budget)

`scripts/draft_articles.py` with `configs/seo-drafts.json` writes Markdown drafts into the ignored `drafts/` folder. Every draft is marked `status: draft`, `noindex`, `review_required` and `verified: false`. Claims that need evidence are flagged `[source needed]` instead of being given citations. It never publishes. A per-run budget of $0.50 is enforced from the cost the provider reports. A provider failure stops the run, keeps the summary and counts the reservation; topics beyond `max_drafts_per_run` are listed as `not_attempted`. The key comes from `HEALTHCODE_OPENROUTER_KEY` or `--key-file` (an empty key file is a clear error).

```bash
python scripts/draft_articles.py --topics <topic-slug> --dry-run   # planned topics and worst-case cost only
```

A draft must pass [EDITORIAL-AND-COPYRIGHT-POLICY.md](legal/EDITORIAL-AND-COPYRIGHT-POLICY.md) before any publication.

### Capacity model (offline arithmetic)

```bash
python wordpress-native/scripts/capacity_model.py wordpress-native/data/capacity-plan.json
```

## Quality gates

Run all of these before opening a pull request. Report any gate you could not run; don't skip it silently.

```bash
# Every committed offline suite (12 suites, 427 checks); prints one summary line per suite
bash scripts/run-all-tests.sh
bash scripts/run-coverage.sh      # coverage floors: V1 toolkit 55% (65% measured), total ratchet 54% (55% measured)
node --check frontend/scripts/app.mjs

# All pre-commit hooks: Gitleaks, Bandit, Semgrep (WSL bridge when installed), Ruff, hygiene
pre-commit run --all-files

# Lint, types, security
ruff check scripts/ tests/ wordpress-native/scripts
mypy wordpress-native/scripts --ignore-missing-imports
bandit -q -ll -r wordpress-native/scripts
gitleaks protect --staged      # or: gitleaks detect
```

Individual suite commands are in [tests/README.md](../tests/README.md). `tests/test_job_requirements.py` and `tests/test_live_integration.py` need a running local WordPress stack and are not part of the offline set; the script lists them without running them.

## Legacy, not used for the live site

These files are kept for history and for the retained V1 automation toolkit. The live native site does not use them, and they are not part of the release procedure in [OPERATIONS-RUNBOOK.md](OPERATIONS-RUNBOOK.md):

- `.github/workflows/deploy.yml` and `.cpanel.yml`: deployment to the retired cPanel host.
- `docker/`: the original local WordPress stack for the automation toolkit. For the native site, use `wordpress-native/compose.yaml` as described above.
- The V1 automation toolkit in `scripts/` and `configs/` (site cloning and content swap; see [scripts/README.md](../scripts/README.md)). `configs/seo-drafts.json` is the exception: it is new and current.

## Configuration rules

- Secrets live only in ignored `.env` files or platform secret stores. `.env.example` files contain names and safe placeholders only.
- Environment-dependent values go through typed loaders (`wordpress-native/scripts/native_settings.py`, `scripts/frontend_settings.py`).
- Product policy and content live in data files (`wordpress-native/data/*.json`, `frontend/data/*.json`), not in control flow.
- Never hardcode model IDs, provider URLs, prices, ports or timeouts in business logic.
- Tests use unmistakably fake values (for example `test-key`, `example.invalid`).

## Branches, commits and pull requests

- Branch from `main`: `feat/…`, `fix/…`, `docs/…`, `chore/…`.
- Use conventional commit prefixes (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`).
- One concern per pull request. Fill in the pull request template: acceptance criteria, gates run, real flow exercised.
- User-visible changes go in [CHANGELOG.md](../CHANGELOG.md).

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full contribution process.
