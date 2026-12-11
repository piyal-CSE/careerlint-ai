# CareerLint v0.3.1 — CV import and navigation patch

Upgrade from v0.3 without changing the local URL or browser. Stop the old server, extract into a new folder and run start-windows.bat. Back up important drafts first. Existing browser data remains associated with the same origin; server accounts/usage databases are separate and must be backed up/migrated if necessary (see v0.3 setup).

- DOCX: read paragraphs and tables in document order, nested tables, common list bullets, and available header/footer text. Merged cells are not repeated. Text boxes may be omitted.
- PDF: extract positioned text blocks and use a conservative two-column detection heuristic; warn when columns or low-text pages are detected. No OCR or exact layout reconstruction.
- Import review: editable extracted text, cancellation without overwriting, and automatic backup of the prior draft when accepted. Empty extraction never replaces a draft.
- Recognise conventional section headings regardless of case; do not classify arbitrary uppercase company names/skills as headings. Used by preview, structured editor, exports and ATS section checks.
- Theme and clear-data controls are now beside Quick Navigation, with responsive wrapping and a destructive-action confirmation.

The editable resume is text-first and reflows into the selected template. It cannot reproduce original PDF/DOCX fonts, columns, graphics, or exact pagination. Review extraction before using it. No original user CV was available for testing; regression fixtures cover common document structures. Live Redis and external provider checks remain outstanding from v0.3.
