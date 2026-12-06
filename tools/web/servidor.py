"""Servidor local que imita a Cloudflare Pages: sirve site/ y aplica site/_headers.

Uso: python3 tools/web/servidor.py [--puerto 8766]

Sirve solo en 127.0.0.1 (no queda expuesto en tu red). Sirve para probar las
cabeceras de seguridad, sobre todo la Content-Security-Policy, antes de publicar:
si algo queda bloqueado, el navegador lo avisa en la consola.

Entiende el subconjunto de _headers que usa el sitio: una ruta por línea (exacta
o con *) y, debajo, líneas con sangría "Nombre: valor". Como Cloudflare, no sirve
el propio archivo _headers, responde /reservas con reservas.html y, si una ruta no
existe, entrega 404.html con código 404.
"""
import argparse
import fnmatch
import functools
import http.server
import io
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITIO = os.path.join(RAIZ, "site")


def leer_reglas(ruta):
    """Devuelve [(patrón, [(cabecera, valor), ...]), ...] en el orden del archivo."""
    reglas = []
    with open(ruta, encoding="utf-8") as fh:
        for linea in fh:
            if not linea.strip() or linea.lstrip().startswith("#"):
                continue
            if not linea[0].isspace():
                reglas.append((linea.strip(), []))
            elif reglas:
                nombre, _, valor = linea.strip().partition(":")
                reglas[-1][1].append((nombre.strip(), valor.strip()))
    return reglas


class Manejador(http.server.SimpleHTTPRequestHandler):
    reglas = []

    def ruta(self):
        return self.path.split("?", 1)[0].split("#", 1)[0]

    def send_head(self):
        if os.path.basename(self.ruta()) == "_headers":
            return self.pagina_404()
        local = self.translate_path(self.ruta())
        if not os.path.exists(local):
            if os.path.isfile(local + ".html"):  # /reservas -> reservas.html
                self.path = self.ruta() + ".html"
            else:
                return self.pagina_404()
        return super().send_head()

    def pagina_404(self):
        """Como Cloudflare Pages: 404.html con código 404 (o el error simple si no existe)."""
        ruta = os.path.join(SITIO, "404.html")
        if not os.path.isfile(ruta):
            self.send_error(404)
            return None
        datos = open(ruta, "rb").read()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        return io.BytesIO(datos)

    def end_headers(self):
        for patron, cabeceras in self.reglas:
            if fnmatch.fnmatchcase(self.ruta(), patron):
                for nombre, valor in cabeceras:
                    self.send_header(nombre, valor)
        super().end_headers()


def main():
    p = argparse.ArgumentParser(description="Sirve site/ con las cabeceras de site/_headers.")
    p.add_argument("--puerto", type=int, default=8766)
    a = p.parse_args()

    Manejador.reglas = leer_reglas(os.path.join(SITIO, "_headers"))
    manejador = functools.partial(Manejador, directory=SITIO)
    with http.server.ThreadingHTTPServer(("127.0.0.1", a.puerto), manejador) as servidor:
        print(f"http://127.0.0.1:{a.puerto}/  ({len(Manejador.reglas)} reglas de _headers)", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
