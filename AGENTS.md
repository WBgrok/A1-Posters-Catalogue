# AGENTS.md — Community Cinema Spare Poster Catalogue

## 1. Project Overview

A free (£0/month), mobile-first online catalogue of spare film posters for a local community cinema.

- **Patrons** scan a QR code in the foyer and browse available posters with no sign-in. They can search by title, year, sticker, or note, tap a poster to enlarge it, and see the exact sticker to request at the box office. Posters are not alphabetised in the rack, so the sticker is the key identifier.
- **Volunteers** can reduce stock in one click from `admin.html`. The catalogue owner adds rows with a local, Git-ignored Python helper. No volunteer needs a Google account or Sheet access.

This file describes the **current implementation**.

---

## 2. Current Architecture

```text
Public site  ── GET ──>  Apps Script ── reads ──> Sheet1
Admin page   ── POST ─>  Apps Script ── writes ─> Sheet1 Quantity
Owner script ── POST ─>  Apps Script ── writes ─> Sheet1 new row
Published CSV = fallback only
```

- **Google Sheets** is the data store. `Sheet1` is also published as a public CSV for fallback, but the live site reads through Apps Script so quantity changes appear immediately.
- **GitHub Pages** hosts the static frontend, poster images, and favicon.
- **Google Apps Script** provides two write actions: decrement `Quantity` for an exact title, and append a new poster row.
- The published CSV URL and Apps Script URL are public configuration in `config.js`.
- The volunteer PIN is stored only in Apps Script Script Properties as `BOX_OFFICE_TOKEN`.
- A separate owner PIN is stored only as `ADMIN_TOKEN` and hard-coded in the ignored `tools/add_poster_local.py`.
- The Google Sheets **edit link** remains private for direct year/notes edits.

No frameworks, npm build chain, database, or paid service are used.

---

## 3. Repository Layout

| Path | Purpose |
| :--- | :--- |
| `index.html` | Public catalogue page |
| `admin.html` | Volunteer page: PIN unlock and giveaway buttons |
| `app.js` | CSV loading, parsing, search, poster modal, refresh |
| `admin.js` | PIN state, stock list, giveaway API calls |
| `styles.css` | ActOne Cinema-inspired visual styling |
| `config.js` | Public `dataUrl`, `apiUrl`, and `localFallback`; no secrets |
| `assets/posters/` | Optimised master JPEG posters served by GitHub Pages; used in the detail modal |
| `assets/posters/thumbs/` | 320px thumbnails used by catalogue cards and the admin stock list |
| `assets/favicons/` | ActOne Cinema favicon files |
| `gas/Code.gs` | Apps Script read, giveaway, and add endpoint |
| `migration/` | Generated CSVs used to review/import the data |
| `promos/` | Generated promo composites and QR codes |
| `tools/` | Repeatable extraction and CSV build scripts |
| `tools/sync_sheet1.py` | Refreshes `migration/sheet1_import.csv` from the remote Sheet1 |
| `tools/add_poster_local.py` | Ignored local owner helper; resizes the image and thumbnail, adds the row, and contains the admin PIN |
| `tools/build_thumbnails.py` | Idempotently builds/repairs `assets/posters/thumbs/` from the master images |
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
- `tools/add_poster_local.py` applies the same image rules to each newly added poster before calling the endpoint.
- `tools/sync_sheet1.py` refreshes `migration/sheet1_import.csv` from Apps Script or the published CSV before promo generation.
- `tools/build_import_csv.py` combines the extracted data with `migration/years.csv` to produce `migration/sheet1_import.csv`.

Generated images:

- Stored in `assets/posters/`.
- Maximum width `640px`, target 40–100 KB per JPEG, used in the detail modal.
- Thumbnails in `assets/posters/thumbs/`: maximum width `320px`, target under 45 KB, used by card/stock grids.
- Clean slugs based on normalised titles.
- Current masters total about 3.0 MB for 57 posters; thumbnails about 1.1 MB.

---

## 5. Current `Sheet1` Schema

`Sheet1` is published as CSV, so **every column in this tab becomes public**. Keep internal notes, costs, contacts, or private comments in a different, unpublished tab.

| Column | Type | Public? | Notes |
| :--- | :--- | :---: | :--- |
| `Title` | Text | Yes | Normalised public display title; used as the Apps Script lookup key |
| `Year` | Text / Number | Yes | Currently blank; volunteers fill in later |
| `Quantity` | Integer | Yes | `0` hides the poster; `1+` makes it available |
| `Sticker Number` | Text | Yes | Currently `P` for all rows |
| `Image URL` | Relative path or HTTPS URL | Yes | Normally `assets/posters/<slug>.jpg` |
| `Public Notes` | Text | Yes | Short condition or variant notes |

