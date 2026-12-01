# TODO — Community Cinema Spare Poster Catalogue

## Current architecture

The original Apps Script architecture in `AGENTS.md` has been deliberately superseded by the user's chosen **published CSV** approach:

- No Apps Script code, deployment, `ADMIN_PASSWORD`, or server-side API.
- The public site fetches a published CSV URL from Google Sheets.
- Volunteers edit `Sheet1` directly using a private edit link.
- Security relies on keeping the edit link private; the published CSV URL is public.

## Completed

- [x] Read `AGENTS.md`.
- [x] Moved the unzipped XLSX internals to `raw_export/` and added it to `.gitignore`; files remain on disk locally.
- [x] Confirmed the target tab is `Sheet1`.
- [x] Confirmed the sticker is `P`; use `Sticker Number = P` and leave `Sticker Colour` blank.
- [x] Confirmed `The audience` is excluded.
- [x] Confirmed titles should be normalised for public display.
- [x] Confirmed all `Year` values stay blank for now and will be filled later directly in the Sheet.
- [x] Removed the `In Stock` column; `Quantity > 0` is the only stock signal.
- [x] Confirmed default quantity `1`, `Brides = 2`, `MadFabulous = 2`, `The Lost King = 3`.
- [x] Confirmed out-of-stock posters: `The Fifth Step`, `Stitch Head`, `La Sonnambula (Royal Ballet)`, `Hitpig!`, `Lilo & Stitch`, `How to Blow Up a Pipeline`.
- [x] Committed and pushed the stub; GitHub Pages is reachable.
- [x] Extracted 57 mapped poster images into `assets/posters/` — about 3.1 MB total, max 99 KB each.
- [x] Generated `migration/extracted.csv`, `migration/years.csv`, and `migration/sheet1_import.csv`.
- [x] Built the CSV-driven public frontend: search, refresh, in-stock filtering, sticker badge, poster modal, blank-year handling.
- [x] Built `admin.html` as a private-link opener and editing guide, with no stored link or password.

## Remaining setup

- [ ] Commit and push the generated images, migration CSVs, tools, and new frontend.
- [ ] Import `migration/sheet1_import.csv` into `Sheet1` in the live Google Sheet.
- [ ] Publish **only `Sheet1`** as CSV via **File → Share → Publish to web**.
- [ ] Paste the published CSV URL into `config.js` → `dataUrl`.
- [ ] Commit and push the `config.js` change.
- [ ] Confirm the public site loads the published Sheet rather than the local fallback.
- [ ] Share the Google Sheets edit link privately with volunteers; keep it out of Git and all public pages.
- [ ] Test on a phone:
  - in-stock posters appear;
  - quantity `0` posters are hidden;
  - search works;
  - the `P` badge is readable in the modal;
  - refresh picks up a Sheet change.
- [ ] Generate/update the foyer QR code to point to the final GitHub Pages URL.

## Later improvements

- [ ] Fill in `Year` directly in `Sheet1` when confirmed.
- [ ] Add colour stickers later if the batch changes; the code already supports optional colour chips.
- [ ] Expand this README after the first live deployment if volunteers need more detail.

## Definition of done

- [ ] Patrons can browse, search, and identify the `P` sticker without signing in.
- [ ] Volunteers can edit stock directly in the private Sheet from a phone.
- [ ] Only the published tab's columns reach the browser.
- [ ] Images load quickly over GitHub Pages HTTPS.
- [ ] Total hosting cost remains £0/month.
