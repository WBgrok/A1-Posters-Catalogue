#!/usr/bin/env python3
"""Create missing poster thumbnails; rerun safely to repair failed ones.

Thumbnails are written to assets/posters/thumbs/ and are deliberately separate
from the master JPEGs used by the modal and the Sheet's Image URL column.

Usage:
    python tools/build_thumbnails.py
    python tools/build_thumbnails.py --force
    python tools/build_thumbnails.py --check
"""

import argparse
import sys

from PIL import Image

from poster_images import (
    POSTERS_DIR,
    THUMBS_DIR,
    THUMB_WIDTH,
    make_thumbnail,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Build poster thumbnails idempotently."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate thumbnails even when valid ones already exist",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report missing/invalid thumbnails without writing files",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    masters = sorted(POSTERS_DIR.glob("*.jpg"))
    if not masters:
        sys.exit("No master posters found in {}".format(POSTERS_DIR))

    THUMBS_DIR.mkdir(parents=True, exist_ok=True)

    counts = {"created": 0, "updated": 0, "skipped": 0, "invalid": 0}
    total_bytes = 0

    for master in masters:
        if args.check:
            destination = THUMBS_DIR / master.name
            try:
                with Image.open(destination) as image:
                    image.verify()
                status = "skipped"
                size = destination.stat().st_size
            except Exception:
                status = "invalid"
                size = 0
        else:
            status, _, size = make_thumbnail(master, force=args.force)

        counts[status] += 1
        total_bytes += size
        if status in ("created", "updated", "invalid"):
            action = "missing" if status == "invalid" else status
            print("{}: {} ({} KB)".format(master.name, action, size // 1024))

    print(
        "{} masters: {} created, {} updated, {} skipped, {} missing/invalid; {} KB thumbnails (max {}px wide).".format(
            len(masters),
            counts["created"],
            counts["updated"],
            counts["skipped"],
            counts["invalid"],
            total_bytes // 1024,
            THUMB_WIDTH,
        )
    )

    if counts["invalid"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
