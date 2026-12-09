import re
import html
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Charset": "utf-8"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


PATTERN = re.compile(
    r'<img\s+src="(//live\.staticflickr\.com/[^"]+)"[^>]*>.*?'
    r'<a\s+class="photo-link"\s+href="(/photos/badlands_me_uk/(\d+)/in/album-[^"]+)"\s+title="([^"]*)"',
    re.S,
)

albums = json.loads((BUILD / "albums.json").read_text(encoding="utf-8"))

for album in albums:
    photos = []
    seen = set()
    for page_num in range(1, 30):
        url = album["url"] + (f"?page={page_num}" if page_num > 1 else "")
        page = get(url)
        found = 0
        for m in PATTERN.finditer(page):
            pid = m.group(3)
            if pid in seen:
                continue
            seen.add(pid)
            found += 1
            photos.append({
                "id": pid,
                "title": html.unescape(m.group(4)),
                "src": "https:" + m.group(1),
                "page": "https://www.flickr.com" + m.group(2),
                "album": album["title"],
            })
        print(f"  {album['title']} page {page_num}: +{found}")
        if found == 0:
            break
        time.sleep(0.25)
    album["photos"] = photos
    print(f"{album['title']}: {len(photos)} photos")

(BUILD / "albums_full.json").write_text(
    json.dumps(albums, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("TOTAL", sum(len(a["photos"]) for a in albums))
