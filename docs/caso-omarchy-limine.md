# Caso técnico: Omarchy, CachyOS EAC y Limine

Este caso explica una instalación real. No sustituye la ruta oficial de otra distribución ni convierte las versiones indicadas en requisitos universales.

## Entorno y nivel de evidencia

- PC UEFI con CPU Intel y GPU AMD, raíz LUKS/Btrfs y dual boot con Windows.
- Omarchy 4.5.0, Limine 12.9.4 y kernel CachyOS EAC 7.3.5-2 en la fecha del caso.
- Fortnite abrió según la prueba del usuario y la sesión EAC pasó todas las comprobaciones, incluida la verificación medida de su CA.
- El menú automático posterior se comprobó con la herramienta real de regeneración de entradas. El reinicio físico de ese nuevo recorrido todavía no se había registrado al redactar el caso.

Las cifras describen ese entorno. No deben fijarse en una instalación futura ni usarse para elegir los controladores de otro equipo.

## Qué fallaba inicialmente

El launcher pedía `sysctl.kernel.kexec_load_disabled=1` en la línea del kernel. También faltaban otros elementos de la sesión protegida. Aplicar un sysctl en vivo no resolvía la cadena completa.

Se conservó el arranque normal de Omarchy y se preparó la ruta EAC con el kernel original firmado, initramfs separado, cargador firmado de CachyOS y una entrada propia del firmware.

## Particularidad de UKI y dependencias

Omarchy generaba UKI locales, firmados con la clave local. La ruta EAC utilizó el `vmlinuz` original de su paquete, evitando que el UKI local se confundiera con una imagen admitida.

Además, el paquete del cargador firmado exigía una versión de systemd distinta de la ofrecida por los repositorios de Omarchy en ese momento. Se verificó el paquete oficial y se extrajo su ejecutable EFI independiente, manteniendo intacto el systemd instalado. Esa copia manual necesita una política de mantenimiento explícita.

## Plantilla de archivos separados

Estos pasos representan el diseño, no un instalador. Antes se revisan paquetes, firmas, cifrado y contenido del initramfs. Los valores se obtienen del equipo destino:

```bash
F_EAC_ESP="$(sudo bootctl --print-esp-path)"
F_EAC_ID="$(cat /etc/machine-id)"
F_EAC_KVER="<VERSION_INSTALADA_DEL_KERNEL_EAC>"
F_EAC_DIR="$F_EAC_ESP/$F_EAC_ID/linux-cachyos-eac"
sudo install -d "$F_EAC_DIR"
sudo sbverify --cert /usr/share/cachyos-eac/cachyos-eac-ca.crt \
  "/usr/lib/modules/$F_EAC_KVER/vmlinuz"
sudo mkinitcpio -k "$F_EAC_KVER" -g "$F_EAC_DIR/initramfs"
sudo install -m600 "/usr/lib/modules/$F_EAC_KVER/vmlinuz" \
  "$F_EAC_DIR/vmlinuz"
```

Una implantación mantenible genera primero archivos temporales, verifica sus firmas y contenido y los publica después. En otro equipo puede corresponder `sd-encrypt`, otro sistema de archivos, otros módulos gráficos o ningún cifrado. Revisar que un initramfs publicado en la ESP no exponga claves de disco.

La entrada `loader/entries/cachyos-eac.conf` conservó las opciones de raíz y cifrado del equipo y añadió los requisitos EAC, con el ajuste Intel únicamente donde correspondía. No se reutilizan UUID, `resume_offset` ni parámetros de otro ordenador.

## Claves: lo visual no bastaba

Los primeros intentos manuales no dejaron los dos certificados esperados en `db`. En una inspección, los archivos elegidos habían quedado reemplazados por una exportación de la base EFI. Se reconstruyeron los certificados desde sus fuentes locales y se verificó el contenido real en vez de deducir éxito por la interfaz.

La ruta que funcionó fue:

1. Respaldar la confianza del firmware y las claves locales.
2. Exportar el conjunto propuesto y demostrar que conservaba todos los certificados anteriores necesarios.
3. Obtener autorización específica para cambiar PK/KEK/db.
4. Entrar en Setup Mode mediante la operación manual admitida por el firmware.
5. Registrar el conjunto desde Linux, conservando Microsoft, certificados del firmware, la clave local y la CA EAC.
6. Exportar de nuevo y comparar los certificados esperados.

En esa plataforma se usó `--firmware-builtin`. La guía pública advierte que no debe copiarse esa opción a todas las placas.

Linux marcaba KEK y db como inmutables. Se guardaron sus atributos, se retiró temporalmente `i` solo en esas dos variables y se restauró incluso ante fallo. No se modificó todo efivarfs mediante comodines.

Después del registro se observaron `SetupMode=0` y `AuditMode=0`; luego se activó Secure Boot y se verificó la ruta directa.

## Una entrada creada no siempre aparece en el menú

La entrada EFI EAC existía, pero no estaba dentro de BootOrder. Se añadió al final conservando Limine primero y Windows. Esto también era necesario para que `efi_boot_entry` pudiera localizar su etiqueta.

## EAC primero desde Limine

Se agregó una entrada `CachyOS EAC` con `protocol: efi_boot_entry` y `entry: CachyOS EAC`, selección predeterminada y cinco segundos de espera. El protocolo establece BootNext y reinicia hacia el cargador verificado. Se preservaron los kernels normales y Windows.

Un hook soportado por Limine mantuvo ese menú al regenerar entradas y ocultó la opción duplicada de UKI EAC que no representaba la ruta protegida. La firma del cargador y los hashes se comprobaron después de una regeneración real.

## Qué se debe comprobar al replicarlo

- La cadena EAC directa pasa completa antes de automatizar el menú.
- El recorrido físico del nuevo menú también pasa EAC después del reinicio breve.
- Windows y un kernel de respaldo arrancan realmente.
- Las actualizaciones mantienen los módulos, initramfs, firmas y entradas correctos.
- Una GPU NVIDIA u otro firmware requieren sus propias decisiones, no las de este caso AMD.

Referencia: [guía oficial CachyOS](https://wiki.cachyos.org/configuration/easy_anti_cheat/) y [protocolo Limine](https://github.com/limine-bootloader/limine/blob/v12.x/common/protos/efi_boot_entry.c).
