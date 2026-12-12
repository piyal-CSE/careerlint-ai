# CareerLint AI

**A local-first, ATS-aware resume studio and job application workspace.**

[![Live Demo](https://img.shields.io/badge/Live_Demo-Try_CareerLint-2E7D32?style=flat-square)](https://careerlint-ai.onrender.com)
[![CI](https://github.com/piyal-CSE/careerlint-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/piyal-CSE/careerlint-ai/actions)
[![Version](https://img.shields.io/badge/Version-v0.1.5-blue)](https://github.com/piyal-CSE/careerlint-ai/releases/tag/v0.1.5)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

CareerLint combines resume editing, document parsing, explainable job alignment, optional generative AI and application management in a responsive web workspace. It runs on your computer without an account, cloud database or paid API. Built with Python, FastAPI and a lightweight custom HTML/CSS/JavaScript interface.

> Compatibility scores are heuristic estimates, not results from an employer's ATS, predictions of hiring decisions or guarantees of interviews. Missing keywords do not establish that a candidate lacks a skill.

## Live Demo

**[Launch CareerLint AI](https://careerlint-ai.onrender.com)** · [Open workspace directly](https://careerlint-ai.onrender.com/index.html#overview)

Try the resume studio, ATS analyser, templates and application tracker without installing anything. The hosted demo may take longer to load after inactivity. Generative AI and accounts are disabled in hosted mode; optional AI is available locally. Use fictional data in the public demo.

## Product Demonstration

Experience CareerLint AI in action - from resume creation and ATS analysis to template selection and job application tracking.

<p align="center">
  <a href="https://careerlint-ai.onrender.com">
    <img src="docs/screenshots/demo.gif" alt="CareerLint AI Product Demonstration" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://careerlint-ai.onrender.com"><strong>Try CareerLint AI for free →</strong></a>
</p>

## Product Showcase

### Landing Page

A responsive, modern landing page with light and dark themes.

![CareerLint Landing Page](docs/screenshots/landing.png)

### Application Dashboard

Manage resumes, analyse job requirements and access career tools from a single workspace.

![Dashboard](docs/screenshots/dashboard.png)

### Resume Studio

Edit resumes with live previews, structured sections, version history and multiple export formats.

![Resume Studio](docs/screenshots/resume-studio.png)

### ATS Analysis

Explainable compatibility estimates, keyword matching, skills-gap identification and document structure checks.

![ATS Analysis](docs/screenshots/ats-analysis.png)

<details>
<summary>Explore more application screenshots</summary>

### Template Gallery

![Templates](docs/screenshots/templates.png)

### Application Tracker

![Application Tracker](docs/screenshots/application-tracker.png)

### Account and AI Configuration

![AI Settings](docs/screenshots/ai-settings.png)

### Mobile Experience

<img src="docs/screenshots/landing-mobile.png" width="320" alt="Mobile landing page">

</details>


## Quick start

Requires Python 3.11+ and internet access for the initial dependency installation. Download the repository or clone it, then open its root folder.

**Windows:** double-click `start-windows.bat`, or run it from PowerShell.  
**macOS/Linux:** run `sh start.sh`.

Open **http://127.0.0.1:8000**. No registration, API key, SMTP, Redis or Node.js is needed for the core tools. Use **Try with example data** on the overview or **Use example** in ATS analysis. Stop the server with Ctrl+C. If the browser opens before startup finishes, refresh after the terminal shows the server listening.

Manual setup (Windows PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe run.py
```

On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead. The launcher loads an optional `.env` file; existing shell variables take precedence.

## Features

- Resume Studio with live preview, focus mode, structured section editing, autosave, undo/redo and versions.
- 12 single-column resume templates; PDF, DOCX and text export.
- PDF/DOCX/TXT import with editable extraction review and improved reading order.
- Explainable keyword, skills and formatting checks; job-description comparison and optional local neural similarity.
- Rule-based writing assistance and optional AI bullet rewriting, summaries, reviews and cover letters.
- Public GitHub repository metadata import, application tracker and analysis history.
- Optional accounts, terminal verification, server-side credits, atomic quota reservations and admin controls.
- Responsive light/dark design, quick navigation and local browser storage.

## Choose an operating mode

| Mode | Setup | AI access |
| --- | --- | --- |
| Demo (default) | No mandatory account or external services | Optional local Ollama or personal Groq key; shared cloud AI disabled |
| Development | Optional accounts; verification code in terminal unless SMTP configured | Local Ollama; verified account for shared or personal cloud AI |
| Hosted | Single-worker public demo with HTTPS origin | Disabled |
| Production (configuration scaffold) | HTTPS, Redis, SMTP, Turnstile and administrator configuration | Verified accounts and server-managed cloud quotas; Ollama disabled |

To switch modes, copy `.env.example` to `.env` and set `CAREERLINT_MODE=development`, or run `python run.py --mode development` using the project's Python environment. The legacy `CAREERLINT_PUBLIC=1` always forces production mode. Do not expose demo/development mode to the internet.

## Optional free AI setup

**Local Ollama:** install Ollama from https://ollama.com/, run `ollama pull qwen2.5:7b`, and keep its service running on the same machine as CareerLint. Open **Account & AI**, choose **Ollama**, enter the installed model and click **Apply provider**. Hardware and initial model download are required; no per-request API fee.

**Personal Groq key:** obtain a key at https://console.groq.com/keys, choose **Groq · your own key**, enter your key and optionally an available model, then apply. Demo mode does not require an account for this option. The key stays in page memory and is sent to the backend only for requested inference. It is lost on refresh. Free quotas and model availability depend on your provider account. Never commit a real key.

**Shared cloud AI:** switch to development mode and set `CAREERLINT_AI_KEY`, `CAREERLINT_AI_MODEL` and optionally `CAREERLINT_ADMIN_EMAIL` in `.env`. Restart, register using a password of 10–128 characters, copy the verification code from the terminal, verify and sign in. Select shared cloud AI. SMTP is optional locally. Account creation is not necessary for core tools. A verified account matching the configured admin email can access the usage dashboard.

The default UI selection is offline. Existing rule-based writing tools remain available without a model. Generative AI requires explicit processing consent. The application performs heuristic contact filtering and numerical-claim checks; these do not guarantee anonymisation or factual correctness.

**Optional embeddings:** see [architecture and configuration](docs/architecture.md). Model files are not bundled.

## Docker

```sh
docker compose up --build
```

Open http://127.0.0.1:8000. The Compose configuration binds the published port to loopback and stores account metadata in a named volume. It is intended for local demo use. Ollama on the host is not automatically accessible from inside the container, so use native installation for local Ollama. Docker configuration is provided but has not been executed in the release environment.

## Architecture and API

See [architecture and configuration](docs/architecture.md) for a system diagram, scoring model, API endpoints and optional dependencies. FastAPI provides interactive OpenAPI documentation at http://127.0.0.1:8000/docs and a schema at `/openapi.json`.

## Tests and CI

From the project environment:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

For live Redis tests, set `TEST_REDIS_URL` to a disposable Redis instance. JavaScript syntax checks can be run with `node --check static/app.js`, `node --check static/advanced.js`, and `node --check static/security.js`. Optional browser checks: install Chromium with `python -m playwright install chromium`, then run `python test_account_browser.py` and `python test_focus_browser.py`. The GitHub Actions workflow runs Python tests with Redis, checks JavaScript and builds the Docker image on pushes and pull requests. It does not deploy a public service. See [test results](TEST-RESULTS.txt) for checks actually completed before packaging.

## Privacy and limitations

Resumes, job descriptions, tracker entries and versions are stored in browser localStorage, not synced through an account. Export backups before clearing browser data or changing origin. SQLite contains account hashes, sessions, quota counters and usage metadata. Never publish the database, personal documents or `.env`. Scanned PDFs need OCR; complicated layouts can require manual correction. Imported documents reflow into the selected template instead of reproducing original page design. Preview and exported pagination may differ, and PDF font coverage is limited. AI factual checks are heuristic; all outputs require human review. Commercial ATS compatibility, accessibility and public deployment security have not been independently certified.

Read [SECURITY.md](SECURITY.md) before hosting. Production configuration is retained for future development, not a claim of SaaS readiness. See [CHANGELOG.md](CHANGELOG.md) and the [historical release notes](docs/history/) for prior versions. Screenshots are not bundled because browser navigation was blocked in the release environment. See [screenshot capture instructions](docs/screenshots/README.md) to generate them using fictional sample data.

## License

MIT — see [LICENSE](LICENSE). Third-party libraries and optional model weights have their own licenses and terms; they are not relicensed by this project.

## Public portfolio demo (v0.1.1)

The new `hosted` mode is intended for a single-worker, free Render instance. It exposes core resume tools without accounts, shared AI, personal API keys, Ollama, or SMTP. Local demo/development and production modes retain their previous behavior. Do not use the local modes for internet-facing deployment.

On Render, connect this repository (main), select Python and Free, build with `pip install -r requirements.txt`, and start with `python -m uvicorn app:app --host 0.0.0.0 --port $PORT --workers 1`. Set `CAREERLINT_MODE=hosted`, `CAREERLINT_ALLOW_OLLAMA=0`; set `CAREERLINT_ORIGIN` to the exact HTTPS service origin (no path) or let the service use `RENDER_EXTERNAL_URL`. Leave `CAREERLINT_PUBLIC` unset, and do not configure AI keys or account secrets. Use `/healthz` for health checks. `render.yaml` is an optional blueprint for a new service, not necessary when using the dashboard.

The hosted guard accepts only approved core write endpoints, enforces exact host/origin checks, caps JSON at 256 KB and multipart uploads at 8.1 MB (including overhead), limits uploads to 15 seconds, and limits writes to 15/minute per observed IP, 60/minute globally and two concurrent requests per process. Limits are in memory and reset when the process restarts. Proxy IP behavior may cause visitors to share an IP bucket. This is a constrained portfolio demo, not a hardened multi-tenant service. Malicious document processing, distributed denial of service and all browser behaviors have not been comprehensively tested. Avoid uploading sensitive CVs to a public demo; server-side parsing and export temporarily process document contents.
