# Roadmap

**Last reviewed:** 4 December 2026.

Organised as **done**, **in progress** and **planned**, latest first. A milestone is done only when its exit criteria have evidence (test output, monitoring data, restore records), not when code or a diagram exists. Nothing under **Planned** is built or measured.

Scaling stages: [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md). Availability objectives and error budget: [SERVICE-LEVELS.md](SERVICE-LEVELS.md). System design: [ARCHITECTURE.md](ARCHITECTURE.md).

## Current stage at a glance

| Area | State |
|---|---|
| Publication | Native WordPress 7.1 / PHP 8.5 with Elementor Free 4.2.4 and the `healthcode-native` plugin, live and verified (editor round trip, 13/13 browser interactions, 21/21 HTTP/security checks, MFA, release parity 129/129 files). |
| Content | Imported library articles await editorial verification and are served `noindex`. The browser tools are educational and not clinically validated. |
| Capacity | **Stage 0:** single origin behind Cloudflare with an origin page cache and anonymous limits. Origin components measured on temporary cloud machines; the full public path has not been load-tested. **1M+ concurrent readers is an architecture target, not a result.** |
| Availability | 99% monthly objective defined; the probe starts measuring once it runs on the default branch. **No measured availability figure exists yet.** |
| Backups | Daily scheduled backups (RPO ≤ 24 h) with 7/4/3 retention; isolated restore of 68 pages and 156 layouts verified. Full timed recovery drill pending. |
| Legal | No analytics, ads, affiliates, newsletter, public accounts or health-data collection. A legal operator has not yet been named. |

```mermaid
flowchart LR
    S0["Stage 0<br/>single origin + origin cache<br/>LIVE"] --> M1["SLO measurement<br/>99% objective<br/>IN PROGRESS"]
    M1 --> S1["Stage 1<br/>edge HTML cache + shield<br/>10k–100k readers"]
    S1 --> S2["Stage 2<br/>stateless nodes, managed DB,<br/>Redis, object storage,<br/>admin origin · 99.9% stretch"]
    S2 --> S3["Stage 3<br/>static pre-rendering,<br/>multi-region failover<br/>1M+ readers"]
    M1 --> L["Track L<br/>legal + editorial activation"]
    M1 --> Q["Track Q<br/>quality + CI"]
```

## In progress

| Item | Detail | Exit evidence |
|---|---|---|
| Uptime probe on the default branch | `.github/workflows/uptime.yml` (every 15 minutes, one location) and `scripts/slo_report.py` take effect once the pending pull request is merged. Dependabot settings take effect at the same time. | First scheduled run recorded. |
| First 30-day availability window | Starts with the first scheduled probe. | `slo_report.py` output published whether or not it meets 99%, with monitoring gaps shown separately. |
| Site guide evaluation | Held-out first-run rates are regression floors, not quality claims. Set 3 (never tuned against): emergency 21/30, medical 29/30, answer 26/30, not-emergency 9/10. | Set 4, written fresh, after any pattern tuning against set 3. |
| Editor review of SEO drafts | Three drafts produced by `scripts/draft_articles.py` are unverified and `noindex`. | Editorial sign-off under the editorial policy. |

### Pending owner items

These need the owner's decision or access; they are listed without priority.

| Item | Why it matters |
|---|---|
| Naming a legal operator | Required before any commercial use, operator-specific policies, and a decision on the residual GDPR Art. 9 risk of "Ask AI" ([legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md)). |
| Completing editorial verification of the imported library | Articles stay `noindex` and unverified until claim checks, authorship and image rights are reviewed. |
| Owner visual acceptance | Final sign-off on the native rendering of the approved design. |
| Removing retired legacy Cloudflare resources | Takes the legacy static snapshot and the still-reachable retired chatbot Worker offline. |
| A dedicated capped AI key per environment | Limits the cost and blast radius of a leaked or misused key. |
| Rotating the server root credential | Routine credential hygiene. |

## Planned

Ordered by intended sequence. Every stage needs a written cost estimate and explicit budget approval before anything paid is created; no resource is provisioned by this roadmap.

