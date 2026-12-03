# Backup and disaster recovery

**Status (4 December 2026):** a **daily scheduled backup** runs on the server, and a restore of one of its backups into an isolated database container is **verified** (database and content archive only). Automated off-site copies, encryption of off-server copies and a timed full recovery drill are **planned** (SLO milestones in [ROADMAP.md](ROADMAP.md)). Recovery objectives are also summarised in [SERVICE-LEVELS.md](SERVICE-LEVELS.md#6-recovery-objectives-rpo-and-rto).

## 1. What must be recoverable

| Data | Source of truth | Backup method |
|---|---|---|
| Application code and configuration | Git repository | Git history on GitHub plus local clones. |
| Page content, layouts, users, settings | WordPress database | Daily SQL dump taken inside the database container as its root account; the credential stays in the container. Also taken before deploys. |
| Uploads and media | WordPress content volume | Daily `wp-content` archive of the content volume (the release-owned plugin is excluded; it is rebuilt from Git). |
| Release artifacts | Versioned release directory | SHA-256 manifest per release (latest: 129/129 files matched on the server); the prior release is retained on the host. |
| Routing configuration | Project-scoped Caddy site file | Previous version retained; automatic restore on failed activation. |
| Secrets | Private credential store (not Git) | Kept in the private recovery record; rotated after incidents. |

## 2. Evidence to date

- **Daily backup timer (4 December 2026):** `deploy/backup/` installs a systemd service and timer on the server. Each run takes the database dump and the content archive, verifies both, records `SHA256SUMS`, and keeps 7 daily, 4 weekly and 3 monthly copies. The first run succeeded in about 28 seconds.
- **Off-server restore (4 December 2026):** that backup was copied off the server, its checksums were verified, and it was restored into an isolated MySQL container: 68 published pages and 156 valid Elementor layouts; the content archive was readable. The database restore took about 13 seconds. Scope limit: database and archive only, not a full runtime drill.
- A fresh SQL + content snapshot was restored on a separate isolated server runtime: 68 published pages and 156 valid Elementor layouts; public interactions, film, MFA and the native editor worked on the restored copy.
- The production transition saved a database backup before applying the prepared export.
- Routing rollback to the retained static release is built into activation.
- Database readiness requires an authenticated TCP query, so a temporary initialization server cannot pass as ready.

## 3. Recovery objectives (targets)

| Scenario | RPO (data loss) | RTO (time to restore) |
|---|---|---|
| Bad deploy / broken layout | 0 (roll back release) | 30 minutes |
| Database corruption | Last backup (target ≤ 24 h) | 4 hours |
| Host loss | Last off-site backup (target ≤ 24 h) | 24 hours on replacement infrastructure |
| CDN/DNS misconfiguration | 0 | 1 hour |

The daily timer gives an RPO of at most 24 hours for database and content. The RTO figures are targets: the isolated partial restore (68 pages, 156 layouts) is verified, but a **full timed recovery drill is pending**. Targets become commitments only after two consecutive timed drills meet them.

From Stage 2 of the scaling plan ([SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md)), a managed database replica reduces the RPO for primary failure to the replication lag, and from Stage 3 public reading continues from the static bundle during an origin or region loss. Replication never replaces backups.

## 4. Backup policy (target state)

- **3-2-1:** three copies, two media types, one off-site and access-separated from the production host. **Not yet in place:** copies off the server are manual; an automated off-site target needs a paid or owner-provided storage target.
- **Frequency:** daily database dump; content volume daily or after each publish; before every deploy or plugin update. **In place:** daily database dump and content archive.
- **Retention:** 7 daily, 4 weekly, 3 monthly. **In place** on the server.
- **Integrity:** checksum every archive; encrypt off-site copies; restrict access to named operators. **In place:** verification and `SHA256SUMS`. **Not yet in place:** encryption of off-server copies.
- **Privacy:** backups contain administrator account data. Apply the same retention and deletion rules as the live system.

## 5. Restore procedure (summary)

1. Declare the incident and freeze authoring ([INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md)).
2. Select the newest backup that predates the problem; verify its checksum.
3. Restore into an **isolated** runtime first, never directly over production.
4. Verify: page count, Elementor layout validity, MFA login, editor opens, public browser scenarios, HTTP security checks.
5. Compare editable facts with the last known-good state.
6. Activate routing to the restored runtime; the previous configuration is retained for rollback.
7. Invalidate the gateway cache and regenerate Elementor CSS together.
8. Confirm local/live SHA256 parity; record timings to measure actual RTO/RPO.

## 6. Drill schedule (planned)

Run a quarterly restore drill, and another after any major version upgrade. Each drill records backup age, restore duration, the checks passed and the issues found.
