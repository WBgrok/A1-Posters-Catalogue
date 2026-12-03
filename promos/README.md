# Promo images

Generated from the in-stock posters in `assets/posters/` by `build_promos.py`.

## Pick a composite

- `contact_sheet.jpg` — all four options side by side
- `composite_fan.jpg` — five posters fanned out
- `composite_stack.jpg` — six posters stacked diagonally
- `composite_scatter.jpg` — seven posters in a loose overlapping grid
- `composite_hero.jpg` — four posters behind one large feature poster
- `composite_fan_with_qr.jpg` — fan option with a tight panel containing the QR and the line “Scan to see our full catalogue!”
- `composite_scatter_with_qr.jpg` — scatter option with the same tight QR panel
- `composite_scatter_with_qr_b.jpg` and `composite_scatter_with_qr_c.jpg` — two more scatter options with different poster selections
- `contact_sheet_qr.jpg` — all four QR-built-in options side by side

All composites are 1800×1350 JPEGs.

## QR codes

- `qr_public_url.png` — bare 1200×1200 QR code
- `qr_public_url_labelled.png` — QR code with an “A1 POSTERS” heading and the URL underneath

Both encode:

<https://wbgrok.github.io/A1-Posters-Catalogue/>

The QR codes use high error correction and include a quiet zone, so they can be printed at a small size.

## Regenerate

Requires Pillow and qrcode:

```bash
python -m pip install Pillow qrcode
python promos/build_promos.py
python promos/build_promos.py "The Lost King" Brides MadFabulous
```

`build_promos.py` first runs `tools/sync_sheet1.py`, which refreshes `migration/sheet1_import.csv` from Apps Script (falling back to the published CSV). It then skips posters with `Quantity = 0`. Use `--no-sync` if you want to build from the current local CSV without a network call.

You can supply up to seven film names positionally. Spaces are turned into hyphens to match the poster filenames, so `"The Lost King"` uses `assets/posters/the-lost-king.jpg`. Names are quoted only because of the spaces in the shell. Named posters take priority in this order: middle, top left, bottom left, top right, bottom right, top middle, bottom middle. Any remaining scatter locations are filled randomly. Other composites also include the named posters first.

The random seeds are fixed, so rerunning with the same data and film names produces the same layouts.
