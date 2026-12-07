# TODO — Community Cinema Spare Poster Catalogue

## Current architecture

The site uses a hybrid of two free Google services:

- Public reads come from the **same Apps Script web app** via `doGet`, so quantity changes appear immediately.
- Volunteer “Give one away” and owner “add poster” writes go through `doPost`.
- The published `Sheet1` CSV and local import CSV are fallbacks only.
- There is no client-side PIN storage, no database, and no paid service.

```text
Public site  ── GET ──>  Apps Script ── reads ──> Sheet1
Admin page   ── POST ─>  Apps Script ── writes ─> Sheet1 Quantity
Owner script ── POST ─>  Apps Script ── writes ─> Sheet1 new row
Published CSV = fallback only
```

The published CSV URL and Apps Script URL are public configuration in `config.js`. The volunteer PIN is `BOX_OFFICE_TOKEN`; the owner PIN is `ADMIN_TOKEN`, both stored only in Apps Script Script Properties.

## Completed

- [x] Read the original `AGENTS.md`, then updated it to match the current implementation.
- [x] Moved raw XLSX internals to `raw_export/` and ignored them; files remain locally.
- [x] Confirmed live tab name `Sheet1`.
- [x] Confirmed sticker `P`; `Sticker Number = P`. `Sticker Colour` was removed from the Sheet.
- [x] Excluded `The audience`.
- [x] Normalised display titles.
- [x] Left all `Year` values blank for later direct Sheet editing.
- [x] Removed `In Stock` and `Size`; `Quantity > 0` is the only stock signal.
- [x] Default quantity `1`, `Brides = 2`, `MadFabulous = 2`, `The Lost King = 3`.
- [x] Six zero-quantity posters: `The Fifth Step`, `Stitch Head`, `La Sonnambula (Royal Ballet)`, `Hitpig!`, `Lilo & Stitch`, `How to Blow Up a Pipeline`.
- [x] Extracted and compressed 57 poster images into `assets/posters/`.
- [x] Generated `migration/extracted.csv`, `migration/years.csv`, and `migration/sheet1_import.csv`.
- [x] Imported the CSV and published `Sheet1` as CSV.
- [x] Built and deployed the public CSV-driven catalogue.
- [x] Applied ActOne Cinema-inspired styling.
- [x] Added the ActOne Cinema favicon files.
- [x] Created and deployed `gas/Code.gs` for one-click quantity reduction.
- [x] Set `BOX_OFFICE_TOKEN` in Apps Script Script Properties.
- [x] Added `apiUrl` to `config.js`.
- [x] Added PIN unlock, poster list, search, Hide unavailable, refresh, and “Give one away” buttons to `admin.html`/`admin.js`; wrong PIN shows a prominent error.
- [x] Added live JSON reads to `doGet` and switched both pages off the lagging published CSV.
- [x] Added `0-9` and A–Z jump links and group headings to both public and admin pages.
- [x] Restored the proven nested letter-group / poster-grid layout from 373c132 after a container-level grid change broke the card layout; asset URLs are cache-busted.
- [x] Alphabetical sorting and groups ignore leading “The” and “A” on both pages; digit-leading titles go under `0-9`.
- [x] Fixed card caption contrast: resting titles are dark on light, hover/focus titles are white on burgundy with an amber sticker.
- [x] Added `gas/Code.gs`, favicon, and Apps Script setup notes to documentation.
- [x] Added `tools/sync_sheet1.py` and wired promo generation to refresh before building.
- [x] Generated 57 thumbnails in `assets/posters/thumbs/` and an idempotent `tools/build_thumbnails.py` repair tool.
- [x] Public cards and admin stock rows load thumbnails; the modal keeps the full-size master.
- [x] Removed obsolete `In Stock` and `Sticker Colour` handling from Apps Script, frontend, helper tools, and docs.
- [x] Existing titles passed to `add_poster_local.py` now increase `Quantity`; new images are checked/staged first and discarded on duplicates.
- [x] Confirmed digit-leading titles (for example `20,000 Species of Bees`) display in the catalogue and have their own `0-9` group.

## Remaining checks

- [ ] Redeploy `gas/Code.gs` as a **new version** of the existing deployment so the updated read/check/add actions are live and the `/exec` URL stays the same.
- [ ] Set `ADMIN_TOKEN` in Apps Script Script Properties and `ADMIN_PIN` in the ignored local helper.
- [ ] Test one new add-poster run, commit/push both the resized image and thumbnail, and confirm the new row appears after Refresh.
- [ ] Test one repeat add-poster run and confirm only `Quantity` increases with no new image files.
- [ ] Commit and push the latest changes.
- [ ] Open `admin.html` on a phone:
  - enter the PIN;
  - confirm the stock list loads;
  - test one giveaway on a poster with quantity above `1`;
  - confirm the public catalogue shows the new quantity after Refresh.
- [ ] Confirm a wrong PIN is rejected and hides the stock panel.
- [ ] Confirm a quantity `0` poster shows **Already given** and cannot be clicked.
- [ ] Confirm duplicate-title protection by checking there are no duplicate `Title` values in `Sheet1`.
- [ ] Generate/update the foyer QR code to point to the GitHub Pages URL.

## Later improvements

- [ ] Fill in `Year` directly in `Sheet1` when confirmed.
- [ ] Add an undo/`+1` action only if volunteers request it.

## Definition of done

- [ ] Patrons can browse, search, and identify the `P` sticker without signing in.
- [ ] Volunteers can reduce stock in one click from `admin.html`.
- [ ] Catalogue owner can add posters via the ignored local script and edit directly in the private Sheet.
- [ ] Only the published tab's columns reach the browser.
- [ ] Neither PIN is present in Git or browser storage.
- [ ] Images and favicon load over GitHub Pages HTTPS.
- [ ] Total hosting cost remains £0/month.
