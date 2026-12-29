"""Audita la publicación de Propietario Práctico en Cloudflare Pages."""
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import build_opener, HTTPRedirectHandler, Request
import xml.etree.ElementTree as ET

BASE = "https://propietario-practico.pages.dev"
BLOG = "https://proprietariopractico.blogspot.com"
SITE = Path(__file__).resolve().parents[1]
GUIDES = ["/guias/" + f.stem for f in sorted((SITE / "guias").glob("*.html"))]
PATHS = ["/", *GUIDES, "/sobre", "/privacidad", "/cookies"]
LEGACY = {}
for row in (SITE / "_redirects").read_text(encoding="utf-8").splitlines():
    if row.startswith(("/2026/", "/p/")):
        old, new, code = row.split()
        if old.endswith(".html") and code == "301":
            LEGACY[old] = new


class FirstResponse(HTTPRedirectHandler):
    # La primera respuesta permite distinguir una página propia de un reenvío a Blogger.
    def redirect_request(self, *args, **kwargs):
        return None


http = build_opener(FirstResponse())


def get(path, base=BASE):
    if base not in (BASE, BLOG) or not path.startswith("/") or path.startswith("//"):
        raise ValueError("Solo se comprueban rutas locales")
    req = Request(base + path, headers={"User-Agent": "PropietarioPracticoAudit/2.0",
                                        "Accept-Language": "es-ES,es;q=0.9"})
    try:
        with http.open(req, timeout=12) as res:
            return res.status, res.read(1000000).decode("utf-8", "replace"), res.headers
    except HTTPError as e:
        e.close()
        return e.code, "", e.headers
    except (URLError, OSError):
        return 0, "", {}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.title = ""
        self.in_title = False
        self.canon = []
        self.description = ""
        self.noindex = False
        self.refresh = ""
        self.links = []
        self.scripts = []
        self.in_article = False
        self.related = set()
        self.akg = 0
        self.css = []

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "article":
            self.in_article = True
        if tag == "link" and "canonical" in a.get("rel", "").split():
            self.canon.append(a.get("href"))
        if tag == "link" and "stylesheet" in a.get("rel", "").split():
            self.css.append(a.get("href", ""))
        if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            delay, _, target = a.get("content", "").partition(";")
            if delay.strip() == "0" and target.strip().lower().startswith("url="):
                self.refresh = target.strip()[4:].strip().strip("'").strip('"')
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", "").lower():
            self.noindex = True
        if tag == "script" and "src" in a:
            self.scripts.append(a["src"])
        if tag == "a" and "href" in a:
            href = a["href"]
            self.links.append(href)
            if self.in_article and href in GUIDES:
                self.related.add(href)
            if self.in_article and href.startswith("https://akgfotografia.com/"):
                self.akg += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "article":
            self.in_article = False

    def handle_data(self, text):
        if self.in_title:
            self.title += text


def bridge_check():
    """Comprueba la copia del tema por separado de la versión activada en Blogger."""
    try:
        root = ET.parse(SITE / "blogger-migration" / "PP-Cloudflare.xml").getroot()
    except (OSError, ET.ParseError):
        return False
    expected = {BASE + p for p in PATHS}
    refresh = [node.get("content") for node in root.findall(".//{*}meta")
               if node.get("http-equiv") == "refresh"]
    canon = [node.get("href") for node in root.findall(".//{*}link")
             if node.get("rel") == "canonical"]
    conditions = {node.get("cond") for node in root.findall(".//{*}elseif")}
    return (len(refresh) == len(canon) == len(expected) and set(canon) == expected
            and set(refresh) == {"0; url=" + u + "?origen=blogger" for u in expected}
            and all(f'data:blog.canonicalUrl == "{BLOG}{p}"' in conditions for p in LEGACY)
            and "data:view.isHomepage" in conditions
            and len(root.findall(".//{*}skin")) == 1
            and any(widget.get("id") == "Blog1" for widget in root.findall(".//{*}widget")))


def blogger_status(old, new):
    status, html, headers = get(old, BLOG)
    doc = Page()
    if status == 200:
        doc.feed(html)
    target = headers.get("Location", "") if 300 <= status < 400 else doc.refresh
    if target and target.partition("?")[0] == BASE + new:
        return "Reenvío al destino correcto"
    if status == 200:
        return "Sin reenvío HTTP o meta al destino previsto"
    return f"Sin confirmar (HTTP {status})" if status else "Sin respuesta"


