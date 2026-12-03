# Architecture

**Audience:** developers, reviewers and technical clients.
**Status labels used here:** **Live** (serving the public today), **Retained** (in the repository, not in the public request path), **Planned** (designed, not built or not deployed).

HealthCode Analysis is a medical-technology editorial publication built on native WordPress + Elementor Free, with a preserved static design source, browser-only educational tools and retained automation tooling. This document describes how the pieces fit, who owns which state, and where the trust boundaries are. The staged plan toward 1M+ concurrent readers is in [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md); availability indicators, the 99% objective, the error-budget policy and RPO/RTO are in [SERVICE-LEVELS.md](SERVICE-LEVELS.md); security analysis is in [THREAT-MODEL.md](THREAT-MODEL.md).

**Current stage:** a single-origin deployment behind Cloudflare (Stage 0 in the scaling plan). Imported library articles await editorial verification and are served `noindex`; the browser tools are educational and not clinically validated.

## 1. System context

```mermaid
flowchart LR
    Reader([Public reader]) -->|HTTPS| CDN[Cloudflare proxy / TLS]
    Editor([Authorized editor]) -->|HTTPS + password + TOTP| CDN
    CDN --> Caddy[Host TLS router<br/>project-scoped site]
    Caddy --> Gateway[NGINX gateway<br/>anonymous HTML cache,<br/>login and cache-bypass limits,<br/>path denial]
    Gateway -->|cache miss / private| WP[WordPress + Elementor Free<br/>scoped HealthCode plugin]
    WP --> DB[(MySQL-compatible database<br/>internal network only)]
    WP --> Uploads[(Content volume)]
    Reader -.->|browser-only| Tools[Search, reading list,<br/>six educational tools]
    WP -.->|only after a visitor clicks Ask AI| OR[OpenRouter<br/>model provider]
```

| Component | Status | Location in repository | Responsibility |
|---|---|---|---|
| Native WordPress runtime | **Live** | `wordpress-native/compose.yaml`, `wordpress-native/plugin/` | WordPress 7.1 on PHP 8.5 with Elementor Free 4.2.4 and the custom `healthcode-native` plugin. Serves the publication; editors author in Elementor Free. |
| NGINX gateway | **Live** | `wordpress-native/templates/nginx.conf.j2`, `wordpress-native/data/delivery.json` | Anonymous HTML cache, private bypass, login rate limit, anonymous cache-bypass limits, denial of hidden/backup/config paths. |
| Host TLS router (Caddy) | **Live** | `wordpress-native/templates/site.caddy.j2` | Terminates origin TLS for the project hostname only; the single owner of the `Strict-Transport-Security` header. |
| Cloudflare proxy | **Live** | External service | Public TLS, DDoS mitigation, connection-level protection. HTML is **not** edge-cached today. |
| Site guide ("Ask the library") | **Live** | `frontend/scripts/assistant.mjs`, `frontend/site.config.json` (`client.assistant`) | Deterministic, browser-only matching of the visitor's words against pages published on the site; links to them. The matching uses no language model or external service; the optional AI answers are the next row. |
| Site guide AI answers ("Ask AI") | **Live** (deployed 4 December 2026) | `wordpress-native/plugin/guide-ai.php`, `wordpress-native/data/assistant-ai.json` | Optional REST route `POST /wp-json/healthcode/v1/guide`, offered only after the guide found matching pages. Reachable only through the gateway's dedicated location. Builds context only from published, non-password pages and makes one OpenRouter call per accepted question. Off when the key is absent or `"enabled": false`. |
| Daily backup timer | **Live** | `deploy/backup/` | systemd timer on the server: database dump and content archive, verified, checksummed, 7 daily / 4 weekly / 3 monthly. Copies stay on the same host unless copied off manually. |
| Uptime probe | **Written, not yet measuring** | `.github/workflows/uptime.yml`, `scripts/slo_report.py` | One-location synthetic probe every 15 minutes from GitHub-hosted runners; a failure opens an incident issue. Starts only once the workflow is on the default branch. Objectives: [SERVICE-LEVELS.md](SERVICE-LEVELS.md). |
| Neural Frontier static frontend | **Retained** (design source + rollback) | `frontend/`, `scripts/build_frontend.py` | Original approved design; source of the native migration; rollback target. |
| Static rollback container | **Retained** | `deploy/shared-vps/` | Read-only, non-root NGINX container that served the static release. |
| Legacy static snapshot | **Pending deletion** (still publicly reachable) | Produced earlier by `scripts/export_static_site.py` (the Pages publishing wrappers were removed) | An older WordPress export from the automation phase (the "MediCare Plus" sample customer configuration) on Cloudflare Pages. It is not the current publication and is not updated by the native release. It stays online until the retired legacy Cloudflare resources are removed. |
| Static exporter | **Retained**; candidate for Stage 3 | `scripts/export_static_site.py`, `tests/test_static_export.py` (11 offline tests) | Renders published pages to static files and refuses bundles that leak backend origins. Not yet run against the native site; the adaptations needed for static pre-rendering are listed in [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md#8-stage-3-static-pre-rendering-multi-region-origin-capped-dynamic-endpoints-target-1m-concurrent). |
| AskMe Worker | **Being decommissioned**: source and CI deploy job removed from the repository on 3 December 2026; the deployed Worker is still reachable through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) until it can be deleted. Never used by the native site | None (removed) | Cloudflare Worker retrieval chatbot over a bundled public content index; greetings sent to Google Dialogflow. |
| Automation toolkit | **Retained** | `scripts/`, `configs/`, `tests/` | Customer config → validated plan → Elementor content/media/SEO swap via the WordPress REST API. |
| Local development stack | **Retained** | `docker/` | Original local WordPress stack for the automation toolkit. |
| Edge HTML cache (Stage 1); stateless web nodes, managed MySQL with replica, Redis object cache, object storage, separate admin origin (Stage 2); static pre-rendering and multi-region failover (Stage 3); multi-location monitoring, origin metrics, automated off-site backups | **Planned** | [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md), [ROADMAP.md](ROADMAP.md) | Needed for the 10k–1M+ reader targets and the 99% (later 99.9%) availability objective. |

