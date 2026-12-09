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
     "short_es": "La gente", "short_en": "The people", "photo": ("09-bella-vista", 0)},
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
     "short_es": "Conclusión", "short_en": "Conclusion", "photo": ("07-cerro-colorado", 0)},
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
        "technical_text": "Static HTML, CSS and JavaScript site, with no cookies or analytics. Set in Fraunces, Source Serif 4 and Inter, self-hosted under the SIL Open Font License.",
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
        "technical_text": "Sitio estático en HTML, CSS y JavaScript, sin cookies ni analítica. Compuesto en Fraunces, Source Serif 4 e Inter, alojadas localmente bajo la licencia SIL Open Font License.",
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


BRAND_MARK = '<svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true" focusable="false"><rect width="32" height="32" rx="8" fill="currentColor"/><g stroke="#fbf3e6" stroke-width="1.8" stroke-linecap="round" fill="none"><path d="M5 15h22"/><path d="M8 15v8M13 15v8M19 15v8M24 15v8"/><path d="M9 15l2.5-5h2M20 15l2.5-5h-2"/></g><path d="M4 26.5c3 1.4 5 1.4 8 0s5-1.4 8 0 5 1.4 8 0" stroke="#fbf3e6" stroke-width="1.5" fill="none" stroke-linecap="round" opacity=".75"/></svg>'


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
<meta name="theme-color" content="#f4eee3">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title_en)}">
<meta property="og:description" content="{esc(desc_en)}">
<meta property="og:image" content="assets/img/og-cover.jpg">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/source-serif-4.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/site.css">
<script>(function(){{try{{var t=localStorage.getItem("huelva-theme");if(t==="light"||t==="dark"){{document.documentElement.setAttribute("data-theme",t);}}}}catch(e){{}}}})();</script>
<script defer src="assets/js/site.js"></script>
</head>
<body id="top" data-title-en="{esc(title_en)}" data-title-es="{esc(title_es)}" data-description-en="{esc(desc_en)}" data-description-es="{esc(desc_es)}">"""


def lang_block(lang, inner, hidden=False):
    hidden_attr = " hidden" if hidden else ""
    return f'<div data-lang-block="{lang}" lang="{lang}"{hidden_attr}>{inner}</div>'


def site_header(active):
    return f"""<header class="site-header">
  <div class="header-inner">
    <div class="header-start">
      <button class="menu-toggle" type="button" aria-controls="mobile-menu" aria-expanded="false" data-aria-en="Sections" data-aria-es="Secciones" aria-label="Sections">
        <span class="menu-toggle-lines" aria-hidden="true"><span></span><span></span><span></span></span>
        <span class="menu-toggle-text" aria-hidden="true">{bk('sections')}</span>
      </button>
      <a class="brand" href="index.html">
        {BRAND_MARK}
        <span class="brand-text">
          <span class="brand-title">
            <span class="brand-title-long">{bi(esc(LANGS['en']['book_short']), esc(LANGS['es']['book_short']))}</span>
            <span class="brand-title-short">{bi(esc(LANGS['en']['book_short_mobile']), esc(LANGS['es']['book_short_mobile']))}</span>
          </span>
          <span class="brand-sub">1866–1945 · Michael Mason</span>
        </span>
      </a>
    </div>
    <nav class="header-nav" aria-label="{t('en', 'toc')} / {t('es', 'toc')}">
      <a class="header-link" href="index.html#contents-en" data-home-contents>{bk('contents')}</a>
      <a class="header-link" href="illustrations.html">{bk('illustrations')}</a>
      <a class="header-link" href="bibliography.html">{bk('bibliography')}</a>
      <a class="header-link" href="glossary.html">{bk('glossary')}</a>
    </nav>
    <div class="header-actions">
      <div class="lang-switch" role="group" aria-label="Language / Idioma">
        <button class="lang-btn is-active" type="button" data-set-lang="en" aria-pressed="true">EN</button>
        <button class="lang-btn" type="button" data-set-lang="es" aria-pressed="false">ES</button>
      </div>
    </div>
  </div>
