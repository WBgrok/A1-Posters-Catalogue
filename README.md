# A1 Posters Catalogue

A free, mobile-first catalogue of spare cinema posters hosted on GitHub Pages.

The site uses two small Google services:

- a **published CSV** for public read-only data;
- a **Google Apps Script web app** for the volunteer “Give one away” action.

There is no framework, build step, database bill, or paid plan.

## Data flow

```text
Public site ── GET ──> Apps Script ── reads ──> Sheet1
Admin page ── POST ──> Apps Script ── writes ──> Sheet1 Quantity
Published CSV = fallback only
```

The published CSV URL and Apps Script URL are both public. The shared PIN is **not** public: it lives only in Apps Script Script Properties.

## Files

| Path | Purpose |
| :--- | :--- |
| `index.html` | Public catalogue |
| `admin.html` | Volunteer page: giveaway buttons and bulk-edit link helper |
| `app.js` | CSV loading, search, filters, poster modal |
| `admin.js` | PIN prompt, stock list, giveaway API calls |
| `config.js` | Public `dataUrl` and `apiUrl`; no secrets |
| `styles.css` | ActOne Cinema-inspired styling |
| `assets/posters/` | Optimised poster JPEGs |
| `assets/favicons/` | ActOne Cinema favicon files |
| `gas/Code.gs` | Apps Script giveaway endpoint |
| `migration/` | Generated import CSVs |
| `tools/` | Extraction/build scripts |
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
4. Add a property:
   - Name: `BOX_OFFICE_TOKEN`
   - Value: your shared volunteer PIN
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

### Bulk edits

For changing years, notes, or multiple quantities, use the **Open the stock sheet** box in `admin.html`. Ask a committee lead for the private Google Sheets edit link; it is deliberately not stored in the website.

## Public site

In GitHub:

1. **Settings → Pages**
2. Source: **Deploy from a branch**
3. Branch: `main`, Folder: `/ (root)`
4. Save.

Site URL:

<https://wbgrok.github.io/A1-Posters-Catalogue/>

Foyer QR codes should point there. Both pages include A–Z jump links at the top for quick navigation; letters with no posters are dimmed and cannot be followed. Titles are alphabetised ignoring a leading “The” or “A”, e.g. *The Lost King* is filed under **L**.

The two HTML files load CSS and JavaScript with a `?v=3` suffix. Bump that number when shipping frontend changes so browsers fetch the new files instead of a cached copy.

## Security notes

- The published CSV exposes **every column in the published tab**. Keep internal notes, contacts, costs, and private data in another unpublished tab.
- The Apps Script URL is public, but the endpoint rejects requests without the correct PIN.
- Do not put the PIN in `config.js`, `app.js`, `admin.js`, `gas/Code.gs`, CSVs, or documentation.
- The Google Sheets **edit** link is also a secret; share it out of band only.
- Image URLs are restricted to `https://...` or same-origin relative `assets/...` paths.
- Sheet text is rendered with `textContent`, never `innerHTML`.

## Maintenance

- `Year` values are currently blank and can be filled directly in `Sheet1`.
- Quantity `0` hides a poster; no `In Stock` column is used.
- Sticker `P` is the current batch identifier.
- Press **Refresh** on the public page after a Sheet edit if a change does not appear immediately.
