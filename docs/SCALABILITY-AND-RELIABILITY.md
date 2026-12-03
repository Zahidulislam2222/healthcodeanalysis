# Capacity and availability: targets, architecture and evidence

**Status (4 December 2026): staged architecture plan with partial measurements. Not a measured capacity claim and not a contractual SLA.**

The long-term target is **1,000,000+ simultaneous readers** with a 99% monthly availability objective (99.9% stretch). **1M+ concurrent readers is an architecture target, not a measured result.** What has been measured so far is listed in section 2; nothing in this document has been load-tested through the full public path (Cloudflare → Caddy → gateway → WordPress) at any concurrency target.

Service level definitions and the error-budget policy: [SERVICE-LEVELS.md](SERVICE-LEVELS.md). System design: [ARCHITECTURE.md](ARCHITECTURE.md). Milestones: [ROADMAP.md](ROADMAP.md).

## 1. Capability register

| Capability | Status | Evidence or remaining work |
|---|---|---|
| Preserved original design | VERIFIED | Source/rendered snapshot, 205 SHA256-verified files; private recovery record. |
| Native Elementor Free authoring | IMPLEMENTED AND VERIFIED | Representative editor save/restore and 13 public interaction scenarios passed locally and publicly; owner visual acceptance remains. |
| Isolated WordPress/database runtime | IMPLEMENTED | Dedicated Compose project and volumes with CPU/memory limits; not a high-availability cluster. |
| Browser-side search and educational tools | IMPLEMENTED | All six browser tool flows passed locally; no external requests in the exercised public flows. The tools are educational and not clinically validated. |
| Anonymous page cache at the origin | IMPLEMENTED AND VERIFIED | NGINX cache lock, bounded storage and explicit private-route bypass; 21 local and public HTTP checks passed, including cache HIT and private headers. |
| Anonymous cache-bypass limits | IMPLEMENTED AND VERIFIED LIVE | 2 requests/s per client (burst 20) and 8 concurrent in total; a live burst through Cloudflare returned 13×200 and 47×429 while cached pages kept returning 200. |
| Edge (CDN) HTML caching | PLANNED (Stage 1) | Cloudflare currently caches static assets only; HTML reaches the origin on every page view. |
| Static pre-rendered public pages | TOOLING EXISTS, NOT IN USE (Stage 3) | `scripts/export_static_site.py` plus 11 offline tests; see section 8. |
| Multiple web nodes, managed database replica, object cache | PLANNED (Stage 2) | Not deployed. |
| Multi-region failover | PLANNED (Stage 3) | Not deployed. |
| 10k / 100k / 1M concurrent readers | TARGETS, NOT MEASURED | Each needs a staging load test at that stage (sections 6–8 and 10). |
| 99% availability | OBJECTIVE, NOT MEASURED | Probe written; measurement starts once it runs on the default branch ([SERVICE-LEVELS.md](SERVICE-LEVELS.md)). |
| External uptime probe | IMPLEMENTED, NOT YET MEASURING | One location, every 15 minutes; `scripts/slo_report.py` reports the 30-day ratio and gaps separately. |
| Scheduled backups | IMPLEMENTED; ISOLATED RESTORE VERIFIED | Daily timer with 7/4/3 retention; 68 pages and 156 layouts restored in isolation. Full timed recovery drill pending. |
| Automatic scaling | PLANNED | No autoscaler or additional paid resources provisioned. |

## 2. What has been measured

