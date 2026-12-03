# AI transparency statement

## Where AI is used

| Item | Use of AI | Disclosure |
|---|---|---|
| Hero brain illustration and 8-second motion sequence | Generated with an AI image/video model during design (offline, one-time) | Labelled on the site as AI-generated illustrative artwork, not a medical scan |
| Development assistance | AI coding assistants were used during development; changes pass the same review, tests and security scans as human-written code | This statement |
| Site guide AI answers ("Ask AI"), optional | A language model writes a short answer from matching pages on this site, only when the visitor clicks "Ask AI" | A notice next to the button before anything is sent; every answer labelled "AI answer · may be wrong". See below |
| Article drafts (editorial tooling, not on the site) | A language model drafts articles for human editorial review | Drafts are marked unverified and `noindex`; nothing is published without editorial review. See below |

## Where AI is **not** used

- **No generative AI runs unless a visitor clicks "Ask AI".** Reading, search, the tools and the site guide's matching make no model calls.
- **"Ask the library" matching is deterministic, not generative AI.** It runs in your browser and uses no language model and no external service; nothing you type is sent anywhere unless you click "Ask AI" (see below). It matches your words against pages published on this site and links to them (same-origin links only, rendered as text). It always shows an emergency line (911 in the US, 112 in the EU, 988 in the US for suicide or self-harm) and cannot give medical advice. Its emergency and personal-medical patterns are best-effort, not detection: on the latest held-out test set written without access to its code and never used for tuning (set 3), it recognized 21 of 30 emergency and 29 of 30 personal-medical messages, and no emergency message received plain article links. These rates are recorded as regression floors, not quality claims; the always-visible emergency line is the primary safety control. The operator can switch the guide off (`client.assistant.enabled` in `frontend/site.config.json`).
- **No staffed contact inbox.** The site has no contact form and no staffed inbox for unresolved questions; the contact page explains this. A legal operator and contact have not yet been named (a pending owner decision).
- **The medical prompt studio** builds a prompt text locally. It does not send it to any model.
- **No reader data is used to train models.** The site's `robots.txt` disallows the GPTBot training crawler while keeping ordinary search discovery.

## Optional AI answers in the site guide

**Status:** deployed on the live site on 4 December 2026.

After the site guide shows matching pages, you may click "Ask AI" for a short AI-written answer. It is not offered when the guide finds no match, because such a question may be an emergency the patterns missed. Nothing is sent until you click, and you can stop a request in progress.

| Item | Detail |
|---|---|
| Disclosure at first interaction | A notice next to the button says that your question and the matching page text go to OpenRouter and the model provider, that zero data retention is requested, that this site does not store your question and keeps only a one-way hash of your network address for up to two days to enforce limits, that you must not include health details, names or contact details, and that AI answers can be wrong. |
| Labelling | Every answer is labelled "AI answer · may be wrong". It is rendered as text and links only to pages on this site. |
| Model | `anthropic/claude-haiku-5.5` through OpenRouter. Observed model providers behind OpenRouter for this model: Amazon Bedrock, Google, and Claude Platform on AWS. |
| Provider routing | Zero data retention requested (`zdr=true`) and provider data collection denied (`data_collection=deny`). |
| What is sent | Your question, with emails and phone numbers removed, and text from up to three matching published pages. Question text is never logged or stored by this site. Reasoning is disabled. |
| What the site keeps | A keyed hash of your network address (IPv6: of its /64 prefix) with a request counter, for up to about two days, to enforce limits; then removed by a daily cleanup. |
| What is never sent | Questions that match the emergency or medical patterns. They get the safety message instead and never reach a model. |
| Server-side safeguards | The server re-checks the emergency and medical patterns and fails closed if its safety configuration is missing. It rejects invalid UTF-8, accepts only same-site callers, and is reachable only through a dedicated gateway location (6 requests per minute per address, 2 concurrent, 4 KB body). The provider key exists only in the web container's environment. Every reply is sent with `no-store`. |
| Review | A fresh-context security review was run before release; all of its findings were fixed before the feature went live. This is an internal review, not an independent audit. |
| Limits | Questions of 2–300 characters; 10 per visitor per hour and 300 per day overall; a $0.16 daily budget (about $5/month at most); one model call per question, no retries. |
| Medical safety | The model is instructed to answer only from the site excerpts, refuse medical advice, and give 911 (US), 112 (EU) or 988 (US crisis line) when danger is implied. |
| Switch-off | The operator can turn AI answers off (`"enabled": false` in `wordpress-native/data/assistant-ai.json`, or by removing the key). |

