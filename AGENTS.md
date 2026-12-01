# AGENTS.md — Community Cinema Spare Poster Catalogue

## 1. Project Overview

A free (£0/month), mobile-first online catalogue of spare film posters for a local community cinema.

- **Patrons** scan a QR code in the foyer and browse available posters with no sign-in. They can search by title, year, sticker, or note, tap a poster to enlarge it, and see the exact sticker to request at the box office. Posters are not alphabetised in the rack, so the sticker is the key identifier.
- **Volunteers** edit stock directly in the cinema's Google Sheet using a private edit link. The website does not handle passwords, PINs, or writes to Google.

This file describes the **current implementation**. It supersedes the earlier Apps Script-based proposal.

---

## 2. Current Architecture

```text
Google Sheet — Sheet1
        │  File → Share → Publish to web → CSV
        ▼
config.js → dataUrl
        ▼
GitHub Pages static site
(index.html, admin.html, app.js, styles.css)
        ▼
assets/posters/*.jpg
```

- **Google Sheets** is the data store. `Sheet1` is published as a public, read-only CSV.
- **GitHub Pages** hosts the static frontend and the compressed poster images.
- **No Google Apps Script** is used. There is no API, no `gas/` folder, no `ADMIN_PASSWORD`, and no client-side PIN.
- **Volunteer access** is by a private Google Sheets edit link. That link is a secret and must not appear in this repository or any public page.
- The published CSV URL is public by design and lives in `config.js`.

---

## 3. Repository Layout

| Path | Purpose |
| :--- | :--- |
| `index.html` | Public catalogue page |
| `admin.html` | Volunteer helper page with editing instructions and a temporary link opener |
| `app.js` | CSV loading, parsing, search, filters, poster modal, refresh |
| `admin.js` | Opens a pasted Google Sheets edit link without storing it |
| `styles.css` | ActOne Cinema-inspired visual styling |
| `config.js` | Public configuration: `dataUrl` and `localFallback` |
| `assets/posters/` | Optimised JPEG posters served directly by GitHub Pages |
| `migration/` | Generated CSVs used to review/import the data |
| `tools/` | Repeatable extraction and CSV build scripts |
| `raw_export/` | Ignored raw unzipped XLSX internals; retained locally only |
| `README.md` | Setup and volunteer handoff documentation |
| `TODO.md` | Current task list and decisions |

The raw XLSX internals are deliberately **not tracked**. They remain on disk under `raw_export/` for reproducibility.

---

## 4. Source Data and Migration

The original source was an uncompressed `.xlsx` export of the cinema's Google Sheet.

- Original workbook tabs: `Sheet1`, `Sheet2`, `Print Catalogue`.
- Current live tab: **`Sheet1`**.
- `Sheet1` originally contained 58 title rows and 57 floating images. Row 12 was blank.
- Images in `xl/media/` were mapped to rows using `drawings/drawing1.xml` and its relationships, not by filename order.
- `tools/extract_export.py` performs the mapping and image conversion.
- `tools/build_import_csv.py` combines the extracted data with `migration/years.csv` to produce `migration/sheet1_import.csv`.

Generated images:

- Stored in `assets/posters/`.
- Maximum width `640px`.
- Target size roughly 40–100 KB per JPEG.
- Clean slugs based on normalised titles.
- Current total is about 3.1 MB for 57 posters.

---

## 5. Current `Sheet1` Schema

`Sheet1` is published as CSV, so **every column in this tab becomes public**. Keep internal notes, costs, contacts, or private comments in a different, unpublished tab.

| Column | Type | Public? | Notes |
| :--- | :--- | :---: | :--- |
| `Title` | Text | Yes | Normalised public display title |
| `Year` | Text / Number | Yes | Currently blank; volunteers fill in later |
| `Quantity` | Integer | Yes | `0` hides the poster; `1+` makes it available |
| `Sticker Colour` | Text | Yes | Currently blank for all rows |
| `Sticker Number` | Text | Yes | Currently `P` for all rows |
| `Image URL` | Relative path or HTTPS URL | Yes | Normally `assets/posters/<slug>.jpg` |
| `Public Notes` | Text | Yes | Short condition or variant notes |

There is deliberately **no `In Stock` column** and **no `Size` column**:

- Availability is derived solely from `Quantity > 0`.
- `app.js` ignores any extra columns present in the CSV.