| Measurement | Where | Result | What it does **not** show |
|---|---|---|---|
| Origin-component load test (3 December 2026) | Two temporary cloud VMs, 24 minutes, about $0.19 | Cached pages about **1,390 req/s** at the production gateway limit of 0.5 CPU (0 errors up to 200 connections; 310 timeouts at 800) and about **6,000 req/s** with 2 gateway CPUs (0 errors up to 800 connections, p95 247 ms). Uncached PHP **3.7–4.3 req/s** with 1 web CPU and **12–14 req/s** with 4. Limits returned 429 beyond the burst, as designed. | Cloudflare, Caddy, compression, internet latency and the other applications on the shared host were not represented. |
| Local probe (4 December 2026) | Local Compose stack on a 12-core PC, web container limited to 1 CPU, generator on the same machine (`scripts/load_probe.py`) | Cached pages about **620–720 req/s**, no errors up to 50 workers, p95 105 ms at 50. Uncached 4–5 req/s; at 50 workers 20% timed out and the web container reached 749 of 768 MiB **before** the gateway limits were added. | Not the production host or the public path. |
| Live burst (4 December 2026) | Public site through Cloudflare | 60 anonymous cache-bypassing requests → 13×200 and 47×429; cached pages kept returning 200. | Shows the limits work; not a throughput figure. |
| Bounded local smoke | Local | 40/40 successful responses, 4 workers, 40 cache HITs ([artifact](../wordpress-native/docs/LOCAL-SMOKE-RESULTS.json)). | Not capacity. |

Origin-component test details: GCP `us-central1-c`, 2026-12-03 19:55–20:19 UTC; one e2-standard-8 VM running the production compose file and current release with scrubbed data from the 2026-12-03 backup; a separate e2-highcpu-8 load generator; auto-delete set at 4 hours, both VMs deleted after 24 minutes.

**Consequence:** the gateway CPU limit stays at 0.5. A raise to 1.0 was considered and dropped on 4 December 2026: about 1,390 cached req/s is far above current traffic, and the shared 8-core VPS was already running at a load average near 8 with container CPU limits overcommitted. Raise it only on measured need, after checking host headroom.

**The key finding:** a cached page costs the origin almost nothing, while an uncached page costs about a quarter of a second of a PHP worker. Every stage below is therefore about one thing: **keeping anonymous readers away from PHP**, first at the origin cache, then at the edge, and finally by not running PHP for public pages at all.

## 3. Workload model

Concurrent readers are people active during an interval. They are not simultaneous network requests, requests per second or database sessions. Every capacity statement must state the page mix, cache state, geography, bytes per view and arrival pattern.

The model in [capacity-plan.json](../wordpress-native/data/capacity-plan.json) uses **illustrative assumptions**, not observed behaviour: one page view per reader every 30 seconds, 8 requests per page view, a 99% edge hit ratio and 500 kB per page view. The offline [capacity model](../wordpress-native/scripts/capacity_model.py) turns them into rates; it makes no network requests and provisions nothing.

```bash
python wordpress-native/scripts/capacity_model.py wordpress-native/data/capacity-plan.json
```

| Concurrent readers | Page views/s | Edge requests/s | Origin requests/s at 99% edge hit | Edge bandwidth |
|---|---|---|---|---|
| 10,000 | 333 | 2,667 | 27 | 1.3 Gbit/s |
| 100,000 | 3,333 | 26,667 | 267 | 13.3 Gbit/s |
| 1,000,000 | 33,333 | 266,667 | 2,667 | 133 Gbit/s (about 60 TB per hour) |

How the edge hit ratio changes the origin load at 1M readers (8 requests per view):

| Edge hit ratio | Origin requests/s | Comment |
|---|---|---|
| 90% | 26,667 | Far beyond one origin; needs Stage 2 at large scale. |
| 99% | 2,667 | Within the measured cached-gateway rate at 2 CPUs **only if** all misses are gateway cache hits; any PHP misses are the bottleneck. |
| 99.9% | 267 | Achievable only with long edge TTLs and purge on publish. |
| Static pre-rendering (Stage 3) | about 0 for public pages | Origin carries editors and API calls only. |

Notes:

- The 8 requests per page view and 500 kB per view are assumptions. Before each stage's load test, replace them with numbers measured from real page loads (a browser HAR of the top pages).
- The 500 kB figure excludes a fresh download of the multi-megabyte hero film. First visits and video must be modelled separately; poster-only delivery at peak is an option.
- These numbers are arithmetic consequences of assumptions, **not a prediction** that any current server or plan can handle them.

