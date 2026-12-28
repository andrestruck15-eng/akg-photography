# Cloudflare Pages después de la migración

El alojamiento principal de AKG es [IONOS](https://akgfotografia.com/). La URL anterior [akg-photography.pages.dev](https://akg-photography.pages.dev/) conserva las entradas de visitantes, buscadores y enlaces compartidos.

## Cómo se publican las redirecciones

- Proyecto de Pages `akg-photography`, rama `main`, directorio de salida `public`, comando de compilación `exit 0`.
- El archivo `public/_redirects` envía las páginas antiguas a su equivalente en el dominio nuevo mediante respuestas 301. Las reglas explícitas permiten seguir sirviendo los archivos de verificación, las imágenes y los recursos estáticos.
- El archivo `public/_headers` se aplica a Cloudflare. El [empaquetador de IONOS](scripts/package_ionos.py) excluye ambos archivos y añade `ionos/.htaccess`.
- El proyecto alternativo de Workers utiliza `./public` según `wrangler.jsonc`. El otro proyecto de este repositorio, Propietario Práctico, conserva su propio contenido.

## Comprobaciones y recuperación

Prueba la portada, una página interior y el contacto desde el dominio antiguo. Revisa que se conserve la ruta y que los parámetros de campaña de Google lleguen al dominio nuevo. Mantén publicados los archivos de verificación.

Para recuperar la web anterior en caso de incidencia, restaura únicamente `public/` desde la [revisión previa a la migración](https://github.com/andrestruck15-eng/akg-photography/tree/848372c814a83474dde0a768d06d0335937af5fc/public) en un commit nuevo. Revisa primero los cambios posteriores. Comprueba el despliegue en Pages y conserva el historial de los demás proyectos.
