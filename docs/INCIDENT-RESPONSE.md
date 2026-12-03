# Incident response plan

**Applies to:** the live publication, its hosting, CDN, DNS, repository and credentials.
**Status:** defined process, not yet exercised by a real incident. On-call rotation and automated paging are **planned** (roadmap Phase 1); today the single maintainer responds manually.

## 1. Security controls in place

These controls limit what an incident can affect and support detection and recovery. Full detail and residual risks: [THREAT-MODEL.md](THREAT-MODEL.md).

| Control | Relevance to incidents |
|---|---|
| No accounts, contact form, analytics, advertising or health-data collection; tools, search and reading list run in the browser | Little reader personal data exists to be breached: mainly connection metadata, editor accounts and the short-lived "Ask AI" rate-limit hashes |
| "Ask AI" questions are not stored; a keyed (HMAC) hash of the network address is kept for up to about two days; zero data retention requested from the provider | A server compromise exposes no stored questions; the provider key exists only in the web container's environment and can be removed to switch the feature off |
| "Ask AI" limits: 10/hour per client, 300/day, $0.16/day budget | Cost from abuse or a leaked key routed through the site is bounded; a separately leaked provider key is not bounded until a dedicated credit-capped key per environment is in place (pending) |
| Cloudflare, Caddy TLS/HSTS, non-root read-only nginx gateway with rate and concurrency limits | Slows floods and login guessing; the gateway's read-only filesystem limits tampering with it |
| Hash-based CSP for scripts; security headers verified 21/21 live | Reduces the impact of injected content |
| gitleaks, bandit, semgrep in pre-commit and CI; Actions pinned to commit SHAs; Dependabot; CI kill switch | Detects committed secrets and risky code; CI can be stopped by switching the repository variable off |
| Daily backups with a verified off-server copy; isolated partial restore drill (68 pages, 156 layouts) | Recovery source if integrity is in doubt |
| Releases: snapshot → drift check → upload → sha256 parity → config test → restart → live checks, with automatic rollback | A bad release is rolled back automatically; snapshots preserve the pre-release state as evidence |

## 2. Severity levels

| Level | Definition | Examples | Target response |
|---|---|---|---|
| **SEV-1** | Site down, content tampered, or suspected personal-data breach | Origin unreachable; defacement; leaked admin credential | Acknowledge within 1 hour; continuous work until mitigated |
| **SEV-2** | Major degradation or security weakness being exploited | Error rate > 5%; login flood bypassing limits | Acknowledge within 4 hours |
| **SEV-3** | Minor degradation, no data risk | One page broken; slow cold cache | Next business day |
| **SEV-4** | Cosmetic issues or hardening findings | Duplicate header; typo | Scheduled normally |

The response targets above are goals, not a contractual SLA.

## 3. Roles

For a single-maintainer project, one person may hold all of these roles. List them anyway so they can be handed over.

- **Incident lead:** owns decisions and the timeline.
- **Operator:** executes the runbook steps.
- **Communications:** posts a notice on the site or repository (a public status page is planned) and notifies affected parties.
- **Scribe:** keeps the timestamped log used in the review.

## 4. Response flow

1. **Detect:** probe alert, error report, security report (see [SECURITY.md](../SECURITY.md)) or anomaly.
2. **Triage:** assign severity; open a private incident record with a timestamped log.
3. **Contain:**
   - Tampering or compromise: put the site in maintenance or roll back routing to the retained static release; rotate the affected credentials; revoke sessions.
   - Outage: follow the [OPERATIONS-RUNBOOK.md](OPERATIONS-RUNBOOK.md) recovery steps.
   - "Ask AI" abuse, unsafe answers or a leaked provider key: switch the feature off (`"enabled": false` in `wordpress-native/data/assistant-ai.json`, or remove the key from the web container), then revoke and replace the key at the provider.
   - Preserve evidence (logs, database snapshot) **before** destructive cleanup.
4. **Eradicate:** remove the root cause (patch the plugin, close the path, fix the configuration).
5. **Recover:** restore from a known-good backup if integrity is in doubt ([BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md)); verify with the public checks; confirm local/live parity.
6. **Notify:** apply the legal decision tree in section 5.
7. **Review:** blameless post-incident review within 5 business days (template in section 6). Add a row to [DEFECT-LOG.md](../DEFECT-LOG.md) if a quality gate should have caught the problem.

## 5. Personal-data breach decision tree

The site intentionally collects almost no personal data (see [legal/COOKIES-AND-STORAGE.md](legal/COOKIES-AND-STORAGE.md)). Administrator accounts, server logs, CDN metadata and the short-lived "Ask AI" rate-limit hashes still exist, and an "Ask AI" question can contain health information if a visitor ignores the notice, so this process applies. Notification duties rest with the legal operator (controller), who has not yet been named; that is a pending owner decision. Law-by-law applicability: [legal/LAW-APPLICABILITY.md](legal/LAW-APPLICABILITY.md).

| Question | If yes |
|---|---|
| Were personal data accessed, disclosed, altered, lost or made unavailable without authorization? | Treat it as a potential personal-data breach; record the facts and the decision either way. |
| Is the operator subject to the GDPR or UK GDPR for the affected data? | Assess whether the breach is likely to result in a risk to individuals. If so, notify the competent supervisory authority **without undue delay and, where feasible, within 72 hours** of becoming aware. If the risk is high, also inform the affected individuals. |
| Are US residents' data affected? | Assess state breach-notification laws for the affected residents' states (timelines and thresholds vary). |
| Are identifiable health records involved (only possible if a future feature collects them)? | Assess the HIPAA Breach Notification Rule (covered entities/business associates) or the FTC Health Breach Notification Rule (non-HIPAA personal health records). |
| Is the operator established in Bangladesh or otherwise subject to its personal data protection law (the 2025 Ordinance, reported to be replaced by a 2026 Act; not verified against the official gazette)? | Assess its notification duties with local counsel; the regime is phasing in. |
| Is a processor (host, CDN, OpenRouter or a model provider) the source? | Obtain their incident report under the contract terms. |

This table routes decisions; it is not legal advice. Obtain qualified counsel for any real breach.

## 6. Post-incident review template

```
### Incident: <title>  (SEV-n)
- Timeline (UTC): detected / acknowledged / mitigated / resolved
- Impact: users/pages affected, duration, error-budget minutes consumed
- Root cause:
- What went well / what went poorly:
- Corrective actions (owner, due date):
- Gate that should have caught it; gate added?:
- Notifications made (authority / individuals / none, with reasoning):
```

## 7. Contacts

- Security reports: see [SECURITY.md](../SECURITY.md).
- Provider escalation paths (CDN, host, registrar) are kept in the private operations record, not in this public repository.
