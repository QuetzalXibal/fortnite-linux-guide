# Cómo contribuir

Ayuda a que las instrucciones sean claras, verificables y específicas para cada instalación.

## Una corrección útil incluye

- Distribución y versión a las que se aplica.
- Enlace a una fuente primaria o una explicación reproducible de la observación.
- Qué se comprobó realmente: archivos, un reinicio, diagnóstico EAC, partida o arranque alternativo.
- Efecto sobre Windows, cifrado, firmware y recuperación si corresponde.

No publiques contraseñas, claves privadas, recuperación BitLocker, tokens del launcher, números de serie ni registros sin revisar. Elimina los identificadores personales de las salidas que compartas.

## Cambiar documentación

La fuente de la guía es `docs/guia-completa.md`. El prompt vive en `prompts/codex-fortnite-linux.txt`. El PDF se construye con `tools/build_pdf.py` y depende de `requirements.txt`.

Antes de proponer un cambio:

```bash
bash -n scripts/diagnostico.sh
python3 -m py_compile tools/build_pdf.py scripts/verificar-db.py
python3 tools/build_pdf.py
```

Usa un entorno con las dependencias instaladas. Revisa visualmente las páginas generadas y comprueba los enlaces locales del README. No agregues instaladores que modifiquen claves del firmware de forma automática o comandos que se salten controles de seguridad para aparentar compatibilidad.

Los cambios de requisitos deben actualizar también la fecha de referencia y las fuentes. Una experiencia de un equipo no se presenta como validación de todas las variantes de una familia.
