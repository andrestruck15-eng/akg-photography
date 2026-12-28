# AKG Photography — auditoría externa

Comprobación UTC: 2026-12-28T21:34:00.803871+00:00
El informe muestra HTTP y HTML visible para el robot; no prueba indexación ni ejecución real de JavaScript.

## Publicación
- Dominio de producción en IONOS: https://akgfotografia.com
- Home HTTP: 200
- La URL antigua de contacto redirige a la página de IONOS con su URL canónica: False
- URL y fechas del sitemap coinciden con public/sitemap.xml: True
- Versión multipágina detectada: True
- Sitemap HTTP: 200
- Número de URL en sitemap: 19
- robots.txt HTTP: 200
- site.js HTTP: 200
- Script enlazado desde la portada: /assets/akg-site-20261014.js?v=20261204
- Respuesta HTTP del script activo: 200
- Etiqueta GA4 correcta en el script activo: True
- Gestión de consentimiento: True
- Eventos de contacto: True

## Páginas publicadas
| Ruta | HTTP | H1 | Canonical propia | Meta descripción |
|---|---:|---:|:---:|:---:|
| / | 200 | 1 | True | True |
| /contacto/ | 200 | 1 | True | True |
| /cookies/ | 200 | 1 | True | True |
| /fotografia-apartamentos-turisticos-valencia/ | 200 | 1 | True | True |
| /fotografia-hoteles-valencia/ | 200 | 1 | True | True |
| /fotografia-inmobiliaria-castellon/ | 200 | 1 | True | True |
| /fotografia-inmobiliaria-valencia/ | 200 | 1 | True | True |
| /fotografia-para-inmobiliarias/ | 200 | 1 | True | True |
| /fotografo-inmobiliario-sagunto/ | 200 | 1 | True | True |
| /guias/ | 200 | 1 | True | True |
| /guias/fotos-airbnb-booking/ | 200 | 1 | True | True |
| /guias/fotos-idealista-fotocasa/ | 200 | 1 | True | True |
| /guias/precio-fotografia-inmobiliaria-valencia/ | 200 | 1 | True | True |
| /guias/preparar-vivienda-fotografia-inmobiliaria/ | 200 | 1 | True | True |
| /portfolio/ | 200 | 1 | True | True |
| /privacidad/ | 200 | 1 | True | True |
| /real-estate-photo-editing/ | 200 | 1 | True | True |
| /sobre-akg/ | 200 | 1 | True | True |
| /tarifas/ | 200 | 1 | True | True |

## Mejoras de contenidos (13-10-2026)
- Apartamentos turísticos: checklist y orden de fotos: True
- Hoteles: planificación por canal y checklist presupuesto: True
- Sitemap con lastmod apartamentos: True
- Sitemap con lastmod hoteles: True

## Publicación de mejoras locales (13-10-2026)
- Castellón: ampliación contextual activa: True
- Sagunto: checklist práctica activa: True
- Sitemap actualizado Castellón: True
- Sitemap actualizado Sagunto: True

## Diagnóstico de obtención del sitemap
La prueba con Googlebot UA simula solo la cabecera; NO acredita acceso del Googlebot auténtico.
| User-Agent | Método | HTTP | Content-Type | X-Robots-Tag | XML |
|---|---|---:|---|---|---|
| generic | GET | 200 | application/xml | — | 19 entries; 0 imágenes fuera de URL |
| generic | HEAD | 200 | application/xml | — | n/a |
| Googlebot UA | GET | 200 | application/xml | — | 19 entries; 0 imágenes fuera de URL |
| Googlebot UA | HEAD | 200 | application/xml | — | n/a |

## Interpretación
- Filas con comprobación incompleta o problema técnico: 1
- HTTP 429 puede ser bloqueo temporal de robots, no caída.
- Verificar el directorio de IONOS y la versión de public/ si falta el script de portada.
- Comprobar el estado de indexación de las URL en Google Search Console.
- Analítica solo se activa con consentimiento; confirmar eventos en GA4 Tiempo real.
