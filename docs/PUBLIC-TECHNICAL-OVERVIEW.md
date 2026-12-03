# **HealthCode Analysis — Comprehensive Technical Overview**

## *Native Elementor publishing, a safety-bounded site guide, verified security boundaries, US/EU activation requirements and a staged scale architecture*

A public reference for clients and developers. This edition reflects the native WordPress release verified on 4 December 2026, including the site guide and its optional AI answers, and keeps the earlier September and October evidence as dated history. It separates working, verified features from future architecture and business decisions.

Developed by Zahidul Islam. Edition verified: 4 December 2026 · Documentation updated: 4 December 2026

[Open the live site](https://healthcodeanalysis.zahidul-islam.com) · [Source repository](https://github.com/Zahidulislam2222/healthcodeanalysis)

────────────────────────

## Latest status — 4 December 2026

Release. The live site at healthcodeanalysis.zahidul-islam.com runs native WordPress 7.1 on PHP 8.5 with Elementor Free 4.2.4, Ultimate Addons for Elementor (header and footer), the Hello theme, ACF and the custom healthcode-native plugin: 66 native pages, no HTML widgets. The 4 December release followed snapshot → drift check → upload → server-side sha256 parity (129/129 files identical) → configuration tests → restart → live checks, with automatic rollback. Live checks passed: HTTP/security 21/21, browser interactions 13/13 with no JavaScript errors, and the HSTS header sent once. One release attempt rolled back automatically; the retry succeeded.

Site guide. "Ask the library" is deterministic, runs in the browser, links only to the site's own pages, always shows an emergency line (911/112/988) and refuses medical advice. The optional "Ask AI" answers went live on 4 December 2026 after an independent security review whose findings were all fixed; on the final code, a fresh held-out AI set scored 22/22 page answers, 10/10 uncovered questions, 12/12 medical refusals and 8/8 injection attempts; 7 of 8 emergencies were recognised as emergencies, and the eighth was stopped before any AI call by the medical check, whose reply also names 911/112/988 (sections 9 and 13).

Security, testing and delivery. Scripts run under a hash-based CSP with no unsafe-inline scripts, and a raw inline Elementor script that the CSP blocked on every page was fixed. Anonymous cache-bypassing requests are rate- and concurrency-limited. gitleaks, bandit and semgrep run in pre-commit and CI; Actions are pinned to commit SHAs behind a CI kill switch, and CI is green. Twelve offline suites pass 427+ checks.

Capacity and reliability. Origin components were measured on temporary cloud VMs (section 20). Daily backups now run with a checksum-verified off-server copy, and an isolated restore drill passed. A 99% monthly availability objective is defined with an external probe and a 30-day report; no availability figure is claimed in this edition.

Legal and documentation. A law-by-law EU/US applicability assessment was added, the privacy page moved to its canonical /privacy-policy/ address, and the repository gained a service-levels document alongside the existing architecture, operations, recovery, incident, threat-model, security, legal and roadmap documents.

Earlier status updates. 14 October 2026: a documentation review compared this Doc with the overview, changelog, roadmap, threat model and test records; one header-only HTTPS request returned HTTP 200 and showed a duplicate Strict-Transport-Security header (fixed on 4 December). 24 September 2026: the repository gained architecture, operations, incident-response, disaster-recovery, development, threat-model and legal documentation, and an offline rerun passed 316 checks while one retained AskMe test failed (that test was removed with the Worker source on 3 December). 14 September 2026: the native release shipped 66 layouts with zero HTML widgets, editable header and footer, browser-only library search and six educational tools, verified by 13 browser scenarios, 11 motion/accessibility states, 21 HTTP/security checks, MFA/editor access, a separate-runtime restore and 141-file deployment parity. Legal summaries keep their original research context; the Bangladesh summary remains unverified against the official gazette, and primary sources should be refreshed before a commercial launch or changed data flow.

## Before and after — September to December 2026

| Area | Before | After | Evidence |
| :---- | :---- | :---- | :---- |
| HSTS header | Sent twice (seen 14 October 2026) | Sent once; the Caddy TLS edge is the single source | Live release checks on HTML, assets and login, 4 Dec 2026 |
| Site guide | Library search only; no guided help | Deterministic in-browser "Ask the library" with an always-visible 911/112/988 line; optional "Ask AI" live since 4 Dec 2026 | Live click test; release checks 21/21 and 13/13 |
| Guide evaluation | No held-out evaluation | Independently written held-out sets; latest set (never tuned against): emergency 21/30, medical 29/30, article answers 26/30, no emergency given plain article links | Held-out evaluation files in the repository |
| AI answer safety | No AI answers | Eight ordered server checks, a $0.16/day cap under a database lock, plain-text same-site answers | Independent security review (all findings fixed); fresh held-out set on the final code: pages 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8 (the eighth stopped before any AI call with 911/112/988 shown); 50-check PHP suite |
| Offline tests | 316 checks; one failing AskMe test; two runtime suites not run | 427+ checks in 12 offline suites from one command | Test record, 4 Dec 2026 |
| Coverage | No aggregate figure claimed | V1 toolkit 65% (floor 55%); all measured Python 55% (floor 54%) | Coverage run, 4 Dec 2026 |
| CI and supply chain | Manual guarded workflow, never executed; actions pinned by tag; Dependabot paused | Actions pinned to commit SHAs, CI kill switch, Dependabot resumed; gitleaks, bandit and semgrep in pre-commit and CI | Green CI on the pull request |
| Code hygiene | Eight legacy lint findings; machine-specific paths; local Docker ports on all interfaces; trusted-proxy configuration ownership unresolved | Findings fixed; path-specific scripts removed; local ports bound to loopback; trusted proxy networks from typed configuration | Changelog, 3–4 Dec 2026 |
| Browser policy | A raw inline Elementor script blocked by the CSP on every page | Script no longer printed; hash-based CSP with no unsafe-inline scripts | Live pages showed no blocked inline scripts |
| Gateway abuse limits | Login limiter only | Anonymous cache-bypassing requests: 2 r/s per client (burst 20), 8 concurrent | Live 60-request burst: 13×200 and 47×429 while cached pages kept serving |
| Backups | Manual pre-release snapshots; no schedule | Daily backups, checksum-verified off-server copy (first run 28 s, copy 124 s); RPO ≤ 24 h by design | Isolated restore drill: 68 pages, 156 layouts, 0 invalid |
| Capacity | 40-request loopback smoke (about 68 req/s) | Measured origin throughput: cached ≈1,390 req/s at 0.5 CPU, ≈6,000 at 2 CPUs; uncached PHP 3.7–4.3 req/s per web CPU | Temporary cloud VMs, 3 Dec 2026, origin components only |
| Availability | 99% target; no external probe | 99% monthly objective with a 15-minute external probe and a 30-day report that shows monitoring gaps separately | Service-levels document; no availability figure claimed |
| Legacy surfaces | Pages publishing wrappers and AskMe Worker source in the repository | Worker source, its deploy job and the Pages wrappers retired from the repository | Changelog, 3 Dec 2026 |
| Privacy page | Published at /privacy-policy-2/ | Canonical /privacy-policy/; importer stops unpublished pages taking a published page's address | Production page address; importer guard, 4 Dec 2026 |
| Release parity | 141-file parity (14 Sep 2026) | 129/129 files sha256-identical; automatic rollback exercised once, retry succeeded | Release record, 4 Dec 2026 |
| Legal analysis | Compliance register and research report | Law-by-law EU/US applicability assessment, including GDPR Art. 9 and AI Act transparency | Law-applicability document |

## 1. Reading guide and evidence policy

Clients can start with the product, design, editable-content, legal, capacity and acceptance sections. Developers should also read configuration ownership, delivery, recovery, security and verification. The repository contains the native implementation alongside retained automation and the original design; those components have different operating roles.

Implemented means a capability exists in the inspected code. Verified means a named check exercised it in the stated environment. Planned means additional engineering or infrastructure is required. A target is not a measured result. No part of this document promises freedom from vulnerabilities, legal compliance in every jurisdiction, search placement or proven million-user capacity.

Evidence is dated. The 4 December 2026 release evidence is the current record; the 14 September release verification and the 24 September documentation update (documentation, repository settings and offline re-verification, with no production change) remain as history where a paragraph cites them.

## 2. Executive overview and current release

HealthCode Analysis is a medical-technology editorial publication: articles, reviews, a searchable library, a device-local reading list, a site guide and six educational browser tools. Its visual direction combines a dark graphite foundation, mint accents, copper illumination, large editorial typography and an illustrated neural brain, all editable through native Elementor Free layouts in WordPress.

The 4 December 2026 release passed HTTP/security 21/21 and browser interactions 13/13 with no JavaScript errors, with 129/129 files sha256-identical to the reviewed release. The 14 September release passed 13 browser scenarios, 11 motion/accessibility states and 21 HTTP/security checks, with 141-file parity, MFA-protected administration and a 28-request test showing forged client-address headers did not bypass the login limiter.

The site is not a healthcare provider or a validated clinical product. Imported library articles await editorial verification and are excluded from search indexing until verified. The tools are educational, not medical devices and not clinically validated. There are no accounts, no health-data collection, no analytics or ads, and no affiliates or newsletter. The optional "Ask AI" answers use paid model inference capped at $0.16 per day.

## 3. Product purpose and boundaries

The project delivers professional publication design, practical native CMS authoring, browser interaction, controlled deployment and documented engineering boundaries. It preserves 63 original public routes, Unicode navigation and a real missing-page response; policy and CMS records bring the database to 68 published pages. Route, layout and database counts measure different things.

It does not diagnose, prescribe, validate medical images, claim regulatory clearance or provide emergency care. Search retrieves library matches; the site guide links to published pages, and its optional AI answers summarise published pages only and refuse personal medical advice. Calculators and worksheets are educational; their presence is not evidence of clinical validation or a medical-device exemption.

## 4. Frontend design system and motion

The Neural Frontier composition uses a two-line publication headline beside the brain artwork in a centred wide-screen frame. Typography, gutters, card rhythm, outlined and filled buttons, directional icons, review stacks and the lighter toolbox section work together as an editorial medical-technology publication.

The hero sequence occupies 200svh; compared with the earlier 175svh sequence, scroll travel rose from 75vh to 100vh, reducing frame progress per unit of scroll by 25%. Users can pause and resume motion. Reduced-motion preferences, narrow screens and failed media loading show the still illustration; the mobile test verified the film was not requested.

The artwork is disclosed as AI-generated illustration, not a medical scan. One image and one eight-second film were produced under an approved visual pilot and optimised locally with FFmpeg; a Blender composition draft and the original frontend are retained. There is no per-visitor image- or video-generation call.

Desktop, laptop and mobile comparisons covered full-HD, 1440-pixel and 390/320-pixel widths; a theme-added mobile header inset and an overflowing disclosure were corrected. Visual comparison is implementation evidence; whether the result matches the intended design is the owner's judgement.

## 5. Native Elementor editing and ownership

The site has 66 native pages built from Elementor containers and free heading, text, image, button and video widgets, with zero HTML widgets. Header and footer templates use Ultimate Addons for Elementor. Elementor Pro is not required.

Custom functionality lives in the scoped healthcode-native plugin: design, behaviour, 28 library-filter widgets, six educational-tool shortcodes and the site guide. This is an explicit functional exception, not a whole-page HTML wrapper or iframe substitution.

Representative heading, button and image changes were saved through Elementor's own controls; public responses showed the edits, originals were restored, and custom behaviour attributes survived editor reload. ACF provides the search description, a same-site social-image URL and an editorial indexing switch; invalid or external social values fall back to the configured illustration, and five field-save/render cases passed with the original value restored.

## 6. Architecture and state boundaries

Public reader → Cloudflare → Caddy TLS edge (the single HSTS source) → non-root, read-only nginx gateway with an anonymous HTML cache → WordPress on cache miss → database on an internal network. Library search, the site guide and the educational tools run in the browser. Editors use the uncached administration path. The optional "Ask AI" request travels a dedicated gateway route to WordPress, which makes one outbound call to OpenRouter.

The runtime is Docker Compose on a Linux VPS: the database, the web service at 1 CPU and the gateway at 0.5 CPU, with persistent database and content volumes and a tools-profile CLI. The gateway drops capabilities and binds to a loopback host interface behind the TLS edge. Per-service CPU and memory bounds protect the shared host; they do not create horizontal scaling.

WordPress owns editable content after import; source code and maintained configuration own behaviour and release construction; the original frontend is a preserved reference and rollback artefact. Re-importing generated layouts is an explicit replacement, so newer editor changes must be reconciled first. The old static asset route is retained so already-open reference pages keep their CSS, scripts and film.

## 7. Configuration contract and developer ownership

Environment-dependent settings enter through the typed NativeEnvironment boundary and documented examples: image references, origins, port, database settings, administrator setup and, since December 2026, trusted proxy networks (only private or loopback ranges are accepted). Credentials stay in ignored private material; public documentation contains no passwords, tokens, emails, server IPs or private paths.

Maintained JSON owns publication and privacy features, editorial fields, public notices, gateway delivery and abuse limits, the AI-answer policy and budget, tool content and formulas, capacity assumptions and smoke-test bounds. Guide patterns and wording live in the design source's site configuration and data. Protocol identifiers such as the SVG namespace and schema.org vocabulary remain fixed constants; provider and model identifiers stay in configuration, not business logic.

The local importer validates loopback origins and rejects remote Docker endpoints from environment variables or the active context before any Compose mutation, pinning a validated local endpoint. A local-looking URL alone is not treated as proof of a local daemon.

## 8. Delivery lifecycle and safe mutation

Every production change starts with acceptance criteria and a snapshot; files to be changed are compared with live versions, and newer production edits are reconciled locally first. The 4 December release ran snapshot → drift check → upload → server-side sha256 parity (129/129) → configuration tests → restart → live checks, with automatic rollback. One attempt failed on a release-script fault and rolled back automatically with the site healthy; the retry succeeded.

The September native restoration compared editable content, Elementor layouts, page settings and ACF metadata against the authoring copy, saved a database backup, and checked the origin for expected content, canonical identity and production environment before routing changed. The routing candidate was validated, compared with the live configuration and installed only for the intended hostname; activation failures restore the retained static configuration, and repeat checks read current routing rather than trusting an old success record.

## 9. Library, search and reading list

Library search downloads a public content index and matches in the browser; the "Ask the library" guide also matches in the browser. The guide links only to the site's own pages, always shows the 911/112/988 emergency line and refuses medical advice. On the latest independently written held-out set, never used for tuning, it recognised 21/30 emergencies and 29/30 medical questions and answered 26/30 article questions; no emergency ever received plain article links. Pattern recognition is best-effort, so the always-visible emergency line is the primary safety control.

"Ask AI" is offered only after the guide has found matching pages and is sent only when the visitor clicks, same-site and without cookies. The server builds context only from published pages and returns plain text with same-site sources; links, markup and planted codes are removed, and every reply is marked no-store. Answers are labelled as AI output that may be wrong.

Saving a story stores its identifier in browser storage on that device, with removal, an empty state and actionable feedback when storage is blocked. The reading-list route is private/no-store. The browser audit exercised search results, empty states, Escape and focus return, saving and removing stories, category filtering, mobile navigation and blocked storage, with no JavaScript errors or external requests in those flows.

## 10. Six educational tools

The BMI calculator shows adult screening calculations with context and input bounds; the eGFR calculator shows an educational estimation flow; the AF score worksheet supports a bounded scoring exercise. None is presented as a diagnosis or treatment recommendation.

The PICO worksheet structures a research question. The medical prompt studio assembles a prompt locally and does not submit it to a model. The image workbench processes a selected image in the browser and supports a download; it is not clinical interpretation, diagnostic image validation or reliable anonymisation.

All six browser flows passed, including the image download path. Form values are not intentionally sent to the server or embedded in URLs. Telemetry, uploads or model integrations for the tools would change this boundary and require a new security and legal review.

## 11. Search-engine and search-agent optimization

The publication layer generates descriptions, canonical URLs, Open Graph/Twitter image metadata and truthful structured data; eligible pages appear in WordPress sitemaps. Administrative, author-enumeration and reading-list surfaces are not discoverable publication pages, query variants canonicalise to the base URL, and unverified imported material carries noindex.

The ACF indexing field is an editorial gate: claims, source rights and page purpose are verified before it is enabled, and local and staging environments stay noindex regardless. A draft generator writes unverified, noindex drafts for editorial review, flags claims that need sources and never publishes.

Search-agent work follows ordinary crawlability, semantic structure, descriptive links and reliable page facts; no special AI markup file is required, and eligibility does not ensure indexing or citation. The robots policy disallows GPTBot while keeping public discovery; robots rules are cooperative, not access control. Search Console ownership, rankings and citation rates have not been measured or claimed. [Google AI search guidance](https://developers.google.com/search/docs/appearance/ai-features) and [OpenAI publisher guidance](https://help.openai.com/en/articles/12627856) explain the distinction.

## 12. Runtime versions and maintenance

The December release runs WordPress 7.1, PHP 8.5 and Elementor Free 4.2.4 with Ultimate Addons for Elementor, the Hello theme and ACF. The September inventory recorded PHP 8.5.10, Ultimate Addons 2.9.4, ACF 6.8.10, Two Factor 0.16.0 and Hello Elementor 3.5.1, with no pending updates at that time. These are release-time observations.

Official package inventories and checksums informed upgrades; the core checksum check passed with an expected Docker template warning, and the gateway denies that template's path. Because Two Factor's compatibility metadata lagged the WordPress version, real password/code authentication and editor access were tested rather than assumed.

Minor core automatic updates are enabled; major changes and plugin updates require backups, compatibility checks, editor and public-flow tests and deployment parity. No paid or nulled plugin is part of the build, and Dependabot now proposes dependency updates under CI.

## 13. Authentication, authorization and attack-surface controls

The administrator account requires a password and a TOTP second factor; invalid codes were rejected and valid local, restored and public logins opened the editor. The runtime disables application passwords, XML-RPC, comments/pings, public author enumeration, unauthenticated REST user listing and dashboard file editing, while the APIs Elementor needs remain available.

The gateway denies configuration, hidden and backup-like paths, directory listings and execution of uploaded PHP-like files; the database is not publicly exposed. Login requests have a narrow rate limit. Since December, anonymous cache-bypassing requests are limited to 2 r/s per client (burst 20) and 8 concurrent; a live 60-request burst returned 13×200 and 47×429 while cached pages kept serving. The September 28-request test with forged client headers returned 11 successes and 17 HTTP 429 responses, confirming the trust boundary; neither test is a denial-of-service benchmark.

"Ask AI" applies server checks in order: (1) reachable only through a dedicated gateway route (6 requests/min per address, 2 concurrent, 4 KB body); (2) same-site callers only; (3) valid UTF-8 and length; (4) the guide's emergency and medical patterns, failing closed; (5) 10 per hour per visitor (IPv6 by /64) and 300 per day; (6) a $0.16/day spending cap enforced under a database lock; (7) context only from published pages; (8) one OpenRouter call with zero data retention requested and data collection denied. A 50-check PHP behaviour suite exercises the endpoint.

The [STRIDE threat model](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/THREAT-MODEL.md), reviewed 4 December 2026, records 20 threats with controls, status and accepted residual risks. Vulnerabilities are reported privately through the [security policy](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/SECURITY.md) or GitHub private vulnerability reporting.

## 14. Browser policy, caching and privacy isolation

Public responses carry a content security policy, MIME-sniffing protection, same-origin framing, restricted permissions, a referrer policy and HSTS, now sent once from the TLS edge. Scripts are allowed by hash, with no unsafe-inline scripts, so cached HTML cannot run arbitrary inline code; the plugin stopped Elementor printing a lazy-load script the CSP had blocked on every page. Inline styles remain an Elementor constraint.

Private/no-store is the default. Only eligible anonymous successful page responses are cacheable; cookies, authorization, query strings, private routes, non-read methods and responses that set cookies bypass or skip the shared cache. The gateway uses bounded storage, cache locking and controlled stale updates, with a 30-second lifetime plus 30 seconds of stale-while-revalidate. After layout imports, Elementor CSS and the gateway cache are invalidated together.

Cloudflare does not cache HTML by default; the implemented cache is at the origin, and edge HTML caching is part of the staged design (section 21). [Cloudflare cache guidance](https://developers.cloudflare.com/cache/get-started/)

## 15. Privacy and current data inventory

Public reading involves the browser, CDN and host, which process connection information; administration uses authentication cookies, accounts, a database and backups. "No analytics" therefore does not mean "no personal data exists", and security logs need defined purposes, access and retention.

Library queries, educational inputs, image processing and the deterministic guide stay in the browser. Saved story identifiers persist only after a user saves them. With "Ask AI", the question (with emails and phone numbers removed) and published page text go to OpenRouter only after a click, with zero data retention requested. The site does not store questions; it keeps only a keyed hash of the network address for up to about two days to enforce limits. There is no account, newsletter, advertising, affiliate or analytics flow, and no health-data collection.

The site does not invent a legal operator or contact. Before real public submissions or commercial operation, the controller/operator, service providers, lawful purposes, retention and request-handling procedures must be identified.

## 16. European Union: applicability and required activation work

The [law-applicability assessment](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/legal/LAW-APPLICABILITY.md) (4 December 2026) records, law by law, what applies today, why, and what would change it. It is an assessment, not legal advice; its activation conditions apply before any data collection or monetisation.

GDPR is treated as applicable as a precaution: IP addresses, editor accounts and the keyed rate-limit hash are personal data, and final territorial scope depends on the operator's establishment and offering. Where applicable, the controller, notices, lawful bases, minimisation, rights handling, processor agreements and transfer mechanisms are required; server location alone does not settle transfers. Relevant breaches need a prompt notification assessment, including the 72-hour rule. [EDPB territorial scope](https://www.edpb.europa.eu/documents/guideline/guidelines-32018-on-the-territorial-scope-of-the-gdpr-article-3-version-adopted_en), [small-business guide](https://www.edpb.europa.eu/sme_en), [security guidance](https://www.edpb.europa.eu/sme/be-compliant/secure-personal-data_en), [breach guidance](https://www.edpb.europa.eu/sme/assess-the-risks/data-breaches_en) and [transfer rules](https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/rules-international-data-transfers_en)

GDPR Article 9: the site does not collect health data, but a visitor may type a personal health question into "Ask AI", and pattern recognition is best-effort. Before "Ask AI" is operated by a named operator, an Article 9(2) condition such as explicit consent, or a DPIA recording why the residual risk is acceptable, is required; otherwise the feature can be switched off while the in-browser guide keeps working.

ePrivacy: the reading list and editor login cookies are strictly necessary for requested services, and "Ask AI" sends no cookies. Before any analytics or advertising, prior consent with real pre-consent blocking, equally easy refusal and withdrawal are required. [EU online privacy guidance](https://europa.eu/youreurope/business/growing/digitalising/online-privacy/index_en.htm)

Commission guidance states that AI Act Article 50 transparency duties apply from 2 August 2026. "Ask AI" discloses itself before anything is sent, labels every answer and the artwork is labelled AI-generated; AI-drafted articles stay unpublished until human editorial review. [Commission AI transparency guidance](https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations)

The Digital Services Act does not apply while the site hosts no third-party content. The European Accessibility Act covers listed services such as e-commerce, not an informational site without sales. The MDR does not apply by intended purpose: the tools make no diagnostic or treatment claims, but a disclaimer alone does not decide qualification, and patient-specific clinical use requires a qualification and classification decision first. [MDCG software guidance](https://health.ec.europa.eu/latest-updates/update-mdcg-2019-11-rev1-qualification-and-classification-software-regulation-eu-2017745-and-2025-06-17_en) and [EU accessibility guidance](https://europa.eu/youreurope/business/selling-in-eu/selling-goods-services/accessibility/index_en.htm)

## 17. United States: health, privacy and publication

HIPAA does not apply today: the site is neither a covered entity nor a business associate and handles no protected health information; a future client relationship involving PHI would change that. TLS, a plugin or a privacy page does not establish HIPAA compliance. [HHS covered-entity guidance](https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html)

FTC Act Section 5 prohibits deceptive claims, which is why tools are never described as validated, cleared or clinically accurate. The FTC Health Breach Notification Rule can cover non-HIPAA personal-health-record vendors and must be assessed before connecting data sources or retaining identifiable health records. [FTC health-breach guidance](https://www.ftc.gov/business-guidance/resources/complying-ftcs-health-breach-notification-rule-0)

State consumer-health laws, such as Washington's My Health My Data framework, can apply before collecting or inferring identifiable health interests; California CCPA applicability depends on business thresholds and processing facts. [Washington guidance](https://www.atg.wa.gov/protecting-washingtonians-personal-health-data-and-privacy) and [CCPA guidance](https://oag.ca.gov/privacy/ccpa)

COPPA is not applicable while the site is general-audience with no accounts or age collection. Affiliate or endorsement relationships require clear contextual disclosure, and fabricated reviews, testing or credentials must never be used. [FTC COPPA guidance](https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions), [endorsement guidance](https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking) and [review-rule guidance](https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers)

ADA obligations depend on entity and context; WCAG 2.2 AA is the engineering target. FDA clinical-decision-support guidance is relevant before any patient-specific decision support; the tools have no exemption or clearance determination. [FDA clinical decision support](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software) and [DOJ web accessibility](https://www.ada.gov/resources/web-guidance/)

The [compliance register](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/legal/COMPLIANCE-REGISTER.md) adds CAN-SPAM (once a commercial newsletter exists: sender identification, a physical address and unsubscribes honoured within 10 business days), DMCA §512 (a registered designated agent before user uploads are hosted; a takedown process is documented), UK GDPR and the Data Protection Act 2018 (GDPR-equivalent duties, an ICO fee assessment and UK transfer mechanisms where the operator is UK-established or targets the UK), and Bangladesh's Personal Data Protection Act 2026, reported to replace the 2025 Ordinance with phased implementation through 2027 (not verified against the official gazette; local counsel review is required before relying on it). The September research could not retrieve the GDPR text directly because of browser verification, and claims no complete review of every US state or EU Member State.

## 18. Commercial feature activation gates

Real publication requires claim verification, source and media rights, truthful authorship, conflict disclosure and an editorial approval record; medical authority must not be invented to fill a template. Eligible-only indexing supports, but does not replace, editorial review.

Before analytics or advertising is enabled, a data-flow map, consent decision, tested refusal and withdrawal, truthful notices and provider review are required. Before checkout is enabled, consumer-information, cancellation, pricing, tax and country-specific requirements are reviewed. Affiliate links require an actual relationship and contextual disclosure; newsletters require a real operator, a permission basis, unsubscribe, suppression and retention handling.

Before public accounts are enabled, authorization tests, protected recovery, abuse controls, deletion/export procedures and retention are required. Health information requires regulatory qualification, a processing basis, contracts, a risk assessment, access controls and a breach procedure. Generative AI features require role and disclosure analysis, provider configuration and safeguards against health-data transfer or training use; "Ask AI" applies the provider configuration and safeguards described in sections 13 and 15.

These collection and monetisation features are disabled, and no placeholder policy is presented as proof that a business is legally operational. The [legal pack](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/legal/README.md) supports these gates with a medical disclaimer, a cookie and storage inventory, a service-provider register, an AI-transparency statement, an accessibility statement, an editorial and copyright policy, launch templates for a privacy policy and terms of use, and the law-applicability assessment. None of it is legal advice.

## 19. Accessibility and resilient interaction

The implementation includes keyboard navigation, visible focus, focus restoration in the search dialog, a skip link, responsive navigation, readable fallback states and reduced-motion handling. Hidden duplicate image links are out of the tab order, and long imported URLs wrap within narrow columns.

Browser tests exercised these behaviours, including stacked review links and mobile navigation. They are engineering evidence, not a full screen-reader, physical-device, cross-browser or WCAG conformance assessment.

The [accessibility statement](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/legal/ACCESSIBILITY.md) targets WCAG 2.2 Level AA, makes no conformance claim and lists known limitations, including unaudited alternative text and contrast in imported articles.

## 20. Capacity target: 10k–1M concurrent readers

Measured results (3 December 2026, temporary cloud VMs, origin components only): cached pages ≈1,390 req/s at the production gateway limit of 0.5 CPU and ≈6,000 req/s at 2 CPUs; uncached PHP 3.7–4.3 req/s per web CPU. Cloudflare, Caddy and internet latency were not represented, so these are origin figures, not public-path capacity. A cached page costs the origin almost nothing; an uncached one costs about a quarter of a second of a PHP worker, which is why the gateway limits cache-bypassing requests.

Concurrent readers differ from requests per second, database sessions and video streams. A credible claim must define geography, browsing interval, page mix, cache hit ratio, media bytes, cold starts and arrival pattern. The example model (30-second page interval, eight requests per page, 99% edge hit ratio, 500 kB per page view) implies, at one million readers, about 266,667 edge requests/second, 2,667 origin requests/second and 133.3 Gbit/second at the edge; these are calculations, not observed capacity, and exclude the hero film.

The single-origin site has not been shown to serve 10,000, 100,000 or one million concurrent readers. No high-load test was aimed at the shared production server; provider limits, bandwidth terms and costs are reviewed before any large test. The earlier loopback smoke (40/40 cache hits, about 67.91 req/s, p95 about 9.75 ms) remains a bounded tooling check, not capacity.

## 21. Staged scale architecture and qualification

The staged design reaches 1M+ concurrent readers by keeping anonymous readers away from PHP. Stage 1: edge caching of anonymous HTML with an origin shield. Stage 2: stateless web nodes with a managed database and object cache, and a separate editing origin. Stage 3: static pre-rendering of public pages to the CDN, with Elementor remaining the authoring system. This is a design, not a deployed capability.

Each stage requires a staging load test before any claim: cold and warm caches, purges, bursts, sustained traffic, media, bots and failure under load (for example losing a node, failing the database primary or rolling back a bad release), recording release identity, duration, geography, request mix, errors, latency percentiles, headroom and dropped generator iterations. A script or diagram is not a passing result. [k6 threshold guidance](https://grafana.com/docs/k6/latest/using-k6/thresholds/)

The September edition described the same path in four steps: a measured baseline; CDN HTML or static publication; redundant origins with database replication, noting that copying containers does not replicate state; and gradual production-representative qualification. Today's Stage 0 baseline, a single origin behind Cloudflare with an origin cache and anonymous limits, is measured (section 20).

## 22. Availability target: 99% and recovery objectives

The objective is 99% monthly availability for public pages. An external probe every 15 minutes requires valid TLS, HTTP 200, the expected page marker and exactly one HSTS header; a 30-day report computes the success ratio and shows monitoring gaps separately, so missing samples never count as uptime. 1% of 30 days is 432 minutes. The objective is not a contractual SLA, and no achieved figure is claimed. Editing availability, publication freshness and "Ask AI" availability are separate indicators. [Google SRE guidance](https://sre.google/workbook/implementing-slos/)

The error-budget policy: under 50% of the budget used, normal releases; 50–75%, each release needs a written rollback plan; 75–100%, only reliability and security fixes ship; beyond 100%, a release freeze until an incident review is written, and the miss is published. Details are in the [service levels](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/SERVICE-LEVELS.md) and [scalability and reliability](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/SCALABILITY-AND-RELIABILITY.md) documents.

The [incident response plan](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/INCIDENT-RESPONSE.md) defines four severities, with SEV-1 incidents (site down, tampered content or suspected personal-data breach) acknowledged within one hour, a breach decision tree and a review template.

## 23. Backup, restoration and rollback evidence

Daily backups dump the database and archive content, verify them and copy them off-server with checksum verification (first run 28 s, copy 124 s), keeping 7 daily, 4 weekly and 3 monthly copies. RPO ≤ 24 h by design. An isolated restore drill rebuilt 68 pages and 156 layouts with 0 invalid.

The September restoration took a snapshot with authoring writes stopped and restored it on a separate runtime: 68 published pages and 156 valid layouts, with public interactions, film, MFA and the editor working before activation. Database readiness requires an authenticated TCP query, because a process ping passed during a socket-only initialisation phase, and transformed exports use connection-scoped SQL compatibility rather than relaxed global modes. Recovering content and rolling back routing are distinct operations.

The [backup and disaster-recovery plan](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/BACKUP-AND-DISASTER-RECOVERY.md) proposes recovery objectives: a broken deploy within 30 minutes by release rollback; database corruption within 4 hours and host loss within 24 hours from a backup no older than 24 hours; a CDN/DNS misconfiguration within 1 hour. They become commitments only after two consecutive timed drills meet them.

## 24. Verification, security scanning and limitations

On 4 December 2026, twelve offline suites passed 427+ checks from one command, including a 50-check PHP behaviour suite for the AI endpoint. Coverage was 65% for the V1 toolkit (floor 55%) and 55% for all measured Python (floor 54%), with the total floor only allowed to rise. CI is green; gitleaks, bandit and semgrep run in pre-commit and CI. An independent security review of the AI answers was completed before release with all findings fixed, and on the final code, a fresh held-out AI set scored 22/22 page answers, 10/10 uncovered questions, 12/12 medical refusals and 8/8 injection attempts; 7 of 8 emergencies were recognised as emergencies, and the eighth was stopped before any AI call by the medical check, whose reply also names 911/112/988.

On 24 September 2026, an offline rerun passed 316 checks (11 native, seven frontend, five tool-calculation, 11 static-export, one admin-header and 281 retained automation checks), with scoped Ruff, Mypy, Bandit and Gitleaks passing; the retained AskMe test failed and was not counted, and two runtime-dependent suites were not run. The 14 September verification included the native suite (11 tests), Semgrep general and PHP packs with no findings, a 178-file Gitleaks scan and a clean 43-commit history scan.

Static analysis and passing checks reduce risk; they do not prove that vulnerabilities are absent. Real HTTP, browser and editor checks complement code tests, and independent review corrected deployment, importer, metadata and workflow defects before acceptance.

## 25. Retained automation and optional publication tooling

The repository retains customer-schema validation, deterministic planning and dry runs, structural Elementor parsing, content and media orchestration, a centralised WordPress client, an authenticated legacy REST bridge and a static exporter. These are separate from the native reader path and must be revalidated before reuse.

The automation sequence is configuration → validation → reviewable plan → authenticated narrow mutation → readback → publication artefact → verification. Structural matching fails on ambiguity rather than picking an arbitrary widget, and decisive fields are read back after writes. The legacy bridge's application authentication conflicts with the native runtime's disabled application passwords, so old workflows are never enabled merely because their files exist.

The 24 September review recorded that a legacy static snapshot exposed the retained AskMe route; the native site never called it. On 3 December 2026 the AskMe Worker source, its deploy job and the Pages publishing wrappers with machine-specific paths were retired from the repository.

## 26. Developer handoff and configuration audit

Start with wordpress-native/README.md, ACCEPTANCE.md, the typed environment loader, the publication and delivery policies and the native builder. Trace one page from maintained source into Elementor data, through the plugin, gateway and browser, then exercise an editor save/restore and inspect metadata and cache behaviour. Run every offline suite with one command after any change.

Use local-first drift checks for every production change; keep credentials out of code, fixtures, logs and documentation; never reimport a frozen layout over newer editor changes. Configuration regression tests reject credential material and provider identifiers in the runtime; environment examples hold safe values only.

## 27. Client ownership and acceptance

The client owns legal identity, approved copy, media rights, editorial verification, intended clinical or commercial use and the decision to activate collection or monetisation. Developers own faithful implementation, permission boundaries, test evidence, recovery and truthful reporting of limitations.

Acceptance review compares the preserved original design with the public native site, the brain hero and scroll, desktop and mobile spacing, header and footer templates, ACF metadata, library search, the site guide, saved items and all six tools. Engineering checks passed for the recorded releases; aesthetic approval is the owner's decision, and search ranking, legal compliance, clinical validity, sustained concurrency and long-term uptime are not claimed.

## 28. Operating roadmap and change control

Change control: the roadmap is updated in the same pull request that completes or changes a milestone; a milestone is complete only when its exit criteria have evidence; a changed workload, business model or data flow reopens security, privacy and capacity assumptions; and a planned item never becomes a claim without evidence. Additional infrastructure or paid services require explicit cost approval.

Completed milestones: the native Elementor Free foundation with MFA, attack-surface reduction, CSP, origin cache, tested restore and release parity (September 2026); the public documentation and legal pack (24 September); and, by 4 December 2026, CI activation with SHA-pinned actions, the code-hygiene fixes, the HSTS and CSP fixes, gateway abuse limits, daily backups with a verified off-server copy, the origin load measurement, the deterministic site guide, "Ask AI", the privacy-page address fix and the retirement of legacy surfaces from the repository.

Planned work is described in the public [roadmap](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/ROADMAP.md).

## 29. Reference material and maintenance entry points

The repository's native verification record, US/EU research report, law-applicability assessment and capacity/availability documents hold the supporting evidence; configuration files hold the executable assumptions, and test results identify what was exercised. This overview is a scrubbed derivative of the private project record.

Primary references include [WordPress hardening](https://developer.wordpress.org/advanced-administration/security/hardening/), [WordPress performance](https://developer.wordpress.org/advanced-administration/performance/optimization/), [NGINX request limiting](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html), [Google structured-data guidance](https://developers.google.com/search/docs/appearance/structured-data/article) and the regulator sources above. Research and release checks are time-bound; refresh them before a materially different launch.

The [documentation index](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/README.md) links every current document, including the [architecture](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/ARCHITECTURE.md), [scalability and reliability](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/SCALABILITY-AND-RELIABILITY.md), [service levels](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/SERVICE-LEVELS.md), [operations runbook](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/OPERATIONS-RUNBOOK.md), [backup and disaster recovery](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/BACKUP-AND-DISASTER-RECOVERY.md), [incident response](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/INCIDENT-RESPONSE.md), [threat model](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/THREAT-MODEL.md), [security policy](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/SECURITY.md) (private vulnerability reporting), [legal pack](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/legal/README.md), [roadmap](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/ROADMAP.md) and [development guide](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/docs/DEVELOPMENT.md). History is kept in the [changelog](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/CHANGELOG.md) and [defect log](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/DEFECT-LOG.md); contribution and support routes are in [CONTRIBUTING.md](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/CONTRIBUTING.md) and [SUPPORT.md](https://github.com/Zahidulislam2222/healthcodeanalysis/blob/main/SUPPORT.md).

────────────────────────

HealthCode Analysis · Public technical overview · Edition verified 4 December 2026. Earlier editions: 14 September, 24 September and 14 October 2026. Developed by Zahidul Islam.