def main():
    checks = []

    def check(label, ok):
        checks.append((label, bool(ok)))

    # Si Pages sigue desplegando, dar margen antes de iniciar la lectura.
    for attempt in range(5):
        home = get("/")
        if home[0] == 200 and "/guias/como-preparar-piso-para-alquilar" in home[1]:
            break
        if home[0] == 429 or attempt == 4:
            break
        sleep(8)

    robots_code, robots, _ = get("/robots.txt")
    map_code, xml, _ = get("/sitemap.xml")
    try:
        listed = [loc.text for loc in ET.fromstring(xml).findall(".//{*}loc")]
    except ET.ParseError:
        listed = []
    check("Mapa XML con las 18 URL públicas", map_code == 200 and len(listed) == len(PATHS) == 18
          and set(listed) == {BASE + p for p in PATHS})
    check("Robots permite la web y anuncia su mapa", robots_code == 200 and "Allow: /" in robots
          and "Disallow: /" not in robots and BASE + "/sitemap.xml" in robots)
    check("Inventario de 14 guías y 3 páginas informativas",
          len(GUIDES) == 14 and len(LEGACY) == 17 and set(LEGACY.values()) == set(PATHS[1:]))

    rows, bad, titles, count_ok = [], [], set(), 0
    for path in PATHS:
        status, html, headers = home if path == "/" else get(path)
        doc = Page()
        doc.feed(html)
        own = doc.canon == [BASE + path]
        allowed = not doc.noindex and "noindex" not in headers.get("X-Robots-Tag", "").lower()
        valid = (status == 200 and own and allowed and doc.h1 == 1 and doc.description.strip()
                 and doc.title.strip() and doc.title not in titles and 'id="pp-preferencias"' in html
                 and any(x.startswith("/site.js") for x in doc.scripts)
                 and any(x.startswith("/styles.css") for x in doc.css)
                 and "googletagmanager.com/gtag" not in html)
        titles.add(doc.title)
        if path in GUIDES:
            valid = valid and len(doc.related) >= 3 and doc.akg >= 1
        if path == "/":
            check("Las 14 guías aparecen en portada", set(GUIDES).issubset(doc.links))
            check("Se conserva la verificación de Google", 'name="google-site-verification"' in html)
        if valid:
            count_ok += 1
        else:
            bad.append(path)
        rows.append(f"| [{path}]({BASE}{path}) | {status} | {'Sí' if own else 'No'} | "
                    f"{doc.h1} | {len(doc.description)} | {len(doc.related) if path in GUIDES else '–'} | "
                    f"{'OK' if valid else 'Revisar'} |")
    check("Páginas con respuesta propia, etiquetas y enlaces correctos", count_ok == len(PATHS))
    js_code, js, _ = get("/site.js")
    check("JavaScript con la etiqueta de PP, preferencias y evento de contacto",
          js_code == 200 and all(k in js for k in ("G-6RSQYHEC5G", "lead_click", "pp-analytics-v1")))
    css_code, css, _ = get("/styles.css")
    check("Estilos y controles de preferencias", css_code == 200 and ".pp-consent" in css)
    check("Respuesta 404 para una ruta inexistente", get("/comprobacion-pp-ruta-inexistente")[0] == 404)

    redirect_rows, redirected = [], 0
    for old, new in sorted(LEGACY.items()):
        status, _, headers = get(old)
        location = urljoin(BASE + old, headers.get("Location", ""))
        valid = status == 301 and location == BASE + new
        redirected += int(valid)
        redirect_rows.append(f"| {old} | {status} | {new} | {'OK' if valid else 'Revisar'} |")
    check("Redirecciones de las rutas heredadas dentro de Pages", redirected == len(LEGACY) == 17)
    check("XML del tema para Blogger con 18 destinos y etiquetas canónicas", bridge_check())
    source_home = blogger_status("/", "/")
    old_guide = "/2026/09/como-preparar-piso-para-alquilar.html"
    source_guide = blogger_status(old_guide, "/guias/como-preparar-piso-para-alquilar")
    errors = sum(not ok for _, ok in checks)
    summary = f"{count_ok}/{len(PATHS)} páginas correctas y {redirected}/{len(LEGACY)} redirecciones correctas"
    report = [
        "# Propietario Práctico en Cloudflare Pages", "",
        f"[Web]({BASE}/) · [Mapa]({BASE}/sitemap.xml) · {datetime.now(timezone.utc):%d/%m/%Y %H:%M UTC}",
        "", f"**{summary}.**", "",
        *[f"- {'OK' if ok else 'Revisar'} · {label}" for label, ok in checks],
        "", "## Dominio anterior de Blogger", "",
        f"- [Portada]({BLOG}/) · {source_home}",
        f"- [Guía de alquiler]({BLOG}{old_guide}) · {source_guide}",
        "", "La validación del archivo XML comprueba su estructura y sus destinos. Solo estas dos consultas revisan el dominio antiguo, sin ejecutar JavaScript.",
        "", "## Páginas públicas", "",
        "| Página | HTTP | URL canónica propia | H1 | Caracteres de descripción | Guías relacionadas | Estado |",
        "|---|---:|---|---:|---:|---:|---|", *rows,
        "", "## Rutas antiguas solicitadas en el dominio de Cloudflare", "",
        "| Origen en Pages | HTTP | Destino esperado | Estado |", "|---|---:|---|---|", *redirect_rows,
        "", "La presencia de la etiqueta de Analytics no acredita la recepción de eventos ni la indexación en Google.", "",
    ]
    (SITE / "seo-ops" / "LIVE-AUDIT-LATEST.md").write_text("\n".join(report), encoding="utf-8")
    print(summary)
    if errors:
        print(f"::warning::{errors} comprobaciones pendientes. Revisar el informe de PP.")
    for path in bad:
        print(f"Revisar {path}")


if __name__ == "__main__":
    main()
