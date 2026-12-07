#!/usr/bin/env python3
"""Shared image rules for the poster catalogue.

Master JPEGs live in assets/posters/<slug>.jpg. Thumbnails live alongside them
as assets/posters/thumbs/<slug>.jpg and are used by the catalogue card grids.
The Sheet schema is unchanged: Image URL still points at the master, and the
frontend derives the thumbnail path from it.
"""

import io
from pathlib import Path

from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[1]
POSTERS_DIR = REPO_ROOT / "assets" / "posters"
THUMBS_DIR = POSTERS_DIR / "thumbs"

MASTER_WIDTH = 640
THUMB_WIDTH = 320
MAX_IMAGE_BYTES = 100 * 1024
MAX_THUMB_BYTES = 45 * 1024
MIN_WIDTH = 240

try:
    RESAMPLING = Image.Resampling.LANCZOS
except AttributeError:  # Pillow < 9.1
    RESAMPLING = Image.LANCZOS


def thumbnail_path(master: Path) -> Path:
    """Return assets/posters/thumbs/<name> for a master in assets/posters/."""
    return THUMBS_DIR / master.name


def _save_jpeg(image: Image.Image, destination: Path, max_bytes: int) -> tuple:
    """Write a progressive JPEG atomically, reducing quality until it fits."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destination.with_name(destination.name + ".tmp")
    if temp_path.exists():
        temp_path.unlink()

    width = image.width
    while True:
        for quality in (85, 78, 70, 62):
            image.save(
                temp_path,
                format="JPEG",
                quality=quality,
                optimize=True,
                progressive=True,
            )
            size = temp_path.stat().st_size
            if size <= max_bytes:
                temp_path.replace(destination)
                return image.size, size

        if width <= MIN_WIDTH:
            temp_path.replace(destination)
            return image.size, size

        width = max(MIN_WIDTH, int(width * 0.9))
        scale = width / image.width
        image = image.resize(
            (width, max(1, int(image.height * scale))), RESAMPLING
        )


def make_thumbnail(master: Path, force: bool = False, destination: Path = None) -> tuple:
    """Create/repair a thumbnail from an existing master JPEG.

    Returns (status, final_size, bytes). Status is 'created', 'updated',
    'skipped', or 'invalid'. Existing thumbnails are skipped unless force=True
    or they are unreadable/truncated, so rerunning the tool is safe.
    Pass destination to stage a thumbnail before the final file is committed.
    """
    destination = destination or thumbnail_path(master)

    if destination.exists() and not force:
        try:
            with Image.open(destination) as existing:
                existing.verify()
            return "skipped", None, destination.stat().st_size
        except Exception:
            pass  # Repair a corrupt or truncated thumbnail below.

    try:
        with Image.open(master) as opened:
            image = ImageOps.exif_transpose(opened).convert("RGB")
    except Exception:
        return "invalid", None, 0

    image.thumbnail((THUMB_WIDTH, THUMB_WIDTH * 10), RESAMPLING)
    final_size, size = _save_jpeg(image, destination, MAX_THUMB_BYTES)
    status = "updated" if destination.exists() and force else "created"
    return status, final_size, size


def optimise_master(data: bytes, destination: Path) -> tuple:
    """Resize/compress downloaded source data into a master poster JPEG."""
    try:
        with Image.open(io.BytesIO(data)) as opened:
            image = ImageOps.exif_transpose(opened).convert("RGB")
    except Exception as error:
        raise ValueError("Could not open image: {}".format(error))

    original_size = image.size
    image.thumbnail((MASTER_WIDTH, MASTER_WIDTH * 10), RESAMPLING)
    final_size, final_bytes = _save_jpeg(image, destination, MAX_IMAGE_BYTES)
    return original_size, final_size, final_bytes
