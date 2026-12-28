from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import xml.etree.ElementTree as ET
import time

HOST="https://akgfotografia.com"
OLD_HOST="https://akg-photography.pages.dev"
SITEMAP_NS="{http://www.sitemaps.org/schemas/sitemap/0.9}"
PUBLIC=Path(__file__).resolve().parents[1]/"public"
PAGES=sorted("/"+p.relative_to(PUBLIC).as_posix().removesuffix("index.html")
             for p in PUBLIC.rglob("index.html"))
URLS=PAGES+["/robots.txt","/sitemap.xml","/assets/site.js","/assets/akg-site-20261014.js","/assets/style.css"]

class HTMLAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title="";self.description="";self.canonical="";self.h1=0;self.robots=""
        self.in_title=False
        self.scripts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="script" and a.get("src"): self.scripts.append(a["src"])
        if tag=="title":self.in_title=True
        if tag=="h1":self.h1+=1
        if tag=="meta" and a.get("name")=="description":self.description=a.get("content","")
        if tag=="meta" and a.get("name")=="robots":self.robots=a.get("content","")
        if tag=="link" and "canonical" in (a.get("rel") or "").split():self.canonical=a.get("href","")
    def handle_endtag(self,tag):
        if tag=="title":self.in_title=False
    def handle_data(self,s):
        if self.in_title:self.title+=s

def fetch(path, host=HOST, target=None):
    time.sleep(1)
    req=Request(host+path,headers={"User-Agent":"Mozilla/5.0 (compatible; AKGSiteAudit/1.0)"})
    try:
        with urlopen(req,timeout=15) as r:
            if target and r.geturl()!=target:
                return 0,""
            return r.status,r.read(1000000).decode("utf-8","replace")
    except HTTPError as e:return e.code,""
    except (URLError,TimeoutError) as e:return 0,str(e)

data={}
for path in URLS:
    data[path]=fetch(path)
    print(path,data[path][0],flush=True)

home=data["/"][1]
home_info=HTMLAudit()
home_info.feed(home)
active_script=next((src for src in home_info.scripts if src.split("?")[0] in
                    ("/assets/akg-site-20261014.js", "/assets/site.js")), "")
script_linked=bool(active_script)
script_result=(data.get(active_script) or fetch(active_script)) if script_linked else (0,"")
js=script_result[1]
legacy_status,legacy_content=fetch("/contacto/", host=OLD_HOST, target=HOST+"/contacto/")
legacy_info=HTMLAudit()
legacy_info.feed(legacy_content)
legacy_ok=legacy_status==200 and legacy_info.canonical==HOST+"/contacto/"
multipage="/fotografia-inmobiliaria-valencia/" in home and "/contacto/" in home
sitemap=data["/sitemap.xml"][1]
try:urls=[e.text for e in ET.fromstring(sitemap).findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if e.text]
except ET.ParseError:urls=[]

def dates(source):
    try:
        return {url.findtext(SITEMAP_NS+"loc"):url.findtext(SITEMAP_NS+"lastmod")
                for url in ET.fromstring(source).findall(SITEMAP_NS+"url")}
    except ET.ParseError:
        return {}

expected_dates=dates((PUBLIC/"sitemap.xml").read_text(encoding="utf-8"))
published_dates=dates(sitemap)
sitemap_matches=bool(expected_dates) and published_dates==expected_dates and len(urls)==len(expected_dates)
def same_date(path):
    expected=expected_dates.get(HOST+path)
    return bool(expected) and published_dates.get(HOST+path)==expected

report=[
"# AKG Photography — auditoría externa",
"",
"Comprobación UTC: "+datetime.now(timezone.utc).isoformat(),
"El informe muestra HTTP y HTML visible para el robot; no prueba indexación ni ejecución real de JavaScript.",
"",
"## Publicación",
"- Dominio de producción en IONOS: "+HOST,
"- Home HTTP: "+str(data["/"][0]),
"- La URL antigua de contacto redirige a la página de IONOS con su URL canónica: "+str(legacy_ok),
"- URL y fechas del sitemap coinciden con public/sitemap.xml: "+str(sitemap_matches),
"- Versión multipágina detectada: "+str(multipage),
"- Sitemap HTTP: "+str(data["/sitemap.xml"][0]),
"- Número de URL en sitemap: "+str(len(urls)),
"- robots.txt HTTP: "+str(data["/robots.txt"][0]),
"- site.js HTTP: "+str(data["/assets/site.js"][0]),
"- Script enlazado desde la portada: "+(active_script or "No encontrado"),
"- Respuesta HTTP del script activo: "+str(script_result[0]),
"- Etiqueta GA4 correcta en el script activo: "+str("G-7888FPYJP1" in js),
"- Gestión de consentimiento: "+str("cookieBanner" in js and "getConsent" in js),
"- Eventos de contacto: "+str("whatsapp_click" in js and "phone_click" in js),
"",
"## Páginas publicadas",
"| Ruta | HTTP | H1 | Canonical propia | Meta descripción |",
"|---|---:|---:|:---:|:---:|"
]
anomalies=sum([not legacy_ok, not sitemap_matches, script_result[0]!=200])
for path in PAGES:
    code,html=data[path]
    p=HTMLAudit()
    if code==200:p.feed(html)
    own=(p.canonical.rstrip("/")== (HOST+path).rstrip("/")) if code==200 else None
    desc=bool(p.description) if code==200 else None
    report.append(f"| {path} | {code} | {p.h1 if code==200 else '—'} | {own} | {desc} |")
    if code!=200 or not own or not desc or p.h1!=1 or "noindex" in p.robots:
        anomalies+=1

