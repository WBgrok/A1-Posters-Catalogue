# TODO — Community Cinema Spare Poster Catalogue

## Status

- [x] Read `AGENTS.md`.
- [x] Moved the unzipped XLSX internals to `raw_export/` and added it to `.gitignore`; files remain on disk locally.
- [x] Confirmed the main data and design decisions (see below).
- [x] Added a minimal GitHub Pages stub (`index.html`, `admin.html`, `config.js`, CSS/JS, `assets/posters/`).
- [x] User committed/pushed the stub; GitHub Pages and the Apps Script deployment are reachable.
- [x] Extracted 57 mapped poster images into `assets/posters/` (about 3.1 MB total, max 99 KB each).
- [x] Generated `migration/extracted.csv`, `migration/years.csv`, and `migration/sheet1_import.csv`.
- [ ] Confirm the open data questions below, then build the full API/frontend against them.
- [ ] Resolve the few remaining research/formatting details before finalising the migration CSV.
- [ ] Obtain explicit confirmation before changing the live Google Sheet or deploying the Apps Script API.

No live data has been modified during planning. The volunteer password has been supplied separately and must be entered directly into Apps Script Script Properties — it must never appear in this file, the frontend, `gas/Code.gs`, Git history, or any committed document.

## Confirmed decisions

- Target tab is `Sheet1`.
- Volunteer view is a separate `admin.html`, linked from the public page but password-protected by the API.
- No `Size` column is needed; omit it from the target schema and CSV.
- The `℗` mark is this batch's sticker. Use `Sticker Number = P` for every poster and leave `Sticker Colour` blank for now.
  - Public badge format should be `Ask at the desk for: P`.
  - If colour stickers are introduced later, the format can become `[Colour] #[Number]`.
  - Colour filter chips should be hidden until at least one colour value exists.
