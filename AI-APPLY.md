# AI review and apply (v0.1.5)

Extract the patch at the repository root. No provider, environment, server or database changes required. Existing README, screenshots, GIF and secrets are not included in this patch.

- Generate AI summary: review original and editable proposed summary, then select Apply to CV. Existing recognised summary/profile/objective content is replaced; if absent, SUMMARY is inserted immediately before the first recognised section. Ambiguous multiple summaries or documents without a section heading require manual organisation first.
- AI-assisted rewrite selection: highlight a bullet or paragraph in Resume Studio first. Only the highlighted text is sent as resume evidence and replaced on approval. The full resume cannot be replaced through this tool. Confirm factual accuracy before applying.
- Discard leaves the CV unchanged. Warnings remain separate from CV text. A resume changed during generation cannot be overwritten by the stale suggestion. Applying a suggestion saves a pre-edit version and uses the existing undo/redo, autosave and preview path. General analysis recommendations remain advisory; cover-letter generation continues to populate its own editor.
- Test: `node --test test_ai_apply.cjs`; `python -m pytest -q`. Seven JavaScript unit tests and 48 backend tests passed locally; one optional Redis integration test skipped. JavaScript syntax validated. Browser navigation was blocked by the environment, so end-to-end UI testing remains to be done. No live Groq requests were made.
