# Service levels: indicators, objectives and error budget

**Status (4 December 2026):** objectives defined; measurement not yet started. **No measured availability figure exists.** Everything below marked *objective* or *target* is a goal the project works toward, not a result, a warranty or a contractual SLA.

Related: capacity stages in [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md), system design in [ARCHITECTURE.md](ARCHITECTURE.md), incident process in [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md), recovery procedure in [BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md), milestones in [ROADMAP.md](ROADMAP.md).

## 1. Service level indicators (SLIs)

| SLI | Definition | Source | Status |
|---|---|---|---|
| **Public page availability** (primary) | Successful external probes ÷ completed probes over a rolling 30-day window. A probe succeeds on a valid TLS connection, HTTP 200, the expected page marker and exactly one `Strict-Transport-Security` header, all within a 20-second deadline. | `.github/workflows/uptime.yml` + `scripts/slo_report.py` | Implemented; starts measuring once the workflow runs on the default branch. |
| **Monitoring coverage** (reported beside availability, never merged into it) | Completed probes ÷ expected probes (4 per hour). Missing samples are **gaps**, not uptime. | `scripts/slo_report.py` | Implemented. |
| **Latency** | Probe total time (`time_total`) for the public homepage; p95 over the window. | Probe step summary | Recorded per run; no aggregation or alert yet. |
| **Error rate** | Share of public page responses with HTTP 5xx at the origin gateway. 429 responses from the documented anonymous limits are tracked separately (they are deliberate load shedding, not failures). | Gateway access logs | Planned: no log aggregation exists yet. |
| **Publication freshness** (secondary) | Time from an editor publishing to readers seeing the change. | Planned check | Planned; becomes important from Stage 1 onward, when the edge caches HTML. |
| **Authoring availability** (secondary) | Editor login and dashboard reachable. | Planned check | Planned; tracked separately and never counted in the reader SLI. |
| **"Ask AI" availability** (secondary) | Share of accepted questions answered with HTTP 200. Budget (503 `budget`) and rate-limit (429) replies are expected outcomes and reported separately. | Planned check | Planned; excluded from the public page SLI because the feature is optional and capped. |

## 2. Objectives (SLOs)

| Objective | Target | Allowed unavailability | When it applies |
|---|---|---|---|
| **Current:** public page availability | **99%** of probes per rolling 30 days | 432 minutes (7 h 12 min) per 30 days; about 7 h 18 min over an average calendar month of 30.4 days | From the first full 30-day window after the probe runs on the default branch. |
| **Stretch (later):** public page availability | **99.9%** | About 43 minutes per 30 days | Only after Stage 2 (redundant web nodes, managed database with replica) is in place **and** measurement is upgraded (see section 3). |
| Latency (supporting) | p95 probe time under 800 ms for cached pages | — | Proposed; confirm against the first measured baseline. |
| Publication freshness (supporting) | Published edits visible within 5 minutes | — | Proposed for Stage 1 onward. |

Maintenance windows count against the budget. There is no exclusion clause.

## 3. How availability is measured

| Item | Current setup |
|---|---|
| Probe | GitHub Actions workflow `uptime.yml`, scheduled at minutes 7, 22, 37 and 52 of every hour (every 15 minutes). |
| Location | **One** location (GitHub-hosted runners). A second, independent location is not set up. |
| Check | `curl` with a 20-second deadline and up to two retries 5 seconds apart, then: status 200, page marker present, exactly one HSTS header. |
| On failure | The workflow opens, or comments on, an "Uptime probe failing" GitHub issue. There is no paging. |
| Report | `python scripts/slo_report.py --repo Zahidulislam2222/healthcodeanalysis [--days 30] [--target 0.99]` (set `GITHUB_TOKEN` to avoid API rate limits). It prints completed, successful and expected samples, monitoring coverage, the success ratio and whether the target is met. |
| Start | When the workflow is on the default branch and the `HEALTHCODE_ACTIONS_ENABLED` repository variable is `true`. The pull request that brings it there is being merged now; the first 30-day figure is due about 30 days after the first scheduled run. |

**Honest limits of this measurement**