## 2. Frontend

"Frontend" in this project means two related things:

1. **What readers see (Live):** WordPress renders pages built from Elementor Free containers and core widgets (heading, text, image, button, video). The build uses **zero HTML widgets**. A small scoped plugin (`wordpress-native/plugin/`) adds the parts standard widgets cannot express: 28 library-filter widgets, six educational-tool shortcodes, publication metadata and security headers.
2. **The design source (Retained):** `frontend/` holds the approved Neural Frontier design as Jinja templates, CSS, ES modules, maintained JSON content and locally served fonts. `wordpress-native/scripts/build_native.py` compiles it into Elementor layouts once; after import, **WordPress owns the editable content**.

Browser behavior (both variants):

| Feature | Where it runs | Data leaving the browser |
|---|---|---|
| Library search | Browser, over a downloaded public index | None beyond fetching the public index. |
| "Ask the library" site guide | Browser, deterministic matching over the site's published pages; no language model | None beyond fetching the public index. Links are same-origin only and answers are rendered as text. |
| "Ask AI" (optional, per click, only after the guide found matching pages) | Server: the plugin's REST route, then OpenRouter and the model provider | Only when the visitor clicks "Ask AI" (same origin, no cookies): the question (emails and phone numbers removed) and matching page text. Zero data retention is requested. The site does not store the question; for rate limiting it keeps only a keyed hash of the client's network address for up to about two days. |
| Reading list | Browser `localStorage` (one key) | None. |
| BMI, eGFR, AF score, PICO worksheet, prompt studio, image workbench | Browser | None intentionally sent; image processing is local. |
| Hero film | Browser video with HTTP range requests | Standard media requests; skipped on reduced motion / narrow screens. |

## 3. Backend

