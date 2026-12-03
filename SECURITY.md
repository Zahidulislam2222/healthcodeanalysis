# Security Policy

This is the vulnerability disclosure policy for HealthCode Analysis: this repository and the live publication at <https://healthcodeanalysis.zahidul-islam.com>. The project is maintained by one person; there is no separate security team.

## Supported versions

| Version | Supported |
|---|---|
| `main` branch and the currently deployed native release | Yes |
| Older commits, retained legacy tooling in its original deployment context | No. Report anyway if it affects `main` |

## Reporting a vulnerability

**Please do not open a public issue, pull request or discussion for security problems.**

Report privately through **GitHub private vulnerability reporting**:

1. Open the repository's **Security** tab and choose **Report a vulnerability**, or go directly to <https://github.com/Zahidulislam2222/healthcodeanalysis/security/advisories/new>.
2. The report creates a private draft security advisory visible only to you and the maintainer. Discussion, fix coordination and, where appropriate, a CVE request happen in that advisory.

If the reporting form is unavailable, open a public issue that says only that you have a security report and asks for a private channel. Do not include any details in that issue.

Please include:

- A description of the issue and its impact.
- Steps to reproduce or a proof of concept (minimal and non-destructive).
- Affected URL, file or component, and the commit or date you tested.
- Any suggested fix.

## Response targets

| Stage | Target |
|---|---|
| Acknowledgment | Within 48 hours |
| Initial assessment | Within 5 business days |
| Fix for critical issues | Within 7 days of confirmation |
| Fix for other issues | Within 30 days of confirmation |

These are **targets** for a single-maintainer project, not a contractual SLA or guarantee. You will be kept informed of progress in the advisory, including if a target will be missed.

## Scope

**In scope:**

- The live site at <https://healthcodeanalysis.zahidul-islam.com>, **within the safe-harbour rules below**, including:
  - the optional "Ask AI" endpoint of the site guide (for example bypassing its rate limits, same-site check, safety patterns or budget, or making it return off-site links, markup or content that is not from published pages);
  - the nginx gateway behaviour (cache poisoning, serving private responses from cache, forged client-address headers);
  - WordPress administration hardening applied by this project.
- `wordpress-native/`: the `healthcode-native` plugin, gateway templates, build/import scripts and policy data.
- `frontend/`: design source scripts and templates, including the in-browser site guide.
- `scripts/`: automation toolkit and PHP plugins (`healthcode-api-bridge.php`, `hc-auto-activate.php`, the design system).
- `deploy/`, `docker/` and `.github/workflows/`.
- The retired legacy `healthcodeanalysis.pages.dev` snapshot and its deployed AskMe Worker (`/askme-proxy`). Their source was removed from the repository on 3 December 2026; their removal from Cloudflare is pending.

**Out of scope:**

- Vulnerabilities in WordPress core, Elementor or other third-party plugins. Report those upstream (for example through the WordPress or plugin vendor's security programme), unless our configuration makes them exploitable.
- Denial-of-service or load testing, deliberately using up the "Ask AI" daily budget, spam, social engineering, and physical attacks.
- Missing security headers without a proven impact, and self-XSS.
- Findings from automated scanners without a working proof.
- Services on other domains or subdomains that this project does not run.

## Safe harbour

If you make a good-faith effort to follow this policy, we will consider your research authorised, will not pursue or support legal action against you for it, and will work with you to understand and fix the issue. Good-faith research:

- Avoids privacy violations, data destruction and service degradation.
- Does not access, modify or keep data beyond the minimum needed to show the issue, and deletes anything obtained once the report is closed.
- Does not brute-force logins or run high-volume automated scanning against the live site.
- Sends only a few "Ask AI" requests, and never real personal or health information in them.
- Gives us reasonable time to fix the issue before public disclosure.

This safe harbour covers only this project's own code and site. It cannot authorise testing of third-party services (Cloudflare, OpenRouter, model providers, GitHub, the hosting provider); follow their own policies.

## Disclosure

We follow coordinated disclosure. Once a fix is released, we publish the advisory and credit you in it, the release notes or the fix commit if you wish. If a fix takes longer than 90 days, we aim to agree a disclosure date with you.

## Security controls in place

A summary; details and residual risks are in the [threat model](docs/THREAT-MODEL.md). Passing checks reduce risk; they do not prove the absence of vulnerabilities, and no independent penetration test has been performed.

- **Edge and transport:** Cloudflare in front; Caddy terminates TLS and is the only source of HSTS (sent once).
- **Gateway:** a non-root, read-only nginx gateway caches anonymous pages and enforces limits (anonymous cache-bypassing requests 2/s per client with burst 20 and 8 concurrent; login 10/min).
- **Browser policy:** hash-based Content-Security-Policy with no `unsafe-inline` for scripts (inline styles remain allowed for Elementor); security headers checked 21/21 on the live site.
- **Data minimisation:** no accounts, contact form, analytics, advertising or health-data collection; search, the reading list and the six educational tools run in the browser.
- **"Ask AI":** sent only on click; server-side safety re-check that fails closed; same-site callers only; dedicated gateway location (6/min per address, 2 concurrent, 4 KB body); 10/hour per client, 300/day and a $0.16/day budget; zero data retention requested; questions not stored; replies `no-store`; provider key only in the web container's environment.
- **Supply chain and CI:** gitleaks, bandit and semgrep in pre-commit and CI; GitHub Actions pinned to commit SHAs; Dependabot; a CI kill switch; 12 offline test suites (427 checks).
- **Operations:** daily backups with a verified off-server copy and an isolated partial restore drill; releases with snapshot, drift check, sha256 parity, live checks and automatic rollback.

## Security documentation

- [Threat model](docs/THREAT-MODEL.md): controls and residual risks.
- [Incident response](docs/INCIDENT-RESPONSE.md): how incidents and breaches are handled.
- [Architecture](docs/ARCHITECTURE.md): trust boundaries.
- [Law applicability](docs/legal/LAW-APPLICABILITY.md): privacy and health-technology laws and their triggers.
