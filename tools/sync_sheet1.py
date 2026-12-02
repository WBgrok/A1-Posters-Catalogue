#!/usr/bin/env python3
"""Refresh the local Sheet1 copy from the remote catalogue.

By default this reads the live JSON from config.js -> apiUrl (Apps Script
doGet). If that is unavailable it falls back to the published CSV at
config.js -> dataUrl. The result overwrites migration/sheet1_import.csv using
the standard seven public columns.

No PIN or private edit link is needed; both sources are public read-only URLs.
"""

import argparse
import csv
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.js"
TARGET = ROOT / "migration" / "sheet1_import.csv"

HEADERS = [
    "Title",
    "Year",
    "Quantity",
    "Sticker Colour",
    "Sticker Number",
    "Image URL",
    "Public Notes",
]


def config_value(name: str) -> str:
    text = CONFIG_PATH.read_text(encoding="utf-8")
    match = re.search(r"\b" + re.escape(name) + r"\s*:\s*'([^']*)'", text)
    return match.group(1).strip() if match else ""


def cache_bust(url: str) -> str:
    separator = "&" if "?" in url else "?"
    return "{}{}_cb={}".format(url, separator, int(time.time() * 1000))


def open_url(url: str):
    request = urllib.request.Request(
        cache_bust(url),
        headers={
            "Cache-Control": "no-cache",
            "User-Agent": "A1-Posters-Catalogue/1.0 (+sync helper)",
        },
    )
    return urllib.request.urlopen(request, timeout=30)


def normalise_rows(rows: list[dict]) -> list[dict]:
    result = []
    for row in rows:
        clean = {}
        for header in HEADERS:
            value = row.get(header, "")
            clean[header] = "" if value is None else str(value).strip()
        if not clean["Title"]:
            continue
        if clean["Quantity"].isdigit():
            clean["Quantity"] = str(int(clean["Quantity"]))
        result.append(clean)
    return result


def fetch_api(api_url: str) -> list[dict]:
    with open_url(api_url) as response:
        payload = json.load(response)

    if not payload.get("ok"):
        raise RuntimeError(payload.get("error", "API error"))

    return normalise_rows(payload.get("posters", []))


def fetch_csv(data_url: str) -> list[dict]:
    with open_url(data_url) as response:
        text = response.read().decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "Title" not in reader.fieldnames:
        raise RuntimeError("Published CSV does not look like Sheet1")

    return normalise_rows(list(reader))


def write_csv(rows: list[dict]) -> None:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    temporary = TARGET.with_name(TARGET.name + ".tmp")

    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=HEADERS, lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)

    temporary.replace(TARGET)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Refresh migration/sheet1_import.csv from the remote Sheet1."
    )
    parser.add_argument(
        "--source",
        choices=("auto", "api", "csv"),
        default="auto",
        help="Read Apps Script JSON, published CSV, or try API first (default: auto)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_url = config_value("apiUrl")
    data_url = config_value("dataUrl")

    errors = []
    rows = None
    source = ""

    if args.source in ("auto", "api") and api_url:
        try:
            rows = fetch_api(api_url)
            source = "Apps Script"
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError) as error:
            errors.append("API: {}".format(error))

    if rows is None and args.source in ("auto", "csv") and data_url:
        try:
            rows = fetch_csv(data_url)
            source = "published CSV"
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError) as error:
            errors.append("CSV: {}".format(error))

    if rows is None:
        sys.exit("Could not sync Sheet1. " + "; ".join(errors or ["No URL configured."]))

    write_csv(rows)
    available = sum(1 for row in rows if row["Quantity"] != "0")
    try:
        display_target = TARGET.relative_to(ROOT).as_posix()
    except ValueError:
        display_target = str(TARGET)
    print(
        "Synced {} rows ({} available) from {} into {}.".format(
            len(rows), available, source, display_target
        )
    )


if __name__ == "__main__":
    main()
