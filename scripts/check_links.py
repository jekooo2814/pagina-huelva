from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
HTML_TARGETS = sorted(path for folder in (ROOT, ROOT / "capitulos", ROOT / "consulta")
                      for path in folder.glob("*.html"))
CSS_TARGETS = sorted((ROOT / "assets" / "css").glob("*.css"))
errors = []
checked = 0

URL_RE = re.compile(r'(?:href|src|data-full)="([^"]+)"')
CSS_URL_RE = re.compile(r"url\((['\"]?)([^)'\"]+)\1\)")


def check(target: str, base: Path, source: Path) -> None:
    global checked
    target = target.strip()
    if not target or target.startswith(
        ("http://", "https://", "mailto:", "tel:", "data:", "//", "var(", "%")
    ):
        return
    clean = target.split("#", 1)[0].split("?", 1)[0]
    clean = clean.removeprefix("/pagina-huelva/")
    path = (base / clean).resolve() if clean else source
    fragment = target.partition("#")[2]
    if fragment and path.is_file() and path.suffix == ".html":
        if f'id="{fragment}"' not in path.read_text(encoding="utf-8"):
            errors.append(f"{source.relative_to(ROOT)} -> {target} (missing id)")
    checked += 1
    if not path.exists():
        errors.append(f"{source.relative_to(ROOT)} -> {target}")


for html_file in HTML_TARGETS:
    text = html_file.read_text(encoding="utf-8")
    for match in URL_RE.finditer(text):
        check(match.group(1), html_file.parent, html_file)

for css_file in CSS_TARGETS:
    text = css_file.read_text(encoding="utf-8")
    for match in CSS_URL_RE.finditer(text):
        check(match.group(2), css_file.parent, css_file)

print(f"checked {checked} local links/assets")
if errors:
    print("MISSING:")
    for error in errors:
        print("  ", error)
    raise SystemExit(1)
print("all local links/assets exist")
