#!/usr/bin/env python3
"""Build layered poster promo images and a QR code for the public catalogue.

Refreshes migration/sheet1_import.csv from the remote Sheet1 first, so
zero-quantity posters are excluded. Use --no-sync to skip that step.

Run from anywhere:
    python promos/build_promos.py

Outputs are written next to this script in promos/.
Requires Pillow and qrcode.
"""

import argparse
import csv
import random
import subprocess
import sys
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
POSTERS_DIR = ROOT / "assets" / "posters"
IMPORT_CSV = ROOT / "migration" / "sheet1_import.csv"
OUT_DIR = ROOT / "promos"
SYNC_SCRIPT = ROOT / "tools" / "sync_sheet1.py"

PUBLIC_URL = "https://wbgrok.github.io/A1-Posters-Catalogue/"

WIDTH, HEIGHT = 1800, 1350
BG = (230, 226, 214, 255)
SURFACE = (255, 255, 251, 255)
INK = (24, 22, 23)
BRAND = (150, 8, 12)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["C:/Windows/Fonts/impact.ttf"] if bold else ["C:/Windows/Fonts/arial.ttf"]
    )
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def available_posters() -> list[Path]:
    """Use posters that are in stock in the shipped import, not the zero rows."""
    paths: list[Path] = []

    if IMPORT_CSV.exists():
        with IMPORT_CSV.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                if (row.get("Quantity") or "").strip() == "0":
                    continue
                relative = (row.get("Image URL") or "").strip()
                if relative:
                    candidate = ROOT / relative
                    if candidate.exists():
                        paths.append(candidate)

    if not paths:
        paths = sorted(POSTERS_DIR.glob("*.jpg"))

    return paths


def average_colour(path: Path) -> tuple[int, int, int]:
    with Image.open(path) as image:
        return image.convert("RGB").resize((1, 1)).getpixel((0, 0))


def varied_picks(paths: list[Path], count: int, seed: int) -> list[Path]:
    """Greedily choose posters with different average colours."""
    rng = random.Random(seed)
    candidates = list(paths)
    rng.shuffle(candidates)

    colours = {path: average_colour(path) for path in candidates}
    picks = [candidates.pop()]

    while len(picks) < count:
        best = None
        best_distance = -1
        for path in candidates:
            distance = min(
                sum((a - b) ** 2 for a, b in zip(colours[path], colours[other]))
                for other in picks
            )
            if distance > best_distance:
                best_distance = distance
                best = path
        picks.append(best)
        candidates.remove(best)

    return picks


def new_canvas() -> Image.Image:
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(canvas)
    draw.polygon(
        [(0, HEIGHT), (0, HEIGHT - 360), (WIDTH, HEIGHT - 900), (WIDTH, HEIGHT)],
        fill=(BRAND[0], BRAND[1], BRAND[2], 18),
    )
    draw.rectangle([18, 18, WIDTH - 19, HEIGHT - 19], outline=(*BRAND, 70), width=4)
    return canvas


def rotated_poster(path: Path, width: int, angle: float) -> Image.Image:
    with Image.open(path) as opened:
        image = opened.convert("RGBA")
    height = int(image.height * width / image.width)
    image = image.resize((width, height), Image.Resampling.LANCZOS)
    return image.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)


def paste_layer(
    canvas: Image.Image,
    path: Path,
    center: tuple[int, int],
    width: int,
    angle: float,
) -> None:
    layer = rotated_poster(path, width, angle)
    x = int(center[0] - layer.width / 2)
    y = int(center[1] - layer.height / 2)

    shadow_mask = layer.getchannel("A").point(lambda value: int(value * 0.32))
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow.putalpha(shadow_mask)
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas.paste(shadow, (x + 16, y + 20), shadow)
    canvas.paste(layer, (x, y), layer)