- Default `Quantity` is `1`, with these exceptions:
  - `Brides` = `2`
  - `MadFabulous` = `2`
  - `The Lost King` = `3` (confirmed from the user's “The Last King” note; the export contains The Lost King).
- The following are already out of stock and must be set to `Quantity = 0`:
  - `La sonnambula (Royal Ballet)`
  - `How to blow up a pipeline (approx)`
  - `Hit Pig` / `Hitpig!`
  - `Stitch head`
  - `Lilo & Stitch`
  - `NT Live - The Fifth Step (approx)` / `The Fifth Step`
- `The audience` is excluded from this catalogue; do not add it.
- Titles should be normalised appropriately for public display; record each change in the review list.
- `Image URL` values use relative paths such as `assets/posters/<slug>.jpg`, so they work on any GitHub Pages URL.
- `Year` must be researched and populated using web searches before import.
- Raw export files stay on disk under `raw_export/` but are ignored by Git.
- A tiny public `config.js` stub is the editable place for the future Apps Script URL; it contains no secrets.

## Remaining questions

- [x] The `℗`/`P` sticker appears only as the sticker badge, not in `Public Notes`.
- [ ] Where meaningful parentheticals exist, confirm whether they become `Public Notes` (for example “poster has more text”) or are dropped from the normalised title.
- [ ] Supply the deployed Apps Script Web App URL (public URL, safe to share).
- [ ] Confirm whether an existing `gas/Code.gs` should be adapted, or whether I should write it from scratch.
- [ ] Confirm that `ADMIN_PASSWORD` has been set in Apps Script Script Properties.
- [ ] Confirm whether the live sheet still needs `sheet1_import.csv` imported, or already has the target headers/data.
- [x] Leave all `Year` values blank for now; the user will populate them later directly in `Sheet1`.

## Audit notes from the local export

- Ignored source files are now under `raw_export/`.
- The workbook contains `Sheet1`, `Sheet2`, and `Print Catalogue`.
- `Sheet1` has headers `Title` and `Image`, plus 58 title rows (rows 2–59). Row 12 is blank.
- `raw_export/xl/drawings/drawing1.xml` and `raw_export/xl/drawings/_rels/drawing1.xml.rels` map 57 floating images to title rows. Images use non-sequential filenames (`image1.png`–`image57.png`), so mapping must come from drawing anchors, not filename order.
- `raw_export/xl/media/` contains 57 PNGs totalling roughly 68 MB. They must be converted and compressed before web use.
- `Print Catalogue` contains 57 cleaned-up titles and can help normalise display titles, but `Sheet1` remains the source of truth.
- `Sheet2` is a generated/sorted helper view, not an authoritative data source.
- The export contains no year, quantity, sticker, or notes data; confirmed values are listed above.

## Phase 0 — Put the stub online

- [x] Create `index.html` as the public placeholder page.
- [x] Create `admin.html` as the separate volunteer placeholder page.
- [x] Create `config.js` with editable, non-secret settings and `useStubData: true`.
- [x] Create `styles.css`, `app.js`, and `admin.js`.
- [x] Create `assets/posters/.gitkeep` so the image folder exists.
- [ ] Run `git add -A && git commit -m "Add catalogue stub and ignore raw export"`.
- [ ] Run `git push origin main`.
- [ ] In GitHub, open **Settings → Pages → Build and deployment**.
- [ ] Set **Source = Deploy from a branch**, **Branch = main**, **Folder = / (root)**, then save.
- [ ] Wait for the Pages build and open `https://wbgrok.github.io/A1-Posters-Catalogue/`.
- [ ] Confirm both `/` and `/admin.html` load the dark placeholder screens.
- [ ] Later, replace `config.js` → `apiUrl` with the Apps Script Web App URL and set `useStubData: false`; push to update the site.

## Phase 1 — Audit, extract, research, and prepare migration data

- [ ] Write a small repeatable extraction script that parses:
  - `raw_export/xl/sharedStrings.xml`
  - `raw_export/xl/worksheets/sheet1.xml`
  - `raw_export/xl/drawings/drawing1.xml`
  - `raw_export/xl/drawings/_rels/drawing1.xml.rels`
- [ ] Produce an intermediate title-to-image map keyed by spreadsheet row, explicitly flagging blank row 12 and any missing or duplicate images.
- [ ] Reconcile the out-of-stock list against extracted titles; do not include `The audience`.
- [ ] Compare `Sheet1` titles with `Print Catalogue` and write the normalised display title for each row.
- [ ] Research every poster title on the web to determine its release year; keep a private source/uncertainty log such as `migration/year_sources.csv`.
- [ ] Flag remakes, live recordings, and touring productions where a single year may be ambiguous.
- [ ] Convert all mapped PNGs to web JPEGs in `assets/posters/`:
  - preserve aspect ratio;
  - `max-width: 640px`;
  - target roughly 40–100 KB per image;
  - use clean, predictable filenames derived from stable normalised titles/slugs;
  - keep the image-map record linking each output file back to its source row.
- [ ] Visually spot-check a sample of converted images against title rows to catch anchor mistakes.
- [ ] Generate `migration/sheet1_import.csv` with exactly these columns:
  `Title`, `Year`, `Quantity`, `In Stock`, `Sticker Colour`, `Sticker Number`, `Image URL`, `Public Notes`.
- [ ] Populate `In Stock` consistently with `Quantity > 0`.
- [ ] Apply the confirmed quantity overrides and out-of-stock values; do not leave duplicates or blank quantities.
- [ ] Set `Sticker Number` to `P` on every row and leave `Sticker Colour` blank unless later instructed.
- [ ] Decide the `Public Notes` treatment for parenthetical title details; the `P` sticker is represented only by `Sticker Number`.
- [ ] Validate the CSV: expected row count, non-empty titles, valid relative image paths, integer quantities, and consistent `P` sticker values.
- [ ] Present the CSV, image map, normalised titles, and year research for review before any live import.

## Phase 2 — Build the Google Apps Script API

- [ ] Create `gas/Code.gs` using the confirmed target sheet name `Sheet1`.
- [ ] Implement `doGet(e)`:
  - return only whitelisted public fields;
  - include only rows with `Quantity > 0`;
  - derive `In Stock` from quantity rather than trusting stale checkbox state;
  - use `CacheService` with a five-minute TTL;
  - return JSON via `ContentService.createTextOutput(...).setMimeType(...JSON)`.
- [ ] Implement `doPost(e)` accepting `text/plain;charset=utf-8` JSON payloads.
- [ ] Verify the supplied password server-side against `PropertiesService.getScriptProperties().getProperty('ADMIN_PASSWORD')`; never hardcode or commit it.
- [ ] Support actions:
  - `getStaffPosters` — whitelisted fields including out-of-stock rows;
  - `adjustStock` — `-1` / `+1`, never below zero;
  - `editPoster` — whitelisted editable fields only;
  - `addPoster` — optional, with duplicate-title protection.
- [ ] Wrap every mutation in `LockService.getScriptLock().waitLock(10000)`.
- [ ] Re-read and verify the target row using `expectedTitle` before writing; reject stale or ambiguous writes.
- [ ] Keep `In Stock` synchronised with `Quantity > 0` after each write.
- [ ] Clear the public cache immediately after a successful mutation.
- [ ] Return consistent `{ ok: true, ... }` / `{ ok: false, error: ... }` JSON responses.
- [ ] Review the code for secrets, raw-row leakage, unchecked input, and missing lock release (`finally`).

## Phase 3 — Build the GitHub Pages frontend

- [ ] Replace the public stub in `app.js` with API loading, search, filtering, grid, and modal.
- [ ] Replace the volunteer stub in `admin.js` with PIN entry and stock/edit actions.
- [ ] Build a dark, high-contrast, mobile-first layout suitable for dim foyers.
- [ ] Render a responsive poster grid using `loading="lazy"`.
- [ ] Add instant client-side search across title, year, sticker code, and public notes.
- [ ] Generate sticker-colour filter chips only when colour values exist; currently hide them.
- [ ] Add a tap-to-enlarge modal showing the poster and **“Ask at the desk for: P”**.
- [ ] Add an unobtrusive “Volunteers” link to `admin.html`.
- [ ] In `admin.html`, implement Volunteer Mode:
  - password prompt sent directly to the Apps Script API;
  - no password in source, URLs, logs, or persistent browser storage;
  - `-1` / `+1` stock controls;
  - toggle to show out-of-stock posters;
  - optional edit form for approved public fields.
- [ ] Render all sheet-provided text with `textContent`; never interpolate it into `innerHTML`.
- [ ] Validate every image URL before assigning `img.src`: allow `https://` or same-origin relative `assets/` paths only.
- [ ] Show clear loading, empty, error, and retry states.
- [ ] Check keyboard access, focus handling, modal dismissal, and visible focus styles.
- [ ] Smoke-test on a phone-sized viewport and a tablet-sized viewport.

## Phase 4 — Deployment and handoff

- [ ] Confirm GitHub Pages is serving the root `index.html` and `admin.html`.
- [ ] Manually set `ADMIN_PASSWORD` under Apps Script **Project Settings → Script Properties**; do not paste it into repository files.
- [ ] Deploy the Web App with **Execute as: Me** and **Who has access: Anyone**.
- [ ] Update `config.js` → `apiUrl` with the deployed Apps Script URL and set `useStubData: false`; push the change.
- [ ] Verify that deploying code changes uses **Deploy → Manage deployments → Edit → New version → Deploy**, preserving the existing URL.
- [ ] Import the reviewed CSV into `Sheet1` only after confirmation.
- [ ] Verify committee leads can still open and inspect the private sheet directly.
- [ ] Confirm the sheet is not published to the web.
- [ ] Test the public flow from a QR-code-sized mobile browser:
  - in-stock posters appear;
  - quantity `0` posters are hidden;
  - search works;
  - the `P` sticker badge is readable.
- [ ] Test the volunteer flow from `admin.html`:
  - wrong PIN is rejected;
  - correct PIN loads admin data;
  - stock changes persist and appear publicly after cache refresh;
  - stale-title writes are rejected.
- [ ] Confirm no secret, raw export file, or internal spreadsheet column is committed or exposed by `doGet`.
- [ ] Expand `README.md` into full setup, deployment, password rotation, cache behaviour, troubleshooting, and volunteer instructions.
- [ ] Generate/update the foyer QR code to point to the final GitHub Pages URL.

## Definition of done

- [ ] Patrons can browse, search, and identify the exact `P` sticker without signing in.
- [ ] Volunteers can update stock and edit entries from a phone using the server-side PIN.
- [ ] The sheet stays private; only whitelisted columns reach the browser.
- [ ] Concurrent writes are locked and validated.
- [ ] Images load quickly over GitHub Pages HTTPS.
- [ ] Total hosting cost remains £0/month.
- [ ] Documentation is sufficient for a volunteer to deploy future updates safely.
