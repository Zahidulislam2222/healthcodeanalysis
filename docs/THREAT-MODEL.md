# Threat model

**Method:** STRIDE per trust boundary. **Scope:** the live native WordPress publication and the retained components in this repository. **Last reviewed:** 4 December 2026.

Controls are labelled **Implemented** (in code and verified by a named check), **Partial** or **Planned**. Static analysis and passing checks reduce risk; they do not prove the absence of vulnerabilities. No independent penetration test or audit has been performed. To report a vulnerability, see [SECURITY.md](../SECURITY.md).

## 1. Security controls in place (summary, 4 December 2026)

This summary restates verified facts; the per-threat status, evidence and residual risks are in section 4.

| Area | Control |
|---|---|
| Platform | Native WordPress 7.1 (PHP 8.5) with Elementor Free and the custom `healthcode-native` plugin, in Docker Compose on a shared Linux server; database on an internal network with no public port |
| Edge and TLS | Cloudflare in front; Caddy terminates TLS and is the only source of HSTS (sent once) |
| Gateway | Non-root, read-only nginx gateway; caches anonymous pages only; anonymous cache-bypassing requests limited to 2/s per client (burst 20) and 8 concurrent; login limited to 10/min |
| Browser policy | Hash-based Content-Security-Policy with no `unsafe-inline` for scripts (inline styles allowed for Elementor); security headers verified 21/21 live |
| Data | No accounts, contact form, analytics, advertising or health-data collection; search, reading list and the six educational tools run in the browser (`localStorage` only) |
| Site guide | Deterministic, in-browser matching; always-visible emergency line (911/112/988); refuses medical advice |
| Optional "Ask AI" | Offered only after the guide matched pages; sent only on click, same-site, without cookies. Server re-checks emergency/medical patterns and fails closed; rejects invalid UTF-8; same-site callers only; reachable only through a dedicated gateway location (6/min per address, 2 concurrent, 4 KB body). 10/hour per client (IPv6 by /64), 300/day, $0.16/day budget. Context from published pages only; zero data retention requested and provider data collection denied; plain-text answers with same-site sources; every reply `no-store`. Questions are not stored; a keyed (HMAC) hash of the network address is kept for up to about two days; the key exists only in the web container's environment. Held-out evaluation 60/60; fresh-context security review findings all fixed before release |
| Supply chain and CI | gitleaks, bandit and semgrep in pre-commit and CI; GitHub Actions pinned to commit SHAs; Dependabot; CI kill switch; 12 offline test suites (427 checks), including a 50-check PHP behaviour suite for the AI endpoint |
| Operations | Daily backups with a verified off-server copy; isolated partial restore drill (68 pages, 156 layouts); releases follow snapshot → drift check → upload → server-side sha256 parity → config test → restart → live checks, with automatic rollback |

## 2. Assets

| Asset | Why it matters |
|---|---|
| Administrator accounts and sessions | Full control of published medical-technology content. |
| Published content integrity | Tampered health content can harm readers and the publisher's reputation. |
| Database and uploads | Content, accounts and media; recovery depends on them. |
| Deployment and cloud credentials | Server, DNS, CDN and Worker control. |
| AI provider key and budget | The OpenRouter key for AI answers (only the `web` container receives it); misuse costs money. |
| Reader privacy | Connection metadata at the CDN/host, and a keyed hash of the network address of "Ask AI" users kept for up to about two days for rate limiting; nothing else is intentionally collected. |
| Availability | Readers expect the publication to load. |

## 3. Trust boundaries

```mermaid
flowchart LR
    subgraph Internet
      R[Reader browser]
      A[Attacker]
      E[Editor browser]
    end
    subgraph Edge[Cloudflare]
      CF[Proxy / TLS]
    end
    subgraph Host[Shared server]
      C[Caddy]
      G[NGINX gateway]
      subgraph App[Application network]
        W[WordPress]
      end
      subgraph Data[Internal network]
        D[(Database)]
      end
    end
    R & A & E --> CF --> C --> G --> W --> D
```

- **B1 Internet → Cloudflare:** untrusted input from any client.
- **B2 Cloudflare → origin:** the origin trusts client-address headers only from configured proxy ranges (`TRUSTED_PROXY_CIDRS` in the deployment environment; only private or loopback ranges no broader than /8 (IPv4) or /48 (IPv6) are accepted).
- **B3 Gateway → WordPress:** only eligible anonymous responses are cached; everything else passes through.
- **B4 WordPress → database:** internal Docker network, no public port.
- **B5 Browser-only tools and site guide:** reader inputs never cross B1 by design, except a site-guide question the visitor chooses to send with "Ask AI".
- **B6 WordPress → OpenRouter → model provider:** only after an "Ask AI" click; the question (emails and phone numbers removed) and matching published page text leave the server.

