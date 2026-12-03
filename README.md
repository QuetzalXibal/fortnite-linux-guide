<div align="center">

![Fortnite en Linux: entiende el arranque, verifica EAC y conserva tu dual boot](assets/hero.svg)

# Fortnite en Linux

**Del primer diagnóstico a una partida real.**

Una guía en español para preparar Easy Anti-Cheat Linux v2, elegir la ruta de tu distribución y conservar Windows y tus opciones de recuperación.

[![Guía PDF](https://img.shields.io/badge/DESCARGAR-GU%C3%8DA_PDF-7c3aed?style=for-the-badge&logo=readthedocs&logoColor=white)](downloads/fortnite-linux-guia-completa.pdf)
[![Leer guía](https://img.shields.io/badge/LEER-GU%C3%8DA_COMPLETA-0891b2?style=for-the-badge&logo=linux&logoColor=white)](docs/guia-completa.md)
[![Prompt Codex](https://img.shields.io/badge/USAR-PROMPT_CODEX-059669?style=for-the-badge&logo=openai&logoColor=white)](prompts/codex-fortnite-linux.txt)

**PCs y portátiles · Intel / AMD · AMD / NVIDIA / Intel · Distintas distribuciones**

</div>

> **Fecha de referencia: 2 de diciembre de 2026.** Fortnite en Linux está en beta. Una guía para público general no implica compatibilidad universal: importan el firmware, las firmas y la configuración real de cada equipo. [Estado oficial de Epic](https://onlineservices.epicgames.com/news/eac-linux-v2-brings-fortnite-to-linux-in-beta).

## Empieza por tu ruta

| Tu instalación | Qué consultar |
| --- | --- |
| **Bazzite** | Parámetros mediante `rpm-ostree`, sin tratarlo como Fedora tradicional. |
| **Fedora** | Ajustes de arranque con `grubby` y el kernel/controladores compatibles de tu distribución. |
| **Debian / Ubuntu** | Diferenciar la versión de Ubuntu y la lista LSM; conservar AppArmor cuando corresponda. |
| **CachyOS** | Configurador `eac-setup`, kernel EAC y módulos firmados. |
| **Arch / Omarchy** | Preparación específica; se explica el caso avanzado con UKI y Limine. |
| **Otra distribución o hardware** | Inventario y requisitos primero; seguir la documentación vigente antes de cambiar el arranque. |

La guía incluye recetas por distribución verificadas en la [página oficial de EAC](https://www.easy.ac/support/articles#linux-setup), además de una ruta avanzada de referencia. No hay un instalador que escriba claves del BIOS sin revisar el equipo.

## Lo que encontrarás

<table>
<tr>
<td width="50%"><h3>🧭 El camino correcto</h3><p>Requisitos, versiones, firmware, GPU y elección de la ruta de instalación. Cada distribución tiene su sección.</p></td>
<td width="50%"><h3>🔐 Un arranque verificable</h3><p>Secure Boot, TPM, certificados, módulos firmados y comprobaciones antes y después de cada reinicio.</p></td>
</tr>
<tr>
<td><h3>🎮 Una prueba de verdad</h3><p>Launcher oficial, servicio EAC, diagnóstico de la sesión y validación con una partida.</p></td>
<td><h3>🪟 Tu dual boot</h3><p>Windows, kernels alternativos, respaldos, recuperación y mantenimiento del menú de arranque.</p></td>
</tr>
</table>

## La ruta, de un vistazo

```mermaid
flowchart LR
    A[Identificar el equipo] --> B[Elegir la ruta de la distro]
    B --> C[Preparar y respaldar]
    C --> D[Verificar el arranque EAC]
    D --> E[Probar una partida]
    E --> F[Conservar y probar el dual boot]
```

**Si utilizas Limine con la ruta CachyOS EAC:** primero funciona el arranque directo desde el firmware; después puedes dejar EAC como selección automática del menú. El protocolo `efi_boot_entry` hace un reinicio breve hacia la entrada verificada, en lugar de cargar directamente un kernel EAC desde la sesión de Limine.

## Descargas y herramientas

- **[Guía completa en PDF](downloads/fortnite-linux-guia-completa.pdf)**: instalación, distribuciones, gráficos, claves, recuperación y mantenimiento.
- **[Guía navegable](docs/guia-completa.md)**: el mismo contenido técnico, con enlaces y comandos seleccionables.
- **[Prompt para Codex](prompts/codex-fortnite-linux.txt)**: identifica el equipo real y trabaja por fases, con autorización específica antes de modificar la confianza del firmware.
- **[Diagnóstico de lectura](scripts/diagnostico.sh)**: informa sobre el estado local sin instalar paquetes, descargar programas ni escribir claves.
- **[Caso técnico Omarchy + Limine](docs/caso-omarchy-limine.md)**: qué se comprobó y qué particularidades no deben generalizarse.
- **[Fuentes primarias](docs/fuentes.md)** y **[cómo contribuir](CONTRIBUTING.md)**.

### Usar Codex

1. Abre Codex en el Linux que quieras configurar.
2. Adjunta el PDF o indica la guía de este repositorio.
3. Pega el [prompt completo](prompts/codex-fortnite-linux.txt).
4. Continúa desde el mismo chat después de cada paso manual de BIOS.

El prompt conserva tu cargador y tus sistemas existentes. No presupone un fabricante, modelo o GPU, y no copia claves ni identificadores de otro ordenador.

### Consultar el diagnóstico

Después de descargar y revisar el repositorio:

```bash
bash scripts/diagnostico.sh
```

Es una comprobación preliminar, **no una certificación de Epic ni un sustituto del diagnóstico oficial**. Algunos valores pueden requerir permisos de lectura adicionales. Antes de compartir salidas en un issue, revisa y elimina cualquier dato personal.

## Qué significa “comprobado”

- Las recetas generales se contrastaron con fuentes primarias en la fecha indicada.
- Se documenta una experiencia real de Omarchy con kernel CachyOS EAC en la que Fortnite abrió y el diagnóstico EAC pasó completo.
- La configuración automática de Limine se comprobó mediante regeneración de entradas; su arranque físico posterior no se había registrado al documentar ese caso.
- Las demás combinaciones de hardware no se presentan como probadas personalmente.

## Mantener el PDF

La fuente está en Markdown y el generador está incluido. No necesitas el ordenador del autor ni sus fuentes privadas:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tools/build_pdf.py
```

La salida se escribe en `downloads/fortnite-linux-guia-completa.pdf`. El PDF incluye también el prompt. Revisa visualmente las páginas antes de publicar una actualización.

---

<div align="center">

**Primero entiende tu equipo. Después cambia lo necesario. Al final, verifica jugando.**

Guía comunitaria independiente. Los requisitos y el soporte del juego los define Epic; las herramientas de cada distribución mantienen su propia documentación.

</div>
