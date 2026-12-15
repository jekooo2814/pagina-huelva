# Scripts

Herramientas para reconstruir la edición desde los documentos originales. Se ejecutan desde la raíz del proyecto.

| Script | Qué hace |
| --- | --- |
| `fetch_fonts.py` | Descarga las tipografías libres y genera `assets/css/fonts.css` y `assets/fonts/`. |
| `extract_structured.py` | Lee los PDF de `source/pdf/` y genera `build/content_en.json` y `build/content_es.json` por capítulos, bibliografía y glosario. |
| `fetch_albums.py` | Lee `build/albums.json` y actualiza `build/albums_full.json` con las fotos públicas de los álbumes de Flickr. |
| `download_photos.py` | Descarga las fotos, las optimiza en `assets/img/gallery/` y escribe `build/photos.json`. Usa `build/photos_raw/` como carpeta temporal. |
| `build_site.py` | Copia los PDF a `assets/docs/`, elige la portada y genera la portada y las páginas de capitulos/ y consulta/. |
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


## Pruebas de navegación

El script test_site.cjs usa Node.js y Playwright Core con Chromium. Para instalar las dependencias de prueba ejecuta `npm install --no-save --package-lock=false playwright-core` y `npx playwright-core install chromium`.

Ejecuta `node scripts/test_site.cjs` para probar la copia local. Para probar una publicación ejecuta `node scripts/test_site.cjs playwright-core https://jekooo2814.github.io/pagina-huelva/`. La variable CHROME_PATH permite elegir un ejecutable de Chromium ya instalado. Las pruebas recorren los enlaces del índice y comprueban los controles con anchos de 1280 y 360 píxeles.
