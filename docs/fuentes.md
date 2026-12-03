# Fuentes y revisión editorial

Referencia de esta edición: **2 de diciembre de 2026**. Priorizar las fuentes primarias y volver a consultarlas antes de modificar una instalación nueva.

| Fuente | Para qué se utiliza |
| --- | --- |
| [Asistencia de Fortnite](https://www.epicgames.com/help/c-34254770/c-38015632/can-i-play-fortnite-on-linux-a22610900) | Disponibilidad y entrada a la documentación de Linux. |
| [Anuncio oficial de Epic](https://onlineservices.epicgames.com/news/eac-linux-v2-brings-fortnite-to-linux-in-beta) | Beta, alcance y equipos/plataformas anunciados. |
| [Requisitos técnicos de EAC](https://onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2) | Requisitos de integridad y cadena de confianza. |
| [Pasos oficiales por distribución](https://www.easy.ac/support/articles#linux-setup) | Bazzite, Fedora, Debian, Ubuntu y servicio para Flatpak. |
| [CachyOS EAC](https://wiki.cachyos.org/configuration/easy_anti_cheat/) | Herramientas y ruta específica de esa distribución. |
| [Código de eac-setup](https://github.com/CachyOS/CachyOS-Settings/blob/master/usr/bin/eac-setup) | Comportamiento del configurador que debe revisarse según versión. |
| [Repositorios de CachyOS](https://wiki.cachyos.org/features/optimized_repos/) | Incorporación y compatibilidad de repositorios. |
| [sbctl](https://github.com/Foxboron/sbctl) | Gestión de claves, exportación y comprobaciones. |
| [Configuración de Limine](https://github.com/limine-bootloader/limine/blob/v12.x/CONFIG.md) | Menú, selección predeterminada y protocolos. |
| [efi_boot_entry](https://github.com/limine-bootloader/limine/blob/v12.x/common/protos/efi_boot_entry.c) | Búsqueda en BootOrder, BootNext y reinicio. |
| [Parámetros del kernel Linux](https://www.kernel.org/doc/html/latest/admin-guide/kernel-parameters.html) | Significado y alcance de las opciones de arranque. |
| [Especificaciones UEFI](https://uefi.org/specifications) | Variables y estados del firmware. |

La página de EAC usa secciones interactivas: abrir **EAC Linux v2 Setup Steps** y expandir la distribución o **If using Flatpak**. Un extractor que muestre solo la sección de preguntas sobre cuentas no ha recuperado las recetas de Linux.

Las recetas de shell son funcionalmente equivalentes a los pasos consultados, divididas en líneas para facilitar la lectura. Los límites de hardware, las condiciones de versión y las rutas avanzadas no se deben eliminar al simplificar el texto.

## Criterios para una actualización

1. Cambiar la fecha solo después de revisar las fuentes relevantes.
2. Identificar la distribución y versión afectadas.
3. Distinguir documentación del proveedor, comprobación local y experiencia de terceros.
4. No convertir la ausencia de un error en una afirmación de compatibilidad.
5. Regenerar el PDF desde Markdown y revisar su presentación.
6. Mantener la prueba de partida y los arranques alternativos entre los criterios de aceptación.
