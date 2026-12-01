#!/usr/bin/env python3
"""Extract the raw XLSX export into web images and a migration CSV.

Run from the repository root:

    python tools/extract_export.py

The script only reads files under raw_export/ and writes generated files under
assets/posters/ and migration/. It never touches the live Google Sheet.
"""

from __future__ import annotations

import csv
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_export"
POSTERS = ROOT / "assets" / "posters"
MIGRATION = ROOT / "migration"

NS_MAIN = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
NS_DRAW = {
    "xdr": "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
NS_PKG = {"p": "http://schemas.openxmlformats.org/package/2006/relationships"}

QUANTITY_OVERRIDES = {
    "brides": 2,
    "madfabulous": 2,
    "the last king": 3,
}

# These titles are in stock zero even though the default quantity is one.
OUT_OF_STOCK = {
    "la sonnambula (royal ballet)",
    "how to blow up a pipeline (approx)",
    "hit pig",
    "stitch head",
    "lilo & stitch",
    "nt live - the fifth step (approx)",
}

# Display-title corrections. Keys are lower-cased raw titles with extra
# whitespace removed; parentheticals are retained in the key.
NORMALISED_TITLES = {
    "father mother sister brother": "Father Mother Sister Brother",
    "master gardener": "Master Gardener",
    "sudan, remember us": "Sudan, Remember Us",
    "the marching band": "The Marching Band",
    "the nature of love (poster has more text)": "The Nature of Love",
    "drawn to war": "Drawn to War",
    "i want your sex": "I Want Your Sex",
    "the other way around": "The Other Way Around",
    "power station (actual poster has got more text)": "Power Station",
    "just an illusion": "Just an Illusion",
    "to a land unknown": "To a Land Unknown",
    "caligula - the ultimate cut": "Caligula: The Ultimate Cut",
    "bring them down": "Bring Them Down",
    "spa weekend": "Spa Weekend",
    "small things like these (not quad)": "Small Things Like These",
    "nt live - the fifth step (approx)": "The Fifth Step",
    "stitch head": "Stitch Head",
    "la sonnambula (royal ballet)": "La Sonnambula (Royal Ballet)",
    "the last viking": "The Last Viking",
    "hit pig": "Hitpig!",
    "eagles of the republic": "Eagles of the Republic",
    "paul & paulette take a bath": "Paul & Paulette Take a Bath",
    "julie keeps quiet (approx)": "Julie Keeps Quiet",
    "how to blow up a pipeline (approx)": "How to Blow Up a Pipeline",
    "the way we talk": "The Way We Talk",
    "men": "Men",
}

# Parenthetical details moved out of the display title and into Public Notes.
PUBLIC_NOTES = {
    "the nature of love (poster has more text)": "Poster has more text",
    "power station (actual poster has got more text)": "Poster has more text",
    "small things like these (not quad)": "Not a UK quad",
    "nt live - the fifth step (approx)": "Approximate poster image; NT Live",
    "julie keeps quiet (approx)": "Approximate poster image",
    "how to blow up a pipeline (approx)": "Approximate poster image",
}

# Years are filled by the separate web-research pass in migration/years.csv.
# Leave blank here so the script can be rerun without losing research.
YEARS: dict[str, str] = {}

TARGET_WIDTH = 640
MAX_BYTES = 100 * 1024
MIN_WIDTH = 360


def shared_strings() -> list[str]:
    root = ET.parse(RAW / "xl" / "sharedStrings.xml").getroot()
    strings = []
    for si in root.findall("m:si", NS_MAIN):
        strings.append(
            "".join(node.text or "" for node in si.iter(f"{{{NS_MAIN['m']}}}t"))
        )
    return strings


def cell_value(cell: ET.Element, strings: list[str]) -> str:
    value = cell.find("m:v", NS_MAIN)
    inline = cell.find("m:is", NS_MAIN)
    if value is not None and value.text is not None:
        if cell.get("t") == "s":
            return strings[int(value.text)]
        return value.text
    if inline is not None:
        return "".join(
            node.text or "" for node in inline.iter(f"{{{NS_MAIN['m']}}}t")
        )
    return ""


def sheet_titles(strings: list[str]) -> dict[int, str]:
    root = ET.parse(RAW / "xl" / "worksheets" / "sheet1.xml").getroot()
    result: dict[int, str] = {}
    for row in root.findall(".//m:sheetData/m:row", NS_MAIN):
        row_number = int(row.get("r", "0"))
        if row_number < 2:
            continue
        for cell in row.findall("m:c", NS_MAIN):
            if cell.get("r", "").startswith("A"):
                title = cell_value(cell, strings).strip()
                if title:
                    result[row_number] = title
    return result


def drawing_image_map() -> dict[int, str]:
    rels_root = ET.parse(
        RAW / "xl" / "drawings" / "_rels" / "drawing1.xml.rels"
    ).getroot()
    rels = {
        rel.get("Id"): rel.get("Target")
        for rel in rels_root.findall("p:Relationship", NS_PKG)
    }

    root = ET.parse(RAW / "xl" / "drawings" / "drawing1.xml").getroot()
    result: dict[int, str] = {}
    for anchor in root:
        start = anchor.find("xdr:from", NS_DRAW)
        blip = anchor.find(".//a:blip", NS_DRAW)
        if start is None or blip is None:
            continue
        row_node = start.find("xdr:row", NS_DRAW)
        if row_node is None or row_node.text is None:
            continue
        row_number = int(row_node.text) + 1
        rid = blip.get(f"{{{NS_DRAW['r']}}}embed")
        target = rels.get(rid or "")
        if not target:
            continue
        result[row_number] = Path(target).name
    return result


def normalise_key(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip().lower())


def slugify(title: str) -> str:
    text = unicodedata.normalize("NFKD", title)
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = text.replace("&", "and")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def optimise_image(source: Path, destination: Path) -> int:
    with Image.open(source) as opened:
        image = opened.convert("RGB")
        image.thumbnail((TARGET_WIDTH, TARGET_WIDTH * 10), Image.Resampling.LANCZOS)

        width = image.width
        while True:
            for quality in (85, 78, 70, 62):
                image.save(
                    destination,
                    format="JPEG",
                    quality=quality,
                    optimize=True,
                    progressive=True,
                )
                if destination.stat().st_size <= MAX_BYTES:
                    return destination.stat().st_size
            if width <= MIN_WIDTH:
                return destination.stat().st_size
            width = max(MIN_WIDTH, int(width * 0.9))
            scale = width / image.width
            image = image.resize(
                (width, max(1, int(image.height * scale))),
                Image.Resampling.LANCZOS,
            )


def main() -> None:
    POSTERS.mkdir(parents=True, exist_ok=True)
    MIGRATION.mkdir(parents=True, exist_ok=True)

    strings = shared_strings()
    titles = sheet_titles(strings)
    images = drawing_image_map()

    rows = []
    used_slugs: set[str] = set()

    for row_number in sorted(titles):
        raw_title = titles[row_number]
        key = normalise_key(raw_title)
        display_title = NORMALISED_TITLES.get(key, raw_title)
        notes = PUBLIC_NOTES.get(key, "")
        slug = slugify(display_title)

        if slug in used_slugs:
            raise RuntimeError(f"Duplicate slug generated: {slug}")
        used_slugs.add(slug)

        source_image = images.get(row_number)
        if source_image is None:
            raise RuntimeError(f"No image mapped for row {row_number}: {raw_title}")

        output_name = f"{slug}.jpg"
        output_path = POSTERS / output_name
        size = optimise_image(RAW / "xl" / "media" / source_image, output_path)

        quantity = 0 if key in OUT_OF_STOCK else QUANTITY_OVERRIDES.get(key, 1)
        rows.append(
            {
                "source_row": row_number,
                "raw_title": raw_title,
                "title": display_title,
                "year": YEARS.get(key, ""),
                "quantity": quantity,
                "in_stock": "TRUE" if quantity > 0 else "FALSE",
                "sticker_colour": "",
                "sticker_number": "P",
                "image_file": f"assets/posters/{output_name}",
                "public_notes": notes,
                "source_image": source_image,
                "output_bytes": size,
            }
        )

    fieldnames = [
        "source_row",
        "raw_title",
        "title",
        "year",
        "quantity",
        "in_stock",
        "sticker_colour",
        "sticker_number",
        "image_file",
        "public_notes",
        "source_image",
        "output_bytes",
    ]
    with (MIGRATION / "extracted.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Extracted {len(rows)} posters; images are in {POSTERS}")
    print(f"Review file: {MIGRATION / 'extracted.csv'}")


if __name__ == "__main__":
    main()
