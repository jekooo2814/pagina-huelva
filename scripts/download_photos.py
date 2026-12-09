import json
import re
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
RAW = BUILD / "photos_raw"
OUT = ROOT / "assets" / "img" / "gallery"
RAW.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

SLUGS = {
    "Valverde del Camino": "valverde-del-camino",
    "Punta Umbría": "punta-umbria",
    "Huelva city": "huelva-ciudad",
    "La Zarza, mine & town": "la-zarza",
    "Corrales & Tharsis Muelle": "corrales-tharsis-muelle",
    "Tharsis Mining Company": "tharsis-mining-company",
    "Cerro Colorado, Río Tinto": "cerro-colorado",
    "Casa 21, Bella Vista, Río Tinto": "casa-21-bella-vista",
    "Bella Vista, Río Tinto": "bella-vista",
    "Corta Atalaya, Río Tinto": "corta-atalaya",
    "Río Tinto Mining Railway": "rio-tinto-railway",
    "Río Tinto Mining Museum": "rio-tinto-museum",
    "Nerva and Peña de Hierro mine": "nerva-pena-de-hierro",
    "Minas de Río Tinto town": "minas-de-rio-tinto",
}


def fetch(url: str, dest: Path, attempts: int = 6) -> bool:
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Referer": "https://www.flickr.com/",
            "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        },
    )
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 1000:
                return False
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return True
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503):
                wait = exc.headers.get("Retry-After")
                wait = int(wait) if wait and wait.isdigit() else min(60, 4 * (attempt + 1) ** 2)
                print(f"  rate limited ({exc.code}), waiting {wait}s: {dest.name}")
                time.sleep(wait)
            elif exc.code in (404, 410):
                return False
            else:
                print(f"  http error {exc.code}: {dest.name}")
                time.sleep(2)
        except Exception as exc:
            print(f"  fetch error {exc!r}: {dest.name}")
            time.sleep(2)
    return False


def larger_url(src: str) -> str:
    """Try the 1024px version, keeping the original as fallback."""
    if re.search(r"_[a-z]\.jpg$", src):
        return re.sub(r"_[a-z]\.jpg$", "_b.jpg", src)
    return src


def process_image(raw_path: Path, out_path: Path, thumb_path: Path) -> bool:
    try:
        with Image.open(raw_path) as im:
            im = ImageOps.exif_transpose(im)
            im = im.convert("RGB")
            # Full gallery image.
            full = im.copy()
            full.thumbnail((1400, 1400), Image.LANCZOS)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            full.save(out_path, "JPEG", quality=82, optimize=True, progressive=True)
            # Thumbnail.
            thumb = im.copy()
            thumb.thumbnail((640, 640), Image.LANCZOS)
            thumb_path.parent.mkdir(parents=True, exist_ok=True)
            thumb.save(thumb_path, "JPEG", quality=78, optimize=True, progressive=True)
            return True
    except Exception as exc:
        print("process error", raw_path, exc)
        return False


def main():
    albums = json.loads((BUILD / "albums_full.json").read_text(encoding="utf-8"))
    tasks = []
    original_order = {}
    for idx, album in enumerate(albums, 1):
        original_order[album["id"]] = {
            photo["id"]: i for i, photo in enumerate(album["photos"])
        }
        slug = f"{idx:02d}-{SLUGS.get(album['title'], 'album')}"
        album["slug"] = slug
        album["local_photos"] = []
        for photo in album["photos"]:
            raw = RAW / slug / f"{photo['id']}.jpg"
            out = OUT / slug / f"{photo['id']}.jpg"
            thumb = OUT / slug / "thumbs" / f"{photo['id']}.jpg"
            tasks.append((album, photo, raw, out, thumb))

    print(f"{len(tasks)} photos to fetch")

    def download(task):
        album, photo, raw, out, thumb = task
        if out.exists() and thumb.exists() and out.stat().st_size > 1000:
            return task, True
        ok = fetch(larger_url(photo["src"]), raw) or fetch(photo["src"], raw)
        if not ok:
            return task, False
        ok = process_image(raw, out, thumb)
        return task, ok

    done = 0
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(download, t) for t in tasks]
        for fut in as_completed(futures):
            task, ok = fut.result()
            done += 1
            if done % 25 == 0 or not ok:
                print(f"{done}/{len(tasks)} — {'ok' if ok else 'FAILED'}")
            if ok:
                album, photo, raw, out, thumb = task
                album["local_photos"].append({
                    "id": photo["id"],
                    "title": photo["title"],
                    "full": str(out.relative_to(ROOT)).replace("\\", "/"),
                    "thumb": str(thumb.relative_to(ROOT)).replace("\\", "/"),
                    "flickr": photo["page"],
                })

    # Remove failed photos from the metadata, preserving the album order.
    for album in albums:
        order = original_order[album["id"]]
        album["photos"] = sorted(
            album["local_photos"], key=lambda photo: order.get(photo["id"], 999999)
        )
        album.pop("local_photos", None)

    tmp_path = BUILD / "photos.json.tmp"
    tmp_path.write_text(
        json.dumps(albums, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    tmp_path.replace(BUILD / "photos.json")
    print("TOTAL downloaded:", sum(len(a["photos"]) for a in albums))


if __name__ == "__main__":
    main()
