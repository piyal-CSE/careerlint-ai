# Architecture and configuration

```mermaid
flowchart TD
    UI[Browser workspace] --> API[FastAPI]
    UI --> LS[Browser localStorage]
    API --> PARSE[PDF DOCX TXT import]
    API --> MATCH[Rules vocabulary and optional embeddings]
    API --> EXPORT[PDF DOCX TXT generation]
    API --> AUTH[Account sessions and verification]
    API --> AI[AI gateway]
    AUTH --> DB[SQLite account metadata]
    AI --> CHECK[Consent privacy filtering and quota reservation]
    CHECK --> DB
    CHECK --> REDIS[Optional Redis / required in public mode]
    CHECK --> GROQ[Groq cloud]
    CHECK --> OLLAMA[Local Ollama]
    AI --> FLAGS[Heuristic claim checks and editable output]
```

## Main modules

| File | Responsibility |
| --- | --- |
| `app.py` | FastAPI routes, scoring, export, security middleware |
| `importer.py` | PDF/DOCX extraction and heading detection |
| `upgrade.py` | Template definitions and alias-aware similarity |
| `gateway.py` | Operating mode, accounts, verification, quotas, provider gateway and administration |
| `embeddings.py` | Optional local sentence embedding comparison |
| `static/` | Responsive frontend, editor, analysis, tracker and account settings |
| `run.py` | Local launcher, optional environment loading and production configuration checks |

## API reference

Use `/docs` for the actual request schemas and interactive testing. AI requests can consume quota; do not test with private data unless you understand the selected provider.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/templates` | Template identifiers |
| POST | `/api/parse` | Multipart document extraction |
| POST | `/api/analyse` | Job alignment estimate |
| POST | `/api/export/{fmt}` | PDF, DOCX or TXT export |
| POST | `/api/github` | Public repository metadata |
| GET | `/api/account` | Mode, session, provider availability and quota |
| POST | `/api/auth/register`, `/api/auth/resend`, `/api/auth/verify` | Account and verification operations |
| POST | `/api/auth/login`, `/api/auth/logout` | Session operations |
| POST | `/api/ai` | Approved AI writing task |
| GET | `/api/admin` | Administrator usage summary |
| POST | `/api/admin/switch` | Enable or disable new AI generations |

## Scoring and quotas

The ATS estimate combines keyword overlap (40%), recognised skill overlap (40%) and basic text structure (20%). Unavailable metrics are excluded and weights renormalised. The skill dictionary is limited and primarily English/technical. Alias similarity and optional neural similarity are supplementary; neither establishes actual qualifications or employer ATS results.

Shared inference costs 1 credit for rewrite, 2 for summary, 3 for cover letter and 4 for review. Verified users receive 5 credits/day and 50/month (UTC windows). All providers are limited to 2 requests per minute per identity, 10 per minute per IP and one in-flight generation per identity. Default global shared reservation is 150,000 tokens/day, 6,000/minute and 900 requests/day. Reservations are estimates, not exact tokenisation. Upstream failures retain reserved quota; no automatic retry. SQLite uses transactional quota reservations; Redis uses atomic Lua reservation. Shared AI is disabled in demo mode. BYOK and Ollama do not consume shared credits. The emergency switch blocks new AI requests, not already-running inference.

## Optional local neural model

Install `requirements-embeddings.txt` inside the same virtual environment. Obtain a compatible Sentence Transformers model (e.g. `sentence-transformers/all-MiniLM-L6-v2`) from its official model repository and save the complete model locally. Set `CAREERLINT_EMBEDDING_PATH` to that directory in `.env`. Loading uses local files only and does not trust remote model code. If not configured, alias-based similarity remains available. Check the model license separately.

## Deployment prerequisites

See `.env.example` for the exact variable names. Development and demo are intended for loopback only. Production needs the `CAREERLINT_ORIGIN` exact HTTPS URL, authenticated Redis service, SMTP settings, Cloudflare Turnstile keys and hostname, and admin email. Shared Groq key is optional if shared AI will not be offered. The launcher validates these configuration fields but cannot certify external services. Use a properly configured reverse proxy, HTTPS, trusted forwarding settings and request/body size limits. Public mode uses Redis and fails closed when quota services fail. Run a single instance with persistent SQLite or migrate to a production database before scaling. Do not rely on local host-header checking as a network firewall.
