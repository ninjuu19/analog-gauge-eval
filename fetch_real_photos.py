"""Download real gauge photos from Wikimedia Commons, with licence and author for each.

Usage:
    python fetch_real_photos.py            # all files in the categories below
    python fetch_real_photos.py --limit 20 # first 20 only (quick check)

Writes:
    data/real/images/real_<hash>.jpg  photos (name from a hash of the Commons title, so it is stable), resized by Commons to at most 960 px wide
    data/real/manifest.csv       one row per photo: source page, licence, author

Ground-truth readings are NOT fetched; they live in data/real/labels.csv, which was
labelled by hand (see TECHNICAL.md). Commons hosts only freely licensed files, but each
licence still requires attribution, so keep manifest.csv with any copy of the images.
"""

from __future__ import annotations

import argparse
import sys
import csv
import hashlib
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "data" / "real"
API = "https://commons.wikimedia.org/w/api.php"
# Pressure-gauge photos only. Sub-categories are listed by name because the API does not
# recurse; barometers, diagrams, digital gauges and diving watches are left out on purpose.
CATEGORIES = [
    "Pressure_gauges", "Manometers",
    "Single_scale_pressure_gauges", "Dual_scale_pressure_gauges", "Bourdon_gauge",
    "Submersible_pressure_gauges", "Manometers_in_Germany", "Steam_gauges",
    "Contact_pressure_gauges", "Tyre_pressure_gauges", "Vacuum_gauges",
]
THUMB_WIDTH = 960  # one of Wikimedia's standard thumbnail sizes (https://w.wiki/GHai)
USER_AGENT = "analog-gauge-eval/1.0 (research evaluation script; python urllib)"
PHOTO_MIMES = {"image/jpeg", "image/png", "image/webp", "image/tiff"}
MANIFEST_FIELDS = ["image", "category", "title", "page_url", "license", "artist", "width", "height"]


def _get_json(params: dict) -> dict:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _plain(value: str) -> str:
    """Commons metadata fields contain HTML; keep the text only."""
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def list_category(category: str) -> list[dict]:
    files: list[dict] = []
    params = {
        "action": "query", "format": "json", "generator": "categorymembers",
        "gcmtitle": f"Category:{category}", "gcmtype": "file", "gcmlimit": "50",
        "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata",
        "iiurlwidth": str(THUMB_WIDTH),
    }
    while True:
        data = _get_json(params)
        for page in data.get("query", {}).get("pages", {}).values():
            info = (page.get("imageinfo") or [{}])[0]
            if info.get("mime") not in PHOTO_MIMES:
                continue  # skip drawings (SVG), PDFs, video
            meta = info.get("extmetadata", {})
            files.append({
                "category": category,
                "title": page["title"],
                "page_url": info.get("descriptionurl", ""),
                "thumb_url": info.get("thumburl") or info.get("url"),
                "license": _plain(meta.get("LicenseShortName", {}).get("value", "")),
                "artist": _plain(meta.get("Artist", {}).get("value", "")),
                "width": info.get("width"),
                "height": info.get("height"),
            })
        if "continue" not in data:
            return files
        params.update(data["continue"])
        time.sleep(0.5)


def download(url: str, dest: Path, attempts: int = 6) -> None:
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as resp:
                dest.write_bytes(resp.read())
            return
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == attempts - 1:
                raise
            retry_after = exc.headers.get("Retry-After", "")
            time.sleep(int(retry_after) if retry_after.isdigit() else 30 * (attempt + 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, help="download at most this many photos")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # titles are in many scripts

    images_dir = OUT_DIR / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    seen: set[str] = set()
    files: list[dict] = []
    for cat in CATEGORIES:
        for f in list_category(cat):
            if f["title"] not in seen:  # a file can sit in several categories
                seen.add(f["title"])
                files.append(f)
        print(f"{cat}: {len(files)} photos so far")
    files.sort(key=lambda f: (f["category"], f["title"]))
    if args.limit:
        files = files[: args.limit]

    rows = []
    for i, f in enumerate(files):
        name = "real_" + hashlib.sha1(f["title"].encode("utf-8")).hexdigest()[:10] + ".jpg"
        dest = images_dir / name
        if not dest.exists():
            try:
                download(f["thumb_url"], dest)
            except Exception as exc:  # keep going; report at the end
                print(f"  skipped {f['title']}: {exc}")
                continue
            time.sleep(1.0)  # stay well inside Wikimedia's rate limits
        rows.append({"image": name, **{k: f[k] for k in MANIFEST_FIELDS if k != "image"}})
        if (i + 1) % 25 == 0:
            print(f"  downloaded {i + 1}/{len(files)}")

    with (OUT_DIR / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} photos to {images_dir} and manifest.csv")


if __name__ == "__main__":
    main()
