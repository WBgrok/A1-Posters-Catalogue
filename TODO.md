# TODO — Community Cinema Spare Poster Catalogue

## Status

- [x] Read `AGENTS.md`.
- [ ] Resolve the open decisions below.
- [ ] Complete work phase by phase, in order.
- [ ] Obtain explicit confirmation before changing the live Google Sheet or deploying updates.

No live data has been modified during planning.

## Audit notes from the local export

- The workbook contains `Sheet1`, `Sheet2`, and `Print Catalogue`; `AGENTS.md` refers to the target tab as `Sheet 1`. Confirm the exact live tab name before writing Apps Script.
- `Sheet1` has headers `Title` and `Image`, plus 58 title rows (rows 2–59). Row 12 is blank.
- `drawing1.xml` and `drawing1.xml.rels` map 57 floating images to title rows. Images use non-sequential filenames (`image1.png`–`image57.png`), so image mapping must come from drawing anchors, not filename order.
- `xl/media/` contains 57 PNGs totalling roughly 68 MB. They must be converted and compressed before web use.
- `Print Catalogue` contains 57 cleaned-up titles and can help normalise obvious capitalisation/spelling issues, but `Sheet1` remains the source of truth.
- `Sheet2` is a generated/sorted helper view, not an authoritative data source.
- The export contains no year, quantity, sticker colour/number, size, or notes. These values cannot be safely invented.

## Open decisions — answer before migration

- [ ] Confirm the live tab name: `Sheet1` or `Sheet 1`.
- [ ] Confirm the final GitHub Pages base URL for `Image URL` values (or approve relative `assets/posters/...` paths).
- [ ] Supply or confirm sticker colour and sticker number for each poster.
- [ ] Confirm starting quantities and whether quantity `1` is a safe default for every in-stock poster.
- [ ] Decide whether missing `Year`, `Size`, and `Public Notes` can be left blank.
- [ ] Confirm one shared volunteer password/PIN stored as `ADMIN_PASSWORD` in Apps Script Script Properties.
- [ ] Confirm whether volunteer mode is embedded in `index.html` or placed in `admin.html`.
- [ ] Confirm whether the raw unzipped export should be moved into `raw_export/` before being ignored by Git.

## Phase 1 — Audit, extract, and prepare migration data

- [ ] Write a small repeatable extraction script that parses `sharedStrings.xml`, `worksheets/sheet1.xml`, `drawings/drawing1.xml`, and the drawing relationships.
- [ ] Produce an intermediate title-to-image map keyed by spreadsheet row, explicitly flagging blank row 12 and any missing or duplicate images.
- [ ] Compare `Sheet1` titles with `Print Catalogue` and list proposed normalisations for review; do not silently rewrite titles.
- [ ] Convert all 57 mapped PNGs to web JPEGs in `assets/posters/`:
  - preserve aspect ratio;
  - `max-width: 640px`;
  - target roughly 40–100 KB per image;
  - use clean, predictable filenames derived from stable titles/slugs;
  - keep the image-map record linking each output file back to its source row.
- [ ] Visually spot-check a sample of converted images against title rows to catch anchor mistakes.
- [ ] Generate `migration/sheet1_import.csv` with exactly these columns:
  `Title`, `Year`, `Quantity`, `In Stock`, `Sticker Colour`, `Sticker Number`, `Size`, `Image URL`, `Public Notes`.
- [ ] Populate `In Stock` consistently with `Quantity > 0`; leave internal-only columns out of the public CSV.
- [ ] Validate the CSV: expected row count, non-empty titles, valid image paths/URLs, integer quantities, and unique `Sticker Colour` + `Sticker Number` combinations.
- [ ] Add `.gitignore` rules for the raw unzipped export internals (preferably after moving them to `raw_export/`).
- [ ] Present the CSV, image map, and normalisation list for review before any live import.

## Phase 2 — Build the Google Apps Script API

- [ ] Create `gas/Code.gs` using a named target sheet resolved from the confirmed tab name.
- [ ] Implement `doGet(e)`:
  - return only whitelisted public fields;
  - include only rows with `Quantity > 0`;
  - derive `In Stock` from quantity rather than trusting stale checkbox state;
  - use `CacheService` with a five-minute TTL;
  - return JSON via `ContentService.createTextOutput(...).setMimeType(...JSON)`.
- [ ] Implement `doPost(e)` accepting `text/plain;charset=utf-8` JSON payloads.
- [ ] Verify the supplied password server-side against `PropertiesService.getScriptProperties().getProperty('ADMIN_PASSWORD')`.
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

- [ ] Add `index.html`, `styles.css`, and `app.js` with no frameworks or build step.
- [ ] Configure the Apps Script Web App URL in a non-secret frontend config value.
- [ ] Build a dark, high-contrast, mobile-first layout suitable for dim foyers.
- [ ] Render a responsive poster grid using `loading="lazy"`.
- [ ] Add instant client-side search across title, year, sticker code, and public notes.
- [ ] Generate sticker-colour filter chips from the API response; support “All”.
- [ ] Add a tap-to-enlarge modal showing the poster and **“Ask at the desk for: [Colour] #[Number]”**.
- [ ] Add Volunteer Mode:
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

- [ ] Enable GitHub Pages for the repository and confirm the public URL.
- [ ] Set `ADMIN_PASSWORD` under Apps Script **Project Settings → Script Properties**.
- [ ] Deploy the Web App with **Execute as: Me** and **Who has access: Anyone**.
- [ ] Update the frontend config with the deployed Apps Script URL.
- [ ] Verify that deploying changes uses **Deploy → Manage deployments → Edit → New version → Deploy**, preserving the existing URL.
- [ ] Import the reviewed CSV into the live `Sheet 1` only after confirmation.
- [ ] Verify committee leads can still open and inspect the private sheet directly.
- [ ] Confirm the sheet is not published to the web.
- [ ] Test the public flow from a QR-code-sized mobile browser:
  - in-stock posters appear;
  - quantity `0` posters are hidden;
  - search and colour filters work;
  - sticker badge is readable.
- [ ] Test the volunteer flow:
  - wrong PIN is rejected;
  - correct PIN loads admin data;
  - stock changes persist and appear publicly after cache refresh;
  - stale-title writes are rejected.
- [ ] Confirm no secret, raw export file, or internal spreadsheet column is committed or exposed by `doGet`.
- [ ] Write `README.md` with setup, deployment, password rotation, cache behaviour, troubleshooting, and volunteer instructions.
- [ ] Generate/update the foyer QR code to point to the final GitHub Pages URL.

## Definition of done

- [ ] Patrons can browse, search, filter, and identify the exact rack sticker without signing in.
- [ ] Volunteers can update stock and edit entries from a phone using the server-side PIN.
- [ ] The sheet stays private; only whitelisted columns reach the browser.
- [ ] Concurrent writes are locked and validated.
- [ ] Images load quickly over GitHub Pages HTTPS.
- [ ] Total hosting cost remains £0/month.
- [ ] Documentation is sufficient for a volunteer to deploy future updates safely.
