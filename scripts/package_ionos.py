"""Build the static IONOS document root from the tracked production source."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ORIGIN = "https://akgfotografia.com"


def package(output):
    output = output.expanduser().resolve()
    if output.is_relative_to(PUBLIC) or output.suffix.lower() != ".zip":
        raise ValueError("Elige un ZIP fuera de public/")
    src = {}
    for item in sorted(PUBLIC.rglob("*")):
        if item.is_symlink():
            raise ValueError(f"No se admiten enlaces simbólicos en {item}")
        key = item.relative_to(PUBLIC).as_posix()
        if item.is_file() and key not in {"_headers", "_redirects"}:
            if any(part.startswith(".") for part in item.relative_to(PUBLIC).parts):
                raise ValueError(f"Archivo oculto inesperado en public/{key}")
            src[key] = item
    src[".htaccess"] = ROOT / "ionos" / ".htaccess"
    for key in ["index.html", "robots.txt", "sitemap.xml", "404.html", ".htaccess"]:
        if not src[key].is_file():
            raise ValueError(f"Falta {key}")
    if f"Sitemap: {ORIGIN}/sitemap.xml" not in src["robots.txt"].read_text("utf-8"):
        raise ValueError("El mapa anunciado en robots.txt no coincide con el dominio")
    page_urls = {ORIGIN + "/" + key.removesuffix("index.html") for key in src
                 if key == "index.html" or key.endswith("/index.html")}
    urls = [e.text for e in ET.parse(src["sitemap.xml"]).findall("./{*}url/{*}loc")]
    if page_urls != set(urls) or len(urls) != len(page_urls):
        raise ValueError("Revisa las rutas del mapa web")
    for address in urls:
        page = src[urlsplit(address).path[1:] + "index.html"].read_text("utf-8")
        if f'rel="canonical" href="{address}"' not in page:
            raise ValueError(f"Revisa la URL canónica de {address}")
    output.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(output, "x") as archive:
        for key, file in sorted(src.items()):
            entry = ZipInfo.from_file(file, key)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, file.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=7)
    with ZipFile(output) as archive:
        if archive.testzip() or any(archive.read(k) != p.read_bytes() for k, p in src.items()):
            raise ValueError("No se pudo comprobar el paquete generado")
    print(output, len(src), "archivos,", len(urls), "páginas")
    print("SHA256", sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    package(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "AKG-IONOS.zip")
