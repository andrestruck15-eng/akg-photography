# AKG Photography

[Web de AKG Photography](https://akgfotografia.com/) · [Mapa del sitio](https://akgfotografia.com/sitemap.xml) · [Última comprobación](audits/AKG-LIVE-AUDIT-LATEST.md)

## Publicación en IONOS

El sitio se sirve desde IONOS Hosting Plus con HTTPS. El dominio principal es `akgfotografia.com`. Los enlaces con `www` conservan la ruta y los parámetros al redirigir al dominio principal.

La fuente de la web está en `public/` y las reglas de Apache en `ionos/.htaccess`. Las copias de HTML y XML de la raíz son históricas. El material de Propietario Práctico pertenece a otro proyecto.

1. Edita las páginas y los recursos de `public/`. Si añades una página, revisa su URL canónica, los enlaces internos y `public/sitemap.xml`.
2. Desde la raíz del repositorio ejecuta `python3 scripts/package_ionos.py AKG-IONOS.zip` con Python 3.9 o posterior. Elige un nombre de archivo nuevo. El programa comprueba las rutas, las URL canónicas, el mapa y el contenido del ZIP.
3. En el espacio web de IONOS, sube el ZIP fuera del directorio público. Extrae su contenido en una carpeta nueva y comprueba que `index.html` y `.htaccess` se encuentran en su primer nivel.
4. Vincula el dominio al nuevo directorio. Conserva el anterior para poder volver atrás. Comprueba la portada, los servicios, las imágenes, el contacto, el certificado y las direcciones con y sin `www`.
5. Verifica los enlaces procedentes de [Cloudflare Pages](CLOUDFLARE-PAGES.md) después de publicar. Un cambio en `main` actualiza Cloudflare. La publicación del ZIP en IONOS es independiente.

## Pruebas y seguimiento

- La portada carga `public/assets/akg-site-20261014.js`. Las páginas interiores usan `public/assets/site.js`. Ambos mantienen el consentimiento de analítica y los enlaces de contacto.
- Usa `?akg_test=1` para comprobar una página sin activar Google Analytics. El formulario prepara el mensaje de WhatsApp en el dispositivo del visitante.
- El flujo [AKG live SEO audit](.github/workflows/akg-live-audit.yml) ejecuta `scripts/audit_akg_live.py` para revisar la web publicada, los enlaces de migración, el mapa y las etiquetas. Su resultado técnico no acredita que Google haya indexado las páginas.