report += ["", "## Mejoras de contenidos (13-10-2026)",
"- Apartamentos turísticos: checklist y orden de fotos: "+str("Cómo preparar el apartamento antes de la sesión" in data["/fotografia-apartamentos-turisticos-valencia/"][1] and "Orden recomendado de fotografías para un anuncio vacacional" in data["/fotografia-apartamentos-turisticos-valencia/"][1]),
"- Hoteles: planificación por canal y checklist presupuesto: "+str("Qué imágenes necesita cada canal de reserva" in data["/fotografia-hoteles-valencia/"][1] and "Checklist antes de pedir presupuesto para el hotel" in data["/fotografia-hoteles-valencia/"][1]),
"- Sitemap con lastmod apartamentos: "+str(same_date("/fotografia-apartamentos-turisticos-valencia/")),
"- Sitemap con lastmod hoteles: "+str(same_date("/fotografia-hoteles-valencia/")),
]

report+=["","## Publicación de mejoras locales (13-10-2026)",
"- Castellón: ampliación contextual activa: "+str("Cobertura en Castellón y entrega de las imágenes" in data["/fotografia-inmobiliaria-castellon/"][1]),
"- Sagunto: checklist práctica activa: "+str("Preparación práctica antes del reportaje" in data["/fotografo-inmobiliario-sagunto/"][1]),
"- Sitemap actualizado Castellón: "+str(same_date("/fotografia-inmobiliaria-castellon/")),
"- Sitemap actualizado Sagunto: "+str(same_date("/fotografo-inmobiliario-sagunto/")),
]

# Diagnose sitemap fetches with two user agents, recording headers and XML parseability.
# Spoofing Googlebot's user agent does NOT reproduce Google's IP or actual Google crawl.
def sitemap_diagnostic(agent, method):
    req = Request(HOST + "/sitemap.xml", headers={
        "User-Agent": agent,
        "Accept": "application/xml,text/xml,*/*",
    }, method=method)
    try:
        with urlopen(req, timeout=15) as response:
            body = response.read(1000000) if method == "GET" else b""
            parsed = "n/a"
            if method == "GET":
                try:
                    root = ET.fromstring(body)
                    misplaced = len(root.findall("{http://www.google.com/schemas/sitemap-image/1.1}image"))
                    parsed = str(len(root.findall(
                        ".//{http://www.sitemaps.org/schemas/sitemap/0.9}url"
                    ))) + " entries; " + str(misplaced) + " imágenes fuera de URL"
                except ET.ParseError as err:
                    parsed = "XML parse error: " + str(err)
            return {
                "code": response.status,
                "type": response.headers.get("Content-Type", ""),
                "robots": response.headers.get("X-Robots-Tag", ""),
                "cache": response.headers.get("Cache-Control", ""),
                "redirect": response.geturl(),
                "parsed": parsed,
            }
    except HTTPError as err:
        return {"code": err.code, "type": err.headers.get("Content-Type", ""),
                "robots": err.headers.get("X-Robots-Tag", ""), "cache": "",
                "redirect": err.geturl(), "parsed": "not readable"}
    except (URLError, TimeoutError) as err:
        return {"code": 0, "type": "", "robots": "", "cache": "",
                "redirect": "", "parsed": str(err)}

agents = [
    ("generic", "Mozilla/5.0 (compatible; AKGSiteAudit/1.0)"),
    ("Googlebot UA", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"),
]
report += [
    "", "## Diagnóstico de obtención del sitemap",
    "La prueba con Googlebot UA simula solo la cabecera; NO acredita acceso del Googlebot auténtico.",
    "| User-Agent | Método | HTTP | Content-Type | X-Robots-Tag | XML |",
    "|---|---|---:|---|---|---|",
]
for label, user_agent in agents:
    for method in ("GET", "HEAD"):
        time.sleep(1)
        check = sitemap_diagnostic(user_agent, method)
        report.append(
            f"| {label} | {method} | {check['code']} | {check['type']} | "
            f"{check['robots'] or '—'} | {check['parsed']} |"
        )

report+=["","## Interpretación",f"- Filas con comprobación incompleta o problema técnico: {anomalies}",
"- HTTP 429 puede ser bloqueo temporal de robots, no caída.",
"- Verificar el directorio de IONOS y la versión de public/ si falta el script de portada.",
"- Comprobar el estado de indexación de las URL en Google Search Console.",
"- Analítica solo se activa con consentimiento; confirmar eventos en GA4 Tiempo real.",
]
out=Path("audits/AKG-LIVE-AUDIT-LATEST.md")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("\n".join(report)+"\n",encoding="utf-8")
