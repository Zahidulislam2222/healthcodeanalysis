# Legal and compliance documentation

> **Not legal advice.** These documents were prepared by the engineering maintainer from primary regulator guidance and the system's actual, verified data flows. They are an applicability assessment and a set of templates, not a legal opinion. Before any data collection, monetisation, operator change or new feature that changes a data flow, a qualified lawyer in the relevant jurisdictions and a named legal operator must review them.

## What the site is today

HealthCode Analysis is a medical-technology editorial publication with educational browser tools. Today it collects no health data and has no accounts, contact form, analytics or advertising. The imported library articles have not yet completed editorial verification and are excluded from search indexing (`noindex`) until they do. The six tools are educational tools, not medical devices, and are not clinically validated. The legal operator (controller) and its contact have not yet been named; this is a pending owner decision.

## Two kinds of document

| Kind | Where | Status |
|---|---|---|
| **Published notices.** These are what visitors see today at `/privacy-policy/`, `/terms-of-use/`, `/accessibility/`, `/affiliate-disclosure/` and the editorial policy page. | Source of truth: [`wordpress-native/data/public-notices.json`](../../wordpress-native/data/public-notices.json) | **Live.** They describe the current site. Edit that data file, not a copy. |
| **Launch templates and registers.** These are for a named legal operator taking the publication into commercial operation. | This folder | **Templates and registers.** `[BRACKETED]` fields must be completed and reviewed. |

## Contents

| Document | Purpose | Usable as-is? |
|---|---|---|
| [LAW-APPLICABILITY.md](LAW-APPLICABILITY.md) | Law-by-law applicability assessment for a US/EU health-technology publication: applies today or not, why, the trigger, and the controls in place or required | Yes, as an engineering assessment; legal review required before relying on it |
| [COMPLIANCE-REGISTER.md](COMPLIANCE-REGISTER.md) | Data inventory, current status and activation gates per law (EU, UK, US, Bangladesh) | Yes, as an engineering register |
| [MEDICAL-DISCLAIMER.md](MEDICAL-DISCLAIMER.md) | Not-medical-advice and educational-tool boundaries | Yes (extends the live terms) |
| [COOKIES-AND-STORAGE.md](COOKIES-AND-STORAGE.md) | Verified inventory of cookies and browser storage | Yes (inventory as of the review date) |
| [SUBPROCESSORS.md](SUBPROCESSORS.md) | Service providers that can process data | Needs the hosting provider named |
| [AI-TRANSPARENCY.md](AI-TRANSPARENCY.md) | Where AI is and is not used | Yes |
| [ACCESSIBILITY.md](ACCESSIBILITY.md) | Accessibility statement, target and known limits | Needs an operator feedback contact |
| [EDITORIAL-AND-COPYRIGHT-POLICY.md](EDITORIAL-AND-COPYRIGHT-POLICY.md) | Editorial verification, corrections, image rights, takedown | Needs operator contacts |
| [PRIVACY-POLICY-TEMPLATE.md](PRIVACY-POLICY-TEMPLATE.md) | Full privacy policy for a named operator | Template |
| [TERMS-OF-USE-TEMPLATE.md](TERMS-OF-USE-TEMPLATE.md) | Full terms of use for a named operator | Template |

The detailed US/EU research with citations is in [`wordpress-native/docs/US-EU-RESEARCH.md`](../../wordpress-native/docs/US-EU-RESEARCH.md). The long-form narrative is in [PUBLIC-TECHNICAL-OVERVIEW.md](../PUBLIC-TECHNICAL-OVERVIEW.md) sections 15–18. Security policy and controls: [SECURITY.md](../../SECURITY.md), [THREAT-MODEL.md](../THREAT-MODEL.md), [INCIDENT-RESPONSE.md](../INCIDENT-RESPONSE.md).

## Pending owner decisions

| Item | Why it matters |
|---|---|
| Name a legal operator (controller) and a contact | Needed for GDPR transparency, rights requests, breach notification and every template in this folder |
| Decide on the GDPR Art. 9 residual risk of optional "Ask AI" questions | A personal medical question that the safety patterns miss can reach the model provider ([LAW-APPLICABILITY.md](LAW-APPLICABILITY.md)) |
| A dedicated, credit-capped AI key per environment | Limits cost and blast radius if a key leaks |
| Remove the retired legacy Cloudflare resources | The legacy snapshot and its AskMe Worker still process visitor messages until deleted |

## Ground rules

1. A policy must describe what the system **actually does**. When code changes a data flow, the policy changes in the same pull request.
2. Collection features (`analytics`, `advertising`, `affiliates`, `newsletter`, `public_accounts`, `health_data_collection` in [`publishing-policy.json`](../../wordpress-native/data/publishing-policy.json)) stay `false` until the matching gate in the compliance register and the law-applicability assessment is met.
3. No invented operator identity, credentials, reviewers, ratings or compliance certifications.
