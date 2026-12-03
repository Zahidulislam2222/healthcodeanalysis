# AI transparency statement

## Where AI is used

| Item | Use of AI | Disclosure |
|---|---|---|
| Hero brain illustration and 8-second motion sequence | Generated with an AI image/video model during design (offline, one-time) | Labelled on the site as AI-generated illustrative artwork, not a medical scan |
| Development assistance | AI coding assistants were used during development; changes pass the same review, tests and security scans as human-written code | This statement |

## Where AI is **not** used

- **No generative AI runs when readers use the site.** There are no per-visitor model calls.
- **"Ask the library" is a deterministic site guide, not generative AI.** It runs in your browser and uses no language model and no external service; nothing you type is sent anywhere. It matches your words against pages published on this site and links to them (same-origin links only, rendered as text). It always shows an emergency line (911 in the US, 112 in the EU, 988 in the US for suicide or self-harm) and cannot give medical advice. Its emergency and personal-medical patterns are best-effort, not detection: on a held-out test set written without access to its code, the first run recognized 20 of 30 emergency and 22 of 30 personal-medical messages. These rates are recorded as regression floors, not quality claims. The operator can switch the guide off (`client.assistant.enabled` in `frontend/site.config.json`).
- **No staffed contact inbox.** This demonstration has no staffed inbox for unresolved questions; the contact page explains this.
- **The medical prompt studio** builds a prompt text locally. It does not send it to any model.
- **No reader data is used to train models.** The site's `robots.txt` disallows the GPTBot training crawler while keeping ordinary search discovery.

## AskMe chatbot (being decommissioned)

The AskMe Cloudflare Worker chatbot answered from a bundled public content index and used Dialogflow ES only for greetings. Its source and CI deploy job were removed from the repository on 3 December 2026, and the native site never called it. The deployed Worker is **still publicly reachable** through the legacy `healthcodeanalysis.pages.dev` snapshot (`/askme-proxy`) until it can be deleted; there, visitor messages are processed by the Worker and greetings by Google Dialogflow. Re-enabling a chatbot or adding any generative model requires a new assessment of transparency (EU AI Act Art. 50), data transfers and medical-safety boundaries ([COMPLIANCE-REGISTER.md](COMPLIANCE-REGISTER.md)).

## Imported content

Imported demonstration articles may not have complete provenance, and parts may have been machine-assisted. They are unverified, excluded from indexing, and must be reviewed before real publication ([EDITORIAL-AND-COPYRIGHT-POLICY.md](EDITORIAL-AND-COPYRIGHT-POLICY.md)).
