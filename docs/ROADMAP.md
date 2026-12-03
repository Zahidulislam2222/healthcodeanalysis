# Roadmap

**Status:** forward-looking plan. Nothing in the **Planned** phases is built or measured yet. A phase is complete only when its exit criteria have evidence (test output, monitoring data, restore records), not when code or a diagram exists.

**Last reviewed:** 4 December 2026.

## Where the project is today

| Area | State |
|---|---|
| Native Elementor Free publication | Live and verified (editor round trip, 13 browser scenarios, 21 HTTP/security checks, MFA, 141-file deployment parity). |
| Owner visual acceptance | Pending. |
| Capacity | Single origin, single database. Origin HTML cache implemented. One paid origin-component load test ran on temporary cloud machines (3 December 2026); the full public path (Cloudflare, Caddy, internet latency) has not been load-tested. |
| Availability | A single-location uptime probe and SLO report are written; no measurement exists yet. **99% is a target, not a result.** |
| Backups | Daily scheduled backups on the server with 7/4/3 retention; one off-server database and archive restore verified. No automated off-site copy or encryption yet. |
| Legal | Demonstration mode: no analytics, ads, affiliates, newsletter, public accounts or health-data collection. Operator identity not yet assigned for a commercial launch. |
| CI | Workflows run on pushes to `main` and on pull requests, behind the `HEALTHCODE_ACTIONS_ENABLED` kill switch. Pull request #7 ran green. |
| Site guide AI answers | Deployed 4 December 2026 (optional "Ask AI", offered only after the guide finds matching pages; gateway and server limits and a $0.16 daily budget); held-out set 3 re-run against the final code passed 60/60; live checks passed. |

## Open owner items (4 December 2026)

| Item | Why |
|---|---|
| Create a dedicated, credit-capped OpenRouter key per environment | Limits the cost and blast radius of a leaked or misused key. |
| Delete the `healthcodeanalysis.com` Cloudflare zone, the Pages project and the AskMe Workers | Decided: the domain is not needed; this removes the legacy snapshot and the still-reachable Worker. |
| Rotate the VPS root password | Credential hygiene. |
| Merge pull request #7 | The uptime probe and the Dependabot settings take effect only on `main`. |
| Visual sign-off | Owner visual acceptance is still pending. |
| Editor review of the SEO drafts | Drafts are unverified and `noindex` until reviewed. |
| Legal-operator decision on the GDPR Art. 9 residual risk of "Ask AI" | Required before commercial use ([legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md)). |

## Phase overview

```mermaid
flowchart LR
    P0[Phase 0<br/>Foundation<br/>DONE] --> P1[Phase 1<br/>Observability +<br/>99% SLO window]
    P1 --> P2[Phase 2<br/>Edge delivery<br/>10k–100k readers]
    P2 --> P3[Phase 3<br/>Redundant origin<br/>+ database HA]
    P3 --> P4[Phase 4<br/>1M-reader<br/>qualification]
    P1 --> L[Track L<br/>Legal + commercial<br/>activation]
    P1 --> Q[Track Q<br/>Quality + CI]
```

## Phase 0: Foundation (complete)

- Native Elementor Free migration with zero HTML widgets; editable header and footer.
- Security baseline: MFA, disabled XML-RPC/application passwords/author enumeration, CSP with script hashes, login rate limiting, path denial.
- Origin anonymous HTML cache with private bypass.
- Tested backup and isolated restore; routing rollback; SHA256 deployment parity.
- US/EU applicability research and demonstration feature gates.

## Phase 1: Observability and the 99% SLO window (started)

**Goal:** know the real availability and performance of the live site.