def build_fan(paths: list[Path], seed: int) -> Image.Image:
    canvas = new_canvas()
    picks = varied_picks(paths, 5, seed)
    specs = [
        ((430, 740), 940, -10),
        ((1370, 740), 940, 10),
        ((635, 680), 1000, -5),
        ((1165, 680), 1000, 5),
        ((900, 650), 1080, 0),
    ]
    for path, (center, width, angle) in zip(picks, specs):
        paste_layer(canvas, path, center, width, angle)
    return canvas.convert("RGB")


def build_stack(paths: list[Path], seed: int) -> Image.Image:
    canvas = new_canvas()
    picks = varied_picks(paths, 6, seed)
    rng = random.Random(seed + 1)
    for index, path in enumerate(picks):
        center = (520 + index * 150, 420 + index * 125)
        angle = rng.uniform(-5, 5)
        paste_layer(canvas, path, center, 880, angle)
    return canvas.convert("RGB")


def build_scatter(paths: list[Path], seed: int) -> Image.Image:
    canvas = new_canvas()
    picks = varied_picks(paths, 7, seed)
    specs = [
        ((430, 390), 620, -7),
        ((900, 350), 640, 4),
        ((1370, 400), 620, -4),
        ((420, 930), 640, 6),
        ((900, 980), 660, -3),
        ((1390, 920), 620, 7),
        ((900, 670), 720, 0),
    ]
    for path, (center, width, angle) in zip(picks, specs):
        paste_layer(canvas, path, center, width, angle)
    return canvas.convert("RGB")


def build_hero(paths: list[Path], seed: int) -> Image.Image:
    canvas = new_canvas()
    picks = varied_picks(paths, 5, seed)
    specs = [
        ((570, 430), 820, -11),
        ((1230, 430), 820, 10),
        ((570, 920), 820, 8),
        ((1230, 920), 820, -8),
        ((900, 675), 1060, -1),
    ]
    for path, (center, width, angle) in zip(picks, specs):
        paste_layer(canvas, path, center, width, angle)
    return canvas.convert("RGB")


def make_qr_image() -> Image.Image:
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4,
    )
    qr.add_data(PUBLIC_URL)
    qr.make(fit=True)
    image = qr.make_image(fill_color=INK, back_color=(255, 255, 251)).convert("RGB")
    return image.resize((1200, 1200), Image.Resampling.NEAREST)


def add_qr_panel(
    composite: Image.Image,
    qr: Image.Image,
    position: tuple[int, int] = (1420, 930),
) -> Image.Image:
    image = composite.copy()
    draw = ImageDraw.Draw(image, "RGBA")

    caption = "Scan to see our full catalogue!"
    font = load_font(24, bold=True)
    caption_box = draw.textbbox((0, 0), caption, font=font)
    caption_width = caption_box[2] - caption_box[0]
    caption_height = caption_box[3] - caption_box[1]

    padding = 18
    gap = 6
    qr_size = 300
    panel_width = max(qr_size, caption_width) + padding * 2
    panel_height = padding + qr_size + gap + caption_height + padding
    x, y = position

    draw.rounded_rectangle(
        [x, y, x + panel_width, y + panel_height],
        radius=18,
        fill=(255, 255, 251, 250),
        outline=(*BRAND, 255),
        width=5,
    )

    small_qr = qr.resize((qr_size, qr_size), Image.Resampling.NEAREST)
    image.paste(small_qr, (x + padding, y + padding))

    text_x = x + (panel_width - caption_width) / 2 - caption_box[0]
    text_y = y + padding + qr_size + gap - caption_box[1]
    draw.text((text_x, text_y), caption, font=font, fill=INK)

    return image


def make_labelled_qr(qr: Image.Image) -> Image.Image:
    canvas = Image.new("RGB", (1200, 1480), (255, 255, 251))
    draw = ImageDraw.Draw(canvas)

    draw.text(
        (600, 70),
        "A1 POSTERS",
        font=load_font(64, bold=True),
        fill=BRAND,
        anchor="ma",
    )
    canvas.paste(qr, (0, 170))

    draw.text(
        (600, 1400),
        PUBLIC_URL,
        font=load_font(28),
        fill=INK,
        anchor="mm",
    )
    return canvas