### SLO milestones

| Milestone | Exit evidence |
|---|---|
| Second independent probe location and log-based error rate | Two locations reporting; 5xx rate from gateway logs. |
| Origin metrics | CPU, memory, PHP workers, database connections, cache HIT ratio, p50/p95/p99 latency. |
| Burn-rate alerting | Fast-burn alert (more than 10% of the monthly budget in 24 h) beyond today's GitHub issue. |
| Timed full recovery drill | Measured end-to-end RTO and achieved RPO recorded; quarterly thereafter ([BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md)). |
| Automated, encrypted off-site backups | Needs a paid or owner-provided storage target. |
| Public status page | Incidents and maintenance published honestly. |
| 99.9% stretch objective | Only after Stage 2, with one-minute probes from two or more locations and one full measured window. |

### Stage 1: edge HTML caching and origin shield (target 10k–100k concurrent readers)

| Work item | Detail |
|---|---|
| Cache rules | Cloudflare rules that cache anonymous HTML with the same bypass rules as the gateway (cookies, authorization, query strings, admin, login, REST, previews, private routes). |
| Cache-busting on publish | Plugin hook purges changed URLs at the edge and the gateway, together with Elementor CSS regeneration; purge token scoped to cache purge only. |
| Origin shield | Tiered caching so edge locations fetch from an upper tier, not the origin. |
| Cache safety tests | Bypass, poisoning, purge and invalidation tests. |
| Staging load test | 10k then 100k workloads through Cloudflare on a staging copy, never the shared host. |

**Exit criteria:** measured edge hit ratio and origin request rate; thresholds pass at both workloads with a published report (release hash, duration, geography, errors, latency percentiles, generator saturation).

### Stage 2: stateless web nodes and managed data services

| Work item | Detail |
|---|---|
| Shared state | Uploads to object storage behind the CDN; Redis persistent object cache; WP-Cron run by one scheduler. |
| Web pool | Two or more identical nodes behind a health-checked load balancer; edge-level anonymous rate limits. |
| Database | Managed MySQL with a replica and tested failover. |
| Admin origin | Separate editor hostname, isolated from reader traffic. |
| Failure drills | Kill a node, fail the primary, lose Redis, roll back a bad release, each under load on staging. |

**Exit criteria:** failure drills recorded with observed downtime and data loss; RTO/RPO targets met in two consecutive drills.

### Stage 3: static pre-rendering and multi-region failover (target 1M+ concurrent readers)

| Work item | Detail |
|---|---|
| Static pipeline | Adapt `scripts/export_static_site.py` (11 offline tests today; not yet run against the native site) for incremental, validated, versioned bundles with atomic switch-over and rollback. |
| Headers at the edge | Reproduce CSP with script hashes and the other security headers in CDN configuration. |
| Multi-region origin/admin | Warm standby in a second region with a cross-region database replica. |
| Capped dynamic endpoints | "Ask AI" behind edge rate limits with its own budget, quotas and SLI; any budget increase needs owner approval and a spending cap. |
| Qualification | Staged ramps 100k → 250k → 500k → 1M on staging with cold-cache, purge-storm and origin-failure scenarios; written CDN provider confirmation of limits and terms. |

**Exit criteria:** a published qualification report at each step. "Handles 1M concurrent readers" may be stated only for the configuration and workload that passed.

### Track L: legal and editorial activation (per feature)

Each item stays **off** until its gate in [legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md) is satisfied.

1. Name the legal operator, establishment, and privacy/accessibility/corrections contacts.
2. Replace the current-stage notices with operator-specific policies (templates in [legal/](legal/)); obtain qualified legal review.
3. Editorial verification: claim checks, authorship, image rights and a corrections log before any article is indexed as verified.
4. Analytics or advertising: data-flow map, consent mechanism with real pre-consent blocking, processor contracts.
5. Newsletter: permission basis, unsubscribe, suppression and retention.
6. Public accounts: authorization tests, recovery, deletion/export, abuse controls.
7. Any health-data collection or further AI integration: regulatory qualification (HIPAA, FTC HBNR, state health-data laws, GDPR Art. 9, EU AI Act, MDR/FDA), a DPIA and contracts. **Partly addressed for "Ask AI":** AI Act Art. 50 disclosure and labelling are in place; the GDPR Art. 9 / Washington MHMDA risk is mitigated but not resolved and needs the operator's decision before commercial use.

