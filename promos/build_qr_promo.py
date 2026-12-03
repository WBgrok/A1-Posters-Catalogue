#!/usr/bin/env python3
"""Build portrait QR posters with a tiled poster background.

Each 1200x1800 poster uses all in-stock posters in a random order as a
tiled background, with a central panel containing the QR code and the
message "Scan to see our full catalogue!". Three different layouts are
generated with fixed seeds. Outputs are written next to this script in
promos/. Requires Pillow and qrcode.
"""

import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from build_promos import (
    BG,
    BRAND,
    INK,
    OUT_DIR,
    PUBLIC_URL,
    SYNC_SCRIPT,
    available_posters,
    load_font,
    make_qr_image,
)

WIDTH, HEIGHT = 1200, 1800
SEEDS = (101, 202, 303)
MESSAGE = "Scan to see our full catalogue!"


def tiled_background(paths: list[Path], seed: int) -> Image.Image:
    """Tile all posters across a portrait canvas in a shuffled order."""
    rng = random.Random(seed)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
    ordered = list(paths)
    rng.shuffle(ordered)

    # Three columns, with the poster aspect ratio preserved.
    columns = 3
    tile_width = WIDTH // columns
    rows = math.ceil(len(ordered) / columns)
    tile_height = HEIGHT // rows

    for index, path in enumerate(ordered):
        column = index % columns
        row = index // columns
        x = column * tile_width
        y = row * tile_height
        with Image.open(path) as opened:
            image = opened.convert("RGB")
        # Cover the tile without distortion, cropping the excess.
        scale = max(tile_width / image.width, tile_height / image.height)
        size = (math.ceil(image.width * scale), math.ceil(image.height * scale))
        image = image.resize(size, Image.Resampling.LANCZOS)
        left = (image.width - tile_width) // 2
        top = (image.height - tile_height) // 2
        canvas.paste(
            image.crop((left, top, left + tile_width, top + tile_height)),
            (x, y),
        )

    return canvas


def add_central_panel(image: Image.Image, qr: Image.Image) -> Image.Image:
    draw = ImageDraw.Draw(image, "RGBA")
    heading = "Our Posters"
    heading_font = load_font(58, bold=True)
    message_font = load_font(30, bold=True)

    def text_width(text: str, font) -> int:
        box = draw.textbbox((0, 0), text, font=font)
        return box[2] - box[0]

    qr_size = 600
    padding = 36
    heading_gap = 18
    message_gap = 24
    panel_width = max(qr_size, text_width(heading, heading_font), text_width(MESSAGE, message_font)) + padding * 2
    panel_height = padding + heading_gap + heading_font.size + 16 + qr_size + message_gap + message_font.size + padding
    if panel_width > WIDTH - 40:
        panel_width = WIDTH - 40
    x = int((WIDTH - panel_width) / 2)
    y = int((HEIGHT - panel_height) / 2)

    # Build a soft white wash: fully white in the middle, fading to 75%
    # transparency at the panel edges so the posters show through.
    wash = Image.new("RGBA", (panel_width, panel_height), (255, 255, 255, 0))
    wash_draw = ImageDraw.Draw(wash)
    wash_draw.rounded_rectangle(
        [0, 0, panel_width - 1, panel_height - 1],
        radius=26,
        fill=(255, 255, 255, 191),
    )
    wash = wash.filter(ImageFilter.GaussianBlur(60))
    wash_draw = ImageDraw.Draw(wash)
    wash_draw.rounded_rectangle(
        [12, 12, panel_width - 13, panel_height - 13],
        radius=20,
        fill=(255, 255, 255, 255),
    )
    wash = wash.filter(ImageFilter.GaussianBlur(70))
    image.paste(wash, (x, y), wash)

    # 75% transparent burgundy border.
    border = Image.new("RGBA", image.size, (0, 0, 0, 0))
    border_draw = ImageDraw.Draw(border)
    border_draw.rectangle(
        [x, y, x + panel_width - 1, y + panel_height - 1],
        outline=(*BRAND, 64),
        width=8,
    )
    image.paste(border, (0, 0), border)

    heading_box = draw.textbbox((0, 0), heading, font=heading_font)
    draw.text(
        (WIDTH / 2 - heading_box[2] / 2 - heading_box[0], y + padding - heading_box[1]),
        heading,
        font=heading_font,
        fill=BRAND,
    )

    small_qr = qr.resize((qr_size, qr_size), Image.Resampling.NEAREST)
    qr_x = int(WIDTH / 2 - qr_size / 2)
    qr_y = y + padding + heading_gap + heading_font.size + 16
    image.paste(small_qr, (qr_x, qr_y))

    message_box = draw.textbbox((0, 0), MESSAGE, font=message_font)
    draw.text(
        (
            WIDTH / 2 - message_box[2] / 2 - message_box[0],
            qr_y + qr_size + message_gap - message_box[1],
        ),
        MESSAGE,
        font=message_font,
        fill=INK,
    )

    return image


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
    if len(paths) < 3:
        raise SystemExit("Need at least three in-stock posters to build QR posters.")

    qr = make_qr_image()
    for index, seed in enumerate(SEEDS, start=1):
        image = tiled_background(paths, seed)
        image = add_central_panel(image, qr)
        name = "qr_poster_{}.jpg".format(index)
        image.save(OUT_DIR / name, format="JPEG", quality=92, optimize=True)
        print("Wrote", OUT_DIR / name)


if __name__ == "__main__":
    main()