There is deliberately **no `In Stock` column**, **no `Size` column**, and **no `Sticker Colour` column**:

- Availability is derived solely from `Quantity > 0`.
- `app.js` ignores any extra columns present in the CSV.

Current data decisions:

- Default quantity is `1`.
- `Brides = 2`, `MadFabulous = 2`, `The Lost King = 3`.
- Zero quantity: `The Fifth Step`, `Stitch Head`, `La Sonnambula (Royal Ballet)`, `Hitpig!`, `Lilo & Stitch`, `How to Blow Up a Pipeline`.
- `The audience` is excluded from the catalogue.
- The sticker for this batch is `P`; the public badge reads **“Sticker (batch): P”**.

---

## 6. Frontend Behaviour

### Public page — `index.html` + `app.js`

- Fetches live JSON from `config.js` → `apiUrl` via `doGet`.
- Falls back to `config.js` → `dataUrl`, then `localFallback`, only when `apiUrl` is not configured.
- Uses `fetch(..., { cache: 'no-store' })` so **Refresh** picks up Sheet edits.
- **Every change to any page's CSS, JavaScript, or HTML must bump the cache-busting `?v=N` number on the script/stylesheet tags in both `index.html` and `admin.html`.** Otherwise GitHub Pages visitors keep seeing the old version. Bump `config.js` → `assetVersion` too when replacing image files with the same filenames.
- Parses quoted CSV fields, including escaped quotes and embedded newlines.
- Shows only posters where `Quantity > 0`.
- Instant client-side search across title, year, sticker code, and public notes.
- Posters are sorted alphabetically, ignoring a leading “The” or “A”; titles starting with a digit are grouped under `0-9`. `0-9` and A–Z jump links scroll to the matching group, whose heading is hidden when that group has no posters.
- Renders a responsive poster grid with `loading="lazy"`, `decoding="async"`, and 4:3 landscape tiles whose titles sit beside the image. Cards load the thumbnail derived from the `Image URL` master path.
- Tap/click opens a modal with the full-size poster, title, optional year, optional notes, and the sticker badge.
- Blank years are handled as absent; no `undefined` is displayed.
- All sheet text is rendered with `textContent`.
- Image URLs are restricted to `https://...` or same-origin relative `assets/...` paths.

### Volunteer page — `admin.html` + `admin.js`

- Accepts the shared PIN at runtime and keeps it only in memory.
- Loads all posters from the published CSV and shows a small thumbnail, title, sticker, and quantity.
- Provides search, `0-9` and A–Z jump links, **Hide unavailable**, and **Refresh list**.
- **Give one away** sends:

  ```js
  fetch(config.apiUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain;charset=utf-8' },
    body: JSON.stringify({ token: enteredPin, title: selectedTitle })
  })
  ```

- Displays the new quantity returned by the script.
- Disables the button for quantity `0`.
- Rejects an invalid PIN with a prominent error message, clears it, and hides the stock panel.
- Does not expose the Google Sheets edit link; front of house staff only mark posters as given away.

### Styling — `styles.css`

- Matches the ActOne Cinema look: beige background, black header/footer, burgundy brand, amber active state.
- Uses Bebas Neue for headings/buttons and Roboto for body text.
- Glass-style cards, `10px` radii, strong shadows, and a button shine effect. Resting cards use dark ink text on a light caption; hover/focus switches to white text on burgundy with an amber sticker. The detail dialog uses a solid light background so text stays readable over the dark backdrop.
- Same ActOne favicon is used on both pages via `assets/favicons/`.
- Mobile-first and high-contrast enough for foyer use.

---

## 7. Apps Script Endpoint — `gas/Code.gs`

Deployed as a Web App:

- **Execute as:** `Me`
- **Who has access:** `Anyone`

Behaviour:

- `doGet()` returns whitelisted rows as JSON so quantity changes appear immediately; `?action=health` remains a lightweight check.
- `doPost()` parses a `text/plain` JSON body and dispatches on `action` (default `give`):
  - `action: 'give'` checks `BOX_OFFICE_TOKEN`, finds the exact `Title`, and subtracts `1` from `Quantity`, never below zero;
  - `action: 'check'` checks `ADMIN_TOKEN` and reports whether an exact title exists without writing anything; used by the local helper before it processes images.
  - `action: 'add'` checks `ADMIN_TOKEN`, validates the title/notes/image URL, then appends a new row or increases `Quantity` on an exact existing title by the supplied `quantity`.