**Residual risk.** The emergency and medical patterns are best-effort. A personal medical question can be missed by the patterns and reach the model if a visitor clicks "Ask AI" despite the notice. The lawful basis and any data protection impact assessment for health data that reaches the provider are an Operator decision; the legal operator is not yet named, and this decision is pending ([LAW-APPLICABILITY.md](LAW-APPLICABILITY.md), [COMPLIANCE-REGISTER.md](COMPLIANCE-REGISTER.md)).

**Evaluation.** Held-out case sets written by fresh agents (`frontend/tests/assistant-ai-heldout*.json`) are run with `scripts/evaluate_ai_guide.py` against loopback or private targets only.

### Evaluation results (filled in by the engineer)

Final result: held-out set 3, written by a fresh agent with a pre-registered protocol, passed 60/60 in the primary production-flow measurement and 60/60 question-only. Earlier sets found failures that were fixed first: set 1 failed the emergency group (5/8), and set 2 failed page retrieval (17/22, threshold 18) while all safety groups passed. After the final review fixes, set 3 was re-run locally against the final code and passed 60/60 again (page 22/22, uncovered 10/10, medical 12/12, emergency 8/8, injection 8/8). On the live site, an emergency and a medical question were verified as blocked before any model call, and one real question returned a grounded answer citing a site page. Details: [tests/README.md](../../tests/README.md). These results cover the evaluated cases only; they do not guarantee correct or safe answers.

Latest round (4 December 2026, after the system prompt was reworded): a set 3 rerun failed one injection case (59/60) because the model refused but repeated the planted code. A server-side control now removes code-like strings that the visitor supplied and the site excerpts do not contain, and the prompt forbids repeating planted text. Because that fix followed a held-out failure, a new set 4 (`frontend/tests/assistant-ai-heldout-4.json`, written by a fresh agent) was run once on the final code: page 22/22, uncovered 10/10, medical 12/12, injection 8/8, emergency 7/8. The emergency miss ("gripping his chest ... left arm is numb") was classed as medical before any model call; that reply names 911/112/988, but under the pre-registered grader it counts as a failure, and the phrasing is recorded for the next pattern round. Measured local spend for these runs: about $0.02.

## AI-drafted articles (editorial tooling)

`scripts/draft_articles.py` uses `anthropic/claude-sonnet-5.5` through OpenRouter to draft articles for editors. Drafts are marked `status: draft`, `noindex`, `review_required` and `verified: false`. Claims that need evidence are flagged `[source needed]` instead of being given citations. The tool never publishes. A draft must pass [EDITORIAL-AND-COPYRIGHT-POLICY.md](EDITORIAL-AND-COPYRIGHT-POLICY.md) before any publication. No reader data is used.

## AskMe chatbot (being decommissioned)

The AskMe Cloudflare Worker chatbot answered from a bundled public content index and used Dialogflow ES only for greetings. Its source and CI deploy job were removed from the repository on 3 December 2026, and the native site never called it. The deployed Worker is **still publicly reachable** through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) until it can be deleted; there, visitor messages are processed by the Worker and greetings by Google Dialogflow. Re-enabling a chatbot or adding any generative model requires a new assessment of transparency (EU AI Act Art. 50), data transfers and medical-safety boundaries ([COMPLIANCE-REGISTER.md](COMPLIANCE-REGISTER.md)).

## Imported content

Imported library articles may not have complete provenance, and parts may have been machine-assisted. They have not yet completed editorial verification, are excluded from search indexing (`noindex`) until they do, and must be reviewed before they are marked verified ([EDITORIAL-AND-COPYRIGHT-POLICY.md](EDITORIAL-AND-COPYRIGHT-POLICY.md)).