| Layer | Implementation | Key properties |
|---|---|---|
| Gateway | NGINX (non-root, read-only, capabilities dropped, loopback-bound) | 30 s public cache + 30 s stale-while-revalidate; cache lock; bounded cache (128 MB); login limited to 10 req/min per real client (requires the production `TRUSTED_PROXY_CIDRS` deployment variable; see the runbook); anonymous requests that bypass the page cache and are not static files limited to 2/s per client (burst 20) and 8 concurrent in total, with 429 beyond (cached pages, `?ver=` assets and signed-in editors unaffected; values in `delivery.json`); the AI answers route has its own location with 6 requests/min per address (burst 5), 2 concurrent in total (separate from the anonymous pool and applied even with cookies) and a 4 KB body limit (413 above); every proxied location overwrites `X-HealthCode-Client-IP` with the resolved client address; config/hidden/backup paths denied; uploaded PHP never executed. |
| Application | WordPress + Elementor Free + ACF + Two Factor + Ultimate Addons header/footer builder | Application passwords, XML-RPC, comments/pings, author enumeration and file editing disabled; unauthenticated REST user listing rejected. |
| Database | MySQL-compatible database (image pinned via environment) on an internal-only Docker network | Not publicly reachable; readiness requires an authenticated TCP query. |
| Resource bounds | Compose CPU/memory limits per service: web 1 CPU / 768 MiB, gateway 0.5 CPU / 384 MiB, database 0.75 CPU / 768 MiB | Protect the shared 8-core host; **do not** provide horizontal scaling. The gateway stays at 0.5 CPU because the host is near full load; it is raised only on measured need. |
| Configuration | Typed loader `wordpress-native/scripts/native_settings.py`, `.env.example`, `wordpress-native/data/*.json` | No credentials in source; feature flags and policy in data files. |

