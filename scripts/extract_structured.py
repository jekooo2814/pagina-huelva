import json
import re
import unicodedata
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
BUILD.mkdir(exist_ok=True)

CONFIG = {
    "en": {
        "pdf": "source/pdf/english-original.pdf",
        "title": "The British in Huelva Province, Spain",
        "dates": "1866–1945",
        "author": "Michael Mason",
        "bibliography_pages": (95, 96),
        "known_headings": [
            ("preface", "PREFACE"),
            ("sections", "SECTIONS"),
            ("introduction", "INTRODUCTION"),
            ("tharsis-la-zarza", "THE THARSIS AND LA ZARZA MINES"),
            ("valverde", "VALVERDE DEL CAMINO"),
            ("rio-tinto", "THE RÍO TINTO MINING COMPANY"),
            ("relations", "THE RÍO TINTO COMPANY’S RELATIONS WITH THE PEOPLE"),
            ("after-wwi", "THE RÍO TINTO COMPANY AFTER THE FIRST WORLD WAR"),
            ("civil-war", "THE MINING COMPANIES AND THE SPANISH CIVIL WAR"),
            ("foreign-communities", "THE FOREIGN COMMUNITIES IN HUELVA PROVINCE"),
            ("wwii", "THE SECOND WORLD WAR"),
            ("espionage", "ESPIONAGE IN HUELVA DURING WORLD WAR TWO"),
            ("claim-to-fame", "HUELVA’S CLAIM TO FAME"),
            ("endpiece", "ENDPIECE"),
            ("conclusion", "CONCLUSION: ISABEL NAYLOR MÉNDEZ"),
            ("illustrations", "ILLUSTRATIONS: HUELVA AND THE MINES TODAY"),
            ("bibliography", "BIBLIOGRAPHY: SOURCES"),
            ("glossary", "GLOSSARY"),
        ],
    },
    "es": {
        "pdf": "source/pdf/spanish-original.pdf",
        "title": "Los británicos en la provincia de Huelva, España",
        "dates": "1866–1945",
        "author": "Michael Mason",
        "bibliography_pages": (71, 72),
        "known_headings": [
            ("preface", "PREFACIO"),
            ("sections", "SECCIONES"),
            ("introduction", "INTRODUCCIÓN"),
            ("tharsis-la-zarza", "LAS MINAS DE THARSIS Y LA ZARZA"),
            ("valverde", "VALVERDE DEL CAMINO"),
            ("rio-tinto", "LA COMPAÑÍA MINERA RÍO TINTO"),
            ("relations", "LAS RELACIONES DE LA COMPAÑÍA RÍO TINTO CON LA GENTE"),
            ("after-wwi", "LA COMPAÑÍA RÍO TINTO DESPUÉS DE LA PRIMERA GUERRA MUNDIAL"),
            ("civil-war", "LAS COMPAÑÍAS MINERAS Y LA GUERRA CIVIL ESPAÑOLA"),
            ("foreign-communities", "LAS COMUNIDADES EXTRANJERAS EN LA PROVINCIA DE HUELVA"),
            ("wwii", "LA SEGUNDA GUERRA MUNDIAL"),
            ("espionage", "EL ESPIONAJE EN HUELVA DURANTE LA SEGUNDA GUERRA MUNDIAL"),
            ("claim-to-fame", "EL MOTIVO POR EL QUE HUELVA SE HACE FAMOSA"),
            ("endpiece", "PIEZA FINAL"),
            ("conclusion", "CONCLUSIÓN: ISABEL NAYLOR MÉNDEZ"),
            ("illustrations", "ILUSTRACIONES: HUELVA Y LAS MINAS HOY"),
            ("bibliography", "FUENTES BIBLIOGRÁFICAS"),
            ("glossary", "GLOSARIO"),
        ],
    },
}


def tidy(value: str) -> str:
    """Collapse layout whitespace and rejoin words hyphenated at line breaks."""
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"(?<=[a-záéíóúñü])- (?=[a-záéíóúñü])", "-", value)
    return value


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def get_lines(page):
    words = page.extract_words(extra_attrs=["size", "fontname"], use_text_flow=True)
    lines = {}
    for w in words:
        lines.setdefault(round(w["top"], 1), []).append(w)
    result = []
    for top in sorted(lines):
        ws = sorted(lines[top], key=lambda x: x["x0"])
        text = " ".join(w["text"] for w in ws).strip()
        if not text:
            continue
        font = ws[0]["fontname"].split("+")[-1]
        result.append({
            "text": text,
            "top": top,
            "bottom": max(w["bottom"] for w in ws),
            "font": font,
            "size": round(ws[0]["size"], 1),
        })
    return result