## 4. Threats and controls

| # | STRIDE | Threat | Control | Status |
|---|---|---|---|---|
| T1 | Spoofing | Password guessing or credential stuffing against `wp-login.php` | TOTP second factor required; login rate limit of 10/min per real client; generic login errors | Implemented (invalid-TOTP rejection and 28-request forged-header test verified) |
| T2 | Spoofing | Forged `X-Forwarded-For` / client-IP headers to evade the limiter | Outer router overwrites the application client-IP header; CDN connecting-address header accepted only from official CDN ranges | Implemented (17 of 28 forged requests limited with the real IP) |
| T3 | Tampering | Stored XSS through content or plugins | Hash-based CSP for scripts (no `unsafe-inline` scripts); `object-src 'none'`; `base-uri 'self'`; Jinja autoescaping in the design source | Partial: inline styles allowed for Elementor. Elementor's raw inline lazy-load script was removed by disabling that feature (4 December 2026) |
| T4 | Tampering | Cache poisoning or serving private pages from cache | Cache only anonymous `GET`/`HEAD` without cookies, authorization or query strings; never store responses that set cookies; private routes `no-store` | Implemented (21 HTTP checks, including BYPASS cases) |
| T5 | Tampering | Malicious upload executed as PHP | Gateway denies execution of PHP-like files in uploads; 20 MB upload ceiling | Implemented |
| T6 | Repudiation | Undetected administrative changes | Gateway/access logs; WordPress revisions | Partial: no central log retention or audit trail yet (roadmap Phase 1) |
| T7 | Information disclosure | Leaking config, backups, `.git`, or dotfiles | Gateway denies hidden, backup-like and configuration paths; no directory listing | Implemented |
| T8 | Information disclosure | User enumeration through REST or author archives | Unauthenticated REST user listing rejected; author enumeration disabled | Implemented |
| T9 | Information disclosure | Secrets committed to Git | `.env`/credential files ignored; pre-commit runs Gitleaks on the staged diff, Bandit, Semgrep (through a local bridge when installed) and private-key detection; the native security workflow runs Gitleaks and Semgrep on pushes to `main` and pull requests | Partial: clean Gitleaks scans recorded for the 2026-09-14 release and the 24 September 2026 documentation release; CI ran green on pull request #7 |
| T10 | Information disclosure | Reader health inputs exposed | Tools, search and the site guide run in the browser; nothing is intentionally transmitted; no analytics. "Ask AI" sends a question only on click, with a notice not to include health details, names or contact details; emergency/medical patterns stop matching questions on the server; emails and phone numbers removed; zero data retention requested; question text never logged or stored; only a keyed hash of the client network address is kept, for up to about two days | Implemented for browser-only flows (browser audit found no external requests in exercised flows). Partial for "Ask AI": see T18 |
| T11 | Denial of service | Traffic floods exhaust PHP/database on a single origin | Cloudflare proxy; origin HTML cache with cache lock; per-service CPU/memory bounds | Partial: single origin; no edge HTML cache or autoscaling (roadmap Phases 2–3) |
| T12 | Denial of service | Expensive uncached requests (query strings, search) | Query strings bypass the cache and reach PHP; login limited | Partial: plan edge rate limiting for uncached paths |
| T13 | Elevation of privilege | Exploiting XML-RPC, application passwords or the file editor | All disabled in the native runtime | Implemented |
| T14 | Elevation of privilege | Vulnerable plugin or core version | Minor core auto-updates; official packages only (no nulled plugins); versions checked against official inventories | Partial: plugin updates are manual; no automated vulnerability feed yet |
| T15 | Elevation of privilege | Compromised CI or supply chain | Workflows run on push to `main` and pull requests behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch; least-privilege `permissions`; all actions pinned to commit SHAs; Dependabot weekly updates for pip and GitHub Actions | Partial: CI green on pull requests from 4 December 2026; Dependabot active once merged to `main` |
| T16 | Spoofing / abuse | Deployed AskMe Worker abused as an open endpoint | Decommission decided; source and CI deploy job removed from the repository on 3 December 2026. The deployed Worker accepts `POST`/`OPTIONS` only, with bounded retrieval over a public index and input length caps | **Current exposure until deletion:** not used by the native site, but still reachable through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) with CORS `*` and no rate limit; greetings are forwarded to Google Dialogflow. Decided: the owner deletes the unused `healthcodeanalysis.com` Cloudflare zone, the Pages project and the AskMe Workers (roadmap Track Q) |
| T17 | Tampering | Retained legacy REST bridge (`scripts/healthcode-api-bridge.php`) used on a live site | Header-only API key, per-IP rate limits, path whitelist, prepared SQL | Retained and not installed on the native runtime; review before any reuse |
| T19 | Denial of service | Requests with unique query strings bypass the page cache and saturate PHP (measured locally: one CPU serves about 4–5 such pages/second; 50 concurrent clients caused timeouts and near memory exhaustion) | Gateway limits anonymous cache-bypassing, non-static requests to 2/second per client (burst 20) and 8 concurrent overall, answering 429 beyond that | Verified locally and through the live proxy chain on 4 December 2026. Per-client keying relies on the trusted-proxy address; not independently tested from several client addresses. A distributed flood still denies uncached pages (cached pages keep serving) |
| T18 | Tampering / safety | Site guide or its AI answers used to show off-site links, injected markup or medical guidance, or to send a personal medical question to a model | Deterministic matching over published pages; links same-origin only and answers rendered as text; an emergency line (911 US / 112 EU / 988 US) always shown; no medical advice; disable switch `client.assistant.enabled`. For "Ask AI": offered only after the guide found matching pages (never on "no match", which may be a missed emergency) and sent only on click; the server applies the same emergency/medical patterns as the browser with browser-equivalent regex semantics (matching questions never reach a model; a pattern that fails to compile counts as a match; missing safety configuration fails closed); context only from published pages, marked as data in the prompt; the model is instructed to refuse medical advice and give 911/112/988 when danger is implied; answer stripped of markup, URLs and bare domains; labelled "AI answer · may be wrong"; links only to same-origin pages; switch `"enabled": false` in `wordpress-native/data/assistant-ai.json` | Partial: patterns are best-effort, not detection (deterministic guide held-out set 3, never tuned against: emergency 21/30, medical 29/30; no emergency received plain article links). The always-visible emergency line is the primary safety control. A personal medical question can be missed by the patterns and reach the model if the visitor clicks "Ask AI" despite the notice; the legal-operator decision on this GDPR Art. 9 residual risk is open. AI held-out set 3 re-run against the final code: 60/60. Deployed 4 December 2026; emergency and medical questions verified live as blocked before any model call |
| T20 | Denial of service / abuse / spoofing | Abuse of the AI endpoint for cost or as a free model proxy, including forged client-address headers or routing around the gateway's limits | Dedicated gateway location: 6 requests/min per address (burst 5), 2 concurrent in total (separate from the anonymous pool, applied even with cookies), 4 KB body (413 above); the plugin accepts only requests carrying the header that location sets (cleared everywhere else, so `?rest_route=` and path variants get 404) and only same-site callers (403); client key is an HMAC of the gateway-overwritten `X-HealthCode-Client-IP`, not `X-Forwarded-For` (IPv6 by /64); under a MySQL lock, 10/hour per client (fixed window), 300/day overall and a $0.16 daily budget with the worst case reserved; only connect/DNS/TLS-setup errors refunded; context only from published pages and a fixed system prompt; one call, no retries or redirects; question 2–300 characters, valid UTF-8; output capped; key only in the `web` container | Implemented and deployed 4 December 2026. Verified live: invalid UTF-8 400, foreign Origin 403, `?rest_route=` with a spoofed header 404, 8 KB body 413, too many routes 400 with `no-store`. PHP behaviour suite (50 checks) with mutation checks. Per-client keying relies on the trusted-proxy address. A distributed attacker can use up the daily budget, which turns AI answers off until the next UTC day (cost stays bounded at about $5/month). Open: a dedicated, credit-capped OpenRouter key per environment |

## 5. Residual risks accepted for the current release

- Single origin and single database (availability risk): documented as a target, not a claim.
- Inline styles permitted by CSP (Elementor constraint).
- No centralized security logging, SIEM or intrusion detection.
- No independent penetration test has been performed.
- "Ask AI": pattern misses can send a personal medical question to the model provider; the legal-operator decision on this GDPR Art. 9 residual risk is open.

Pending owner items affecting this model: a dedicated, credit-capped OpenRouter key per environment; removal of the retired legacy Cloudflare resources (the unused `healthcodeanalysis.com` zone, the Pages project and the AskMe Workers; decided, the domain is not needed); naming a legal operator and contact; a decision on the GDPR Art. 9 residual risk of "Ask AI" questions.

## 6. Review triggers

Re-run this model when any of these happen: a new plugin, public accounts, forms, analytics, payments, AI/model integration, health-data collection, a new hosting topology, or a security incident.
