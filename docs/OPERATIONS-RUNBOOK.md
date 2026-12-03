# Operations runbook

Routine procedures for the live native publication (current stage: a single-origin deployment behind Cloudflare; see [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md)). Service level objectives and the error-budget policy that governs releases are in [SERVICE-LEVELS.md](SERVICE-LEVELS.md). Host names, credentials, key paths and provider account details are **deliberately excluded** from this public file; operators keep them in the private recovery record.

## 1. Golden rules

1. **Local first.** Every change is made and verified locally, then deployed. Never hand-edit production.
2. **Detect drift before editing.** Hash the live versions of files you will touch. If live is ahead of local, pull it and reconcile first.
3. **Prove parity after deploying.** Re-hash every deployed file and confirm local equals live.
4. **Never re-import generated layouts over newer editor work.** Export and reconcile first.
5. **Backups before mutation:** before deploys, plugin updates and imports.

## 2. Standard deployment

| Step | Action | Evidence to keep |
|---|---|---|
| 1 | Write acceptance criteria for the change. | Pull request description. |
| 2 | Drift check: compare the live files and editable content with local. | Hash list / diff. |
| 3 | Build locally: `python wordpress-native/scripts/build_native.py --environment <deployment env file>` (production builds must pass the deployment environment file; see section 4). | Build output (page count, zero HTML widgets). |
| 4 | Run the gates (see [DEVELOPMENT.md](DEVELOPMENT.md#quality-gates)). | Test/lint/type/security output. |
| 5 | Import into the **local** stack with `wordpress-native/scripts/import_local.py` (refuses remote Docker endpoints). | Import log. |
| 6 | Browser and HTTP checks locally. | Scenario results. |
| 7 | Back up the production database and content. | Backup checksum. |
| 8 | Restore into an isolated runtime on the server and verify it. | Restored checks. |
| 9 | Activate project-scoped routing; activation auto-restores the previous config on failure. | Activation log. |
| 10 | Invalidate the gateway cache **together with** Elementor CSS regeneration. | Cache HIT after warmup. |
| 11 | Public checks: browser scenarios, 21 HTTP/security checks, MFA login, editor opens. | Results. |
| 12 | SHA256 parity of all release files and the routing file. | Parity report. |

### Release mechanics (public-safe outline)

The private release scripts follow these steps. Hosts, users, passwords and server paths are kept in the private record, not here.

Latest production release: 129/129 files SHA-256 identical on the server; HTTP/security checks 21/21; browser interactions 13/13.

1. **Build** locally with `python wordpress-native/scripts/build_native.py --environment <deployment env file>`.
2. **Snapshot and drift check** every file the release will change: the plugin tree, the gateway configuration, the compose file and the environment file. Save a copy of each live file. If any live file differs from what local expects, stop and reconcile first.
3. **Upload** over SFTP as an unprivileged deploy user.
4. **Byte parity:** compute SHA-256 on the server and compare it with the local hash of every uploaded file.
5. **Validate the gateway** with `nginx -t` before restarting it.
6. **Recreate containers** with `docker compose up -d <services>` for the affected services only, then **restart the gateway**, and wait until they report healthy. An unchanged service is not recreated, and nginx reads its configuration only at start, so a new gateway configuration takes effect only after the restart.
7. **Automatic restore:** on any failure in steps 3–6, put the saved copies back and restart the affected services.
8. **Public checks:** 21 HTTP checks and 13 browser interactions against the public site.
9. **Record** the parity evidence and check results in the private record.

## 3. Rollback

| Situation | Action |
|---|---|
| Routing activation fails | Automatic: the previous project routing file is restored. |
| New release misbehaves after activation | Re-activate the previous release's routing; the retained static release is the last-resort visual fallback. |
| Content damaged | Restore the pre-deploy database backup into isolation, verify it, then switch ([BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md)). |

Rolling back routing and recovering WordPress content are **separate** operations. Decide which one you need.

## 4. Cache operations

- Public cache lifetime: 30 s plus 30 s stale-while-revalidate (`wordpress-native/data/publishing-policy.json`).
- Gateway cache settings: `wordpress-native/data/delivery.json`.
- **Deployment variable:** trusted proxy networks come from `TRUSTED_PROXY_CIDRS` in the deployment environment file (documented in `wordpress-native/.env.example`; empty for local builds). Production builds must use `python wordpress-native/scripts/build_native.py --environment <deployment env file>`, or the login limiter keys on the proxy's address instead of the real client. Only private or loopback ranges no broader than /8 (IPv4) or /48 (IPv6) are accepted; broader or public ranges are rejected at build time.
- After any layout import or CSS-affecting change: regenerate Elementor CSS and restart/invalidate the gateway cache in the same maintenance window. Mismatched markup and CSS show up as a broken layout.
- Verify with response headers: an anonymous second request should be a HIT; cookie, query-string or authorization requests should be BYPASS.

## 5. WordPress maintenance

| Task | Frequency | Notes |
|---|---|---|
| Minor core updates | Automatic | Verify the site afterwards. |
| Major core / plugin / theme updates | Monthly or on security advisories | Back up; update locally; run the editor round trip, browser scenarios and MFA login; then deploy. Use official packages only. |
| PHP / database image updates | Quarterly | Pin image digests; re-run the full checks. |
| Review administrator accounts | Quarterly | Remove unused accounts; confirm MFA on all privileged users. |
| Core checksum verification | Monthly | `wp core verify-checksums` through the tools-profile CLI container. |
| Backups | Daily, automatic | systemd timer from `deploy/backup/`; see [BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md). Off-site copies are manual until an automated target exists. |

## 6. Secret rotation

| Trigger | Action |
|---|---|
| Suspected exposure | Rotate immediately; revoke sessions; review logs (SEV-1). |
| Staff/contractor offboarding | Rotate all credentials that person could access. |
| Routine | Annually for passwords, API tokens and database users. |

After rotation, update the environment/secret store, redeploy, verify, and record the rotation date (not the value) in the private record.

## 7. Monitoring and SLO reporting

**Current (4 December 2026):** `.github/workflows/uptime.yml` probes the public homepage every 15 minutes from GitHub-hosted runners (one location). A probe passes on HTTP 200, a page marker and exactly one `Strict-Transport-Security` header; a failure opens or updates an "Uptime probe failing" issue. `scripts/slo_report.py` computes the 30-day success ratio from run history and reports monitoring gaps separately. The probe starts only once the workflow is on the default branch and the `HEALTHCODE_ACTIONS_ENABLED` variable is on, so **no SLO measurement exists yet**. A second probe location is not set up.

**Monthly SLO report** (once measurement has started):

```bash
GITHUB_TOKEN=<read-only token> python scripts/slo_report.py --repo Zahidulislam2222/healthcodeanalysis --days 30 --target 0.99
```

Publish the success ratio and the monitoring coverage side by side; apply the error-budget actions in [SERVICE-LEVELS.md](SERVICE-LEVELS.md#4-error-budget-policy) before approving risky releases.

**Target state:**

| Signal | Alert condition |
|---|---|
| External probe success | 3 consecutive failures from 2+ locations → page |
| Error-budget burn | > 10% of the monthly budget in 24 h → ticket |
| TLS certificate expiry | < 14 days → ticket |
| Origin CPU / memory | > 85% for 10 min → ticket |
| Login 429 rate | Spike above baseline → review |
| Anonymous 429 rate (cache-bypass limit) | Sustained 429s for anonymous uncached requests mean a flood or a misbehaving client; cached pages keep serving. If legitimate traffic is hit, raise `anonymous_dynamic_*` in `wordpress-native/data/delivery.json`, rebuild with `--environment` and redeploy |
| Disk usage | > 80% → ticket |

## 8. Retained components

- **AskMe Worker (being decommissioned):** the source and CI deploy job were removed from the repository on 3 December 2026. The deployed Worker and the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) stay online until the owner deletes them. Decided: the `healthcodeanalysis.com` domain is not needed, so the owner deletes its Cloudflare zone, the Pages project and the AskMe Workers. Until then, Google Dialogflow remains a service provider for the legacy snapshot only.
- **Automation toolkit / legacy REST bridge:** requires application passwords, which the native runtime deliberately disables. Treat any reuse as a new activation with its own review.
- **GitHub Actions:** CI and the native security gates run on pushes to `main` and on pull requests (public repository, standard runners); the uptime probe runs on a schedule. Every job stays behind the `HEALTHCODE_ACTIONS_ENABLED` repository variable, which is the kill switch. Dependabot resumes when this configuration reaches `main` (weekly pip and GitHub Actions updates, at most 5 open pull requests each), now that CI has run green on pull requests.

## 9. Site guide AI answers ("Ask AI")

**Status:** deployed to production on 4 December 2026 (129/129 release files SHA-256 identical on the server; live checks in [wordpress-native/docs/VERIFICATION.md](../wordpress-native/docs/VERIFICATION.md)).

Route: `POST /wp-json/healthcode/v1/guide` in `wordpress-native/plugin/guide-ai.php`, reachable only through the gateway's dedicated location (6 requests/min per address, burst 5; 2 concurrent in total; 4 KB body). Settings: `wordpress-native/data/assistant-ai.json` and `wordpress-native/data/delivery.json` (`guide_*`). Key: the `HEALTHCODE_OPENROUTER_KEY` environment variable, passed only to the `web` container; the `cli` tools service does not receive it. **Open:** create a separate, credit-capped key per environment.

**Disable switch.** Set `"enabled": false` in `assistant-ai.json`, or remove the key from the environment file. Then rebuild and redeploy through the standard procedure. The deterministic site guide keeps working without AI answers.

**Watching spend.**

- The provider dashboard shows actual spend for the key. Keep a spending cap on the key there.
- WordPress keeps the day's spend (UTC) in the option `hcn_ai_spend_YYYYMMDD`. Read it with the CLI container: `wp option get hcn_ai_spend_<date>`. Before each call the plugin reserves the worst-case cost under a database lock, then replaces it with the cost the provider reports. Only connect/DNS/TLS-setup errors (cURL 6/7/35/60) are refunded; timeouts and responses without usage keep the worst case.
- The daily budget is $0.16 (about $5/month at most). Once the next question could exceed it, the route answers 503 until the next UTC day.
- Rate-limit counters are stored as options keyed by an HMAC of the client network address (IPv6 by /64); a daily scheduled cleanup removes them after about two days, and spend records after seven days.

**What the responses mean.**

| HTTP | `kind` | Meaning | Action |
|---|---|---|---|
| 200 | `ai` | Answer returned. | None. |
| 200 | `emergency` / `medical` | The question matched a safety pattern and was not sent to a model. | None; expected behavior. |
| 200 | `no_context` | No published page matched; no model call. | None. |
| 400 | `invalid` | Invalid UTF-8, or question shorter than 2 or longer than 300 characters. WordPress's own parameter validation (for example too many routes) also answers 400, with its own error body and `no-store`. | None. |
| 403 | `forbidden` | Foreign `Origin`, or `Sec-Fetch-Site` not `same-origin`. | None; expected for cross-site callers. |
| 404 | `invalid` | Request did not come through the gateway's dedicated location (for example `?rest_route=` or a path variant). | None. If the site's own requests get 404, check that the gateway was restarted after deploy. |
| 413 | — | Body above 4 KB (gateway). | None. |
| 429 | `limited` | Per-client limit (10/hour) or overall limit (300/day) reached. A 429 without a `kind` comes from the gateway's AI-route limits (6/min per address, burst 5; 2 concurrent in total). | Sustained 429s mean heavy use or abuse; check gateway logs before raising limits. |
| 503 | `unavailable` | Feature switched off, no key, safety configuration missing (fail closed) or database lock not obtained. | Expected if disabled on purpose; otherwise check the environment file and `frontend/site.config.json` (`client.assistant`). |
| 503 | `budget` | Daily budget reached. | Check spend and the provider dashboard; do not raise the budget without owner approval. |
| 502 | `unavailable` | The provider call failed or returned an empty answer (no retries). | Check provider status; repeated failures may need the switch turned off. |
