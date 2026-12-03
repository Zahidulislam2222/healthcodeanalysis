# Threat model

**Method:** STRIDE per trust boundary. **Scope:** the live native WordPress publication and the retained components in this repository. **Last reviewed:** 4 December 2026.

Controls are labelled **Implemented** (in code and verified by a named check), **Partial** or **Planned**. Static analysis and passing checks reduce risk; they do not prove the absence of vulnerabilities.

## 1. Assets

| Asset | Why it matters |
|---|---|
| Administrator accounts and sessions | Full control of published medical-technology content. |
| Published content integrity | Tampered health content can harm readers and the publisher's reputation. |
| Database and uploads | Content, accounts and media; recovery depends on them. |
| Deployment and cloud credentials | Server, DNS, CDN and Worker control. |
| Reader privacy | Connection metadata at the CDN/host; nothing else is intentionally collected. |
| Availability | Readers expect the publication to load. |

## 2. Trust boundaries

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
- **B5 Browser-only tools and site guide:** reader inputs never cross B1 by design.

## 3. Threats and controls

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
| T9 | Information disclosure | Secrets committed to Git | `.env`/credential files ignored; pre-commit runs Gitleaks on the staged diff, Bandit, Semgrep (through a local bridge when installed) and private-key detection; the native security workflow runs Gitleaks and Semgrep on pushes to `main` and pull requests | Partial: clean Gitleaks scans recorded for the 2026-09-14 release and the 24 September 2026 documentation release; no green CI run recorded yet |
| T10 | Information disclosure | Reader health inputs exposed | Tools, search and the site guide run in the browser; nothing is intentionally transmitted; no analytics | Implemented (browser audit found no external requests in exercised flows) |
| T11 | Denial of service | Traffic floods exhaust PHP/database on a single origin | Cloudflare proxy; origin HTML cache with cache lock; per-service CPU/memory bounds | Partial: single origin; no edge HTML cache or autoscaling (roadmap Phases 2–3) |
| T12 | Denial of service | Expensive uncached requests (query strings, search) | Query strings bypass the cache and reach PHP; login limited | Partial: plan edge rate limiting for uncached paths |
| T13 | Elevation of privilege | Exploiting XML-RPC, application passwords or the file editor | All disabled in the native runtime | Implemented |
| T14 | Elevation of privilege | Vulnerable plugin or core version | Minor core auto-updates; official packages only (no nulled plugins); versions checked against official inventories | Partial: plugin updates are manual; no automated vulnerability feed yet |
| T15 | Elevation of privilege | Compromised CI or supply chain | Workflows run on push to `main` and pull requests behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch; least-privilege `permissions`; all actions pinned to commit SHAs; Dependabot weekly updates for pip and GitHub Actions | Partial: CI green on pull requests from 4 December 2026; Dependabot active once merged to `main` |
| T16 | Spoofing / abuse | Deployed AskMe Worker abused as an open endpoint | Decommission decided; source and CI deploy job removed from the repository on 3 December 2026. The deployed Worker accepts `POST`/`OPTIONS` only, with bounded retrieval over a public index and input length caps | **Current exposure until deletion:** not used by the native site, but still reachable through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) with CORS `*` and no rate limit; greetings are forwarded to Google Dialogflow. Deletion awaits the owner's Cloudflare re-authentication (roadmap Track Q) |
| T17 | Tampering | Retained legacy REST bridge (`scripts/healthcode-api-bridge.php`) used on a live site | Header-only API key, per-IP rate limits, path whitelist, prepared SQL | Retained and not installed on the native runtime; review before any reuse |
| T19 | Denial of service | Requests with unique query strings bypass the page cache and saturate PHP (measured locally: one CPU serves about 4–5 such pages/second; 50 concurrent clients caused timeouts and near memory exhaustion) | Gateway limits anonymous cache-bypassing, non-static requests to 2/second per client (burst 20) and 8 concurrent overall, answering 429 beyond that | Verified locally and through the live proxy chain on 4 December 2026. Per-client keying relies on the trusted-proxy address; not independently tested from several client addresses. A distributed flood still denies uncached pages (cached pages keep serving) |
| T18 | Tampering / safety | Site guide used to show off-site links, injected markup or medical guidance | Deterministic matching over published pages, no language model; links same-origin only and answers rendered as text; an emergency line (911 US / 112 EU / 988 US) always shown; no medical advice; disable switch `client.assistant.enabled` | Partial: emergency and personal-medical patterns are best-effort, not detection (held-out first run: emergency 20/30, medical 22/30) |

## 4. Residual risks accepted for the demonstration

- Single origin and single database (availability risk): documented as a target, not a claim.
- Inline styles permitted by CSP (Elementor constraint).
- No centralized security logging, SIEM or intrusion detection.
- No independent penetration test has been performed.

## 5. Review triggers

Re-run this model when any of these happen: a new plugin, public accounts, forms, analytics, payments, AI/model integration, health-data collection, a new hosting topology, or a security incident.
