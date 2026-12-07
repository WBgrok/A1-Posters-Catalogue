# A1 Posters Catalogue

A free, mobile-first catalogue of spare cinema posters hosted on GitHub Pages.

The site uses two small Google services:

- a **published CSV** for public read-only data;
- a **Google Apps Script web app** for the volunteer “Give one away” action and the owner-only “add poster” action.

There is no framework, build step, database bill, or paid plan.

## Data flow

```text
Public site  ── GET ──>  Apps Script ── reads ──> Sheet1
Admin page   ── POST ─>  Apps Script ── writes ─> Sheet1 Quantity
Owner script ── POST ─>  Apps Script ── writes ─> Sheet1 new row
Published CSV = fallback only
```

The published CSV URL and Apps Script URL are both public. The volunteer PIN and the owner PIN are **not** public: they live only in Apps Script Script Properties.

## Files

| Path | Purpose |
| :--- | :--- |
| `index.html` | Public catalogue |
| `admin.html` | Volunteer page: PIN unlock and giveaway buttons |
| `app.js` | CSV loading, search, poster modal |
| `admin.js` | PIN prompt, stock list, giveaway API calls |
| `config.js` | Public `dataUrl` and `apiUrl`; no secrets |
| `styles.css` | ActOne Cinema-inspired styling |
| `assets/posters/` | Optimised master poster JPEGs (used by the detail modal) |
| `assets/posters/thumbs/` | 320px thumbnails used by the catalogue and stock grids |
| `assets/favicons/` | ActOne Cinema favicon files |
| `gas/Code.gs` | Apps Script read, giveaway, and add endpoint |
| `migration/` | Generated import CSVs |
| `promos/` | Generated promo composites and QR codes |
| `tools/` | Extraction/build scripts |
| `tools/build_thumbnails.py` | Idempotent thumbnail builder; rerun to repair missing/corrupt files |
| `tools/sync_sheet1.py` | Refreshes the local Sheet1 CSV from the remote sheet |
| `tools/add_poster_local.py` | Ignored, local-only owner script; contains the admin PIN |
| `raw_export/` | Ignored raw XLSX internals, retained locally only |

## Public data setup

1. Import `migration/sheet1_import.csv` into `Sheet1`.
2. In Google Sheets, open **File → Share → Publish to web**.
3. Publish **only `Sheet1`** as **CSV**.
4. Copy the published URL into `config.js` → `dataUrl`.

The published CSV is used only as a fallback when `apiUrl` is not configured. Until `dataUrl` is set, that fallback uses `migration/sheet1_import.csv` from this repository.

## Giveaway endpoint setup

A personal Google account is sufficient. You do not need Google Workspace or a paid plan.

1. Open the Sheet and choose **Extensions → Apps Script**.
2. Paste the contents of `gas/Code.gs` into the editor and save.
3. Open **Project Settings → Script Properties**.
4. Add two properties:
   - `BOX_OFFICE_TOKEN` — the shared volunteer PIN used by `admin.html`
   - `ADMIN_TOKEN` — your own PIN used only by the local add-poster script
5. Run `testAuthorisation()` once and grant access.
   - With a personal account, Google may show “This app isn’t verified”.
   - Choose **Advanced → Go to [project name] (unsafe)**; you are authorising your own script.
6. Choose **Deploy → New deployment → Web app**:
   - **Execute as:** `Me`
   - **Who has access:** `Anyone`
7. Copy the `/exec` URL into `config.js` → `apiUrl`.

For future code changes, use:

**Deploy → Manage deployments → Edit → New version → Deploy**

That keeps the same URL.

## Volunteers

Open `admin.html`.

### Give one away

1. Enter the shared PIN and click **Unlock**.
2. Find the poster; tick **Hide unavailable** to show only posters with stock.
3. Click **Give one away**.

The script finds the exact title in `Sheet1`, subtracts `1` from `Quantity`, and returns the new value. When quantity reaches `0`, the poster disappears from the public catalogue after the public page is refreshed. The public page reads live data from the same script, so there is no published-CSV delay.

The PIN is held only in memory for that page session. It is not written to browser storage or source code. An incorrect PIN produces a prominent red warning.

