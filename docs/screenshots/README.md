# Product screenshots

Run CareerLint locally in demo mode in a separate terminal. In the project's Python environment:

```powershell
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -m playwright install chromium
.venv\Scripts\python.exe capture_screenshots.py
```

The script uses a fresh browser context and fictional example data. Inspect images before committing. Once generated, add these lines to the main README:

```markdown
## Screenshots
![Landing page](docs/screenshots/landing.png)
![Resume Studio](docs/screenshots/resume-studio.png)
![ATS analysis](docs/screenshots/ats-analysis.png)
![Template gallery](docs/screenshots/templates.png)
```

The script could not be run end-to-end in the release environment because Chromium blocked loopback navigation. No placeholder screenshots are committed.
