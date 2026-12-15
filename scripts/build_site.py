import posixpath
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
ASSETS = ROOT / "assets"
DOCS = ASSETS / "docs"
OUT = ASSETS / "img" / "gallery"

LANGS = {
    "en": {
        "book_title": "The British in Huelva Province, Spain",
        "book_short": "The British in Huelva",
        "book_short_mobile": "The British in Huelva",
        "running_title": "The British in Huelva Province",
        "hero_title": "The British in <em>Huelva Province</em>",
        "hero_kicker": "A British story in Andalusia",
        "byline": "1866–1945 · Bilingual edition",
    },
    "es": {
        "book_title": "Los británicos en la provincia de Huelva, España",
        "book_short": "Los británicos en Huelva",
        "book_short_mobile": "Los británicos",
        "running_title": "Los británicos en la provincia de Huelva",
        "hero_title": "Los británicos en <em>la provincia de Huelva</em>",
        "hero_kicker": "Una historia británica de Andalucía",
        "byline": "1866–1945 · Edición bilingüe",
    },
}

PAGE_DEFS = [
    {"slug": "introduction", "num": "01", "es": "Introducción", "en": "Introduction",
     "short_es": "Introducción", "short_en": "Introduction", "photo": ("03-huelva-ciudad", 0)},
    {"slug": "tharsis-la-zarza", "num": "02", "es": "Las minas de Tharsis y La Zarza", "en": "The Tharsis and La Zarza Mines",
     "short_es": "Tharsis y La Zarza", "short_en": "Tharsis & La Zarza", "photo": ("06-tharsis-mining-company", 0)},
    {"slug": "valverde", "num": "03", "es": "Valverde del Camino", "en": "Valverde del Camino",
     "short_es": "Valverde", "short_en": "Valverde", "photo": ("01-valverde-del-camino", 0)},
    {"slug": "rio-tinto", "num": "04", "es": "La Compañía Minera Río Tinto", "en": "The Río Tinto Mining Company",
     "short_es": "Río Tinto", "short_en": "Río Tinto", "photo": ("10-corta-atalaya", 0)},
    {"slug": "relations", "num": "05", "es": "Las relaciones de la Compañía Río Tinto con la gente", "en": "The Río Tinto Company’s Relations with the People",
     "short_es": "La compañía y la población", "short_en": "Company and community", "photo": ("09-bella-vista", 0)},
    {"slug": "after-wwi", "num": "06", "es": "La Compañía Río Tinto después de la Primera Guerra Mundial", "en": "The Río Tinto Company after the First World War",
     "short_es": "Tras la Gran Guerra", "short_en": "After the Great War", "photo": ("11-rio-tinto-railway", 0)},
    {"slug": "civil-war", "num": "07", "es": "Las compañías mineras y la Guerra Civil española", "en": "The Mining Companies and the Spanish Civil War",
     "short_es": "Guerra Civil", "short_en": "Civil War", "photo": ("14-minas-de-rio-tinto", 0)},
    {"slug": "foreign-communities", "num": "08", "es": "Las comunidades extranjeras en la provincia de Huelva", "en": "The Foreign Communities in Huelva Province",
     "short_es": "Comunidades extranjeras", "short_en": "Foreign communities", "photo": ("08-casa-21-bella-vista", 0)},
    {"slug": "wwii", "num": "09", "es": "La Segunda Guerra Mundial", "en": "The Second World War",
     "short_es": "Segunda Guerra Mundial", "short_en": "Second World War", "photo": ("12-rio-tinto-museum", 0)},
    {"slug": "espionage", "num": "10", "es": "El espionaje en Huelva durante la Segunda Guerra Mundial", "en": "Espionage in Huelva during World War Two",
     "short_es": "Espionaje", "short_en": "Espionage", "photo": ("03-huelva-ciudad", 5)},
    {"slug": "claim-to-fame", "num": "11", "es": "El motivo por el que Huelva se hace famosa", "en": "Huelva’s Claim to Fame",
     "short_es": "Por qué Huelva es famosa", "short_en": "Claim to fame", "photo": ("05-corrales-tharsis-muelle", 0)},
    {"slug": "endpiece", "num": "12", "es": "Pieza final", "en": "Endpiece",
     "short_es": "Pieza final", "short_en": "Endpiece", "photo": ("13-nerva-pena-de-hierro", 0)},
    {"slug": "conclusion", "num": "13", "es": "Conclusión: Isabel Naylor Méndez", "en": "Conclusion: Isabel Naylor Méndez",
     "short_es": "Conclusión · Isabel Naylor", "short_en": "Conclusion · Isabel Naylor", "photo": ("07-cerro-colorado", 0)},
]

APPENDIX_DEFS = [
    {"slug": "illustrations", "es": "Ilustraciones", "en": "Illustrations"},
    {"slug": "bibliography", "es": "Bibliografía", "en": "Bibliography"},
    {"slug": "glossary", "es": "Glosario", "en": "Glossary"},
]

BIB_HEADINGS = {
    "bibliography sources",
    "bibliography: sources",
    "fuentes bibliograficas",
}


