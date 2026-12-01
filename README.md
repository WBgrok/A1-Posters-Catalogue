# A1 Posters Catalogue

This repository will host a free, mobile-first catalogue of spare cinema posters on GitHub Pages.

Current state: a deliberately small **stub** is in place so the Pages URL can be created and tested before the full catalogue is built.

## Put the stub online

From the repository root:

```bash
git add -A
git commit -m "Add catalogue stub and ignore raw export"
git push origin main
```

`git add -A` also records the move of the raw XLSX internals into `raw_export/`. The files remain on your computer; only the old tracked copies are removed from the repository.

Then, on GitHub:

1. Open **Settings → Pages**.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Choose **Branch: main** and **Folder: / (root)**.
4. Click **Save**.

After a minute or so, the site should be available at:

<https://wbgrok.github.io/A1-Posters-Catalogue/>

Check these two pages:

- `/` — the public placeholder
- `/admin.html` — the volunteer placeholder

## Changing settings later

Edit `config.js`:

```js
window.CATALOGUE_CONFIG = Object.freeze({
  siteTitle: 'A1 Posters Catalogue',
  apiUrl: '',
  useStubData: true
});
```

- Keep `useStubData: true` until the Apps Script API exists.
- Once deployed, paste the Web App URL into `apiUrl` and set `useStubData: false`.
- Push the change; GitHub Pages will update automatically.

Never put the volunteer password in `config.js`, `app.js`, `admin.js`, `gas/Code.gs`, or any committed file. It belongs only in Apps Script **Project Settings → Script Properties** as `ADMIN_PASSWORD`.

## Image paths

Poster URLs will be relative, for example:

```text
assets/posters/a-film-title.jpg
```

Relative paths work regardless of the final GitHub Pages domain or repository subpath, so no base URL needs to be decided now.

## Next steps

See `TODO.md` for the full implementation plan.