def make_contact_sheet(composites: dict[str, Image.Image]) -> Image.Image:
    thumb_width, thumb_height = 820, 615
    label_height = 46
    gap = 20
    canvas = Image.new(
        "RGB",
        (thumb_width * 2 + gap * 3, (thumb_height + label_height) * 2 + gap * 3),
        (255, 255, 251),
    )
    draw = ImageDraw.Draw(canvas)

    for index, (name, image) in enumerate(composites.items()):
        column = index % 2
        row = index // 2
        x = gap + column * (thumb_width + gap)
        y = gap + row * (thumb_height + label_height + gap)
        thumbnail = image.resize((thumb_width, thumb_height), Image.Resampling.LANCZOS)
        canvas.paste(thumbnail, (x, y))
        draw.text(
            (x + 10, y + thumb_height + 8),
            name,
            font=load_font(28, bold=True),
            fill=BRAND,
        )

    return canvas


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-sync",
        action="store_true",
        help="Skip refreshing migration/sheet1_import.csv first",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if not args.no_sync:
        print("Refreshing local Sheet1 copy...", flush=True)
        subprocess.run([sys.executable, str(SYNC_SCRIPT)], check=True)

    paths = available_posters()
    if len(paths) < 7:
        raise SystemExit("Need at least seven in-stock posters to build promos.")

    composites = {
        "composite_fan.jpg": build_fan(paths, seed=11),
        "composite_stack.jpg": build_stack(paths, seed=23),
        "composite_scatter.jpg": build_scatter(paths, seed=37),
        "composite_hero.jpg": build_hero(paths, seed=53),
    }

    for name, image in composites.items():
        image.save(OUT_DIR / name, format="JPEG", quality=90, optimize=True)
        print("Wrote", OUT_DIR / name)

    contact_sheet = make_contact_sheet(composites)
    contact_sheet.save(OUT_DIR / "contact_sheet.jpg", quality=88, optimize=True)
    print("Wrote", OUT_DIR / "contact_sheet.jpg")

    qr = make_qr_image()
    qr.save(OUT_DIR / "qr_public_url.png")
    print("Wrote", OUT_DIR / "qr_public_url.png")

    labelled_qr = make_labelled_qr(qr)
    labelled_qr.save(OUT_DIR / "qr_public_url_labelled.png")
    print("Wrote", OUT_DIR / "qr_public_url_labelled.png")

    qr_composites = {}

    fan_with_qr = add_qr_panel(composites["composite_fan.jpg"], qr)
    fan_with_qr.save(OUT_DIR / "composite_fan_with_qr.jpg", quality=92, optimize=True)
    print("Wrote", OUT_DIR / "composite_fan_with_qr.jpg")
    qr_composites["composite_fan_with_qr.jpg"] = fan_with_qr

    scatter_sources = {
        "composite_scatter_with_qr.jpg": composites["composite_scatter.jpg"],
        "composite_scatter_with_qr_b.jpg": build_scatter(paths, seed=71),
        "composite_scatter_with_qr_c.jpg": build_scatter(paths, seed=97),
    }

    for name, source in scatter_sources.items():
        version = add_qr_panel(source, qr)
        version.save(OUT_DIR / name, quality=92, optimize=True)
        print("Wrote", OUT_DIR / name)
        qr_composites[name] = version

    contact_sheet_qr = make_contact_sheet(qr_composites)
    contact_sheet_qr.save(OUT_DIR / "contact_sheet_qr.jpg", quality=88, optimize=True)
    print("Wrote", OUT_DIR / "contact_sheet_qr.jpg")


if __name__ == "__main__":
    main()