## 4. Stage overview

```mermaid
flowchart LR
    S0["Stage 0 · current, measured<br/>one origin behind Cloudflare<br/>origin HTML cache"] --> S1["Stage 1 · planned<br/>edge HTML caching<br/>+ origin shield<br/>target 10k–100k"]
    S1 --> S2["Stage 2 · planned<br/>2+ stateless web nodes<br/>managed MySQL + replica<br/>Redis, object storage<br/>separate admin origin"]
    S2 --> S3["Stage 3 · planned<br/>static pre-rendering to CDN<br/>multi-region origin/admin<br/>capped dynamic APIs<br/>target 1M+"]
```

| Stage | Status | Reader target | Bottleneck it removes | Estimated monthly cost (re-check) |
|---|---|---|---|---|
| 0 | **Live** | Not established | — | No added cost beyond the existing shared server; "Ask AI" at most about $5 |
| 1 | Planned | 10k–100k concurrent | HTML reaching the origin for every page view | About $0–25, plus $10–150 per staging load test |
| 2 | Planned | 100k+ concurrent, 99.9% stretch | Single host and single database as points of failure; PHP capacity on cache misses | About $150–500 |
| 3 | Planned | 1M+ concurrent | PHP in the public read path at all; single-region origin | About $400–1,500 base, plus CDN delivery at peak (see section 8) |

A stage is entered when its triggers are measured, and is claimed only after its own verification passes (sections 6–8 and 10).

## 5. Stage 0: single origin behind Cloudflare (current, measured)

```mermaid
flowchart LR
    R([Readers]) --> CF[Cloudflare<br/>TLS, DDoS protection<br/>static assets cached]
    E([Editors]) --> CF
    CF --> C[Caddy<br/>origin TLS]
    C --> G[NGINX gateway<br/>0.5 CPU / 384 MiB<br/>30 s page cache<br/>anonymous limits]
    G --> W[WordPress 7.1 / PHP 8.5<br/>Elementor Free 4.2.4<br/>healthcode-native<br/>1 CPU / 768 MiB]
    W --> D[(MySQL-compatible DB<br/>0.75 CPU / 768 MiB)]
    W -. "Ask AI, capped" .-> AI[OpenRouter]
```

| Aspect | Detail |
|---|---|
| Components | Docker Compose on a shared 8-core Linux VPS: gateway, web and database containers with the limits above. Caddy terminates origin TLS; Cloudflare is in front. |
| Protection in place | Gateway page cache (30 s + 30 s stale-while-revalidate, cache lock, 128 MB bound). Anonymous cache-bypassing requests: 2 r/s per client (burst 20), 8 concurrent in total, 429 beyond. "Ask AI" route: its own location, 6/min per address, 2 concurrent, plus server-side caps of 10/hour per client, 300/day and $0.16/day. |
| Failure modes handled | A flood of cache-bypassing requests is shed with 429 while cached pages keep serving (verified live). A cold cache is protected by the cache lock (one request refills each page). A failed release rolls back automatically. Data loss is bounded by daily backups (RPO ≤ 24 h). |
| Failure modes **not** handled | Loss of the host, the database container or the network takes the site down. Other applications on the shared host compete for CPU. Every page view's HTML still reaches the origin. |
| Paper ceiling | One HTML request per page view every 30 s, against about 1,390 cached req/s measured on origin components alone, would suggest a ceiling in the tens of thousands of readers. **This is untested arithmetic**: the public path, host contention and network uplink were not part of the measurement. It is not a capacity claim. |

## 6. Stage 1: edge HTML caching and origin shield (target 10k–100k concurrent)

**Entry triggers (any one, measured):** sustained origin HTML request rate above about 25% of the measured cached gateway rate; gateway CPU above 70% for 10 minutes; p95 probe latency above the 800 ms objective; a planned traffic event; or the SLO error budget being consumed by load rather than faults.

