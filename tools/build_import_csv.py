#!/usr/bin/env python3
"""Build migration/sheet1_import.csv from extracted.csv and years.csv."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIGRATION = ROOT / "migration"

FIELDS = [
    "Title",
    "Year",
    "Quantity",
    "In Stock",
    "Sticker Colour",
    "Sticker Number",
    "Image URL",
    "Public Notes",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    extracted = read_csv(MIGRATION / "extracted.csv")
    years = {row["source_row"]: row for row in read_csv(MIGRATION / "years.csv")}

    output = []
    missing_years = []
    for row in extracted:
        source_row = row["source_row"]
        year = years.get(source_row, {}).get("year", "")
        if not year:
            missing_years.append(row["title"])
        output.append(
            {
                "Title": row["title"],
                "Year": year,
                "Quantity": row["quantity"],
                "In Stock": row["in_stock"],
                "Sticker Colour": row["sticker_colour"],
                "Sticker Number": row["sticker_number"],
                "Image URL": row["image_file"],
                "Public Notes": row["public_notes"],
            }
        )

    destination = MIGRATION / "sheet1_import.csv"
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)

    print(f"Wrote {destination} with {len(output)} rows")
    if missing_years:
        print(f"Rows still missing Year: {len(missing_years)}")


if __name__ == "__main__":
    main()
