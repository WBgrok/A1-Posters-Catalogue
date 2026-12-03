#!/usr/bin/env python3
"""Build portrait QR posters backed by angled 35mm film strips.

Each strip is designed as an SVG (promos/filmstrip_template.svg) using the
35mm geometry below, then rendered with Pillow using the same dimensions
so no extra SVG renderer is needed. Strips are laid horizontally across a
portrait canvas at small random angles, with the QR panel on top.
Outputs: promos/film_qr_poster_1.jpg ... _3.jpg
Requires Pillow and qrcode.
"""

import argparse
import base64
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from build_promos import (
    BRAND,
    INK,
    OUT_DIR,
    PUBLIC_URL,
    ROOT,
    SYNC_SCRIPT,
    available_posters,
    load_font,
    make_qr_image,
)

WIDTH, HEIGHT = 1200, 1800
# Each seed also fixes the number of strips in that variant.
VARIANTS = ((401, 9), (502, 11), (603, 12))
MESSAGE = "Scan to see our full catalogue!"

# Film geometry, in units of H (the 24 mm image-frame height).
H = 240                       # pixel height of the image area per frame
FRAME_W = round(H * 1.4583)   # 350 px = 35 mm
INTERVAL = round(H * 0.1250)  # 30 px = 3 mm
SIDE = round(H * 0.2292)      # 55 px = 5.5 mm
STRIP_H = H + 2 * SIDE        # 350 px = 35 mm total
ADVANCE = FRAME_W + INTERVAL  # 380 px = 38 mm per frame cycle
HOLE_W = round(H * 0.1167)    # 28 px = 2.80 mm
HOLE_H = round(H * 0.0825)    # 20 px = 1.98 mm
HOLE_R = round(H * 0.0208)    # 5 px = 0.50 mm radius
PITCH = round(H * 0.1979)     # 47.5 px = 4.75 mm -> ~8 holes per cycle
OUTER_MARGIN = round(H * 0.0833)  # 20 px = 2.00 mm
# Transparent warm brown film over cinema-red backing.
FILM_INK = (46, 28, 20, 232)
FILM_EDGE = (62, 38, 26, 232)
SPROCKET_INK = (214, 138, 74, 255)
CINEMA_RED = BRAND


def film_svg(paths: list[Path], strip_width: int, strip_count: int) -> str:
    """Return an SVG document describing one film strip with embedded posters."""
    frames = math.ceil(strip_width / ADVANCE)
    bg = "rgb{}".format(CINEMA_RED)
    ink = "rgba({}, {}, {}, {:.2f})".format(*FILM_INK)
    edge = "rgba({}, {}, {}, {:.2f})".format(*FILM_EDGE)
    sprocket = "rgba({}, {}, {}, {:.2f})".format(*SPROCKET_INK)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="{}" height="{}" viewBox="0 0 {} {}">'.format(
            strip_width, STRIP_H, strip_width, STRIP_H
        ),
        '<defs><clipPath id="frame"><rect width="{}" height="{}"/></clipPath></defs>'.format(
            FRAME_W, H
        ),
        '<rect width="{}" height="{}" fill="{}"/>'.format(
            strip_width, STRIP_H, bg
        ),
    ]
    for top in (0, SIDE + H):
        parts.append(
            '<rect x="0" y="{}" width="{}" height="{}" fill="{}"/>'.format(
                top, strip_width, SIDE, ink
            )
        )

    for index in range(frames):
        x = index * ADVANCE
        path = paths[index % len(paths)]
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        suffix = path.suffix.lower().lstrip(".")
        mime = "jpeg" if suffix in ("jpg", "jpeg") else suffix
        parts.append(
            '<image x="{}" y="{}" width="{}" height="{}" '
            'preserveAspectRatio="xMidYMid slice" clip-path="url(#frame)" '
            'href="data:image/{};base64,{}"/>'.format(
                x, SIDE, FRAME_W, H, mime, data
            )
        )
        if x + FRAME_W < strip_width:
            parts.append(
                '<rect x="{}" y="{}" width="{}" height="{}" fill="{}"/>'.format(
                    x + FRAME_W, SIDE, INTERVAL, H, ink
                )
            )

    for row_top in (OUTER_MARGIN, SIDE + H + OUTER_MARGIN):
        hole_y = row_top
        hole_x = (PITCH - HOLE_W) / 2
        while hole_x < strip_width:
            parts.append(
                '<rect x="{:.1f}" y="{}" width="{}" height="{}" rx="{}" '
                'fill="{}"/>'.format(hole_x, hole_y, HOLE_W, HOLE_H, HOLE_R, sprocket)
            )
            hole_x += PITCH

    parts.append("</svg>")
    return "\n".join(parts)