</header>"""


def site_footer():
    chapters = "".join(
        f'<li><a href="{page["slug"]}.html"><span class="n">{page["num"]}</span>'
        f'<span>{bi(esc(page["short_en"]), esc(page["short_es"]))}</span></a></li>'
        for page in PAGE_DEFS
    )
    return f"""<footer class="site-footer">
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <div class="footer-inner">
    <div class="footer-brand">
      {BRAND_MARK}
      <p class="footer-title">{bi(esc(LANGS['en']['book_title']), esc(LANGS['es']['book_title']))}</p>
      <p class="footer-tag">{bk('cover_subtitle')}</p>
      <p class="footer-by">Michael Mason · 1866–1945</p>
    </div>
    <nav class="footer-col footer-col--chapters" aria-label="{t('en', 'contents')} / {t('es', 'contents')}">
      <h2>{bk('contents')}</h2>
      <ol>{chapters}</ol>
    </nav>
    <nav class="footer-col" aria-label="{t('en', 'appendices')} / {t('es', 'appendices')}">
      <h2>{bk('appendices')}</h2>
      <ul>
        <li><a href="illustrations.html">{bk('illustrations')}</a></li>
        <li><a href="bibliography.html">{bk('bibliography')}</a></li>
        <li><a href="glossary.html">{bk('glossary')}</a></li>
        <li><a href="credits.html">{bk('credits')}</a></li>
      </ul>
    </nav>
  </div>
  <div class="footer-bar">
    <div class="footer-bar__inner">
      <p>© Michael Mason</p>
      <a class="to-top" href="#top"><span aria-hidden="true">↑</span> {bk('top')}</a>
    </div>
  </div>
</footer>"""


def toc_nav(lang, active):
    items = []
    for page in PAGE_DEFS:
        current = ' aria-current="page"' if active == page["slug"] else ""
        items.append(
            f'<li><a href="{page["slug"]}.html"{current}>'
            f'<span class="num">{page["num"]}</span><span>{esc(page[lang])}</span></a></li>'
        )
    appendix = []
    for page in APPENDIX_DEFS:
        current = ' aria-current="page"' if active == page["slug"] else ""
        appendix.append(
            f'<li><a href="{page["slug"]}.html"{current}><span>{esc(page[lang])}</span></a></li>'
        )
    return f"""<nav class="toc-nav" aria-label="{t(lang, 'toc')}">
  <p class="toc-nav__label">{t(lang, 'contents')}</p>
  <ol>{''.join(items)}</ol>
  <p class="toc-nav__label" style="margin-top:24px">{t(lang, 'appendices')}</p>
  <ol class="appendix">{''.join(appendix)}</ol>
</nav>"""


def mobile_menu(active):
    return f"""<div class="menu-backdrop" aria-hidden="true"></div>
<div class="mobile-menu" id="mobile-menu" role="dialog" aria-modal="true" aria-label="{t('en', 'sections')} / {t('es', 'sections')}">
  <div class="mobile-menu__head">
    <a class="drawer-brand" href="index.html">{BRAND_MARK}<span>{bi(esc(LANGS['en']['book_short']), esc(LANGS['es']['book_short']))}</span></a>
    <button class="mobile-menu__close" type="button" data-aria-en="{t('en', 'menu_close')}" data-aria-es="{t('es', 'menu_close')}" aria-label="{t('en', 'menu_close')}">×</button>
  </div>
  <div class="mobile-menu__body">
    {lang_block('en', toc_nav('en', active))}
    {lang_block('es', toc_nav('es', active), hidden=True)}
  </div>
  <div class="mobile-menu__foot">
    <a href="credits.html">{bk('credits')}</a>
  </div>
</div>"""


def page_shell(active, title_en, title_es, desc_en, desc_es, main_html, progress=False):
    progress_html = '<div class="progress-track" aria-hidden="true"><div class="progress-bar"></div></div>' if progress else ""
    return (
        base_head(title_en, title_es, desc_en, desc_es)
        + f'\n<a class="skip-link" href="#main">{bk("skip")}</a>\n'
        + '<div class="site-top">\n'
        + site_header(active)
        + "\n"
        + progress_html
        + "\n</div>\n"
        + f'<main id="main">\n{main_html}\n</main>\n'
        + site_footer()
        + "\n"
        + mobile_menu(active)
        + "\n</body>\n</html>\n"
    )


def pick_preview(albums, count=6):
    picks = []
    for album in albums:
        for photo in album.get("photos", []):
            try:
                with Image.open(ROOT / photo["thumb"]) as im:
                    landscape = im.width / im.height >= 1.3
            except Exception:
                continue
            if landscape:
                picks.append((album, photo))
                break
        if len(picks) >= count:
            break
    return picks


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
    photo_count = sum(len(a.get("photos", [])) for a in albums)
    preface = render_paragraphs(content["preface"])
    cards = []
    for i, page in enumerate(PAGE_DEFS):
        section = content["sections"][i]
        minutes = reading_minutes(section["paragraphs"])
        _, photo = chapter_photo(albums, page["photo"])
        if photo:
            media = f'<span class="toc-media"><img src="{esc(photo["thumb"])}" alt="" loading="lazy" decoding="async"></span>'
        else:
            media = '<span class="toc-media toc-media--blank"></span>'
        wide = " toc-item--wide" if i in (0, len(PAGE_DEFS) - 1) else ""
        cards.append(
            f"""<a class="toc-item{wide}" href="{page['slug']}.html">
  {media}
  <span class="toc-body">
    <span class="toc-num">{page['num']}</span>
    <span class="toc-title">{esc(page[lang])}</span>
    <span class="toc-meta">{minutes} {t(lang, 'minutes')}<span class="toc-arrow" aria-hidden="true">→</span></span>
  </span>