def is_bold(line):
    return "Bold" in line["font"] and "BoldItalic" not in line["font"]


def is_running_header(line):
    return "BoldItalic" in line["font"]


def extract_blocks(pdf_path):
    blocks = []
    current = None  # current paragraph block
    last_line_bottom = None
    last_heading = None

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            lines = get_lines(page)
            # Find standalone bullet glyphs and match each to the nearest line
            # at or above it (English layout). Spanish uses inline bullets,
            # handled in the loop below.
            bullets = [ln for ln in lines if ln["text"].strip() == "●"]
            for b in bullets:
                candidates = [
                    ln for ln in lines
                    if ln["text"].strip() != "●"
                    and 0 <= b["top"] - ln["top"] <= 7
                ]
                if candidates:
                    nearest = max(candidates, key=lambda ln: ln["top"])
                    nearest["bullet_start"] = True

            # Work out normal line spacing for this page so that paragraph gaps
            # are detected correctly in both documents.
            text_lines = [ln for ln in lines if ln["text"].strip() != "●"]
            gaps = [
                text_lines[i]["top"] - text_lines[i - 1]["bottom"]
                for i in range(1, len(text_lines))
                if text_lines[i]["top"] > text_lines[i - 1]["bottom"]
            ]
            if gaps:
                # The smallest positive gap is the normal line spacing; using
                # the median fails on pages made mostly of one-line entries.
                normal_gap = min(g for g in gaps if g > 0)
            else:
                normal_gap = 0
            paragraph_threshold = normal_gap + 6

            for line in lines:
                if line["text"].strip() == "●":
                    continue
                if line["text"].lstrip().startswith("●"):
                    # Inline bullet: the text follows the glyph on the same line.
                    line["text"] = line["text"].lstrip("●").strip()
                    line["bullet_start"] = True
                    if not line["text"]:
                        continue
                if is_running_header(line):
                    continue
                # Page 1 title/author lines are handled separately.
                if page_num == 1:
                    continue

                if is_bold(line):
                    # Collect consecutive bold lines into one heading.
                    if last_heading and last_line_bottom is not None:
                        gap = line["top"] - last_line_bottom
                        if gap < paragraph_threshold + 4:
                            last_heading["text"] += " " + line["text"]
                            last_line_bottom = line["bottom"]
                            continue
                    if current:
                        blocks.append(current)
                        current = None
                    last_heading = {
                        "type": "heading",
                        "text": line["text"].strip(),
                        "page": page_num,
                    }
                    blocks.append(last_heading)
                    last_line_bottom = line["bottom"]
                    continue

                # New body line.
                start_new = False
                if current is None:
                    start_new = True
                elif last_line_bottom is not None:
                    gap = line["top"] - last_line_bottom
                    if gap > paragraph_threshold or line.get("bullet_start"):
                        start_new = True
                if start_new:
                    if current:
                        blocks.append(current)
                    current = {
                        "type": "paragraph",
                        "text": line["text"],
                        "page": page_num,
                        "bullet_start": bool(line.get("bullet_start")),
                    }
                else:
                    current["text"] += " " + line["text"]
                last_line_bottom = line["bottom"]
                last_heading = None

            # End of page: flush the paragraph; page-break merging happens later.
            if current:
                blocks.append(current)
                current = None
            last_line_bottom = None
            last_heading = None

    # Merge paragraphs that continue across a page break.
    merged = []
    for block in blocks:
        if block["type"] != "paragraph":
            merged.append(block)
            continue
        if merged and merged[-1]["type"] == "paragraph":
            prev = merged[-1]
            if (
                prev["page"] != block["page"]
                and not prev.get("bullet_start")
                and not block.get("bullet_start")
                and not re.search(r"[.!?…][\"”’)]?$", prev["text"])
            ):
                prev["text"] += " " + block["text"]
                prev["page"] = block["page"]
                continue
        merged.append(block)
    return merged