The **AskMe Worker** source and its CI deploy job were removed from the repository on 3 December 2026 (owner decision to decommission). The native site never used it. The deployed Worker is still publicly reachable through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`), where greetings are sent to Google Dialogflow, until the owner can delete the Worker and the snapshot in Cloudflare.

## 4. State ownership

| State | Owner | Rule |
|---|---|---|
| Page content and layouts after import | WordPress database (editors) | Never re-import generated layouts over newer editor changes without exporting/reconciling first. |
| Application behavior, policy, delivery limits | Git (source + `wordpress-native/data/`) | Changed by pull request; deployed local-first with parity checks. |
| Secrets | Environment files and secret stores (not Git) | `.env.example` lists names only. |
| Reader reading list | Reader's browser | Never sent to the server. |
| Uploads/media | Content volume + backups | Included in restore drills. |

## 5. Request lifecycle

**Anonymous reader:** Cloudflare → Caddy → gateway. If the request has no cookies, no `Authorization`, no query string, is a read method and is not a private route, the gateway may serve a cached copy (HIT) or fetch from WordPress and store it (MISS). Responses that set cookies are never stored.

**Anonymous request that bypasses the cache** (for example any query string, but not a static file): the gateway applies the anonymous limits above before passing it to WordPress. Requests beyond them receive HTTP 429.

**"Ask AI" request:** the button is offered only after the deterministic guide found matching pages (not on "no match", because an unmatched question may be an emergency the patterns missed). The browser posts to `/wp-json/healthcode/v1/guide` only after the visitor clicks, same origin and without cookies; a Stop button and "Start over" cancel requests in flight. The gateway's dedicated location applies its own limits (above) and sets `X-HealthCode-Guide`, which it clears everywhere else. The plugin then checks, in order:

1. Feature switch and key present.
2. The request came through that location (`X-HealthCode-Guide`); `?rest_route=` and path variants get 404.
3. Same-site caller: a foreign `Origin`, or `Sec-Fetch-Site` other than `same-origin`, gets 403.
4. Safety configuration present; otherwise 503 (fail closed).
5. Valid UTF-8 and 2–300 characters; otherwise 400.
6. The same emergency and medical patterns as the browser, with browser-equivalent regex semantics (`(*UTF)`, ASCII word classes, JavaScript whitespace mapped to spaces, the shared apostrophe-fold class in `frontend/site.config.json`). Matching questions never reach a model; a pattern that fails to compile counts as a match.
7. Under a MySQL lock: 10 questions per client per hour (fixed window), 300 per day overall, and the $0.16 daily budget with the worst-case cost reserved.
8. Context from published, non-password pages only, including section listings.

It then makes one OpenRouter call with no retries or redirects, reasoning disabled and provider routing `zdr=true`, `data_collection=deny`. Only connect/DNS/TLS-setup errors (cURL 6/7/35/60) are refunded from the budget; timeouts and missing usage keep the worst case. The answer is stripped of markup, URLs and bare domains. Every reply, including WordPress's own validation errors, is `Cache-Control: private, no-store`. The client key is an HMAC of the gateway-set `X-HealthCode-Client-IP` (not `X-Forwarded-For`; IPv6 keyed by its /64); counters are removed by a daily cleanup after about two days. Question text is never logged or stored. Only the `web` container receives `HEALTHCODE_OPENROUTER_KEY`.

**Editor:** the same path, but the authentication cookie forces BYPASS; every request reaches WordPress. Login attempts pass the rate limiter; a TOTP second factor is required.

**Private routes** (for example the reading-list page) are served `private, no-store`.

## 6. Deployment topology

The live site is a single-origin deployment: Docker Compose on a shared 8-core Linux virtual server, with Caddy for origin TLS and Cloudflare in front. The static release it replaced is kept on the same host for routing rollback. A daily backup timer writes to the same host; copies off the server are manual for now. There is **one** origin and **one** database instance: this is a single point of failure, which is why availability is an objective and not a measured claim. Stages 1–3 in [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md) describe the path to edge caching, redundancy and static pre-rendering; [SERVICE-LEVELS.md](SERVICE-LEVELS.md) defines how availability is measured.

Deployment follows a local-first procedure described in [OPERATIONS-RUNBOOK.md](OPERATIONS-RUNBOOK.md): snapshot → drift check → SFTP upload → server-side SHA-256 parity (latest release 129/129 files) → NGINX and Compose configuration test → container recreation and gateway restart → health checks → live checks (HTTP/security 21/21, browser interactions 13/13), with automatic rollback on failure.

## 7. Key design decisions

| Decision | Why | Trade-off |
|---|---|---|
| Native Elementor Free instead of HTML widgets or iframes | Editors can change real content with the standard tool; no Pro licence dependency. | A migration compiler plus a small plugin for behavior widgets cannot express. |
| Browser-only tools and search | No health inputs reach a server, which shrinks the privacy and breach surface. | Search quality is limited to lexical matching over a public index. |
| Origin HTML cache with strict bypass rules | Cuts PHP work for anonymous readers without risking private-data caching. | 30 s staleness; invalidation must be coordinated with Elementor CSS regeneration. |
| Hash-based CSP for registered scripts | Cacheable HTML without `unsafe-inline` scripts. | Inline styles are still allowed because Elementor requires them. |
| Current stage with collection features off | No analytics, ads, affiliates, newsletter, accounts or health-data collection means no consent or processor obligations for those features today. | Each feature needs a legal, security and data-flow review before it is enabled ([legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md)). |
| Retain the static design and rollback container | Fast visual comparison and a proven fallback. | Two design sources must not drift; WordPress is authoritative for content. |

## 8. Related documents

- [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md): measured capacity, workload model and Stages 0–3 toward 1M+ concurrent readers.
- [SERVICE-LEVELS.md](SERVICE-LEVELS.md): SLIs, the 99% objective, error-budget policy, severities and RPO/RTO.
- [THREAT-MODEL.md](THREAT-MODEL.md): assets, trust boundaries, threats and controls.
- [OPERATIONS-RUNBOOK.md](OPERATIONS-RUNBOOK.md) and [BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md).
- [PUBLIC-TECHNICAL-OVERVIEW.md](PUBLIC-TECHNICAL-OVERVIEW.md): the long-form release narrative and evidence.
