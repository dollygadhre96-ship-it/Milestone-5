# Groww Review-to-Pulse Workflow

## Run the prototype

1. In PowerShell, run `.\setup.ps1` once to install the one Google Play fetch dependency into the included Python environment and create `.env` from `.env.example`.
2. Start the local app with `.\.venv\Scripts\python.exe server.py` and open `http://127.0.0.1:8000`.
3. Choose one of three input tabs: **Use sample**, **Upload CSV**, or **Fetch from stores**. Upload mode accepts CSVs with `date`, `source`, and `review_text` columns. Fetch mode pulls recent Groww reviews from Google Play and Apple App Store for India, using an 8, 10, or 12 week window.
4. Inspect the clusters, top themes, quotes, product pulse, and fee explanation. Tick the approval checkbox and click **Approve & create** only when the displayed outputs are ready to share.

Before approval, no Notes entry or email draft is created. After approval, the prototype appends the structured entry to this browser's local mock Notes log and downloads a JSON entry and an unsent `.eml` draft. It never sends email.

## API key environment

A Python virtual environment is included in `.venv/`. Copy `.env.example` to `.env` and place a key in `OPENAI_API_KEY=` if you later add the optional LLM connector. This prototype currently uses inspectable keyword rules and does not call an LLM or read the key. `.env` is ignored by Git; do not commit or share it. No key was supplied or embedded. Fetching reviews itself does not require an OpenAI key.

## Approval and external tools

This workspace has no connected Google Docs/Notion or Gmail session. The approval step therefore simulates the MCP handoff locally: the exact JSON payload is saved, the browser Notes log is appended, and an unsent draft is prepared for download. Connecting a document and mail MCP would be the next step for real external writes; retain the same explicit approval gate before calling either tool.

## Product and fee issue

Product: Groww mutual funds. The included sample has 12 public items dated 9 Sep–27 Nov 2026. Five items mention fee or plan clarity, including questions about whether MF Prime is paid, a comparison between a BER figure on Groww and a TER figure elsewhere, and a direct-versus-regular plan question. The identified confusion is that customers may read BER as the total scheme expense and may not understand that optional MF Prime routes future purchases into regular plans. The sample does not establish that a fee was incorrectly charged.

## Fetch source notes

- Apple App Store mode reads the India storefront's public customer-review RSS feed. Apple may return an empty feed or restrict availability for a request.
- Google Play mode uses the `google-play-scraper` Python package to read public listing reviews. Google's official Developer API requires Android Publisher authorization and is intended for app developers managing their own listing; this prototype does not use it.
- If one store is unavailable, the prototype reports a partial-fetch warning when the other returns data. Review collection is best effort; check source dates and coverage before interpreting theme counts.

## Deliverables

- `index.html` — interactive prototype with sample, CSV upload, and store-fetch intake modes
- `server.py`, `requirements.txt`, `setup.ps1` — local review-fetch service and setup
- `reviews_sample.csv` — dated public feedback input
- `weekly_product_pulse.md` — internal pulse under 250 words
- `notes_append_entry.json` and `notes_doc_snippet.md` — structured payload and mock document entry
- `email_draft.txt` — copyable, unsent draft
- `sources.md` — six feedback and official source URLs with method limits
- `.env.example`, `.gitignore`, `.venv/` — local API-key environment setup
