# Custom Drop-In Language Packs (`custom_locales/`)

Drop any `<lang>.json` file (e.g. `pt.json`, `fr.json`, `de.json`, `ja.json`) into this folder to add a new UI & Manager language instantly.

1. Click **Export Translation Template** in **Settings -> Integrations -> Multi-Language & Proofreader** (or `GET /api/lang/template?code=pt`).
2. Translate the strings inside `"ui"` and `"manager"`.
3. Save as `custom_locales/<code>.json` and refresh Studio — any untranslated keys automatically fall back to English (`locales/en.json`).
