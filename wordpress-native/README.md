# Native Elementor implementation

This is the deployed, editable WordPress implementation of the preserved Neural Frontier design for [HealthCode Analysis](../README.md), live at <https://healthcodeanalysis.zahidul-islam.com>.

| Component | Version or detail |
|---|---|
| WordPress / PHP | 7.1 / 8.5 (`WP_IMAGE` in `.env.example`) |
| Page builder | Elementor Free 4.2.4; Ultimate Addons for Elementor (header/footer); Hello Elementor theme; Advanced Custom Fields |
| Sign-in | Two Factor 0.16.0 (TOTP) |
| Custom plugin | `healthcode-native`: design, behaviour, the six educational tools, the "Ask the library" site guide and the optional "Ask AI" REST route |
| Compose services (`compose.yaml`) | `db`, `web`, a non-root read-only nginx `gateway`, and `cli` (profile `tools`) |
| Edge | Caddy terminates TLS on the host; Cloudflare is in front |

Build: `python wordpress-native/scripts/build_native.py [--environment <deployment .env>]`. Production gateways need `--environment` so `TRUSTED_PROXY_CIDRS` comes from the typed environment.

 The previous static release is retained as a visual reference and rollback option. Recorded public behavior, security, editor and deployment-parity checks passed; owner visual acceptance and sustained capacity/uptime measurements remain outstanding. See [acceptance criteria](ACCEPTANCE.md), [US/EU research](docs/US-EU-RESEARCH.md) and the [capacity register](../docs/SCALABILITY-AND-RELIABILITY.md). The current evidence and remaining gates are in the [verification record](docs/VERIFICATION.md).

## Editing and preservation

Layouts use Elementor Free containers, headings, text, images, buttons and video. The free Ultimate Addons header/footer builder owns the header and footer templates. Twenty-eight native library-filter widgets provide search/category controls; six shortcodes provide the browser-only educational tools. No HTML widgets are used. Original frontend source remains under `frontend/`; the private recovery snapshot retains the approved source and rendered design.

Representative heading and button edits through visible Elementor controls, and an image edit through Elementor's native settings command, have been saved, checked over public HTTP, and restored. The custom behavior attributes survived editor reload. Typography, visual matching and actual interaction checks are separate gates.

`build_native.py` is an initial migration compiler. Re-importing replaces local Elementor content. Once an editor changes a page, preserve/export those changes before any import. A source rebuild must never silently overwrite editorial work. Local database/content snapshots and a drift check precede deployment.

## Local configuration and import

Use `.env.example` as the environment contract and keep actual credentials in ignored `.env` and the root recovery file. The typed loader is `wordpress-native/scripts/native_settings.py`. Pin the resolved container image digests for a release; examples are not verification of a later image.

After an approved build, use the cache-safe local importer rather than calling the PHP import directly:

```bash
python wordpress-native/scripts/build_native.py
python wordpress-native/scripts/import_local.py \
  --docker docker \
  --environment wordpress-native/.env \
  --compose wordpress-native/compose.yaml \
  --project healthcode-elementor \
  --timeout 240 \
  --replace-native-layouts
```

Pass the installed Docker executable path when it is not on PATH. This command rejects nonlocal site URLs and remote Docker contexts/environment overrides, pins the verified local socket, imports the approved native layout, then restarts the local gateway to invalidate HTML cached against old Elementor CSS. If either step fails, it reports failure. Do not publish while markup and generated CSS belong to different imports.

## Configuration ownership

- Environment and private access: typed native environment and `.env.example`.
- Public notices, feature flags, editorial eligibility and response policy: `data/public-notices.json` and `data/publishing-policy.json`.
- Gateway limits (including the anonymous cache-bypass limits and the AI route's own limits: 6 requests/min per address, burst 5, 2 concurrent in total, 4 KB body), timeouts and trusted proxy networks: `data/delivery.json`.
- Site guide AI answers (deployed 4 December 2026): `data/assistant-ai.json` (model, prices, daily budget, limits, system prompt; `"enabled": false` switches them off). The OpenRouter key is the `HEALTHCODE_OPENROUTER_KEY` environment variable, passed only to the `web` container (not to the `cli` tools service); empty disables AI answers. Use a separate, credit-capped key per environment. The REST route is in `plugin/guide-ai.php`; it accepts only requests through the gateway's dedicated location, which sets `X-HealthCode-Guide` there and clears it elsewhere. Behaviour tests: `tests/guide_ai_test.php`.
- Route slugs: `scripts/import.php` renames an unpublished page that holds a route's slug (for example WordPress's default privacy draft) and fails if a route does not get its slug.
- Native SVG contextual colors: `data/icon-palette.json`, reflecting the approved frontend color system. Preserve rule order: outlined buttons precede filled buttons.
- Capacity assumptions: `data/capacity-plan.json`; its generated output is arithmetic, never a benchmark.
- Source content and design: the existing `frontend/` data, templates, styles and assets.