</a>"""
        )
    appendix_links = "".join(
        f'<a href="{page["slug"]}.html">{esc(page[lang])}</a>' for page in APPENDIX_DEFS
    )
    timeline = "".join(
        f'<li><time datetime="{year}">{year}</time><p>{t(lang, "tl_" + year)}</p></li>'
        for year in ("1866", "1873", "1936", "1945")
    )

    preview = pick_preview(albums, 6)
    if preview:
        strip = "".join(
            f'<a href="illustrations.html" aria-label="{esc(photo.get("title") or t(lang, "photographs"))}">'
            f'<img src="{esc(photo["thumb"])}" alt="{esc(photo.get("title") or "")}" loading="lazy" decoding="async"></a>'
            for _, photo in preview
        )
        gallery_section = f"""<section class="section section--gallery">
  <div class="container">
    <div class="gallery-section-head">
      <h2 class="section-title">{t(lang, 'gallery_title')}</h2>
      <div>
        <p>{t(lang, 'gallery_desc')}</p>
        <p class="gallery-section-head__link"><a class="btn btn--solid" href="illustrations.html">{t(lang, 'view_gallery')}</a></p>
      </div>
    </div>
    <div class="strip">{strip}</div>
  </div>
</section>"""
    else:
        gallery_section = ""

    return f"""<section class="cover">
  <img class="cover__img" src="assets/img/cover-muelle.jpg" alt="{t(lang, 'cover_alt')}" fetchpriority="high" decoding="async">
  <div class="cover__shade" aria-hidden="true"></div>
  <div class="container cover__content">
    <h1 class="cover__title">{LANGS[lang]['hero_title']}</h1>
    <p class="cover__subtitle">{t(lang, 'cover_subtitle')}</p>
    <p class="cover__byline"><span>Michael Mason</span><span class="dot" aria-hidden="true"></span><span>{LANGS[lang]['byline']}</span></p>
    <div class="cover__actions">
      <a class="btn btn--solid" href="introduction.html">{t(lang, 'start')}</a>
      <a class="btn btn--ghost" href="#contents-{lang}">{t(lang, 'contents')}</a>
      <a class="btn btn--ghost" href="illustrations.html">{t(lang, 'photos')}</a>
    </div>
  </div>
  <p class="cover__caption">{t(lang, 'cover_caption')}</p>
</section>

<section class="timeline" aria-label="{t(lang, 'timeline')}">
  <div class="container">
    <ol class="timeline__list">{timeline}</ol>
  </div>
</section>

<section class="section section--preface">
  <div class="container preface-grid">
    <aside class="preface-aside">
      <h2 class="section-title">{t(lang, 'preface')}</h2>
    </aside>
    <div class="preface-text">
      {preface}
      <p class="signature">Michael Mason</p>
    </div>
  </div>
</section>

<section class="section section--contents" id="contents-{lang}">
  <div class="container">
    <div class="section-head">
      <h2 class="section-title">{t(lang, 'contents')}</h2>
      <p>{t(lang, 'contents_desc')}</p>
    </div>
    <div class="toc-grid">{''.join(cards)}</div>
    <div class="toc-appendix">{appendix_links}</div>
  </div>
</section>

{gallery_section}

<section class="section section--about">
  <div class="container about-edition">
    <h2 class="section-title">{t(lang, 'edition_kicker')}</h2>
    <div>
      <p>{t(lang, 'edition_text')}</p>
      <p class="about-edition__facts"><span>13 {t(lang, 'chapters')}</span><span>2 {t(lang, 'languages')}</span><span>{len(albums)} {t(lang, 'albums')}</span><span>{photo_count} {t(lang, 'photographs')}</span></p>
      <p><a class="text-link" href="credits.html">{t(lang, 'credits')}</a></p>
    </div>
  </div>
