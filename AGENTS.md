# AGENTS.md — Community Cinema Spare Poster Catalogue

## 1. Project Overview

Build a free (£0/month), mobile-first online catalogue of spare film posters for a local community cinema.
- **Patrons** scan a QR code in the foyer to browse in-stock posters with no sign-in, filter by title or sticker colour, and see the exact sticker badge to request at the box office (posters are not alphabetised in the rack).
- **Volunteers** use a password/PIN-protected admin view on any phone or tablet to update stock (`-1` / `+1`) or edit entries **without needing a Google account**.

---

## 2. Working Directory & Source Data

This working directory contains the **uncompressed `.xlsx` download** of the cinema's current Google Sheet.

- **Live Google Sheet URL:** `https://docs.google.com/spreadsheets/d/1MnWBhS1xfbQCqZoY4EsCI1NXxXWKaSQ3N1vBY45Fh1A/edit?gid=0#gid=0`
- **Google Sheet ID:** `1MnWBhS1xfbQCqZoY4EsCI1NXxXWKaSQ3N1vBY45Fh1A`
- **Target Tab Name:** `Sheet 1`
- **Local Export Contents:** Inspect `xl/worksheets/`, `xl/sharedStrings.xml`, `xl/drawings/`, `xl/richData/` (if in-cell images were exported as rich data), and `xl/media/` to understand the current columns and extract existing poster images cleanly.

---

## 3. Architecture (Path B: GitHub Pages + Google Apps Script API)

GitHub Pages is strictly static hosting, so dynamic reads/writes and password verification are handled by a lightweight Google Apps Script JSON API:

1. **Frontend & Poster Assets (GitHub Pages):**
   - Static, dependency-free HTML/CSS/JS (`index.html`, plus either an embedded Volunteer Mode or `admin.html`) served from GitHub Pages.
   - Extracted and compressed poster thumbnails live in `assets/posters/` inside this repository and are served directly via GitHub Pages HTTPS URLs (avoid Google Drive image hotlinks, which get throttled).
2. **Database (Google Sheets — `Sheet 1`):**
   - Remains **private** (never "Published to the web").
   - Committee leads can still open and inspect `Sheet 1` directly at any time.
3. **Dynamic API & Auth Gatekeeper (Google Apps Script — `gas/Code.gs`):**
   - Deployed as a Web App: **Execute as `Me`** (the cinema's Google account), **Who has access: `Anyone`**.
   - `doGet(e)`: Returns a JSON list of **in-stock** posters containing only whitelisted public columns. Cached via `CacheService` (5 minutes) for fast mobile loads.
   - `doPost(e)`: Accepts `Content-Type: text/plain;charset=utf-8` JSON payloads (avoids CORS preflight issues with Apps Script). Verifies the volunteer password/PIN server-side against `PropertiesService` (`ADMIN_PASSWORD`), wraps writes in `LockService`, validates the target row before mutating `Sheet 1`, and clears the cache immediately.
4. **Public Entry Point:**
   - Foyer QR codes point to the GitHub Pages URL (or a Google Sites page linking/embedding it).

---

## 4. Target Catalogue Schema (`Sheet 1`)

Reshape the existing spreadsheet into this clean format, preserving any existing data. Add missing columns rather than discarding information:

| Column Header | Type | Publicly Exposed? | Purpose |
| :--- | :--- | :---: | :--- |
| `Title` | Text | Yes | Film title |
| `Year` | Text / Number | Yes | Release year (optional, helpful for remakes) |
| `Quantity` | Integer (`0`, `1`, `2`...) | Yes | Stock count; `0` automatically hides the poster from patrons |
| `In Stock` | Checkbox (optional) | Yes | Kept synced with `Quantity > 0` for quick visual scanning in Sheets |
| `Sticker Colour` | Text | Yes | Rack sticker colour (e.g., `Red`, `Blue`, `Green`, `Yellow`, `White`) |
| `Sticker Number` | Text / Number | Yes | Sequential ID within that colour (e.g., `19` -> `Green #19`) so volunteers never alphabetise |
| `Size` | Text | Yes | e.g., `UK Quad`, `One Sheet`, `A3` |
| `Image URL` | HTTPS URL | Yes | Direct URL to `assets/posters/<file>.jpg` on GitHub Pages (or external HTTPS URL) |
| `Public Notes` | Text | Yes | Optional variant/condition note (e.g., `Double-sided`, `Advance`) |
| *(Any other columns)* | Any | **NO** | Internal notes, contacts, costs — **must never be returned by `doGet`** |

*(Tip: Once `Image URL` is populated, volunteers can still see thumbnails inside `Sheet 1` using `=IMAGE(H2)` in a display column.)*

---

## 5. Planned Milestones for Coding Agents

Work step-by-step and confirm before modifying live data:

1. **Audit & Extract Local `.xlsx` Export:**
   - Parse the unzipped XML files in this directory to inspect existing columns, row count, and how images in `xl/media/` map to film rows.
   - Optimise extracted poster images to lightweight web JPEGs (`max-width: 640px`, ~40–100 KB each) in `assets/posters/` with clean, predictable filenames.
   - Generate a clean `migration/sheet1_import.csv` matching the Target Schema above (with relative/GitHub Pages `Image URL` values) so the user can review and import it into `Sheet 1`.
2. **Build the Apps Script API (`gas/Code.gs`):**
   - Implement `doGet` (public JSON + `CacheService`) and `doPost` (server-side password check, `getStaffPosters`, `adjustStock`, and optional `addPoster`/`editPoster`).
   - Support CORS cleanly by returning `ContentService.createTextOutput(JSON.stringify(...)).setMimeType(ContentService.MimeType.JSON)` and expecting `text/plain` `POST` bodies from the frontend.
3. **Build the GitHub Pages Frontend (`index.html` + `app.js` / `styles.css`):**
   - Dark, high-contrast UI suited to dim cinema foyers; fast mobile grid (`loading="lazy"`).
   - Instant client-side search (title, year, sticker code) + dynamic sticker colour filter chips + tap-to-enlarge modal showing *"Ask at the desk for: [Colour #Number]"*.
   - Password-protected Volunteer Mode (`-1` / `+1` buttons, toggle to show out-of-stock rows) calling the Apps Script API.
4. **Deployment & Handoff (`README.md`):**
   - Document GitHub Pages setup, setting `ADMIN_PASSWORD` in Apps Script **Project Settings -> Script Properties**, and updating Apps Script via **Deploy -> Manage deployments -> Edit -> New version -> Deploy** (never creating a new URL).

---

## 6. Non-Negotiable Rules & Guardrails

- **No secrets in Git or frontend code:** `ADMIN_PASSWORD` must live exclusively in Apps Script `PropertiesService` (Script Properties). Never hardcode passwords or private tokens in HTML/JS/GS files.
- **Strict column whitelist:** `doGet` must explicitly pick approved public fields. Never dump raw spreadsheet rows to the browser.
- **Safe concurrent writes:** Always wrap `Sheet 1` mutations in `LockService.getScriptLock().waitLock(10000)` and verify `expectedTitle` matches the target row before writing.
- **XSS & URL hygiene:** Render all sheet text with `textContent` (never unescaped `innerHTML`) and only allow `https://` or relative `assets/` paths for `<img src>`.
- **Keep it simple & £0:** Use plain HTML, CSS, and vanilla JavaScript (no React, npm build chains, or paid services). Keep the repo tidy so volunteers can maintain it.
- **Do not commit raw unzipped `.xlsx` internals to Git** once extracted—add them (or a `raw_export/` folder) to `.gitignore` after migration.