The publisher excludes imported library articles awaiting editorial verification from search indexing until they are verified, emits truthful WebSite/WebPage metadata, and does not fabricate author credentials or review ratings. The tools are educational tools, not clinically validated. The site has no accounts, no health-data collection, no analytics or ads; analytics, advertising, affiliates, newsletters, public accounts and health-data collection remain disabled until the gates in the [compliance register](../docs/legal/COMPLIANCE-REGISTER.md) are met. Operator-specific legal and privacy information must be completed by a named operator ([law applicability](../docs/legal/LAW-APPLICABILITY.md)).

## Evidence and limitations

Local and public evidence includes the representative editor round trip, 13 interaction scenarios, 11 motion/accessibility states, 21 HTTP security checks, 31 native contract/configuration/hardening tests and 48 AI guide endpoint checks (4 December 2026). Full separate-host SQL/content restoration passed before native production activation. Final 141-file and project-Caddy SHA256 parity passed; the AI-answers release on 4 December 2026 passed 129/129-file server-side SHA-256 parity. A 28-request public proxy test verified real-client rate limiting despite forged application headers. See docs/VERIFICATION.md for scope and exceptions.

Two Factor 0.16.0 is installed locally and on the verified public release. Password-only access is withheld; invalid TOTP is rejected; valid TOTP opens the dashboard and Elementor. Recovery values are private. Do not disable MFA for convenience when updating browser tests.

The implementation includes an anonymous NGINX HTML cache, bounded cache storage, cache locking, private-request bypass and hash-based CSP. A paid origin-component load test on temporary cloud VMs (3 December 2026) measured about 1,390 cached requests/second at the production gateway limit of 0.5 CPU, about 6,000 at 2 CPUs, and about 4 uncached PHP requests/second per web CPU; Cloudflare, Caddy and internet latency were not included. 10k–1M+ concurrent readers is a staged architecture target, not a measured result ([capacity register](../docs/SCALABILITY-AND-RELIABILITY.md)). The 99% monthly availability objective has no measured figure yet ([service levels](../docs/SERVICE-LEVELS.md)). Follow the capability register and qualification gates before making capacity or availability claims.

Daily backups run on the server, with a verified off-server copy and an isolated partial restore drill ([backup and disaster recovery](../docs/BACKUP-AND-DISASTER-RECOVERY.md)).

## Security pipeline activation

The repository contains a separate native security workflow covering the native build, configuration/behavior contracts, lint, types, Bandit, Semgrep, PHP syntax and Gitleaks. As of 4 December 2026 it runs on pushes to `main` and on pull requests (public repository, standard runners), with every action pinned to a commit SHA. The `HEALTHCODE_ACTIONS_ENABLED` repository variable remains the kill switch. Pull request #7 ran green. There is no paid AI-review job. Local results and the machine's mandatory edit scan remain separate evidence; a workflow definition is not a successful CI run.

## Related documentation

- [Architecture](../docs/ARCHITECTURE.md) · [Threat model](../docs/THREAT-MODEL.md) · [Roadmap](../docs/ROADMAP.md)
- [Operations runbook](../docs/OPERATIONS-RUNBOOK.md) · [Backup and disaster recovery](../docs/BACKUP-AND-DISASTER-RECOVERY.md) · [Service levels](../docs/SERVICE-LEVELS.md)
- [Development guide](../docs/DEVELOPMENT.md) · [Tests](../tests/README.md) · [Design source](../frontend/README.md)
- [Legal and compliance pack](../docs/legal/README.md): the published notices are owned by `data/public-notices.json`
