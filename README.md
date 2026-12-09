# The British in Huelva Province / Los británicos en la provincia de Huelva

Edición digital bilingüe del proyecto de **Michael Mason** sobre la comunidad británica en la provincia de Huelva entre **1866 y 1945**.

El sitio aparece **en inglés por defecto**. El selector **EN / ES** de la cabecera cambia todo el contenido —capítulos, navegación, bibliografía, glosario y créditos— en la misma página, sin cambiar de dirección. La elección se recuerda en el navegador.

Incluye el texto íntegro de las dos versiones originales, el prefacio, la bibliografía, el glosario y una galería con las fotografías de la colección pública de Flickr del autor.

Diseño: portada a pantalla completa con la fotografía del muelle de Río Tinto, índice de secciones fijo en la parte superior de todas las páginas, paleta inspirada en el paisaje de Río Tinto (óxido, ocre y cobre) con modo claro y oscuro, y tipografías locales (Fraunces, Source Serif 4 e Inter).

## Cómo verlo

En Windows, haz doble clic en **`abrir-sitio.bat`**. El script busca un puerto libre, inicia el servidor en `127.0.0.1` y abre el navegador.

También puedes iniciarlo manualmente desde esta carpeta:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Y visitar <http://127.0.0.1:8000/>. El parámetro `--bind 127.0.0.1` evita un problema de Python en Windows al escuchar solo en IPv6, que puede dejar la página sin respuesta en `localhost`.

Al abrir el archivo directamente con `file://`, algunos navegadores bloquean las fuentes locales por seguridad; el texto sigue siendo legible con las fuentes del sistema, pero el diseño previsto se ve completo a través del servidor local o de un alojamiento web.

## Estructura

```
index.html                 Portada (inglés por defecto, selector EN / ES)
introduction.html          Capítulos 01–13
...                        (misma página para los dos idiomas)
illustrations.html         Galería con filtro por álbum y visor
bibliography.html          Bibliografía
glossary.html              Glosario con buscador y filtro alfabético
credits.html               Créditos y PDF para descarga
abrir-sitio.bat            Inicia el servidor local en Windows y abre el navegador

assets/
  css/site.css             Diseño completo del sitio (la versión anterior está en build/legacy-css/)
  css/fonts.css            Tipografías locales
  fonts/                   Fraunces, Source Serif 4 e Inter (OFL)
  js/site.js               Cambio de idioma, navegación, filtros y visor
  img/gallery/             Fotografías publicadas y miniaturas
  docs/                    PDF para descarga (nombres aptos para URL)

source/
  pdf/                     PDF originales, tal como se recibieron
  text/                    Volcados de texto limpios, solo para consulta

build/                     JSON generados y metadatos (no se publica)
scripts/                   Extracción, descarga y generación del sitio
```

## Publicación

Para publicar el sitio basta con subir los archivos `.html` de la raíz y la carpeta `assets/`. Las carpetas `build/`, `scripts/` y `source/` son de trabajo y no forman parte del sitio publicado.

## Reconstrucción

Los scripts están pensados para ejecutarse desde la raíz del proyecto:

```powershell
python scripts/fetch_fonts.py           # Tipografías locales -> assets/fonts/
python scripts/extract_structured.py   # PDF -> build/content_es.json / content_en.json
python scripts/fetch_albums.py         # Álbumes públicos de Flickr -> build/albums_full.json
python scripts/download_photos.py      # Descarga y optimiza las fotografías
python scripts/dedupe_photos.py        # Retira fotografías duplicadas (color / blanco y negro)
python scripts/build_site.py           # Genera las páginas en la raíz
python scripts/check_links.py          # Comprueba enlaces y recursos locales
```

Requiere Python 3 y las dependencias `pdfplumber` y `Pillow`.

## Fotografías

Las imágenes proceden de la colección pública de Flickr **The British In Huelva Province, Andalucia, Spain**, de Michael Mason:

<https://www.flickr.com/photos/badlands_me_uk>

La hoja de ilustraciones original menciona 477 fotografías en catorce álbumes. En el momento de generar esta edición, los álbumes públicos exponían 324 fotografías, muchas de ellas repetidas (la misma toma en color y en blanco y negro, o subida dos veces). `scripts/dedupe_photos.py` conserva una sola por toma, la versión en color de mayor resolución, de modo que el sitio muestra 242 y enlaza cada una con su ficha original de Flickr. Las 82 retiradas están en `build/removed-duplicates/`.

El texto y las fotografías pertenecen a sus autores. Esta edición digital no altera el contenido original. Si vas a publicar el sitio, confirma antes los permisos de uso de las imágenes con el autor.
