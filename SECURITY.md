# Security and responsible use

CareerLint v0.4 is a local portfolio application. Default startup binds to loopback; do not make demo/development mode reachable from other hosts. Demo mode allows guest use of personal Groq keys and local Ollama, but disables shared inference. Production mode requires verified cloud accounts, Redis and Turnstile; real SMTP delivery is needed for verification. Do not treat this configuration scaffold as a public-deployment security audit.

Never commit `.env`, database files, model downloads, private CVs, credentials or exports. Credentials should be supplied through local environment configuration. Rotate any accidentally committed secret at its provider immediately; deleting a file from the latest commit alone does not remove it from Git history.

Accounts use scrypt hashing, hashed expiring session tokens, HTTP-only cookies and server-side administrative authorization. AI limits are enforced server-side. Contact filtering and unsupported-number checks are best effort; generated content can still be inaccurate or disclose other personal details. Provider terms should be reviewed before external AI use. Local browser storage is not encrypted or account-isolated.

Before public deployment: add password recovery and deletion, isolated document parsing and upload controls, security and accessibility review, trusted proxy configuration, TLS, backups, observability and abuse response. Validate real email, Redis, CAPTCHA and AI providers. Use provider-side spending limits where possible.

For a vulnerability, contact the repository maintainer privately rather than publishing credentials, exploit details or user documents in a public issue. Report affected version, reproduction steps and impact.

### Hosted portfolio mode
Use `CAREERLINT_MODE=hosted` and a single worker behind HTTPS. The public demo blocks authentication, admin and all AI endpoints. Its per-process limits are not distributed and are not a substitute for upstream abuse protection or sandboxed document processing. Do not configure private credentials on this instance.