| Aspect | Design |
|---|---|
| Components | Cloudflare Cache Rules that make anonymous HTML eligible for edge caching, using the same bypass rules the gateway already enforces: no cookies (WordPress login, password-post and comment cookies), no `Authorization`, no query string, GET/HEAD only, and never `/wp-admin/`, `/wp-login.php`, `/wp-json/`, previews or private routes such as the reading list. Edge TTL longer than the current 30-second `s-maxage` (for example minutes to hours), made safe by **cache-busting on publish**: a plugin hook on publish/update purges the changed URLs and their listing pages through the Cloudflare API, together with the gateway cache and Elementor CSS regeneration. Tiered caching so that edge locations fetch from an upper-tier location instead of the origin (origin shielding). Serving stale content when the origin errors, where the CDN supports it. |
| Bottleneck removed | HTML no longer reaches the origin on every view; the origin sees only misses, purges and dynamic requests. |
| Failure modes handled | Short origin outages are hidden for cached pages (stale serving); traffic spikes are absorbed by the edge; purge storms are bounded by the gateway cache lock. |
| New risks to test | Cache poisoning through headers or query variants; accidental caching of personalised responses; purge failures leaving stale content (tracked by the publication freshness SLI); the purge API token, which must be scoped to cache purge only and kept out of Git. |
| Workload | At 100k readers: about 26,667 edge requests/s and, at a 99% hit ratio, 267 origin requests/s. The edge hit ratio must be **measured** from CDN analytics, not assumed. |
| Verification before claiming | Load test on a **staging** copy (separate hostname and origin, never the shared live host) through Cloudflare: 10k, then 100k concurrent-reader workloads; measured edge hit ratio, origin request rate, error rate and latency percentiles; cache-safety tests (cookie, authorization and query bypass; poisoning attempts; purge on publish). Confirm the CDN's terms for load testing through its network beforehand. |
| Estimated cost | About $0–25/month (Cloudflare Free or Pro; confirm that the needed cache rules, tiered cache and purge features are on the chosen plan). Each staging load test about $10–150 in temporary VMs and generators. Estimates as of 4 December 2026; re-check before approval. |

## 7. Stage 2: stateless web nodes, managed data services, separate admin origin

**Entry triggers (any one, measured):** the error budget is being consumed by host or database faults rather than load; the 99.9% stretch objective is adopted; the Stage 1 origin miss rate approaches one node's measured uncached capacity; or shared-host contention shows in latency or CPU steal.

```mermaid
flowchart TB
    R([Readers]) --> CDN[CDN<br/>edge HTML + assets<br/>tiered cache]
    CDN -->|misses| LB[Health-checked load balancer]
    LB --> W1[Web node 1<br/>gateway + WordPress]
    LB --> W2[Web node 2<br/>gateway + WordPress]
    W1 & W2 --> RC[(Redis<br/>persistent object cache)]
    W1 & W2 --> DBP[(Managed MySQL primary)]
    DBP -->|replication| DBR[(Replica / standby)]
    W1 & W2 --> OBJ[(Object storage<br/>uploads + media)]
    OBJ --> CDN
    E([Editors]) --> ADM[Admin/editor origin<br/>separate hostname<br/>uncached, MFA]
    ADM --> DBP
    ADM --> OBJ
    ADM -->|publish| PURGE[Purge edge + node caches]
```

| Aspect | Design |
|---|---|
| Components | Two or more identical, **stateless** web nodes (gateway + WordPress) built from the same release and verified by the same SHA-256 parity check; a health-checked load balancer; a managed MySQL primary with a replica (failover first; read splitting only if measured necessary); Redis as the WordPress persistent object cache; uploads and media in object storage served through the CDN; a separate admin/editor origin on its own hostname so reader spikes cannot starve editing. |
| Preconditions | No server-local state: uploads off local disk, configuration from the typed environment, WP-Cron disabled on web nodes and run by exactly one scheduler. The "Ask AI" limits and budget already use a MySQL lock in the shared database, so they stay correct across nodes; the gateway's per-node rate limits, however, multiply with node count and must move to the edge or be divided per node. Each node's gateway cache must be purged on publish. |
| Bottleneck removed | The single host and single database instance as points of failure; uncached PHP capacity grows with nodes (measured: 3.7–4.3 req/s per web CPU). |
| Failure modes handled | Loss of one web node (load balancer removes it); database primary failure (promote the replica; RPO follows replication lag); Redis loss (slower, still correct); editor-side incidents isolated from readers. |
| Verification before claiming | Staging load test at the Stage 1 workload plus a higher miss ratio; failure drills under load: kill one node, fail the database primary, lose Redis, roll back a bad release. Record observed downtime and data loss. |
| Estimated cost | About $150–500/month for two web nodes, a load balancer, managed MySQL with a replica, managed Redis, object storage and an admin origin; plus about $50–300 per qualification run. Estimates as of 4 December 2026; re-check before approval. |

