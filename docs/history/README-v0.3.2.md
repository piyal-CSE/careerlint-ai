# v0.3.2 — Focus mode repair

Based on v0.3.1. The old CSS hid the sidebar but left the 230px (170px on tablets) sidebar grid track in place, so the main workspace could occupy the narrow first track. Focus mode now explicitly uses a single full-width grid track and gives the main area the entire grid width. The editor and preview use two shrinkable columns on desktop and one on smaller screens. The button reflects active state, including after saving a version, and Escape exits focus mode when no dialog is open. Navigation away from the studio continues to exit focus mode.

All previous import, template, AI and security functionality is retained. Stop the old server, back up workspace data and the account database, extract into a new folder, and run start-windows.bat.

Tests: 18 Python tests passed, one optional live Redis test skipped. All JavaScript files passed syntax checks. An optional Chromium regression script is included; the environment blocked browser navigation to localhost (ERR_BLOCKED_BY_ADMINISTRATOR), so its layout assertions have not been verified here. Run locally with `pip install playwright`, `python -m playwright install chromium`, then `python test_focus_browser.py` with port 8765 available.