- Both write actions use `LockService.getScriptLock().waitLock(10000)` and return `{ ok: true, ... }` or `{ ok: false, error }`.

New rows require a caller-supplied `stickerNumber` (the sticker code patrons request) and accept a non-negative integer `quantity` (default `1`). They have a blank `Year`, with optional `Public Notes`. An exact existing title is never duplicated; its `Quantity` is increased by the supplied `quantity` instead. The local helper checks first, so an increment run creates no image files and any staged images from a race are discarded. The giveaway action still touches only `Quantity`.

For future code changes, use **Deploy → Manage deployments → Edit → New version → Deploy** so the URL stays the same.

---

## 8. Deployment

### Google Sheet

1. Import `migration/sheet1_import.csv` into `Sheet1`.
2. Use **File → Share → Publish to web** to publish **only `Sheet1`** as CSV.
3. Copy the published CSV URL into `config.js` → `dataUrl`.
4. Keep the normal edit link private for the catalogue owner. Do not put it in Git or in the frontend.

### Apps Script

1. Open **Extensions → Apps Script** from the Sheet.
2. Paste `gas/Code.gs`.
3. Set Script Properties `BOX_OFFICE_TOKEN` (volunteer PIN) and `ADMIN_TOKEN` (owner PIN).
4. Run `testAuthorisation()` once and grant access.
5. Deploy as a web app with **Execute as: Me**, **Who has access: Anyone**.
6. Copy the `/exec` URL into `config.js` → `apiUrl`.

A personal Google account is sufficient. Google may show an “unverified app” warning during first authorisation; this is normal for a personal script.

### GitHub Pages

1. Repository: `https://github.com/WBgrok/A1-Posters-Catalogue`
2. In **Settings → Pages**, set:
   - Source: **Deploy from a branch**
   - Branch: `main`
   - Folder: `/ (root)`
3. Public site: `https://wbgrok.github.io/A1-Posters-Catalogue/`
4. Foyer QR codes should point to that URL.

Data changes need a Sheet edit or giveaway action only. Frontend or script changes need a commit/push **and a `?v=N` bump in both HTML files** (and `assetVersion` in `config.js` if poster images changed). For `gas/Code.gs` changes, also use **Deploy → Manage deployments → Edit → New version → Deploy** so the same URL serves the updated code.

---

## 9. Guardrails

- **No secrets in Git:** no PINs, passwords, tokens, or private edit links in `config.js`, HTML, JS, CSS, CSVs, or documentation.
- **Public tab only:** `Sheet1` is published, so it must contain only the six public fields listed above.
- **Two PINs:** `BOX_OFFICE_TOKEN` is for giveaways and is asked for at runtime; `ADMIN_TOKEN` is for adding rows and lives only in Apps Script plus the ignored local script.
- **Safe writes:** the endpoint uses a script lock and exact-title matching.
- **URL hygiene:** only `https://` or same-origin relative `assets/` paths may be assigned to `img.src`; card/stock images use `assets/posters/thumbs/`, while the modal uses the master.
- **No unescaped HTML from data:** use `textContent`, never `innerHTML`, for sheet-derived values.
- **Keep it £0 and simple:** plain HTML, CSS, and vanilla JavaScript. No frameworks, npm build chain, or paid services.
- **Do not commit `raw_export/`:** it is ignored and retained locally only.
- **Confirm before editing live data:** generated CSVs are for review and import; agents must not change the live Sheet directly without confirmation.

---

## 10. Current Status

Implemented:

- Published-CSV public frontend with search, refresh, modal, and sticker badge.
- Separate volunteer page with PIN unlock and one-click giveaway buttons.
- Apps Script endpoint with lock, exact-title lookup, quantity decrement, and owner-only row adds.
- 57 optimised poster images and ActOne-style favicon.
- Migration CSVs and repeatable tools.
- ActOne-style stylesheet.

Remaining manual/volume-dependent work:

- Set `ADMIN_TOKEN` and `ADMIN_PIN` in the local helper before adding posters.
- Fill in `Year` directly in `Sheet1` when confirmed.
- Keep the private edit link with the catalogue owner only.
- Maintain only public fields in `Sheet1`.
- Test the full volunteer flow on a phone after the next push.