## 8. Stage 3: static pre-rendering, multi-region origin, capped dynamic endpoints (target 1M+ concurrent)

**Entry triggers (any one, measured or planned):** sustained or forecast audience above about 100k concurrent; the Stage 2 cost of adding PHP capacity exceeding the cost of a static pipeline; or a requirement that public reading survives a full origin or region outage.

```mermaid
flowchart TB
    R([Readers worldwide]) --> CDN[Global CDN<br/>pre-rendered HTML + assets<br/>WAF, bot management,<br/>edge rate limits]
    CDN -->|"/wp-json/healthcode/v1/guide<br/>edge-rate-limited"| API[Dynamic API origin<br/>Ask AI, own budget]
    E([Editors]) --> ADM[Admin/editor origin<br/>region A]
    ADM -. failover .-> ADMB[Standby origin<br/>region B]
    ADM --> DBP[(MySQL primary)]
    DBP -->|cross-region replica| DBB[(Standby)]
    ADM -->|publish event| PIPE[Static build:<br/>render changed pages,<br/>validate, version]
    PIPE --> STORE[(Versioned bundle<br/>object storage / CDN)]
    STORE --> CDN
    PIPE --> PURGE[Targeted purge]
    PURGE --> CDN
    Probes[External probes<br/>2+ regions] -.-> CDN
```

**Public pages served as files.** Editors keep authoring in Elementor on the admin origin. On publish, a pipeline renders the changed pages to static HTML, validates the bundle, publishes it as a new version and purges the changed URLs. Readers never reach PHP; the origin serves only editors and APIs.

**What already exists, verified on 4 December 2026:** `scripts/export_static_site.py` fetches published pages, posts and non-empty categories through the WordPress REST API, renders each URL from the source site, rewrites backend origins to the public URL, copies `/wp-content/` and `/wp-includes/` assets (following `url()` references in CSS), disables legacy form actions that would post to WordPress, writes a public content index, and **refuses to finish** if any private or backend origin remains in the bundle. `tests/test_static_export.py` has 11 offline tests (origin rewriting, index shape, form guard, bundle validation); they pass and run in `scripts/run-all-tests.sh`.

**What it does not do yet:** the exporter was written for the earlier automation phase and has **not** been run against the native site. Before Stage 3 it needs: a native-site target instead of the retired legacy Pages default; removal of the legacy AskMe rewrites; exclusion of password-protected content; incremental export of changed pages; reproduction of the HTTP headers the plugin and gateway set today (Content-Security-Policy with script hashes, Referrer-Policy, Permissions-Policy, frame and type options) in the CDN configuration; a check that page count and `noindex` robots tags match WordPress; versioned upload, atomic switch-over and rollback to the previous bundle.