Current data decisions:

- Default quantity is `1`.
- `Brides = 2`, `MadFabulous = 2`, `The Lost King = 3`.
- Zero quantity: `The Fifth Step`, `Stitch Head`, `La Sonnambula (Royal Ballet)`, `Hitpig!`, `Lilo & Stitch`, `How to Blow Up a Pipeline`.
- `The audience` is excluded from the catalogue.
- The sticker for this batch is `P`; the public badge reads **“Ask at the desk for: P”**.

---

## 6. Frontend Behaviour

### Public page — `index.html` + `app.js`

- Fetches the published CSV URL from `config.js` → `dataUrl`.
- Falls back to `config.js` → `localFallback` (`migration/sheet1_import.csv`) when `dataUrl` is empty.
- Uses `fetch(..., { cache: 'no-store' })` so pressing **Refresh** picks up Sheet edits.
- Parses quoted CSV fields, including escaped quotes and embedded newlines.
- Shows only posters where `Quantity > 0`.
- Instant client-side search across title, year, sticker code, and public notes.
- Builds sticker colour filter chips only when at least one colour exists; currently hidden.
- Renders a responsive poster grid with `loading="lazy"`.
- Tap/click opens a modal with the poster, title, optional year, optional notes, and the sticker badge.
- Blank years are handled as absent; no `undefined` is displayed.
- All sheet text is rendered with `textContent`.
- Image URLs are restricted to `https://...` or same-origin relative `assets/...` paths.

### Volunteer page — `admin.html` + `admin.js`

- Explains which Sheet fields to edit.
- Lets a volunteer paste a Google Sheets edit link and open it in a new tab.
- Validates that the link uses `https://docs.google.com/spreadsheets/...`.
- Does **not** store the link, password, or any credential in browser storage or source code.

### Styling — `styles.css`

- Matches the ActOne Cinema look: beige background, black header/footer, burgundy brand, amber active state.
- Uses Bebas Neue for headings/buttons and Roboto for body text.
- Glass-style cards, `10px` radii, strong shadows, and a button shine effect.
- Mobile-first and high-contrast enough for foyer use.

---

## 7. Deployment

### Google Sheet

1. Import `migration/sheet1_import.csv` into `Sheet1`.
2. Use **File → Share → Publish to web** to publish **only `Sheet1`** as CSV.
3. Copy the published CSV URL into `config.js` → `dataUrl`.
4. Share the normal edit link privately with volunteers. Do not put it in Git.

### GitHub Pages

1. Repository: `https://github.com/WBgrok/A1-Posters-Catalogue`
2. In **Settings → Pages**, set:
   - Source: **Deploy from a branch**
   - Branch: `main`
   - Folder: `/ (root)`
3. Public site: `https://wbgrok.github.io/A1-Posters-Catalogue/`
4. Foyer QR codes should point to that URL.

Data changes require only a Sheet edit and a page refresh. Code changes require a normal commit and push.

---

## 8. Guardrails

- **No secrets in Git:** no passwords, PINs, tokens, or private edit links in `config.js`, HTML, JS, CSS, CSVs, or documentation.
- **Public tab only:** `Sheet1` is published, so it must contain only the seven public fields listed above.
- **Private edit link:** treat the Google Sheets edit link as the volunteer credential; share it out of band.
- **URL hygiene:** only `https://` or same-origin relative `assets/` paths may be assigned to `img.src`.
- **No unescaped HTML from data:** use `textContent`, never `innerHTML`, for sheet-derived values.
- **Keep it £0 and simple:** plain HTML, CSS, and vanilla JavaScript. No frameworks, npm build chain, or paid services.
- **Do not commit `raw_export/`:** it is ignored and retained locally only.
- **Confirm before editing live data:** generated CSVs are for review and import; agents must not change the live Sheet without confirmation.

---

## 9. Current Status

Implemented and pushed:

- Published-CSV data flow.
- CSV-driven public frontend with search, refresh, modal, and sticker badge.
- Separate volunteer page.
- 57 optimised poster images.
- Migration CSVs and repeatable tools.
- ActOne-style stylesheet.

Remaining manual steps:

- Keep `Year` blank until confirmed values are entered directly in `Sheet1`.
- Share the private edit link with volunteers.
- Maintain only public fields in `Sheet1`.