| Work item | Detail |
|---|---|
| External synthetic probes | At least two independent locations; check TLS validity, HTTP status and a page marker within a deadline. **Partial (4 December 2026):** `.github/workflows/uptime.yml` probes every 15 minutes from one location (GitHub-hosted runners) for HTTP 200, a page marker and exactly one HSTS header. It starts once the workflow is on the default branch. A second location is not set up. |
| SLO dashboard | Rolling 30-day success ratio against the 99% target; show monitoring gaps separately. **Partial:** `scripts/slo_report.py` computes both from run history; no measurement exists yet. |
| Alerting | Page on sustained probe failure; ticket on error-budget burn rate. See [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md). **Partial:** a failed probe opens or updates an "Uptime probe failing" GitHub issue; no paging or burn-rate alert. |
| Origin metrics | CPU, memory, PHP workers, DB connections, cache HIT ratio, p50/p95/p99 latency. |
| Public status page | Publish incidents and maintenance honestly. |
| Restore drill cadence | Quarterly isolated restore with timed RTO/RPO ([BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md)). **Partial:** daily scheduled backups; one off-server restore of the database and content archive (database restore about 13 seconds). No timed full-runtime drill yet. |
| Off-site backups | Automated off-site copy with encrypted off-server copies. Needs a paid or owner-provided storage target. |
| Housekeeping | **Done (4 December 2026):** the duplicate `Strict-Transport-Security` header observed on 24 September 2026 is fixed. Caddy is the single owner; verified once per response on HTML, static assets and login. |

**Exit criteria:** 30 consecutive days of external probe data; the measured SLI is published whether or not it meets 99%; one timed restore drill recorded.

## Phase 2: Edge delivery, 10k–100k concurrent readers (planned)

**Goal:** anonymous readers are served from the CDN edge, not PHP.

| Work item | Detail |
|---|---|
| Choose the publication strategy | Either (a) CDN HTML caching with strict bypass rules, or (b) a static snapshot generated from WordPress on publish. Elementor stays the authoring tool in both. |
| Cache safety tests | Cookie/authorization/query bypass, cache poisoning, purge and invalidation. |
| Asset strategy | Immutable versioned assets; separate media budget for the hero film; image sizing. |
| Edge security | WAF managed rules and bot controls reviewed for false positives. |
| Load test (10k) | Authorized, gradual k6 test against a production-like **staging** environment, never the shared live host. **Partial (3 December 2026):** a paid test on two temporary GCP VMs (production compose and current release, scrubbed backup data; about $0.19) measured origin components only: cached pages about 1,390 req/s at the production gateway CPU limit of 0.5 and about 6,000 req/s at 2 CPUs; uncached PHP 3.7–4.3 req/s with 1 web CPU. Cloudflare, Caddy, compression and internet latency were not represented, so this does not meet the exit criteria. Results: [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md). |

**Exit criteria:** k6 thresholds pass at the 10k workload defined in [`capacity-plan.json`](../wordpress-native/data/capacity-plan.json) with a published report (release hash, duration, geography, errors, latency percentiles, generator saturation). Edge hit ratio is measured, not assumed.

## Phase 3: Redundant origin and database high availability (planned)

**Goal:** losing one origin or the database primary does not take the site down.

| Work item | Detail |
|---|---|
| Shared state | Move uploads to object storage and sessions/object cache off local disk before adding replicas. |
| Origin pool | Two or more origins behind health-checked load balancing. |
| Database | Primary/replica with tested failover, or a managed database with a documented recovery point. |
| Authoring isolation | The editor path is protected from reader traffic spikes. |
| Failure drills | Kill one origin, fail the database primary and roll back a bad deploy, each under load. |

**Exit criteria:** failure drills recorded with observed downtime; RTO/RPO targets met in at least two consecutive drills.

## Phase 4: 1M concurrent-reader qualification (planned)

**Goal:** evidence, not assertion, that the delivery path handles the target.

The illustrative model estimates about **266,667 edge requests/second, 2,667 origin requests/second and 133 Gbit/second** at one million readers. These figures come from assumptions (30 s page interval, 8 requests per page, 99% edge hit ratio, 500 kB per view), not measurements. See [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md).

| Work item | Detail |
|---|---|
| Provider review | Written confirmation of CDN plan limits, bandwidth terms and burst handling at this volume. |
| Distributed load generation | Multi-region generators with enough capacity to avoid saturating the test itself. |
| Staged ramps | 100k → 250k → 500k → 1M, with cold-cache, purge-storm and origin-failure scenarios at each step. |
| Media | Separate test for hero film delivery; consider adaptive or poster-only delivery at peak. |

**Exit criteria:** a published qualification report at each step. The words "handles 1M concurrent readers" may be used only for the configuration and workload that passed.

**Cost warning:** Phases 2–4 require paid infrastructure and load-generation capacity. No resource is provisioned by this roadmap. Each phase needs a written cost estimate and explicit budget approval first.

## Track L: Legal and commercial activation (planned; per feature)

Each item stays **off** until its gate in [legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md) is satisfied.

