# Service providers (sub-processors)

Providers that can process personal data (mainly connection metadata) when the live site is used. **Last reviewed:** 4 December 2026.

| Provider | Service | Data involved | Used by the live reader path? |
|---|---|---|---|
| Cloudflare, Inc. | CDN, TLS termination, DDoS protection, DNS | IP address, request headers, URLs, security signals | **Yes** |
| `[HOSTING PROVIDER — operator to name]` | Virtual server hosting the origin, database and backups | Server logs (IP address, requests), editor account data, content | **Yes** |
| GitHub, Inc. | Source-code hosting | Contributor data only; no reader data | No |
| Cloudflare Workers | Runtime for the AskMe chatbot (source removed 3 December 2026; deployed Worker pending deletion by the owner) | Chat text submitted to the Worker | Never by the native site; **yes** for visitors of the legacy pages.dev snapshot until it is deleted |
| Google (Dialogflow ES) | Greeting/chit-chat intent detection for the AskMe chatbot (pending deletion) | Chat text classified as greetings/chit-chat | Never by the native site; **yes** for visitors of the legacy pages.dev snapshot until it is deleted |
| OpenRouter | Routing of "Ask AI" requests to a model provider (site guide AI answers; live since 4 December 2026) | The visitor's question (emails and phone numbers removed) and matching published page text; zero data retention requested | **Only when a visitor clicks "Ask AI"** |
| Model providers behind OpenRouter (observed for this model: Amazon Bedrock, Google, Claude Platform on AWS) | Running the language model that writes the answer | Same as OpenRouter; provider data collection denied in routing | **Only when a visitor clicks "Ask AI"** |

The native site's "Ask the library" matching runs in the visitor's browser and uses no service provider. Only the optional "Ask AI" button involves OpenRouter and the model providers above. The set of providers OpenRouter routes to can change; re-check it before relying on this list.

## Notes for the operator

- A real privacy policy must **name** the hosting provider and state where data is processed. International transfers need a documented mechanism where GDPR or UK GDPR applies.
- Enter a data processing agreement with each provider that processes personal data on your behalf (GDPR Art. 28).
- Adding any provider (analytics, email, payments, AI models) requires updating this list, the privacy policy and [COOKIES-AND-STORAGE.md](COOKIES-AND-STORAGE.md) **before** the feature goes live.