def split_sections(blocks, cfg):
    known = {norm(t): slug for slug, t in cfg["known_headings"]}
    sections = []
    current_slug = None
    current = None
    preface = []
    preamble = []

    for block in blocks:
        if block["type"] == "heading":
            slug = known.get(norm(block["text"]))
            if slug is None:
                # Sometimes heading is split; try starts/contains.
                for key, s in known.items():
                    if key and (key in norm(block["text"]) or norm(block["text"]) in key):
                        slug = s
                        break
            if slug in ("preface", "sections"):
                current_slug = slug
                current = None
                continue
            if slug:
                if current:
                    sections.append(current)
                current = {
                    "id": slug,
                    "title": block["text"],
                    "paragraphs": [],
                    "start_page": block["page"],
                    "end_page": block["page"],
                }
                current_slug = slug
                continue
            # Unknown heading: keep as a paragraph marker? Ignore.
            continue

        if current_slug == "preface":
            preface.append(block["text"])
        elif current_slug == "sections":
            continue
        elif current:
            current["paragraphs"].append(block["text"])
            current["end_page"] = max(current.get("end_page", block["page"]), block["page"])
        else:
            preamble.append(block["text"])

    if current:
        sections.append(current)

    # Normalize section titles to canonical names.
    title_map = {slug: title for slug, title in cfg["known_headings"]}
    for s in sections:
        s["title"] = title_map.get(s["id"], s["title"])
    return preface, sections


def parse_bibliography(blocks):
    """Each bullet-marked paragraph is an entry."""
    entries = []
    for b in blocks:
        if b["type"] != "paragraph":
            continue
        text = b["text"].strip()
        if not text:
            continue
        entries.append(re.sub(r"\s+", " ", text))
    return entries


def extract_bibliography(pdf_path, start_page, end_page, heading):
    """Rebuild bibliography entries from bullet positions.

    The English document places the bullet as a separate text object level with
    the first line of each entry (its glyph top is a few points lower). The
    Spanish document puts the bullet inline. Both are handled by marking the
    line each bullet belongs to and splitting there.
    """
    lines = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page, end_page + 1):
            for line in get_lines(pdf.pages[page_num - 1]):
                line["page"] = page_num
                lines.append(line)

    # Skip the section heading and anything before it (the Spanish PDF shares
    # its first bibliography page with the illustrations note).
    heading_norm = norm(heading)
    for i, line in enumerate(lines):
        if norm(line["text"]) == heading_norm:
            lines = lines[i + 1:]
            break

    starts = set()
    for i, line in enumerate(lines):
        text = line["text"].strip()
        if text == "●":
            # Match the text line at the same visual height, not the line above.
            candidates = [
                (abs(line["top"] - other["top"]), j)
                for j, other in enumerate(lines)
                if other["text"].strip() != "●"
                and other.get("page") == line.get("page")
                and abs(line["top"] - other["top"]) <= 6
            ]
            if candidates:
                starts.add(min(candidates)[1])
        elif text.startswith("●"):
            starts.add(i)

    entries = []
    current = []
    for i, line in enumerate(lines):
        text = line["text"].strip()
        if text == "●":
            continue
        if text.startswith("●"):
            text = text.lstrip("●").strip()
        if i in starts and current:
            entries.append(re.sub(r"\s+", " ", " ".join(current)).strip())
            current = []
        current.append(text)
    if current:
        entries.append(re.sub(r"\s+", " ", " ".join(current)).strip())
    return [e for e in entries if e]


def parse_glossary(blocks):
    entries = []
    for b in blocks:
        if b["type"] != "paragraph":
            continue
        text = re.sub(r"\s+", " ", b["text"].strip())
        if not text:
            continue
        # Term is the leading run of capitals / punctuation, up to the first
        # lowercase word. Handles "King ALFONSO Xlll" and "GAMMA Operacion".
        m = re.match(
            r"^((?:King\s+)?[A-ZÁÉÍÓÚÑÜ0-9][A-ZÁÉÍÓÚÑÜ0-9 ,.'’()\-–/&:]*?)"
            r"\s+(?=[a-záéíóúñü¡¿“\"(]|de\b|del\b|la\b|el\b|los\b|las\b)",
            text,
        )
        if m and len(m.group(1).strip()) > 1:
            term = m.group(1).strip(" ,.")
            definition = text[m.end():].strip()
        else:
            m2 = re.match(r"^(.{2,80}?)[,.]\s+(.+)$", text, re.S)
            if m2:
                term, definition = m2.group(1).strip(), m2.group(2).strip()
            else:
                term, definition = text, ""
        entries.append({"term": term, "definition": definition, "raw": text})
    return entries


