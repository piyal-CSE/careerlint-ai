# CareerLint v0.3 — AI and security upgrade

This release extends v0.2 in place. All twelve templates and existing local tools remain available without an account. See README.md for their original documentation; the AI instructions in this file supersede v0.2 instructions.

## Windows quick start

Extract to a new folder, stop the old server, then double-click `start-windows.bat`. Open http://127.0.0.1:8000. Browser drafts from v0.2 remain at the same origin; export important drafts first. The new server stores accounts, hashed sessions, quota counters and usage metadata in a private SQLite file outside the static directory. Do not commit that database.

### Local Ollama (no paid API)

Install Ollama, run `ollama pull qwen2.5:7b`, and ensure its service is running. In Account & AI choose Ollama, enter the installed model name, click Apply provider. Then use the AI buttons in Resume studio, ATS analysis or Cover letters. No account is needed for local Ollama. This uses the server's loopback Ollama, not a remote visitor's device. Local limits still apply (2 requests per minute and one in flight per identity). Model downloads and hardware are your responsibility.

### Shared Groq

Create a key at https://console.groq.com/keys. In PowerShell, from the project directory:

```powershell
$env:CAREERLINT_AI_KEY = 'YOUR_GROQ_KEY'
$env:CAREERLINT_AI_MODEL = 'openai/gpt-oss-20b'
$env:CAREERLINT_ADMIN_EMAIL = 'your-email@example.com'
.\start-windows.bat
```

Check that your provider account has access to the model. Register in Account & AI, retrieve the local verification code from the server terminal, verify and sign in. The local terminal code is a development convenience, not real email delivery. For real mail configure the SMTP settings in `.env.example`. The admin panel appears only for a verified account matching ADMIN_EMAIL. Do not share the local server or terminal. Select Shared cloud AI and apply.

### Bring your own key

Choose Groq · your own key in Account & AI, enter your key and optionally model, and apply. Keys are kept in page memory only, sent to the backend for the individual request, and not stored in the database. Refreshing or signing out clears the key. Verified account required. BYOK does not consume shared credits but is subject to user/IP request limits. No arbitrary user-supplied provider URLs are accepted.

### Optional local embeddings

Install `requirements-embeddings.txt` in the project's venv. Obtain a compatible Sentence Transformers model such as `sentence-transformers/all-MiniLM-L6-v2` from its official model repository and save the complete model locally. Set `CAREERLINT_EMBEDDING_PATH` to that directory before starting. The model loads on demand with local_files_only and trust_remote_code disabled. If absent or load fails, the original vocabulary similarity remains available; neural similarity is displayed as not configured. The neural estimate compares chunks and is separate from the original ATS score.

## Quotas and safety

Shared cloud AI costs 1 credit for rewrite, 2 for summary, 3 for letter, 4 for review. Each verified account receives 5 credits/day and 50/month (UTC fixed windows). 2 requests/minute per identity, 10/minute per IP, one concurrent generation per identity. Shared global defaults: 150,000 reserved tokens/day, 6,000/minute, 900 requests/day. Reservations use a conservative UTF-8 byte estimate plus output allowance, not exact provider tokenization. Failed upstream calls retain quota; no auto-retry. No credits are deducted for a rejected atomic reservation. In public mode Redis is required; an unavailable quota service fails closed. Local mode uses SQLite transactions if Redis is not configured. Redis Lua reservation is all-or-nothing; use a single Redis instance, not a sharded cluster. Fixed-window limits allow boundary bursts. Admin switch blocks new generation requests; it does not cancel already-running calls.

AI inputs use fixed task schemas, bounded lengths and fixed system instructions; there are no tools available to the model. Contact filtering is heuristic and does not guarantee anonymisation. Output checks flag new numbers, but do not prove truth or detect every invented claim. Users must review all drafts. Provider secrets are never deliberately logged. No resume text is stored in usage events. Basic non-AI features remain usable when AI is disabled.

## Public deployment checklist (not production-certified)

Configure the environment variables in `.env.example` in your hosting platform. Set PUBLIC=1, ORIGIN to your exact HTTPS origin, REDIS_URL to a private authenticated Redis service, SMTP credentials, TURNSTILE_SITEKEY, TURNSTILE_SECRET, TURNSTILE_HOSTNAME, ADMIN_EMAIL and shared Groq key. Do not expose the app directly without HTTPS. Configure trusted reverse proxy addresses correctly for accurate IP limits; never trust arbitrary forwarded IP headers. Configure proxy body limits and request limits on all endpoints, not only AI. Public mode disables Ollama, requires Redis and Turnstile on registration/login and SMTP for verification. Use a single backend instance with persistent SQLite storage; migration to PostgreSQL is future work. Accounts do not sync browser resume drafts. Add password recovery, resend verification, account deletion, moderation/abuse policy, email delivery monitoring, backups, privacy review, CSP and comprehensive penetration/accessibility testing before public launch. Free cloud quotas and terms may change; set provider-side spending limits where available.

To load an .env file explicitly install python-dotenv and launch `python -m uvicorn app:app --env-file .env --host 127.0.0.1 --port 8000`. `.env.example` is not loaded automatically.

## Tests

`python -m pip install pytest httpx` then `python -m pytest -q`. For live Redis integration set TEST_REDIS_URL to a disposable Redis instance and rerun. A skipped test means Redis was not tested. External AI, SMTP, Turnstile and model downloads are not exercised by the default suite; upstream AI output is mocked. Browser scripts are syntax checked, not end-to-end tested. The existing template tests export and reparse all 12 designs in PDF and DOCX. ATS scores are heuristic estimates, not employer-system rankings.
