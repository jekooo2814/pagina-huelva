"""Check the published transcription against the reference PDFs, ignoring layout."""

import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent


def normalise(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", text).strip()


def compact(text):
    return re.sub(r"[^a-z0-9]+", "", normalise(text))


class Passage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.depth = 0
        self.buffer = []
        self.blocks = {"en": [], "es": []}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.lang:
            self.depth += 1
        elif tag == "article" and "article-body" in attrs.get("class", "").split():
            self.lang = attrs.get("lang")

    def handle_endtag(self, tag):
        if not self.lang:
            return
        self.depth -= 1
        if tag in ("p", "h2", "h3") and "".join(self.buffer).strip():
            self.blocks[self.lang].append("".join(self.buffer))
            self.buffer = []
        if self.depth == 0:
            self.lang = None

    def handle_data(self, data):
        if self.lang:
            self.buffer.append(data)


def reference_pdf(lang):
    name = "los-britanicos-en-la-provincia-de-huelva-es.pdf" if lang == "es" else "the-british-in-huelva-province-en.pdf"
    return compact(" ".join(page.extract_text() or "" for page in PdfReader(ROOT / "assets/docs" / name).pages))


def main():
    references = {lang: reference_pdf(lang) for lang in ("en", "es")}
    gaps = []
    for path in sorted((ROOT / "capitulos").glob("*.html")):
        check = Passage()
        check.feed(path.read_text(encoding="utf-8"))
        for lang, blocks in check.blocks.items():
            if not blocks:
                gaps.append(f"{path.name} ({lang}): no paragraphs found")
            for block in blocks:
                # A paragraph may end with a heading from the PDF that the site rendered as its own heading.
                if compact(block) not in references[lang]:
                    found = False
                    for split in range(1, len(block)):
                        if block[split - 1 : split] == " " and compact(block[:split]) in references[lang] and compact(block[split:]) in references[lang]:
                            if compact(block[split:]) in references[lang]:
                                found = True
                                break
                    if not found:
                        gaps.append(f"{path.name} ({lang}): {block[:120]!r}")
    if gaps:
        print("\n".join(gaps))
        raise SystemExit(1)
    print("All chapter paragraphs checked against their PDFs.")


if __name__ == "__main__":
    main()