### Adding posters (owner only)

Use the local, Git-ignored `tools/add_poster_local.py` helper. Set `ADMIN_PIN` in that file to the same value as the `ADMIN_TOKEN` Script Property, then run:

```bash
python tools/add_poster_local.py "Film Title" P "https://example.com/quad.jpg" --notes "Small crease" --quantity 3
```

The helper downloads the image (or reads a local file), resizes it to a maximum width of 640px, converts it to a progressive JPEG under 100 KB, and saves it as `assets/posters/<slug>.jpg`. It also creates a 320px thumbnail at `assets/posters/thumbs/<slug>.jpg`. It then adds a row pointing at the master local path; the frontend derives the thumbnail path. Aspect ratio is preserved — it does not crop — so unusually tall or wide images produce a warning but still display with letterboxing.

Passing a local image path works too, e.g. `photo.jpg`, `./images/poster.webp`, `assets/posters/film-title.jpg`, `~/Downloads/poster.png`, or an absolute path. Relative paths are checked from the current working directory first, then the repository root. If the target filename already exists, add `--overwrite` to replace it.

The sticker code is mandatory; pass it as the second argument (for example `P`, `12`, or `A4`). The script adds one row with that `Sticker Number`, a blank `Year`, and your optional notes. Quantity defaults to `1`; use `--quantity N` to set a different non-negative stock count. If the title already exists in `Sheet1`, the script adds `N` to that row's `Quantity` instead and writes no image files. **Commit and push both generated images after a successful new-poster run**, otherwise GitHub Pages will not serve them.

If a thumbnail is missing or corrupt, regenerate it without touching the master images:

```bash
cd tools && python build_thumbnails.py
```

The tool skips valid thumbnails, so it is safe to rerun. Use `--force` to rebuild all thumbnails or `--check` to report problems without writing files.

Before the script works, deploy the updated `gas/Code.gs` as a **new version** of the existing web app. The `/exec` URL stays the same. The helper calls an owner-only `check` action before it touches any image files; an older deployment will reject that action safely.

For editing `Year` or existing notes, continue to edit `Sheet1` directly with the private edit link. Front of house staff do not need that link.

## Public site

In GitHub:

1. **Settings → Pages**
2. Source: **Deploy from a branch**
3. Branch: `main`, Folder: `/ (root)`
4. Save.

Site URL:

<https://wbgrok.github.io/A1-Posters-Catalogue/>

Foyer QR codes should point there. Both pages include `0-9` and A–Z jump links at the top for quick navigation. Titles are alphabetised ignoring a leading “The” or “A”, e.g. *The Lost King* is filed under **L**; titles starting with a digit, such as *20,000 Species of Bees*, are filed under **0-9**.

The two HTML files load CSS and JavaScript with a `?v=11` suffix. Bump that number in both HTML files when shipping frontend changes so browsers fetch the new files instead of a cached copy. `config.js` also has `assetVersion`, which is appended as `?v=11` to local poster/thumbnail URLs; bump it when replacing image files with the same names.

## Security notes

- The published CSV exposes **every column in the published tab**. Keep internal notes, contacts, costs, and private data in another unpublished tab.
- The Apps Script URL is public, but each write action rejects requests without its correct PIN.
- Do not put either PIN in `config.js`, `app.js`, `admin.js`, `gas/Code.gs`, CSVs, or documentation.
- `tools/add_poster_local.py` is ignored by Git because it contains `ADMIN_PIN`. Never force-add it.
- The Google Sheets **edit** link is a secret; the catalogue owner keeps it out of the website and Git.
- Image URLs are restricted to `https://...` or same-origin relative `assets/...` paths.
- Sheet text is rendered with `textContent`, never `innerHTML`.

## Maintenance

- New rows added by the helper default to Quantity `1` and sticker `P`.
- `Year` values are currently blank and can be filled directly in `Sheet1`.
- Quantity `0` hides a poster; no `In Stock` or `Sticker Colour` column is used.
- `Sticker Number` holds the batch code patrons ask for; `P` is the current code.
- Press **Refresh** on the public page after a Sheet edit if a change does not appear immediately.