- A 30-day window has 2,880 expected samples; 99% allows about 28 failed samples. Each sample stands for a 15-minute slot, so the ratio **estimates** time availability. It is not an exact outage duration.
- The retries hide failures shorter than about 10 seconds. Outages shorter than 15 minutes can fall between samples.
- One location cannot tell a site outage from a network problem near GitHub's runners.
- GitHub can delay scheduled runs, and pauses schedules in a public repository after 60 days without activity. These show up as coverage gaps, which is why coverage is reported separately.
- The 99.9% stretch objective cannot be judged meaningfully this way (one failed sample would use about a third of its monthly budget). Before adopting it: probes every minute from at least two independent locations, with failure confirmed from more than one location.

## 4. Error-budget policy

The budget is 1% of the 30-day window. Actions are triggered by the share of the budget already used:

| Budget used in the rolling 30 days | Action |
|---|---|
| Under 50% | Normal releases. |
| 50–75% | Each release needs a rollback plan written in its pull request. |
| 75–100% | Freeze risky releases: only reliability, security and recovery fixes ship. |
| Over 100% (objective missed) | Release freeze until an incident review is written and its corrective actions are scheduled. The missed figure is published, not hidden. |
| Monitoring coverage below 90% | Treat the window as unmeasured: report it as such and fix monitoring before any availability statement. |

Target alerts (not yet built; today the only alert is the GitHub issue):

| Signal | Target alert |
|---|---|
| Fast burn | More than 10% of the monthly budget used within 24 hours → review the same day. |
| Sustained failure | Three consecutive failed probes → treat as a SEV-1 candidate. |

## 5. Incident severities and response targets

Definitions are owned by [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md); summarised here. Response times are **targets** for a single maintainer who responds manually. There is no on-call rotation or paging.

| Severity | Example | Acknowledge (target) | Restore or mitigate (target) |
|---|---|---|---|
| SEV-1 | Public site down, content tampered, suspected data exposure | Within 1 hour | Continuous work until mitigated; recovery objectives in section 6 |
| SEV-2 | Major degradation, error rate above 5%, a limit being bypassed | Within 4 hours | Within 1 business day |
| SEV-3 | Minor degradation, one page broken, slow cold cache | Next business day | Next scheduled release |
| SEV-4 | Cosmetic or hardening finding | Scheduled normally | Scheduled normally |

Every SEV-1 or SEV-2, and every missed objective, gets a written incident review. No incident has been recorded against this objective yet because measurement has not started.

## 6. Recovery objectives (RPO and RTO)

| Scenario | RPO (data loss) | RTO target (time to restore) | Evidence so far |
|---|---|---|---|
| Bad release | 0 (roll back the release) | 30 minutes | Automatic restore on failed release steps; routing rollback built in. |
| Database corruption | **≤ 24 hours** (daily backup) | 4 hours | Isolated restore of a daily backup verified: 68 published pages and 156 valid Elementor layouts; database restore about 13 seconds. |
| Loss of the host | ≤ 24 hours, *provided* a recent off-server copy exists | 24 hours on replacement infrastructure | Off-server copies are manual today; the copy used in the restore test was checksum-verified. |
| CDN/DNS misconfiguration | 0 | 1 hour | Not drilled. |

The daily backup timer gives an RPO of at most 24 hours for the database and content. The RTO figures are **targets**: a full, timed recovery drill (restore, verify, switch routing, measure end-to-end time) is **pending**. Targets become commitments only after two consecutive timed drills meet them. Details: [BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md).

## 7. Milestones

| Milestone | Exit evidence | Status |
|---|---|---|
| Probe live on the default branch | First scheduled run recorded | In progress |
| First 30-day report | `slo_report.py` output published, whether or not it meets 99% | Planned |
| Second probe location + log-based error rate | Two independent locations; 5xx rate from gateway logs | Planned |
| Timed full recovery drill | Measured RTO/RPO recorded | Planned |
| 99.9% stretch objective adopted | Stage 2 in place, one-minute multi-location probes, one full window measured | Planned |

## 8. Wording for clients

Supported today: "The public site has a defined 99% monthly availability objective with an external probe and error-budget policy; measurement is starting, and no availability figure has been published yet."

Not supported: any uptime percentage stated as achieved, any promise of uptime, or an SLA. Revise this section once a measured window exists.
