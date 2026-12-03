# Documentation

Every document here separates what is **Live/Verified** from what is **Planned** or a **Target**. No document claims measured capacity, achieved availability or legal compliance that has not been established.

HealthCode Analysis is a medical-technology editorial publication on native WordPress + Elementor Free, live at <https://healthcodeanalysis.zahidul-islam.com>. Its imported library articles are awaiting editorial verification (excluded from search indexing until verified), its tools are educational tools, not clinically validated, and it has no accounts, no health-data collection, no analytics or ads.

## Start here

| If you are… | Read |
|---|---|
| A client or reviewer | [Main README](../README.md) → [Architecture](ARCHITECTURE.md) → [Service levels](SERVICE-LEVELS.md) → [Roadmap](ROADMAP.md) → [Public technical overview](PUBLIC-TECHNICAL-OVERVIEW.md) |
| A developer | [Development guide](DEVELOPMENT.md) → [Architecture](ARCHITECTURE.md) → [`wordpress-native/README.md`](../wordpress-native/README.md) |
| An operator | [Operations runbook](OPERATIONS-RUNBOOK.md) → [Service levels](SERVICE-LEVELS.md) → [Backup and DR](BACKUP-AND-DISASTER-RECOVERY.md) → [Incident response](INCIDENT-RESPONSE.md) |
| A security researcher | [SECURITY.md](../SECURITY.md) → [Threat model](THREAT-MODEL.md) |
| Legal / compliance | [Legal pack](legal/README.md) → [Law applicability](legal/LAW-APPLICABILITY.md) → [Compliance register](legal/COMPLIANCE-REGISTER.md) |

## Engineering

| Document | Contents |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components (frontend and backend), state ownership, request lifecycle, design decisions |
| [SCALABILITY-AND-RELIABILITY.md](SCALABILITY-AND-RELIABILITY.md) | Capability register, origin load-test results (3 December 2026), capacity model, staged path and 1M-reader reference architecture (a target, not a measured result) |
| [SERVICE-LEVELS.md](SERVICE-LEVELS.md) | 99% monthly availability objective, how it is measured (external probe every 15 minutes), error budget; no measured figure yet |
| [ROADMAP.md](ROADMAP.md) | Phases 0–4 (foundation → 1M-reader qualification), legal and quality tracks, exit criteria |
| [THREAT-MODEL.md](THREAT-MODEL.md) | STRIDE analysis, controls and residual risks |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Setup, repository map, quality gates (12 offline suites, 427 checks; coverage floors; pre-commit), configuration rules |
| [PUBLIC-TECHNICAL-OVERVIEW.md](PUBLIC-TECHNICAL-OVERVIEW.md) | Long-form release narrative and evidence |

## Operations

| Document | Contents |
|---|---|
| [OPERATIONS-RUNBOOK.md](OPERATIONS-RUNBOOK.md) | Release outline (snapshot, drift check, upload, SHA-256 parity, config tests, restart, live checks, automatic rollback), cache, maintenance, secret rotation, monitoring, the uptime probe and AI-answer operations |
| [BACKUP-AND-DISASTER-RECOVERY.md](BACKUP-AND-DISASTER-RECOVERY.md) | What is backed up, the daily backup timer, the verified off-server copy, the isolated partial restore drill, RPO/RTO |
| [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md) | Severity levels, response flow, breach-notification decision tree, post-incident review |

## Legal and compliance

| Document | Contents |
|---|---|
| [legal/LAW-APPLICABILITY.md](legal/LAW-APPLICABILITY.md) | Law-by-law applicability: applies today or not, why, the trigger, and the controls in place or required |
| [legal/COMPLIANCE-REGISTER.md](legal/COMPLIANCE-REGISTER.md) | GDPR, UK GDPR, ePrivacy, EU AI Act, MDR, EAA, HIPAA, FTC, state health-data laws, CCPA, COPPA, ADA, CAN-SPAM, DMCA, Bangladesh PDPA |
| [legal/MEDICAL-DISCLAIMER.md](legal/MEDICAL-DISCLAIMER.md) | Not-medical-advice statement |
| [legal/COOKIES-AND-STORAGE.md](legal/COOKIES-AND-STORAGE.md) | Verified cookie/storage inventory |
| [legal/SUBPROCESSORS.md](legal/SUBPROCESSORS.md) | Service providers |
| [legal/AI-TRANSPARENCY.md](legal/AI-TRANSPARENCY.md) | Where AI is and is not used, including the optional "Ask AI" answers and AI-drafted articles |
| [legal/ACCESSIBILITY.md](legal/ACCESSIBILITY.md) | Accessibility statement and roadmap |
| [legal/EDITORIAL-AND-COPYRIGHT-POLICY.md](legal/EDITORIAL-AND-COPYRIGHT-POLICY.md) | Editorial verification, corrections, takedown |
| [legal/PRIVACY-POLICY-TEMPLATE.md](legal/PRIVACY-POLICY-TEMPLATE.md), [legal/TERMS-OF-USE-TEMPLATE.md](legal/TERMS-OF-USE-TEMPLATE.md) | Launch templates for a real operator |

## Component documentation

- [`wordpress-native/`](../wordpress-native/README.md): native implementation, with its [acceptance criteria](../wordpress-native/ACCEPTANCE.md), [verification record](../wordpress-native/docs/VERIFICATION.md) and [US/EU research](../wordpress-native/docs/US-EU-RESEARCH.md)
- [`frontend/`](../frontend/README.md): design source, with [design notes](../frontend/DESIGN.md) and [validation](../frontend/VALIDATION.md)
- [`scripts/`](../scripts/README.md): build, test, coverage, evaluation and load-probe tooling, plus the retained V1 automation toolkit
- [`tests/`](../tests/README.md): every suite, how to run it and its latest result
- [`docker/`](../docker/README.md): retained local stack for the V1 toolkit · [`deploy/shared-vps/`](../deploy/shared-vps/README.md): static rollback container

## Project records

[CHANGELOG.md](../CHANGELOG.md) · [DEFECT-LOG.md](../DEFECT-LOG.md) · [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md) · [CONTRIBUTING.md](../CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) · [SUPPORT.md](../SUPPORT.md)
