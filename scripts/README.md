# Scripts

Herramientas para reconstruir la edición desde los documentos originales. Se ejecutan desde la raíz del proyecto.

| Script | Qué hace |
| --- | --- |
| `fetch_fonts.py` | Descarga las tipografías libres y genera `assets/css/fonts.css` y `assets/fonts/`. |
| `extract_structured.py` | Lee los PDF de `source/pdf/` y genera `build/content_en.json` y `build/content_es.json` por capítulos, bibliografía y glosario. |
| `fetch_albums.py` | Lee `build/albums.json` y actualiza `build/albums_full.json` con las fotos públicas de los álbumes de Flickr. |
| `download_photos.py` | Descarga las fotos, las optimiza en `assets/img/gallery/` y escribe `build/photos.json`. Usa `build/photos_raw/` como carpeta temporal. |
| `build_site.py` | Copia los PDF a `assets/docs/`, elige la portada y genera las páginas HTML de la raíz. |
| `check_links.py` | Comprueba que todos los enlaces y recursos locales de las páginas y los CSS existen. |

## Orden recomendado

```powershell
python scripts/fetch_fonts.py
python scripts/extract_structured.py
python scripts/fetch_albums.py
python scripts/download_photos.py
python scripts/build_site.py
python scripts/check_links.py
```

`build/photos_raw/` es intermedia: puede borrarse cuando las imágenes ya estén optimizadas en `assets/img/gallery/`. Si se vuelve a ejecutar `download_photos.py`, se descargará de nuevo lo que falte.
