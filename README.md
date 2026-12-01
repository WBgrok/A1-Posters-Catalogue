# A1 Posters Catalogue

A free, mobile-first catalogue of spare cinema posters hosted on GitHub Pages.

There is **no Google Apps Script** in this version. The public site reads a published CSV from Google Sheets; volunteers edit the Sheet directly using a private edit link.

## Data flow

```text
Google Sheet (Sheet1)
        │  File → Share → Publish to web → CSV
        ▼
config.js → dataUrl
        ▼
index.html + app.js on GitHub Pages
```

Volunteers do not sign in to the website. They open the Google Sheet directly, change `Quantity` and other fields, save, then reload the public catalogue.

## Set up the published data

1. Import `migration/sheet1_import.csv` into `Sheet1` of the Google Sheet.
2. In Google Sheets, open **File → Share → Publish to web**.
3. Publish **only `Sheet1`** as **CSV**.
4. Copy the published URL; it will look similar to:

   ```text
   https://docs.google.com/spreadsheets/d/e/2PACX.../pub?gid=0&single=true&output=csv
   ```

5. Paste it into `config.js`:

   ```js
   window.CATALOGUE_CONFIG = Object.freeze({
     siteTitle: 'A1 Posters Catalogue',
     dataUrl: 'PASTED_PUBLISHED_CSV_URL',
     localFallback: 'migration/sheet1_import.csv'
   });
   ```

6. Commit and push. GitHub Pages will update automatically.

Until `dataUrl` is set, the site loads `migration/sheet1_import.csv` from this repository and shows a small notice. That makes it usable immediately and easy to test.

## Publish the site

In GitHub:

1. Open **Settings → Pages**.
2. Set **Source** to **Deploy from a branch**.
3. Choose **Branch: `main`**, **Folder: `/ (root)`**.
4. Save.

The site is available at:

<https://wbgrok.github.io/A1-Posters-Catalogue/>

## Volunteers

`admin.html` does not contain a password or a stored Sheet link. Ask a committee lead for the private Google Sheets edit link, paste it into the Volunteer Mode box, and click **Open sheet**.

Useful edits:

- `Quantity` — set to `0` to hide a poster from patrons.
- `In Stock` — keep ticked when Quantity is above zero.
- `Year` — currently blank; fill in whenever confirmed.
- `Public Notes` — short condition or variant notes.
- `Sticker Number` — currently `P` for every poster.

After saving, reload the public page or press **Refresh**.

## Security notes

- The published CSV URL is public and safe to put in `config.js`, but it exposes **every column in the published tab**. Do not put internal notes, contacts, or costs in `Sheet1`; use another unpublished tab.
- The Google Sheets **edit** link is a secret. Do not put it in this repository, `config.js`, `admin.html`, or any public page.
- There is no client-side PIN in this version; a client-side PIN would not provide real security.

## Files

- `index.html` — public catalogue
- `admin.html` — volunteer instructions and temporary link opener
- `app.js` — CSV loading, search, filters, poster modal
- `styles.css` — dark mobile-first styling
- `config.js` — public configuration
- `migration/` — generated import CSV and year tracking
- `tools/` — repeatable extraction/build scripts
- `raw_export/` — ignored raw XLSX internals, retained locally only
