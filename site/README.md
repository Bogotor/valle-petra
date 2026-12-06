# site/

Landing de Valle Petra en código limpio: HTML estático, CSS y JS sin dependencias ni paso de compilación.
Se pasó desde `design/claude-design/valle-petra-marca.html` (diseño aprobado) y se ve igual en modo claro y oscuro, en escritorio y en celular.

```
site/
├── index.html            la portada; las tarjetas y galerías están escritas en el HTML
├── reservas.html         canales oficiales de reserva (WhatsApp, Airbnb, Booking)
├── 404.html              página de error para rutas que no existen
├── css/
│   ├── fuentes.css       Fraunces (con SOFT/WONK) y Figtree, alojadas en fonts/
│   ├── tokens.css        colores de marca y de modo claro/oscuro, tipografías
│   └── estilos.css       estilos por sección, en el orden de la página
├── js/
│   ├── tema.js           selector Día / Noche (va en <head> para que no parpadee)
│   ├── animaciones.js    menú, aparición al bajar, escalonado y parallax
│   └── galerias.js       carrusel de cada alojamiento y visor de galería
├── fonts/                woff2 recortadas a latín, con sus licencias OFL
├── img/                  WebP sin metadatos (los genera tools/web/recursos.py)
├── _headers              cabeceras de seguridad que aplica Cloudflare Pages (no se publica)
├── robots.txt, sitemap.xml  qué páginas pueden rastrear los buscadores
└── favicon.*, site.webmanifest
```

## Verlo en tu computador

```bash
python3 -m http.server 8765 --directory site
```

Luego abre `http://localhost:8765`.

Para probarlo con las cabeceras de seguridad de `_headers`, como quedará en Cloudflare:

```bash
python3 tools/web/servidor.py
```

Abre `http://127.0.0.1:8766`. Si la Content-Security-Policy bloquea algo, el navegador lo avisa en la consola ("Refused to load…").

## Página de reservas

Los botones "Reservar tu estadía" de la portada llevan a `reservas.html`. Usa los mismos CSS y `js/animaciones.js` (no `galerias.js`, porque no tiene galerías). Como no tiene foto de encabezado, su menú lleva `data-solido` y siempre se ve con fondo.

- El menú, el menú de celular y el pie están **copiados** de `index.html`: si cambias uno, cambia el otro.
- Airbnb y Booking muestran "Perfil próximamente". Cuando existan los perfiles, cambia el `<span class="canal-pronto">` por el enlace que está comentado justo arriba.
- En Cloudflare, `reservas.html` también responde en `/reservas` (sin extensión).

## Página 404

Cloudflare Pages entrega `404.html` con código **404** en cualquier ruta que no exista. Sin ese archivo respondía la portada con código 200, y los buscadores podían tomar direcciones inexistentes como páginas reales.

- Todas sus rutas son **absolutas** (`/css/…`, `/reservas`), porque se muestra en cualquier profundidad, por ejemplo `/img/x/no-existe`.
- Lleva `noindex` siempre, aunque el resto del sitio lo deje de llevar.
- Menú, menú de celular y pie están copiados de `reservas.html`: si cambias esas partes, cambia las tres páginas.
- `tools/web/servidor.py` la sirve igual que Cloudflare, para probarla en local.

## Cabeceras de seguridad

Están en `_headers`, cada una explicada en el propio archivo. La CSP solo permite archivos del propio sitio y el iframe del mapa de Google. Por eso:

- No agregues `<script>` ni `style="…"` dentro del HTML: van en `js/` y `css/`.
- Si sumas un servicio externo (por ejemplo, un motor de reservas o un video), hay que agregar su dominio a la directiva que corresponda (`script-src`, `frame-src`, `img-src`…).

## Fotos

Las genera `tools/web/recursos.py` (ver `tools/README.md`). Todas quedan sin EXIF, GPS ni perfil de color.

| Carpeta | Contenido |
| --- | --- |
| `img/encabezado/` | Foto del valle en dos recortes: ancho (escritorio) y vertical 9:16 (celular) |
| `img/alojamientos/` | Fotos reales de interiores, en 800 y 1.200 px de ancho (`-sm` = tarjeta) |
| `img/espacios/` | Fotos reales de espacios comunes (fogón y una de los jardines) |
| `img/provisorias/` | **Fotos de stock del diseño. No son de Valle Petra.** |
| `img/deco/` | Iconografía diaguita del fondo (solo modo claro) |
| `img/compartir.png` | Vista previa al compartir el enlace: logo sobre terracota, 1200 × 630 (la genera `tools/web/compartir.py`) |

### Fotos provisorias

En el HTML llevan el atributo `data-provisoria` y se muestran con la etiqueta "Imagen referencial".
Faltan fotos reales de:

- Piscina (6), quincho (5) y tinas (4).
- Jardines: hay 1 foto real y 4 provisorias.

Los exteriores de los alojamientos y el fogón ya son reales. Anku y Llu Llu usan la misma foto de exterior, igual que Antay y Cachi.

Para reemplazar una: agrega la foto original a `REALES` en `tools/web/recursos.py`, corre el script y, en `index.html`, cambia la ruta, quita `data-provisoria` y, si era la portada, también la etiqueta `ref-tag` y la clase `es-provisoria`.

## Datos pendientes de confirmar

Llevan `data-pendiente` en el HTML y se muestran entre corchetes:

- `[precio]` por noche de cada alojamiento. El diseño decía desde $80.000 (Chañar desde $120.000); otra fuente, $100.000–$150.000.
- `[capacidad]` y `[m²]` de cada alojamiento.

## Antes de lanzar

- `index.html` lleva `<meta name="robots" content="noindex">` para que los buscadores no muestren el sitio mientras tenga fotos provisorias y datos pendientes. Quítalo cuando esté listo para clientes.
- Lo mismo para `reservas.html`.
- No bloquees el sitio con `robots.txt` (`Disallow`): el buscador dejaría de leer la página y no vería el `noindex`.
- Al lanzar, envía `https://vallepetra.cl/sitemap.xml` en Google Search Console.
- `index.html` trae datos estructurados (`LodgingBusiness`, en JSON-LD): cuando confirmes precios o capacidades, agrégalos ahí también. Se validan en https://search.google.com/test/rich-results.

## Dominio

El sitio se publica en `https://vallepetra.cl` (y `www.vallepetra.cl`), conectado como dominio propio del proyecto de Cloudflare Pages; `valle-petra.pages.dev` sigue funcionando.

Las etiquetas `og:url` y `og:image` del `<head>` (en `index.html` y `reservas.html`) usan direcciones absolutas con `vallepetra.cl`, porque WhatsApp e iMessage no aceptan rutas relativas. Si el dominio cambia, hay que cambiarlas. Las apps guardan la vista previa de cada enlace por un tiempo: para probar un cambio, comparte una variante como `…/?v=2`.

## Reglas

- Nada de `backdrop-filter`: en Mac (Chrome y Safari) causó parpadeos. Usar fondos semitransparentes.
- Contraste de 4,5:1 o más en el texto; controles de al menos 44 px de alto (en los puntos y flechas del carrusel, el área táctil se agranda con un pseudo-elemento invisible).
- Las fotos de `design/fotos-simuladas/` nunca van al sitio.
