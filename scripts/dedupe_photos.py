"""Remove duplicate photographs from build/photos.json.

The Flickr albums often publish the same shot twice: once in colour and once
in black and white, or the same frame re-uploaded with a different crop or
exposure. This script finds those groups with a perceptual hash (greyscale and
contrast-normalised, so a colour photo matches its black-and-white twin) and
keeps one photograph per group: the colour version with the most pixels.

Removed images are moved to build/removed-duplicates/ rather than deleted, and
the original list is saved once as build/photos.before-dedupe.json.

Run it from the project root after download_photos.py and before build_site.py:

    python scripts/dedupe_photos.py            # apply
    python scripts/dedupe_photos.py --dry-run  # only report
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
PHOTOS = BUILD / "photos.json"
BACKUP = BUILD / "photos.before-dedupe.json"
REMOVED = BUILD / "removed-duplicates"

HASH_SIZE = 16
THRESHOLD = 44  # of 256 bits; checked by eye against the real albums
COLOUR_SATURATION = 18  # mean HSV saturation (0-255) above which a photo is colour


def dhash(path: Path) -> int:
    with Image.open(path) as im:
        small = ImageOps.autocontrast(
            im.convert("L").resize((HASH_SIZE + 1, HASH_SIZE), Image.LANCZOS)
        )
    px = list(small.tobytes())
    bits = 0
    for row in range(HASH_SIZE):
        for col in range(HASH_SIZE):
            left = px[row * (HASH_SIZE + 1) + col]
            right = px[row * (HASH_SIZE + 1) + col + 1]
            bits = (bits << 1) | (left > right)
    return bits


def saturation(path: Path) -> float:
    with Image.open(path) as im:
        hsv = im.convert("RGB").resize((64, 64)).convert("HSV")
    values = list(hsv.tobytes())[1::3]
    return sum(values) / len(values)


def main() -> None:
    dry_run = "--dry-run" in sys.argv
    albums = json.loads(PHOTOS.read_text(encoding="utf-8"))

    items = []
    for album in albums:
        for photo in album.get("photos", []):
            thumb = ROOT / photo["thumb"]
            full = ROOT / photo["full"]
            with Image.open(full) as im:
                pixels = im.width * im.height
            items.append(
                {
                    "album": album["slug"],
                    "photo": photo,
                    "hash": dhash(thumb),
                    "colour": saturation(thumb) > COLOUR_SATURATION,
                    "pixels": pixels,
                    "bytes": full.stat().st_size,
                }
            )

    parent = list(range(len(items)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if bin(items[i]["hash"] ^ items[j]["hash"]).count("1") <= THRESHOLD:
                parent[find(i)] = find(j)

    groups: dict[int, list[int]] = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)

    drop: set[str] = set()
    duplicate_groups = 0
    for members in groups.values():
        if len(members) < 2:
            continue
        duplicate_groups += 1
        keeper = max(
            members,
            key=lambda k: (items[k]["colour"], items[k]["pixels"], items[k]["bytes"]),
        )
        for k in members:
            if k != keeper:
                drop.add(items[k]["photo"]["id"])

    total = len(items)
    print(f"{total} photographs, {duplicate_groups} duplicate groups, {len(drop)} duplicates to remove")
    if dry_run or not drop:
        return

    if not BACKUP.exists():
        shutil.copy2(PHOTOS, BACKUP)

    for album in albums:
        kept = []
        for photo in album.get("photos", []):
            if photo["id"] not in drop:
                kept.append(photo)
                continue
            target_dir = REMOVED / album["slug"]
            target_dir.mkdir(parents=True, exist_ok=True)
            for key in ("full", "thumb"):
                src = ROOT / photo[key]
                if src.exists():
                    shutil.move(str(src), str(target_dir / (key + "-" + src.name)))
        album["photos"] = kept

    PHOTOS.write_text(json.dumps(albums, ensure_ascii=False, indent=2), encoding="utf-8")
    remaining = sum(len(a["photos"]) for a in albums)
    print(f"{remaining} photographs remain; originals moved to {REMOVED.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
