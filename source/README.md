# Documentos de origen

Esta carpeta conserva los documentos originales del proyecto, separados del sitio publicable.

## PDF originales

- `pdf/english-original.pdf` — original: `FINAL ENGLISH WORD VERSION OF MY PROJECT.docx.pdf`
- `pdf/spanish-original.pdf` — original: `FINAL SPANISH WORD VERSION OF MY PROJECT.docx.pdf`
- `pdf/illustrations-original.pdf` — original: `ILLUSTRATIONS_ HUELVA AND THE MINES TODAY.pdf`

Los scripts de extracción leen estos PDF. Las copias que se ofrecen para descarga desde la web están en `assets/docs/` con nombres aptos para URL.

## Texto de referencia

- `text/english.txt` — volcado limpio en inglés, con marcas de página.
- `text/spanish.txt` — volcado limpio en español, con marcas de página.
- `text/illustrations.txt` — texto de la hoja de ilustraciones.

Son archivos de consulta. El flujo de generación no depende de ellos: `scripts/extract_structured.py` vuelve a leer los PDF.