1. Assign the legal operator, establishment, and privacy/accessibility/corrections contacts.
2. Replace demonstration notices with operator-specific policies (templates in [legal/](legal/)); obtain qualified legal review.
3. Editorial verification: claim checks, authorship, image rights, and a corrections log before any article is indexed as verified.
4. Analytics or advertising: data-flow map, consent mechanism with real pre-consent blocking, and processor contracts.
5. Newsletter: permission basis, unsubscribe, suppression and retention.
6. Public accounts: authorization tests, recovery, deletion/export, abuse controls.
7. Any health-data collection or AI model integration: regulatory qualification (HIPAA, FTC HBNR, state health-data laws, GDPR Art. 9, EU AI Act, MDR/FDA), a DPIA and contracts. **Partly addressed for the site guide AI answers:** AI Act Art. 50 disclosure and labelling are in place; the GDPR Art. 9 / Washington MHMDA risk is mitigated but not resolved, and needs an Operator decision before commercial use ([legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md)).

## Track Q: Quality and CI (partly done)

| Item | Detail |
|---|---|
| Activate CI | **Done:** CI and the native security gates run on pushes to `main` and on pull requests (public repository, standard runners), still behind `HEALTHCODE_ACTIONS_ENABLED` as a kill switch. Pull request #7 ran green. |
| Pin actions by SHA | **Done:** all actions are pinned to commit SHAs. |
| Node runtime | **Done:** CI uses the current Node LTS (`lts/*`). |
| Fix the AskMe test harness | **Closed:** the Worker source and its test were removed on 3 December 2026. See [DEFECT-LOG.md](../DEFECT-LOG.md). |
| Legacy lint debt | **Done:** the eight legacy Ruff findings are fixed. |
| Machine-specific paths | **Done:** `scripts/publish-static-site.ps1` and `scripts/export-healthcode-pages.ps1` were removed. |
| AskMe / legacy snapshot | **Decided: decommission. Partial:** the Worker source and CI deploy job were removed on 3 December 2026. The deployed Worker and `healthcodeanalysis.pages.dev` stay online until the owner deletes them, together with the unused `healthcodeanalysis.com` Cloudflare zone (decided: the domain is not needed). |
| Trusted proxy config | **Done:** `TRUSTED_PROXY_CIDRS` in the typed deployment environment (`wordpress-native/.env.example`); only private or loopback ranges no broader than /8 (IPv4) or /48 (IPv6) are accepted. |
| Docker port binding | **Done:** `docker/docker-compose.yml` ports bind to `127.0.0.1` only. |
| Accessibility audit | Manual screen-reader and physical-device review against WCAG 2.2 AA. |
| Resume Dependabot | **Done 4 December 2026:** CI ran green on pull requests; limits raised to 5 open pull requests per ecosystem. Takes effect when merged to `main`. |
| Elementor lazy-load script and CSP | **Resolved 4 December 2026:** the plugin disables Elementor's background lazy-load, so the blocked inline script and its background-hiding CSS are no longer printed. |
| Site guide evaluation | Held-out first-run rates are regression floors, not quality claims. After any pattern tuning, write a fresh held-out set rather than tuning against the existing one. Sets 2 and 3 were added on 4 December 2026; set 3, never tuned against: emergency 21/30, medical 29/30, answer 26/30, not-emergency 9/10. Next: set 4 after any tuning against set 3. |
| LLM layer for the site guide | **Done and deployed (4 December 2026):** optional "Ask AI" answers through OpenRouter with zero data retention requested, gateway and per-client/daily limits, a $0.16 daily budget and a disable switch. Held-out set 3 re-run against the final code passed 60/60 ([tests/README.md](../tests/README.md)); release parity 129/129 and live checks passed. Open: a dedicated, credit-capped OpenRouter key per environment. |
| SEO drafting | **Done (4 December 2026):** `scripts/draft_articles.py` writes unverified, `noindex` drafts for editorial review and never publishes; first run produced 3 drafts for $0.0765. A provider failure now stops the run and keeps the summary. Publication still requires the editorial policy; editor review of the drafts is open. |

## Change control

- The roadmap is updated in the same pull request that completes or changes a phase.
- A changed workload, business model or data flow reopens the relevant security, privacy and capacity assumptions.
- A **Planned** item never becomes a claim in the README, proposals or marketing without its exit evidence.