def render_strip(paths: list[Path], strip_width: int) -> Image.Image:
    """Render one film strip with Pillow, matching film_svg() geometry."""
    strip = Image.new("RGBA", (strip_width, STRIP_H), (*CINEMA_RED, 255))
    draw = ImageDraw.Draw(strip, "RGBA")

    draw.rectangle([0, 0, strip_width - 1, STRIP_H - 1], fill=FILM_EDGE)
    for top in (0, SIDE + H):
        draw.rectangle([0, top, strip_width - 1, top + SIDE - 1], fill=FILM_INK)

    for index in range(math.ceil(strip_width / ADVANCE)):
        x = index * ADVANCE
        with Image.open(paths[index % len(paths)]) as opened:
            poster = opened.convert("RGB")
        scale = max(FRAME_W / poster.width, H / poster.height)
        poster = poster.resize(
            (math.ceil(poster.width * scale), math.ceil(poster.height * scale)),
            Image.Resampling.LANCZOS,
        )
        left = (poster.width - FRAME_W) // 2
        top = (poster.height - H) // 2
        strip.paste(
            poster.crop((left, top, left + FRAME_W, top + H)), (x, SIDE)
        )
        if x + FRAME_W < strip_width:
            draw.rectangle(
                [x + FRAME_W, SIDE, x + FRAME_W + INTERVAL - 1, SIDE + H - 1],
                fill=FILM_INK,
            )

    for row_top in (OUTER_MARGIN, SIDE + H + OUTER_MARGIN):
        hole_x = (PITCH - HOLE_W) / 2
        while hole_x < strip_width:
            draw.rounded_rectangle(
                [
                    hole_x,
                    row_top,
                    hole_x + HOLE_W - 1,
                    row_top + HOLE_H - 1,
                ],
                radius=HOLE_R,
                fill=SPROCKET_INK,
            )
            hole_x += PITCH

    return strip


def film_background(paths: list[Path], seed: int, strip_count: int) -> Image.Image:
    """Layer angled film strips; each poster is used at most once."""
    rng = random.Random(seed)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), CINEMA_RED)
    ordered = list(paths)
    rng.shuffle(ordered)
    strip_width = WIDTH + 600
    frames_per_strip = math.ceil(strip_width / ADVANCE)
    needed = strip_count * frames_per_strip
    if len(ordered) < needed:
        raise SystemExit(
            "Need {} unique posters for {} strips; only {} available.".format(
                needed, strip_count, len(ordered)
            )
        )

    for index in range(strip_count):
        posters = ordered[index * frames_per_strip:(index + 1) * frames_per_strip]
        strip = render_strip(posters, strip_width)
        angle = rng.uniform(-7, 7)
        rotated = strip.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        # Spread strips across the full canvas height.
        y = int(-60 + index * (HEIGHT + 120) / max(strip_count - 1, 1))
        x = rng.randint(-280, -80)
        canvas.paste(rotated, (x, y), rotated)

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
    panel_width = max(
        qr_size, text_width(heading, heading_font), text_width(MESSAGE, message_font)
    ) + padding * 2
    panel_height = (
        padding + heading_gap + heading_font.size + 16 + qr_size
        + message_gap + message_font.size + padding
    )
    panel_width = min(panel_width, WIDTH - 40)
    x = int((WIDTH - panel_width) / 2)
    y = int((HEIGHT - panel_height) / 2)

    wash = Image.new("RGBA", (panel_width, panel_height), (255, 255, 255, 0))
    wash_draw = ImageDraw.Draw(wash)
    wash_draw.rounded_rectangle(
        [0, 0, panel_width - 1, panel_height - 1], radius=26,
        fill=(255, 255, 255, 191),
    )
    wash = wash.filter(ImageFilter.GaussianBlur(60))
    wash_draw = ImageDraw.Draw(wash)
    wash_draw.rounded_rectangle(
        [12, 12, panel_width - 13, panel_height - 13], radius=20,
        fill=(255, 255, 255, 255),
    )
    wash = wash.filter(ImageFilter.GaussianBlur(70))
    image.paste(wash, (x, y), wash)

    border = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(border).rectangle(
        [x, y, x + panel_width - 1, y + panel_height - 1],
        outline=(*BRAND, 64), width=8,
    )
    image.paste(border, (0, 0), border)

    heading_box = draw.textbbox((0, 0), heading, font=heading_font)
    draw.text(
        (WIDTH / 2 - heading_box[2] / 2 - heading_box[0], y + padding - heading_box[1]),
        heading, font=heading_font, fill=BRAND,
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
        MESSAGE, font=message_font, fill=INK,
    )
    return image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-sync", action="store_true",
        help="Skip refreshing migration/sheet1_import.csv first",
    )
    parser.add_argument(
        "--write-svg", action="store_true",
        help="Also write filmstrip_template.svg with embedded posters",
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
        raise SystemExit("Need at least three in-stock posters to build film QR posters.")

    if args.write_svg:
        svg = film_svg(paths, strip_width=WIDTH + 600, strip_count=max(VARIANTS)[1])
        (OUT_DIR / "filmstrip_template.svg").write_text(svg, encoding="utf-8")
        print("Wrote", OUT_DIR / "filmstrip_template.svg")

    qr = make_qr_image()
    for index, (seed, strip_count) in enumerate(VARIANTS, start=1):
        image = film_background(paths, seed, strip_count)
        image = add_central_panel(image, qr)
        name = "film_qr_poster_{}.jpg".format(index)
        image.save(OUT_DIR / name, format="JPEG", quality=92, optimize=True)
        print("Wrote", OUT_DIR / name)


if __name__ == "__main__":
    main()