STRINGS = {
    "en": {
        "skip": "Skip to content",
        "toc": "Contents",
        "contents": "Contents",
        "contents_kicker": "The book",
        "contents_desc": "Complete text, chapter by chapter. A history of mines, communities, war and espionage.",
        "cover_subtitle": "Mines, communities, war and espionage in southern Spain",
        "cover_caption": "The Río Tinto Company pier, Huelva",
        "cover_alt": "The long iron pier of the Río Tinto Company reaching out over the estuary at Huelva",
        "cover_note": "Complete text, 13 chapters, {count} photographs",
        "sections": "Sections",
        "top": "Back to top",
        "menu_close": "Close menu",
        "timeline": "A history in four dates",
        "tl_1866": "The British arrive at Tharsis",
        "tl_1873": "The Río Tinto Company takes over the mines",
        "tl_1936": "The Spanish Civil War begins",
        "tl_1945": "The Second World War ends",
        "read_chapter": "Read chapter",
        "read": "Read",
        "preface": "Preface",
        "preface_kicker": "Original text",
        "start": "Start reading",
        "photos": "View photographs",
        "gallery": "Illustrations",
        "gallery_title": "Huelva and the Mines Today",
        "gallery_desc": "A selection from Michael Mason’s photographic collection on the British legacy and the mines of Huelva.",
        "view_gallery": "View the full gallery",
        "edition_kicker": "About this edition",
        "edition_title": "A digital edition faithful to the original project",
        "edition_text": "This edition reproduces the Spanish and English versions of Michael Mason’s project in full. The text, spelling and punctuation have been preserved; only the presentation has been adapted for reading on screen.",
        "chapters": "chapters",
        "languages": "languages",
        "albums": "albums",
        "photographs": "photographs",
        "chapter": "Chapter",
        "minutes": "min read",
        "previous": "Previous",
        "next": "Next",
        "home": "Cover",
        "appendices": "Appendices",
        "appendix": "Appendix",
        "edition": "Edition",
        "credits": "Credits",
        "bibliography": "Bibliography",
        "glossary": "Glossary",
        "illustrations": "Illustrations",
        "search_glossary": "Search by term or definition…",
        "all": "All",
        "showing": "Showing",
        "of": "of",
        "entries": "entries",
        "no_results": "No entries match your search.",
        "bib_lead": "Sources cited in the original text.",
        "source_note": "The spelling and order of the original bibliography have been retained.",
        "gallery_note": "The original collection mentions 477 photographs across fourteen albums. This edition shows the photographs publicly available on Flickr at the time of creation.",
        "credits_lead": "Information about the work, the source documents and the photographs in this digital edition.",
        "author": "Author",
        "author_text": "Michael Mason. Original text in English and Spanish.",
        "digital_edition": "Digital edition",
        "digital_edition_text": "Complete transcription of both versions of the project, chapter by chapter, with bilingual navigation, glossary and photographic gallery.",
        "photography": "Photographs",
        "photography_text": "Michael Mason · Badlands.me.uk Photography. The images come from his public Flickr collection and retain a link to each original photo page.",
        "source_docs": "Source documents",
        "source_docs_text": "The three original PDFs are included for reference and download.",
        "rights": "Rights",
        "rights_text": "The text and photographs belong to their respective authors. This digital edition does not alter the original content and links each image back to its Flickr page.",
        "technical": "Technical note",
        "technical_text": "Static HTML, CSS and JavaScript site, with no cookies or analytics. Fonts: Fraunces, Inter and Source Serif 4.",
        "download_en": "Original English text (PDF)",
        "download_es": "Original Spanish text (PDF)",
        "download_ill": "Illustrations sheet (PDF)",
        "open_flickr": "View on Flickr",
        "close": "Close",
        "prev_photo": "Previous photograph",
        "next_photo": "Next photograph",
        "bilingual_edition": "Bilingual digital edition of the original project.",
    },
    "es": {
        "skip": "Saltar al contenido",
        "toc": "Índice",
        "contents": "Índice",
        "contents_kicker": "El libro",
        "contents_desc": "Texto íntegro, capítulo a capítulo. Una historia de minas, comunidades, guerra y espionaje.",
        "cover_subtitle": "Minas, comunidades, guerra y espionaje en el sur de España",
        "cover_caption": "El muelle de la Compañía Río Tinto, Huelva",
        "cover_alt": "El largo muelle de hierro de la Compañía Río Tinto adentrándose en la ría de Huelva",
        "cover_note": "Texto íntegro, 13 capítulos, {count} fotografías",
        "sections": "Secciones",
        "top": "Volver arriba",
        "menu_close": "Cerrar menú",
        "timeline": "Una historia en cuatro fechas",
        "tl_1866": "Los británicos llegan a Tharsis",
        "tl_1873": "La Compañía Río Tinto adquiere las minas",
        "tl_1936": "Comienza la Guerra Civil española",
        "tl_1945": "Termina la Segunda Guerra Mundial",
        "read_chapter": "Leer capítulo",
        "read": "Leer",
        "preface": "Prefacio",
        "preface_kicker": "Texto original",
        "start": "Comenzar a leer",
        "photos": "Ver fotografías",
        "gallery": "Ilustraciones",
        "gallery_title": "Huelva y las minas hoy",
        "gallery_desc": "Una selección de la colección fotográfica de Michael Mason sobre la huella británica y las minas de Huelva.",
        "view_gallery": "Ver la galería completa",
        "edition_kicker": "Sobre esta edición",
        "edition_title": "Una edición digital fiel al proyecto original",
        "edition_text": "Esta edición reproduce íntegramente las versiones española e inglesa del proyecto de Michael Mason. Se han conservado el texto, la ortografía y la puntuación; solo se ha adaptado la presentación para la lectura en pantalla.",
        "chapters": "capítulos",
        "languages": "idiomas",
        "albums": "álbumes",
        "photographs": "fotografías",
        "chapter": "Capítulo",
        "minutes": "min de lectura",
        "previous": "Anterior",
        "next": "Siguiente",
        "home": "Portada",
        "appendices": "Apéndices",
        "appendix": "Apéndice",
        "edition": "Edición",
        "credits": "Créditos",
        "bibliography": "Bibliografía",
        "glossary": "Glosario",
        "illustrations": "Ilustraciones",
        "search_glossary": "Buscar por término o definición…",
        "all": "Todo",
        "showing": "Mostrando",
        "of": "de",
        "entries": "entradas",
        "no_results": "No hay entradas que coincidan con la búsqueda.",
        "bib_lead": "Fuentes citadas en el texto original.",
        "source_note": "Se respeta la grafía y el orden de la bibliografía del documento.",
        "gallery_note": "La colección original menciona 477 fotografías en catorce álbumes. Esta edición muestra las fotografías disponibles públicamente en Flickr en el momento de su creación.",
        "credits_lead": "Información sobre la obra, los documentos de origen y las fotografías de esta edición digital.",
        "author": "Autor",
        "author_text": "Michael Mason. Texto original en español e inglés.",
        "digital_edition": "Edición digital",
        "digital_edition_text": "Transcripción íntegra de las dos versiones del proyecto, capítulo a capítulo, con navegación bilingüe, glosario y galería fotográfica.",
        "photography": "Fotografías",
        "photography_text": "Michael Mason · Badlands.me.uk Photography. Las imágenes proceden de su colección pública de Flickr y conservan el enlace a la ficha original de cada fotografía.",
        "source_docs": "Documentos de origen",
        "source_docs_text": "Los tres PDF originales se incluyen para consulta y descarga.",
        "rights": "Derechos",
        "rights_text": "El texto y las fotografías pertenecen a sus autores. Esta edición digital no altera el contenido original y remite a la colección de Flickr para cada imagen.",
        "technical": "Nota técnica",
        "technical_text": "Sitio estático en HTML, CSS y JavaScript, sin cookies ni analítica. Fuentes: Fraunces, Inter y Source Serif 4.",
        "download_en": "Texto original en inglés (PDF)",
        "download_es": "Texto original en español (PDF)",
        "download_ill": "Hoja de ilustraciones (PDF)",
        "open_flickr": "Ver en Flickr",
        "close": "Cerrar",
        "prev_photo": "Fotografía anterior",
        "next_photo": "Fotografía siguiente",
        "bilingual_edition": "Edición digital bilingüe del proyecto original.",
    },
}