| Aspect | Design |
|---|---|
| Components | Static bundle on the CDN; admin/editor origin in one region with a warm standby in a second region and a cross-region database replica; health-based failover for the admin and API origins; external probes from two or more regions. |
| Dynamic endpoints | "Ask AI" (`/wp-json/healthcode/v1/guide`) is the only public dynamic route. It scales **separately and stays capped**: edge rate limits per client in front of the existing gateway and server limits, its own budget and quotas (today $0.16/day, 300/day, 10/hour per client), a dedicated capped key per environment, and its own SLI. At 1M readers almost every question would meet the cap; that is by design: the deterministic site guide keeps working, and any higher budget needs explicit owner approval with a spending cap. |
| Bottleneck removed | PHP and the database leave the public read path entirely; a region outage at the origin no longer affects reading. |
| Failure modes handled | Origin or region loss (readers unaffected; editing fails over to the standby); a bad bundle (switch back to the previous version); a pipeline failure (readers keep the last good bundle, and publication freshness is breached and alerted); an AI provider outage or budget exhaustion (feature returns 502/503, pages unaffected). |
| Workload | At 1M readers: about 266,667 edge requests/s and 133 Gbit/s (about 60 TB per hour) at the edge; origin load from readers about zero, plus capped API calls. |
| Verification before claiming | Staged ramps on a staging zone: 100k → 250k → 500k → 1M, each with cold-cache, purge-storm and origin-failure scenarios; distributed multi-region generators sized so the generator is not the bottleneck; dropped iterations reported. Written confirmation from the CDN provider of plan limits, bandwidth terms and burst handling. A full-scale test is itself expensive and must be quoted and approved first. "Handles 1M concurrent readers" may be stated only for the configuration and workload that passed. |
| Estimated cost | Base infrastructure about $400–1,500/month (Stage 2 services, a second-region standby, build pipeline, multi-region probes). CDN delivery dominates at peak: at an assumed $0.005–0.05 per GB on a metered plan, each hour at the 1M peak (about 60 TB) would cost about $300–3,000; flat-rate plans have their own acceptable-use terms, so a written quote is required. Each large qualification test may cost thousands of dollars. All figures are estimates as of 4 December 2026, to be re-checked. |

## 9. Cost and approval

No paid resource, subscription or high-volume test is provisioned or authorised by this document. Every stage needs a written cost estimate checked against current provider pricing and explicit owner approval before anything is created. The "Ask AI" budget is capped separately and is not raised by any stage. Free-plan features are not a promise of free delivery at the target volume.

## 10. Rules for every load test

- Never against the shared live host. Use a staging copy with production-representative topology and scrubbed data.
- Gradual ramps with explicit k6 (or equivalent) pass/fail thresholds; a script is tooling, not evidence that it ran or passed ([k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)).
- Measure cold and warm caches, purges, burst arrivals, sustained traffic, media downloads and bot traffic.
- Report release hash, duration, geography, request mix, successful responses, latency percentiles, edge hit ratio, resource headroom, generator saturation and dropped iterations.
- Set auto-delete on temporary machines and record the actual cost.

## 11. Client-facing wording

Supported: "The site runs behind Cloudflare with an origin page cache and measured origin-component capacity. A staged architecture targets 10k–100k and then 1M+ concurrent readers, with a 99% availability objective. Public-path capacity and availability have not been measured yet."

Not supported: "handles one million simultaneous users", "99% uptime achieved", any promise of uptime, "enterprise autoscaling implemented" or "free at any traffic level". Change this only when measurements and commercial commitments exist.

## 12. Reproduce the bounded local check

The local-only tool validates its environment and request/concurrency bounds, disables environment proxies and does not follow redirects. Its default plan sends 40 requests with 4 workers after a warmup. It measures anonymous HTTP/cache behaviour only; it does not load browser assets or simulate 40 simultaneous people.

```bash
python wordpress-native/scripts/local_smoke.py --environment wordpress-native/.env --plan wordpress-native/data/local-smoke.json --policy wordpress-native/data/publishing-policy.json
```

Keep [local-smoke.json](../wordpress-native/data/local-smoke.json) separate from the illustrative capacity model. A successful local run does not qualify any production concurrency or availability target. Further reading: [Cloudflare cache documentation](https://developers.cloudflare.com/cache/get-started/), [WordPress performance guidance](https://developer.wordpress.org/advanced-administration/performance/optimization/), [Google SRE: implementing SLOs](https://sre.google/workbook/implementing-slos/).