</section>"""


def chapter_version(lang, content, albums, index):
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
  <figcaption><span>{esc(caption)}</span><a href="illustrations.html">{esc(album.get('title', ''))} · {t(lang, 'illustrations')} →</a></figcaption>
</figure>"""
    else:
        figure = ""

    return f"""<section class="chapter-head">
  <div class="chapter-head__inner">
    <p class="chapter-num" aria-hidden="true">{page['num']}</p>
    <div class="chapter-head__text">
      <h1 class="chapter-title">{esc(page[lang])}</h1>
      <p class="chapter-meta"><span>{t(lang, 'chapter')} {page['num']}</span><span class="dot" aria-hidden="true"></span><span>{minutes} {t(lang, 'minutes')}</span></p>
    </div>
  </div>
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
</section>

{figure}

<div class="chapter-layout">
  <article class="article-body" lang="{lang}">
    {body}
  </article>
</div>

<nav class="chapter-nav" aria-label="{t(lang, 'toc')}">
  <a class="prev" href="{prev_href}">
    <span class="label">← {t(lang, 'previous')}</span>
    <span class="title">{esc(prev_title)}</span>
  </a>
  <a class="next" href="{next_href}">
    <span class="label">{t(lang, 'next')} →</span>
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
    <div class="lead">{lead_en}</div>
  </div>
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
</section>"""
    head_es = f"""<section class="page-head">
  <div class="page-head__inner">
    <h1>{t('es', 'gallery_title')}</h1>
    <div class="lead">{lead_es}</div>
  </div>
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
</section>"""

    main = f"""{lang_block('en', head_en)}
{lang_block('es', head_es, hidden=True)}
<div class="page-body">
  <div class="gallery-toolbar">
    <div class="filter-list">{''.join(chips)}</div>
    <p class="gallery-count" data-gallery-count>{t('en', 'showing')} {photo_count} {t('en', 'of')} {photo_count} {t('en', 'photographs')}</p>
  </div>
  {gallery_html}
  <p class="gallery-note">{bi(esc(note_en), esc(note_es))}</p>
</div>

<dialog id="lightbox" class="lightbox" aria-label="{t('en', 'illustrations')} / {t('es', 'illustrations')}">
  <button class="lightbox__close" type="button" data-aria-en="Close" data-aria-es="Cerrar" aria-label="Close">×</button>
  <button class="lightbox__prev" type="button" data-aria-en="Previous photograph" data-aria-es="Fotografía anterior" aria-label="Previous photograph">←</button>
  <figure class="lightbox__figure">
    <div class="lightbox__img-wrap"><img id="lightbox-img" alt=""></div>
    <figcaption class="lightbox__cap">
      <span><strong id="lightbox-title"></strong> · <span id="lightbox-album"></span></span>
      <a id="lightbox-link" href="#" target="_blank" rel="noopener">{bi(esc(t('en', 'open_flickr')), esc(t('es', 'open_flickr')))} ↗</a>
    </figcaption>
  </figure>
  <button class="lightbox__next" type="button" data-aria-en="Next photograph" data-aria-es="Fotografía siguiente" aria-label="Next photograph">→</button>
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
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
</section>

<div class="page-body">
  <div class="narrow">
    <ol class="bibliography">{entries}</ol>
    <p class="source-note">{t(lang, 'source_note')}</p>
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

    letters = [chr(ord("A") + i) for i in range(26)]
    if lang == "es":
        letters.insert(14, "Ñ")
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
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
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
  <div class="strata" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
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
      <p><a href="https://www.flickr.com/photos/badlands_me_uk" target="_blank" rel="noopener">www.flickr.com/photos/badlands_me_uk ↗</a></p>
    </section>
    <section class="credit-card">
      <h2>{t(lang, 'source_docs')}</h2>
      <p>{t(lang, 'source_docs_text')}</p>
      <ul>{doc_links}</ul>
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
    return page_shell(page["slug"], title_en, title_es, desc_en, desc_es, main, progress=True)


def write_page(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    copy_docs()
    albums = load_photos()
    ensure_hero(albums)
    content = {"en": load_content("en"), "es": load_content("es")}

    for lang in ("en", "es"):
        if len(content[lang]["sections"]) != len(PAGE_DEFS):
            raise RuntimeError(f"{lang}: expected {len(PAGE_DEFS)} sections")

    for old_dir in ("en", "es"):
        shutil.rmtree(ROOT / old_dir, ignore_errors=True)

    write_page(ROOT / "index.html", home_page(content, albums))
    for index, page in enumerate(PAGE_DEFS):
        write_page(ROOT / f"{page['slug']}.html", chapter_page(content, albums, index))
    write_page(ROOT / "illustrations.html", illustrations_page(content, albums))
    write_page(ROOT / "bibliography.html", bibliography_page(content))
    write_page(ROOT / "glossary.html", glossary_page(content))
    write_page(ROOT / "credits.html", credits_page(content))

    print("Built single-page bilingual site (English default):")
    print("  index.html + 13 chapters + illustrations, bibliography, glossary, credits")
    print("  photos:", sum(len(a.get("photos", [])) for a in albums))


if __name__ == "__main__":
    main()