### Track Q: remaining quality items

| Item | Detail |
|---|---|
| Accessibility audit | Manual screen-reader and physical-device review against WCAG 2.2 AA. |

## Done

Latest first.

| Date | Item | Evidence |
|---|---|---|
| 4 Dec 2026 | "Ask AI" site guide answers deployed | Optional, offered only after the guide finds matching pages; gateway limits (6/min per address, 2 concurrent) and server caps (10/hour per client, 300/day, $0.16/day); zero data retention requested; disable switch. Held-out set 3 re-run against the final code passed 60/60 ([tests/README.md](../tests/README.md)); release parity 129/129; live checks passed. |
| 4 Dec 2026 | SEO drafting tool | `scripts/draft_articles.py` writes unverified, `noindex` drafts and never publishes; first run 3 drafts for $0.0765; a provider failure stops the run and keeps the summary. |
| 4 Dec 2026 | Held-out evaluation sets 2 and 3 | Added; set 3 never tuned against. |
| 4 Dec 2026 | Daily backup timer and off-server restore | First run about 28 s; off-server copy checksum-verified; isolated restore of 68 pages and 156 layouts; database restore about 13 s. |
| 4 Dec 2026 | Anonymous cache-bypass limits | 2 r/s per client (burst 20), 8 concurrent; live burst returned 13×200 / 47×429 while cached pages kept serving. |
| 4 Dec 2026 | Local load probe | Cached about 620–720 req/s without errors up to 50 workers ([SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md)). |
| 4 Dec 2026 | Uptime probe and SLO report written | One location, every 15 minutes; failures open an incident issue; measurement starts on the default branch. |
| 4 Dec 2026 | Duplicate HSTS header fixed | Caddy is the single owner; verified once per response on HTML, static assets and login. |
| 4 Dec 2026 | Elementor lazy-load script and CSP | The plugin disables Elementor's background lazy-load, so the blocked inline script is no longer printed. |
| 4 Dec 2026 | Dependabot resumed | CI ran green on pull requests; limit of 5 open pull requests per ecosystem; effective on the default branch. |
| 3 Dec 2026 | Origin-component load test | Temporary cloud VMs, about $0.19: cached about 1,390 req/s at 0.5 gateway CPU and about 6,000 at 2 CPUs; uncached PHP 3.7–4.3 req/s with 1 web CPU, 12–14 with 4. Public path not represented. |
| 3 Dec 2026 | Retired chatbot Worker source removed | Source and CI deploy job removed from the repository; deployed resources await removal (pending owner item). |
| Earlier | CI activated | CI and native security gates on pushes to `main` and on pull requests, behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch; actions pinned by SHA; Node LTS. |
| Earlier | Hygiene | Legacy Ruff findings fixed; machine-specific publishing scripts removed; local Docker ports bound to loopback; `TRUSTED_PROXY_CIDRS` validated in the typed deployment environment. |
| Earlier | Foundation | Native Elementor Free migration with zero HTML widgets; MFA, disabled XML-RPC/application passwords/author enumeration, CSP with script hashes, login rate limiting, path denial; origin anonymous HTML cache with private bypass; tested backup and isolated restore; routing rollback; SHA-256 release parity; US/EU applicability research and feature gates. |

## Change control

- The roadmap is updated in the same pull request that completes or changes a milestone.
- A changed workload, business model or data flow reopens the relevant security, privacy and capacity assumptions.
- A **Planned** item never becomes a claim in the README, proposals or marketing without its exit evidence.
- Earlier versions of this roadmap used phase numbers; "Phase 1" (observability) corresponds to the SLO milestones above, and "Phases 2–4" to Stages 1–3.