def t(lang, key):
    return STRINGS[lang][key]


def esc(value):
    return html.escape(str(value), quote=True)


def bi(en_text, es_text):
    return (
        f'<span data-lang-text="en" lang="en">{en_text}</span>'
        f'<span data-lang-text="es" lang="es" hidden>{es_text}</span>'
    )


def bk(key):
    return bi(esc(t("en", key)), esc(t("es", key)))


def normalize(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", value).strip().lower()


def truncate(value, length=150):
    value = re.sub(r"\s+", " ", value or "").strip()
    if len(value) <= length:
        return value
    cut = value[:length]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,.;:") + "…"


def reading_minutes(paragraphs):
    words = sum(len(re.findall(r"\S+", p)) for p in paragraphs)
    return max(1, round(words / 210))


def is_pure_quote(paragraph):
    p = paragraph.strip()
    return (
        (p.startswith("“") and p.endswith("”"))
        or (p.startswith("«") and p.endswith("»"))
        or (p.startswith('"') and p.endswith('"'))
    )


def render_paragraphs(paragraphs):
    parts = []
    for paragraph in paragraphs:
        if is_pure_quote(paragraph):
            parts.append(f"<blockquote><p>{esc(paragraph)}</p></blockquote>")
        else:
            parts.append(f"<p>{esc(paragraph)}</p>")
    return "\n".join(parts)


def linkify_flickr(text):
    escaped = esc(text)
    return re.sub(
        r"(www\.flickr\.com/[^\s<]+)",
        r'<a href="https://\1" target="_blank" rel="noopener">\1</a>',
        escaped,
    )


def load_content(lang):
    return json.loads((BUILD / f"content_{lang}.json").read_text(encoding="utf-8"))


def load_photos():
    path = BUILD / "photos.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def bibliography_items(content):
    items = []
    for item in content["bibliography"]:
        text = re.sub(r"\s+", " ", item).strip()
        if text and normalize(text) not in BIB_HEADINGS:
            items.append(text)
    return items


def copy_docs():
    DOCS.mkdir(parents=True, exist_ok=True)
    pairs = [
        ("source/pdf/english-original.pdf", "the-british-in-huelva-province-en.pdf"),
        ("source/pdf/spanish-original.pdf", "los-britanicos-en-la-provincia-de-huelva-es.pdf"),
        ("source/pdf/illustrations-original.pdf", "huelva-and-the-mines-today-illustrations.pdf"),
    ]
    for source, target in pairs:
        src = ROOT / source
        dst = DOCS / target
        if src.exists():
            shutil.copy2(src, dst)


def ensure_hero(albums):
    hero_path = ASSETS / "img" / "hero.jpg"
    og_path = ASSETS / "img" / "og-cover.jpg"
    if hero_path.exists():
        if not og_path.exists():
            make_og(hero_path, og_path)
        return

    candidates = []
    for album in albums:
        for photo in album.get("photos", []):
            raw_path = BUILD / "photos_raw" / album.get("slug", "") / f"{photo['id']}.jpg"
            path = raw_path if raw_path.exists() else ROOT / photo["full"]
            if not path.exists():
                continue
            try:
                with Image.open(path) as im:
                    w, h = im.size
            except Exception:
                continue
            if w < 600 or h < 350:
                continue
            ratio = w / h
            score = w * h
            if ratio >= 1.25:
                score *= 1.8
            if "corta-atalaya" in album.get("slug", ""):
                score *= 2.2
            elif "tharsis" in album.get("slug", ""):
                score *= 1.5
            elif "rio-tinto" in album.get("slug", ""):
                score *= 1.3
            candidates.append((score, path))

    if not candidates:
        return

    candidates.sort(reverse=True, key=lambda item: item[0])
    _, best = candidates[0]
    with Image.open(best) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        width = min(2200, im.width)
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(hero_path, "JPEG", quality=86, optimize=True, progressive=True)
    make_og(hero_path, og_path)


def make_og(source, target):
    with Image.open(source) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        target_ratio = 1200 / 630
        ratio = im.width / im.height
        if ratio > target_ratio:
            new_w = round(im.height * target_ratio)
            left = (im.width - new_w) // 2
            im = im.crop((left, 0, left + new_w, im.height))
        else:
            new_h = round(im.width / target_ratio)
            top = max(0, round((im.height - new_h) * 0.35))
            im = im.crop((0, top, im.width, top + new_h))
        im = im.resize((1200, 630), Image.LANCZOS)
        im.save(target, "JPEG", quality=84, optimize=True, progressive=True)


def base_head(title_en, title_es, desc_en, desc_es):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title_en)}</title>
<meta name="description" content="{esc(desc_en)}">
<meta name="author" content="Michael Mason">
<meta name="theme-color" content="#151515">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title_en)}">
<meta property="og:description" content="{esc(desc_en)}">
<meta property="og:image" content="assets/img/og-cover.jpg">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/site.css">
<script>(function(){{try{{var t=localStorage.getItem("archive-theme");if(t==="light"||t==="dark"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(e){{}}}})();</script>
<script defer src="assets/js/site.js"></script>
</head>
<body id="top" data-title-en="{esc(title_en)}" data-title-es="{esc(title_es)}" data-description-en="{esc(desc_en)}" data-description-es="{esc(desc_es)}">"""


def lang_block(lang, inner, hidden=False):
    hidden_attr = " hidden" if hidden else ""
    return f'<div data-lang-block="{lang}" lang="{lang}"{hidden_attr}>{inner}</div>'


def page_shell(active, title_en, title_es, desc_en, desc_es, main_html):
    links = "\n".join(
        f'<a href="{p["slug"]}.html"><span class="number">{p["num"]}</span>'
        f'{bi(esc(p["short_en"]), esc(p["short_es"]))}</a>'
        for p in PAGE_DEFS
    )
    return base_head(title_en, title_es, desc_en, desc_es) + f"""
<div class="navbar">
  <button class="menu-toggle" aria-controls="sidebar" aria-expanded="false">
  <span class="open-label">{bi("Show index", "Ver índice")}</span>
  <span class="close-label">{bi("Hide index", "Ocultar índice")}</span>
  </button>
  <a class="inicio" href="index.html">{bi("Home", "Inicio")}</a>
  <a class="fotos" href="illustrations.html">{bi("Photographs","Fotografías")}</a>
  <a class="archivo" href="credits.html">{bi("Documents","Documentos")}</a>
  <div class="header-actions">
    <span class="lang-switch">
      <button data-set-lang="en">EN</button>
      <button data-set-lang="es">ES</button>
    </span>
  </div>
</div>
<aside id="sidebar">
  <div class="titulo-bloque">{bk("contents")}</div>
  <nav class="header-nav">
    <div class="chapter-list">{links}</div>
    <div class="titulo-bloque">{bi("Resources", "Consulta")}</div>
    <div class="resources">
      <a href="illustrations.html">{bi("Illustrations and photographs","Ilustraciones y fotografías")}</a>
      <a href="bibliography.html">{bk("bibliography")}</a>
      <a href="glossary.html">{bk("glossary")}</a>
    </div>
    <details class="documents">
      <summary>{bi("Documents","Documentos")}</summary>
      <a href="final.html">{bi("Final edition", "Edición final")}</a>
      <a href="project.html">{bi("Project", "Proyecto")}</a>
      <a href="credits.html">{bi("Credits and PDFs","Créditos y PDF")}</a>
    </details>
  </nav>
</aside>
<main class="contenedor" id="main">
{main_html}
</main>
<footer>
  © Michael Mason · <a href="index.html#contents-en" data-home-contents>{bk("contents")}</a>

</footer>
</body>
</html>
"""


def final_text(code):
    pages = json.loads((BUILD / f"final-{code}.json").read_text(encoding="utf8"))
    label = "Page" if code == "en" else "Página"
    parts = [f'<a href="assets/docs/final-{code}.pdf">PDF · {len(pages)} {label.lower()}s</a>']
    headings = {}
    if code in FINAL_PAGES:
        # El PDF inglés une varias entradas del índice en la misma línea.
        if code == "en":
            for title in ("THE RÍO TINTO COMPANY AFTER", "THE FOREIGN COMMUNITIES", "GLOSSARY"):
                pages[1] = [part for line in pages[1]
                            for part in re.split(" (?=" + title + ")", line)]
        appendix = [97, 97, 99] if code == "es" else [93, 93, 95]
        headings = dict(zip(pages[1][1:], FINAL_PAGES[code] + appendix, strict=True))
    for number, blocks in enumerate(pages, 1):
        parts.append(f'<h2 id="{code}-{number}">{label} {number}</h2>')
        for block in blocks:
            text = esc(block)
            if number == 2 and block in headings:
                text = f'<a href="#{code}-{headings[block]}">{text}</a>'
            elif block in headings:
                text = f"<strong>{text}</strong>"
            if code == "project" and "https://" in block:
                prefix, url = block.split("https://", 1)
                url = esc("https://" + url.replace(" ", ""))
                text = f'{esc(prefix)}<a href="{url}">{url}</a>'
            if code == "project":
                text = re.sub("[●■ ]*[●■][●■ ]*", "<br>", text).removeprefix("<br>")
            if text:
                parts.append(f"<p>{text}</p>")
    return "\n".join(parts)


def final_page():
    body = ""
    for lang, title in [("en", "Final edition"), ("es", "Edición final")]:
        heading = LANGS[lang]["book_title"]
        intro = f"<h1>{heading}</h1><p>Michael Mason · {title}</p>"
        body += lang_block(lang, intro + final_text(lang), hidden=lang == "es")
    return page_shell("final", "Final edition", "Edición final", "Michael Mason", "Michael Mason", body)


def chapter_photo(albums, spec):
    """First landscape photograph of the chapter's album, from the given offset."""
    slug, start = spec
    for album in albums:
        if album.get("slug") != slug:
            continue
        photos = album.get("photos", [])
        for photo in photos[start:] + photos[:start]:
            try:
                with Image.open(ROOT / photo["thumb"]) as im:
                    ratio = im.width / im.height
            except Exception:
                continue
            if ratio >= 1.3:
                return album, photo
    return None, None


def home_version(lang, content, albums):
    chapters = "\n".join(
        f'<li><a href="{p["slug"]}.html">{esc(p[lang])}</a></li>'
        for p in PAGE_DEFS
    )
    timeline = "".join(
        f'<li><time>{year}</time> {t(lang, "tl_" + year)}</li>'
        for year in ("1866", "1873", "1936", "1945")
    )
    final = json.loads((BUILD / f"final-{lang}.json").read_text(encoding="utf8"))
    quote = final[0][2].split(". ")[1] + "."
    photos = {photo["id"]: photo for album in albums for photo in album["photos"]}
    scenes = [
        ("54380861767", "Paisaje minero de Riotinto", "Riotinto mining landscape"),
        ("54382246359", "Barrio Reina Victoria, Huelva", "Reina Victoria neighbourhood, Huelva"),
        ("54381997684", "Filón Sur", "Filón Sur"),
        ("54382235774", "Instalaciones mineras", "Mine buildings"),
    ]
    cover = "assets/img/cover-muelle.jpg"
    slides = [(cover, cover, t(lang, "cover_caption"))]
    for key, spanish, english in scenes:
        photo = photos[key]
        slides.append((photo["full"], photo["thumb"], spanish if lang == "es" else english))
    thumbnails = "".join(
        f'<button type="button" class="slide" data-full="{src}" aria-label="{esc(label)}" '
        f'aria-pressed="{str(i == 0).lower()}"><img src="{thumb}" alt=""></button>'
        for i, (src, thumb, label) in enumerate(slides)
    )
    return f"""<section class="hero">
  <img class="portada" src="{cover}" alt="{t(lang, 'cover_alt')}" fetchpriority="high">
  <div class="presentacion">
    <h1>{LANGS[lang]['hero_title']}</h1>
    <p>{t(lang, 'cover_subtitle')}</p>
    <div class="datos">Michael Mason <span>1866–1945</span></div>
    <a class="leer" href="introduction.html">{'Comenzar a leer' if lang == 'es' else 'Start reading'}</a>
  </div>
  <div class="seleccion">
    <div class="pie-foto" aria-live="polite"><span>01 / 05</span> <strong>{t(lang, 'cover_caption')}</strong></div>
    <div class="miniaturas">{thumbnails}</div>
  </div>
</section>
<section class="tarjeta">
  <blockquote>
    <p>{esc(quote)}</p>
    <cite><a href="final.html#{lang}-1">{'Prefacio de la edición final' if lang == 'es' else 'Preface to the final edition'}</a></cite>
  </blockquote>
</section>
<section id="contents-{lang}">
  <h2>{t(lang, 'contents')}</h2>
  <ol class="chapters">{chapters}</ol>
</section>
<section>
  <h2>{t(lang, 'preface')}</h2>
  {render_paragraphs(content["preface"])}
  <p><em>Michael Mason</em></p>
</section>
<section>
  <h2>{t(lang, 'timeline')}</h2>
  <ul class="timeline">{timeline}</ul>
</section>
<section>
  <h2>{t(lang, 'edition_kicker')}</h2>
  <p>{t(lang, 'edition_text')}</p>
</section>"""


FINAL_PAGES = {
    "es": [3, 6, 9, 11, 19, 26, 28, 45, 51, 69, 78, 93, 96],
    "en": [3, 6, 9, 11, 19, 26, 28, 44, 50, 67, 75, 89, 92],
}


def chapter_version(lang, content, albums, index):
    final_page_number = FINAL_PAGES[lang][index]
    section = content["sections"][index]
    page = PAGE_DEFS[index]
    minutes = reading_minutes(section["paragraphs"])
    body = render_paragraphs(section["paragraphs"])

    if index > 0:
        prev_page = PAGE_DEFS[index - 1]
        prev_title = prev_page[lang]
        prev_href = f"{prev_page['slug']}.html"
    else:
        prev_title = t(lang, "home")
        prev_href = "index.html"

    if index < len(PAGE_DEFS) - 1:
        next_page = PAGE_DEFS[index + 1]
        next_title = next_page[lang]
        next_href = f"{next_page['slug']}.html"
    else:
        next_title = t(lang, "illustrations")
        next_href = "illustrations.html"

    album, photo = chapter_photo(albums, page["photo"])
    if photo:
        caption = (photo.get("title") or "").strip() or album.get("title", "")
        figure = f"""<figure class="chapter-figure">
  <img src="{esc(photo['full'])}" alt="{esc(caption)} — {esc(album.get('title', ''))}" decoding="async">
  <figcaption><span>{esc(caption)}</span><a href="illustrations.html">{esc(album.get('title', ''))} · {t(lang, 'illustrations')}</a></figcaption>
</figure>"""
    else:
        figure = ""

    return f"""<section class="chapter-head">
  <div class="chapter-head__inner">

    <div class="chapter-head__text">
      <h1 class="chapter-title">{esc(page[lang])}</h1>
      <p class="chapter-meta"><span>{t(lang, 'chapter')} {page['num']}</span><span class="dot" aria-hidden="true"></span><span>{minutes} {t(lang, 'minutes')}</span></p>
    </div>
  </div>
</section>

{figure}

<div class="chapter-layout">
  <article class="article-body" lang="{lang}">
    {body}
  </article>
  <p class="edition-link"><a href="final.html#{lang}-{final_page_number}">{'Edición final, página' if lang == 'es' else 'Final edition, page'} {final_page_number}</a></p>
</div>

<nav class="chapter-nav" aria-label="{t(lang, 'toc')}">
  <a class="prev" href="{prev_href}">
    <span class="label">{t(lang, 'previous')}</span>
    <span class="title">{esc(prev_title)}</span>
  </a>
  <a class="next" href="{next_href}">
    <span class="label">{t(lang, 'next')}</span>
    <span class="title">{esc(next_title)}</span>
  </a>
</nav>"""


def photo_card(album, photo):
    title = (photo.get("title") or "").strip()
    album_title = album.get("title", "")
    caption = title or album_title
    alt = f"{title} — {album_title}" if title else album_title
    return f"""<button class="photo-card" type="button"
  data-album="{esc(album.get('slug', ''))}"
  data-album-title="{esc(album_title)}"
  data-title="{esc(caption)}"
  data-full="{esc(photo['full'])}"
  data-flickr="{esc(photo.get('flickr', ''))}">
  <span class="photo-card__img"><img src="{esc(photo['thumb'])}" alt="{esc(alt)}" loading="lazy" decoding="async"></span>
  <span class="photo-card__cap"><strong>{esc(caption)}</strong><span>{esc(album_title)}</span></span>
</button>"""


def illustrations_page(content, albums):
    photo_count = sum(len(a.get("photos", [])) for a in albums)
    lead_en = "".join(f"<p>{linkify_flickr(p)}</p>" for p in content["en"]["illustrations"]["paragraphs"])
    lead_es = "".join(f"<p>{linkify_flickr(p)}</p>" for p in content["es"]["illustrations"]["paragraphs"])

    chips = [
        f'<button class="filter-chip is-active" type="button" data-filter="*" aria-pressed="true">{bk("all")}</button>'
    ]
    for album in albums:
        chips.append(
            f'<button class="filter-chip" type="button" data-filter="{esc(album.get("slug", ""))}" '
            f'aria-pressed="false">{esc(album.get("title", ""))}</button>'
        )

    cards = []
    for album in albums:
        for photo in album.get("photos", []):
            cards.append(photo_card(album, photo))

    if cards:
        gallery_html = f'<div class="gallery-grid" data-gallery>{"".join(cards)}</div>'
    else:
        gallery_html = f'<p class="glossary-empty">{bk("no_results")}</p>'

    note_en = (
        "The original collection mentions 477 photographs across fourteen albums. "
        f"This edition shows {photo_count} of the photographs publicly available on Flickr at the time of creation; colour and black-and-white copies of the same shot appear only once."
    )
    note_es = (
        "La colección original menciona 477 fotografías en catorce álbumes. "
        f"Esta edición muestra {photo_count} de las fotografías disponibles públicamente en Flickr en el momento de su creación; las copias en color y en blanco y negro de una misma toma aparecen una sola vez."
    )

    head_en = f"""<section class="page-head">
  <div class="page-head__inner">
    <h1>{t('en', 'gallery_title')}</h1>

  </div>
</section>"""
    head_es = f"""<section class="page-head">
  <div class="page-head__inner">
    <h1>{t('es', 'gallery_title')}</h1>

  </div>
</section>"""

    main = f"""{lang_block('en', head_en)}
{lang_block('es', head_es, hidden=True)}
<div class="page-body">
  <div class="gallery-toolbar">
    <details class="albums"><summary>{bi("Filter by album", "Filtrar por álbum")}</summary><div class="filter-list">{''.join(chips)}</div></details>
    <p class="gallery-count" data-gallery-count>{t('en', 'showing')} {photo_count} {t('en', 'of')} {photo_count} {t('en', 'photographs')}</p>
  </div>
  {gallery_html}
  {lang_block("en", lead_en)}
  {lang_block("es", lead_es, hidden=True)}
  <p class="gallery-note">{bi(esc(note_en), esc(note_es))}</p>
</div>

<dialog id="lightbox" class="lightbox" aria-label="{t('en', 'illustrations')} / {t('es', 'illustrations')}">
  <button class="lightbox__close" type="button" data-aria-en="Close" data-aria-es="Cerrar" aria-label="Close">{bi("Close", "Cerrar")}</button>
  <button class="lightbox__prev" type="button" data-aria-en="Previous photograph" data-aria-es="Fotografía anterior" aria-label="Previous photograph">{bk("previous")}</button>
  <button class="lightbox__next" type="button" data-aria-en="Next photograph" data-aria-es="Fotografía siguiente" aria-label="Next photograph">{bk("next")}</button>
  <figure class="lightbox__figure">
    <div class="lightbox__img-wrap"><img id="lightbox-img" alt=""></div>
    <figcaption class="lightbox__cap">
      <span><strong id="lightbox-title"></strong> · <span id="lightbox-album"></span></span>
      <a id="lightbox-link" href="#" target="_blank" rel="noopener">{bi(esc(t('en', 'open_flickr')), esc(t('es', 'open_flickr')))}</a>
    </figcaption>
  </figure>

</dialog>"""

    title_en = f"{t('en', 'illustrations')} — {LANGS['en']['book_short']}"
    title_es = f"{t('es', 'illustrations')} — {LANGS['es']['book_short']}"
    desc_en = truncate(content["en"]["illustrations"]["paragraphs"][0], 160)
    desc_es = truncate(content["es"]["illustrations"]["paragraphs"][0], 160)
    return page_shell("illustrations", title_en, title_es, desc_en, desc_es, main)


def bibliography_version(lang, content):
    items = bibliography_items(content)
    entries = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f"""<section class="page-head">
  <div class="page-head__inner">
    <h1>{t(lang, 'bibliography')}</h1>
    <p class="lead">{t(lang, 'bib_lead')}</p>
  </div>
</section>

<div class="page-body">
  <div class="narrow">
    <ol class="bibliography">{entries}</ol>
    <p class="source-note">{t(lang, 'source_note')}</p>
    <h2>{'Archivos para ampliar la lectura' if lang == 'es' else 'Archives for further reading'}</h2>
    <p><a href="https://fundacionriotinto.es/areas-de-actividad/">Fundación Río Tinto</a>.
      {'El Archivo Histórico Minero conserva documentos de las empresas que trabajaron en Riotinto y otras zonas de la Faja Pirítica Ibérica.' if lang == 'es' else 'The mining archive preserves company records from Riotinto and other parts of the Iberian Pyrite Belt.'}</p>
    <p><a href="https://www.juntadeandalucia.es/cultura/archivos/web_es/contenido?id=61310363-cf2f-11e1-8565-000ae4865a5f&amp;idActivo=&amp;idContArch=b543b490-2f17-11de-8d2f-00e000a6f9bf">Archivo Histórico Provincial de Huelva</a>.
      {'La colección reúne 217 fotografías de las condiciones de trabajo en Minas de Riotinto y Huelva en 1964.' if lang == 'es' else 'A collection of 217 photographs documents working conditions in Minas de Riotinto and Huelva in 1964.'}</p>
  </div>
</div>"""


def bibliography_page(content):
    main = (
        lang_block("en", bibliography_version("en", content["en"]))
        + lang_block("es", bibliography_version("es", content["es"]), hidden=True)
    )
    title_en = f"{t('en', 'bibliography')} — {LANGS['en']['book_short']}"
    title_es = f"{t('es', 'bibliography')} — {LANGS['es']['book_short']}"
    return page_shell("bibliography", title_en, title_es, t("en", "bib_lead"), t("es", "bib_lead"), main)


PARTICLES = {"de", "del", "la", "las", "los", "y", "e", "von", "van", "da", "di", "du", "des", "le", "el"}
ROMAN_NUMERAL = re.compile(r"^M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")


def clean_term(term):
    """Names read as Title Case: 'ALFONSO XIII' -> 'Alfonso XIII'."""
    term = re.sub(r"\s+", " ", term).strip().replace("Xlll", "XIII")
    out = []
    for i, word in enumerate(term.split(" ")):
        if len(word) > 1 and ROMAN_NUMERAL.match(word):
            out.append(word)
        elif word.lower() in PARTICLES and i > 0:
            out.append(word.lower())
        else:
            out.append("-".join(part[:1].upper() + part[1:].lower() for part in word.split("-")))
    return " ".join(out)


def clean_definition(text):
    """Sentence case, one full stop at the end, no doubled punctuation."""
    text = re.sub(r"\s+", " ", text).strip().replace("..", ".")
    text = text[:1].upper() + text[1:]
    return text if not text or text[-1] in ".!?)" else text + "."


def glossary_version(lang, content):
    entries = []
    for item in content["glossary"]:
        term = clean_term(item.get("term", ""))
        definition = clean_definition(item.get("definition", ""))
        if not term:
            continue
        entries.append(
            f'<div class="glossary-entry" data-term="{esc(normalize(term))}">'
            f"<dt>{esc(term)}</dt><dd>{esc(definition)}</dd></div>"
        )

    alphabet_order = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
    initials = {normalize(item["term"])[0:1].upper() if not item["term"].upper().startswith("Ñ") else "Ñ"
                for item in content["glossary"]}
    letters = [letter for letter in alphabet_order if letter in initials]
    alphabet = [
        f'<button class="is-active" type="button" data-letter="*" aria-pressed="true">{t(lang, "all")}</button>'
    ]
    for letter in letters:
        alphabet.append(
            f'<button type="button" data-letter="{letter.lower()}" aria-pressed="false">{letter}</button>'
        )

    return f"""<div data-glossary-block lang="{lang}">
<section class="page-head">
  <div class="page-head__inner">
    <h1>{t(lang, 'glossary')}</h1>
    <p class="lead">{'Términos, personas y lugares citados en el texto original.' if lang == 'es' else 'Terms, people and places mentioned in the original text.'}</p>
  </div>
</section>

<div class="page-body">
  <div class="glossary-tools">
    <div class="glossary-search">
      <input type="search" data-glossary-search placeholder="{t(lang, 'search_glossary')}" aria-label="{t(lang, 'search_glossary')}">
    </div>
    <div class="alphabet">{''.join(alphabet)}</div>
    <p class="glossary-count" data-glossary-count>{t(lang, 'showing')} {len(entries)} {t(lang, 'of')} {len(entries)} {t(lang, 'entries')}</p>
  </div>
  <dl class="glossary-list" data-glossary>{''.join(entries)}</dl>
  <p class="glossary-empty" data-glossary-empty hidden>{t(lang, 'no_results')}</p>
</div>
</div>"""


def glossary_page(content):
    main = (
        lang_block("en", glossary_version("en", content["en"]))
        + lang_block("es", glossary_version("es", content["es"]), hidden=True)
    )
    title_en = f"{t('en', 'glossary')} — {LANGS['en']['book_short']}"
    title_es = f"{t('es', 'glossary')} — {LANGS['es']['book_short']}"
    desc_en = "Terms, people and places mentioned in the original text."
    desc_es = "Términos, personas y lugares citados en el texto original."
    return page_shell("glossary", title_en, title_es, desc_en, desc_es, main)


def credits_version(lang):
    docs = [
        ("download_en", "the-british-in-huelva-province-en.pdf"),
        ("download_es", "los-britanicos-en-la-provincia-de-huelva-es.pdf"),
        ("download_ill", "huelva-and-the-mines-today-illustrations.pdf"),
    ]
    doc_links = "".join(
        f'<li><a href="assets/docs/{filename}" target="_blank" rel="noopener">{t(lang, label)}</a></li>'
        for label, filename in docs
    )
    return f"""<section class="page-head">
  <div class="page-head__inner">
    <h1>{t(lang, 'credits')}</h1>
    <p class="lead">{t(lang, 'credits_lead')}</p>
  </div>
</section>

<div class="page-body">
  <div class="credits-grid">
    <section class="credit-card">
      <h2>{t(lang, 'author')}</h2>
      <p>{t(lang, 'author_text')}</p>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'digital_edition')}</h2>
      <p>{t(lang, 'digital_edition_text')}</p>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'photography')}</h2>
      <p>{t(lang, 'photography_text')}</p>
      <p><a href="https://www.flickr.com/photos/badlands_me_uk" target="_blank" rel="noopener">www.flickr.com/photos/badlands_me_uk</a></p>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'source_docs')}</h2>
      <p>{t(lang, 'source_docs_text')}</p>
      <ul>{doc_links}</ul>
      <h2>{bi("Final documents", "Documentos finales")}</h2>
      <ul>
        <li><a href="final.html">{bi("Read online", "Leer en la web")}</a></li>
        <li><a href="assets/docs/final-es.pdf">Español (PDF)</a></li>
        <li><a href="assets/docs/final-en.pdf">English (PDF)</a></li>
        <li><a href="project.html">Los ingleses en Huelva</a> · <a href="assets/docs/final-project.pdf">PDF</a></li>
      </ul>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'rights')}</h2>
      <p>{t(lang, 'rights_text')}</p>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'technical')}</h2>
      <p>{t(lang, 'technical_text')}</p>
    </section>
  </div>
</div>"""


def credits_page(content):
    main = (
        lang_block("en", credits_version("en"))
        + lang_block("es", credits_version("es"), hidden=True)
    )
    title_en = f"{t('en', 'credits')} — {LANGS['en']['book_short']}"
    title_es = f"{t('es', 'credits')} — {LANGS['es']['book_short']}"
    return page_shell("credits", title_en, title_es, t("en", "credits_lead"), t("es", "credits_lead"), main)


def home_page(content, albums):
    main = (
        lang_block("en", home_version("en", content["en"], albums))
        + lang_block("es", home_version("es", content["es"], albums), hidden=True)
    )
    title_en = f"{LANGS['en']['book_title']} (1866–1945) — Michael Mason"
    title_es = f"{LANGS['es']['book_title']} (1866–1945) — Michael Mason"
    desc_en = truncate(content["en"]["preface"][0], 160)
    desc_es = truncate(content["es"]["preface"][0], 160)
    page = page_shell("home", title_en, title_es, desc_en, desc_es, main)
    return page.replace("<body ", '<body class="page-home" ', 1)


def chapter_page(content, albums, index):
    page = PAGE_DEFS[index]
    main = (
        lang_block("en", chapter_version("en", content["en"], albums, index))
        + lang_block("es", chapter_version("es", content["es"], albums, index), hidden=True)
    )
    title_en = f"{page['en']} — {LANGS['en']['book_short']} (1866–1945)"
    title_es = f"{page['es']} — {LANGS['es']['book_short']} (1866–1945)"
    desc_en = truncate(content["en"]["sections"][index]["paragraphs"][0], 160)
    desc_es = truncate(content["es"]["sections"][index]["paragraphs"][0], 160)
    return page_shell(page["slug"], title_en, title_es, desc_en, desc_es, main)


CHAPTERS = {page["slug"] + ".html" for page in PAGE_DEFS}
EXTRAS = {"final.html", "project.html", "illustrations.html",
          "bibliography.html", "glossary.html", "credits.html"}


def destination(name):
    if name in CHAPTERS:
        return "capitulos/" + name
    if name in EXTRAS:
        return "consulta/" + name
    return name


def write_page(name, text):
    path = ROOT / destination(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    folder = path.parent.relative_to(ROOT).as_posix()

    def relative_link(match):
        attr, url = match.groups()
        target, separator, fragment = url.partition("#")
        if not target or ":" in target or target.startswith("/"):
            return match.group()
        route = posixpath.relpath(destination(target), folder)
        return f'{attr}="{route}{separator}{fragment}"'

    text = re.sub(r'(href|src|data-full|content)="((?:assets/[^"]+|[^"]+\.html(?:#[^"]*)?))"', relative_link, text)
    path.write_text(text, encoding="utf-8")


def legacy_redirects():
    routes = {name: destination(name) for name in sorted(CHAPTERS | EXTRAS)}
    page = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Huelva</title>
  <script>
    const routes = ROUTES;
    const name = location.pathname.split("/").pop();
    if (location.pathname === "/pagina-huelva/" + name && Object.hasOwn(routes, name)) {
      location.replace(routes[name] + location.search + location.hash);
    }
  </script>
</head>
<body>
  <p><a href="/pagina-huelva/">Volver al inicio / Home</a></p>
</body>
</html>
"""
    (ROOT / "404.html").write_text(page.replace("ROUTES", json.dumps(routes, indent=4)), encoding="utf8")


def main():
    legacy_redirects()
    copy_docs()
    albums = load_photos()
    ensure_hero(albums)
    content = {"en": load_content("en"), "es": load_content("es")}

    for lang in ("en", "es"):
        if len(content[lang]["sections"]) != len(PAGE_DEFS):
            raise RuntimeError(f"{lang}: expected {len(PAGE_DEFS)} sections")

    write_page("final.html", final_page())
    project = "<h1>Los ingleses en Huelva</h1>" + final_text("project")
    write_page("project.html", page_shell("project", "Project", "Proyecto", "", "", project))

    write_page("index.html", home_page(content, albums))
    for index, page in enumerate(PAGE_DEFS):
        write_page(f"{page['slug']}.html", chapter_page(content, albums, index))
    write_page("illustrations.html", illustrations_page(content, albums))
    write_page("bibliography.html", bibliography_page(content))
    write_page("glossary.html", glossary_page(content))
    write_page("credits.html", credits_page(content))

    print("Built bilingual site (English default):")
    print("  index.html + 13 chapters + final edition + project + illustrations, bibliography, glossary, credits")
    print("  photos:", sum(len(a.get("photos", [])) for a in albums))


if __name__ == "__main__":
    main()