def build(lang):
    cfg = CONFIG[lang]
    blocks = extract_blocks(ROOT / cfg["pdf"])

    # Page 1: title, author, preface heading and text. The extractor skips page 1,
    # so add the preface blocks manually from the clean text.
    # Find the PREFACE heading block (it appears on page 1, but we skipped page 1).
    # Instead, read page 1 directly here.
    with pdfplumber.open(ROOT / cfg["pdf"]) as pdf:
        page1_lines = get_lines(pdf.pages[0])
    preface_idx = None
    for i, ln in enumerate(page1_lines):
        if norm(ln["text"]) == norm("PREFACE" if lang == "en" else "PREFACIO"):
            preface_idx = i
            break
    preface = []
    if preface_idx is not None:
        current = None
        last_bottom = None
        for ln in page1_lines[preface_idx + 1:]:
            if is_running_header(ln):
                continue
            if current is None:
                current = ln["text"]
            elif last_bottom is not None and ln["top"] - last_bottom > 20:
                preface.append(current)
                current = ln["text"]
            else:
                current += " " + ln["text"]
            last_bottom = ln["bottom"]
        if current:
            preface.append(current)

    # Remove page-1 blocks from the main block list (they were skipped).
    _preface, sections = split_sections(blocks, cfg)

    # Separate special sections.
    by_id = {s["id"]: s for s in sections}
    illustrations = by_id.pop("illustrations", {"id": "illustrations", "title": "", "paragraphs": []})
    bibliography_section = by_id.pop("bibliography", {"id": "bibliography", "title": "", "paragraphs": []})
    glossary_section = by_id.pop("glossary", {"id": "glossary", "title": "", "paragraphs": []})

    # For bibliography, the extractor merged bullets into paragraphs; split by bullet markers.
    # Our blocks do not retain bullet markers, but each entry is its own paragraph because
    # bullet_start forced a new block. So paragraphs are entries.
    bib_start, bib_end = cfg["bibliography_pages"]
    bib_heading = next(title for slug, title in cfg["known_headings"] if slug == "bibliography")
    bibliography = extract_bibliography(ROOT / cfg["pdf"], bib_start, bib_end, bib_heading)
    glossary = parse_glossary([
        {"type": "paragraph", "text": p} for p in glossary_section["paragraphs"]
    ])

    text_sections = []
    for slug in [
        "introduction", "tharsis-la-zarza", "valverde", "rio-tinto", "relations",
        "after-wwi", "civil-war", "foreign-communities", "wwii", "espionage",
        "claim-to-fame", "endpiece", "conclusion",
    ]:
        s = by_id.get(slug)
        if s:
            text_sections.append(s)
        else:
            print(f"WARNING: missing section {slug} ({lang})")

    return {
        "lang": lang,
        "title": cfg["title"],
        "dates": cfg["dates"],
        "author": cfg["author"],
        "preface": [tidy(p) for p in preface],
        "sections": [
            {**section, "paragraphs": [tidy(p) for p in section["paragraphs"]]}
            for section in text_sections
        ],
        "illustrations": {
            "title": illustrations["title"],
            "paragraphs": [tidy(p) for p in illustrations["paragraphs"]],
        },
        "bibliography": [tidy(item) for item in bibliography],
        "glossary": [
            {
                **entry,
                "term": tidy(entry["term"]),
                "definition": tidy(entry["definition"]),
                "raw": tidy(entry["raw"]),
            }
            for entry in glossary
        ],
    }


for lang in ("en", "es"):
    data = build(lang)
    (BUILD / f"content_{lang}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        lang,
        "preface", len(data["preface"]),
        "sections", [(s["id"], len(s["paragraphs"])) for s in data["sections"]],
        "ill", len(data["illustrations"]["paragraphs"]),
        "bib", len(data["bibliography"]),
        "glossary", len(data["glossary"]),
    )
