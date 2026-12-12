# v0.1.4 reliability patch

Extract into the existing v0.1.3 repository root, replacing only the files in this patch. README and deployment settings are unchanged.

- Groq GPT-OSS requests now use max_completion_tokens, low reasoning effort and no returned reasoning. The 800-token cap and hosted quota limits remain unchanged. Empty and truncated completions are explicitly reported.
- Safe provider HTTP error summaries are shown without disclosing response bodies or API keys. The connection test uses fictional data through the existing guarded AI endpoint and consumes one request. Applying a key does not establish its validity.
- Provider action/status spacing and the product homepage link now use theme-aware styling. AI generation rejects repeated clicks while a generation is running.
- PDF gutter detection, conservative wrapped-line joining and heading recognition have been improved. Complex CV layouts still require manual review. Original failing CV was not available for testing.
- Optional direct diagnostic: `.venv\Scripts\python.exe diagnose_groq.py`. This sends only synthetic content to Groq and does not print the key. Real Groq calls and browser layout have not been independently tested for this patch.

Keep CAREERLINT_MODE=hosted, CAREERLINT_ALLOW_OLLAMA=0, CAREERLINT_HOSTED_BYOK=1 on Render. Do not add your personal key to Render or GitHub.
