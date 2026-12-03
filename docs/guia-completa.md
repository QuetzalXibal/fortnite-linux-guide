# Fortnite en Linux: guía completa para público general

Edición pública 1.0 · Referencia técnica: 2 de diciembre de 2026 · Idioma: español

Esta guía está dirigida a usuarios de PCs y portátiles con Linux que quieren jugar Fortnite manteniendo sus sistemas existentes. Separa los requisitos comunes, las recetas de cada distribución y los casos avanzados de arranque. El hardware y el firmware pueden imponer límites aunque una distribución aparezca en una lista de compatibilidad.

No es un instalador universal. Los comandos se ejecutan únicamente en la distribución y etapa indicadas. Los marcadores `<...>` se sustituyen con datos del propio equipo. Nunca se transfieren claves privadas, UUID, PARTUUID, `machine-id`, números `Boot####` o rutas de discos desde otro ordenador.

## 01. Qué está disponible y qué significa compatible

Epic anunció la beta de Fortnite en Linux mediante su launcher y Proton el 2 de diciembre de 2026. La disponibilidad depende de cumplir los requisitos de EAC Linux v2. Consulta el estado actual antes de empezar; una receta de arranque no cambia la política del juego.

En el anuncio, Epic enumera pruebas con Bazzite, CachyOS, Fedora, Omarchy y Ubuntu. Su página de pasos incluye además una receta para Debian. Que exista una receta no equivale a que todas sus versiones o todo su hardware hayan sido probados.

Steam Deck y Steam Machine no estaban admitidos por esta solución en esa fecha, y las competiciones tenían requisitos de integridad todavía no cubiertos. No uses este procedimiento para intentar forzar claves en un dispositivo cuyo firmware no ofrece recuperación o Secure Boot compatible.

La guía desarrolla principalmente el entorno de PC UEFI. Para otras arquitecturas, Apple Silicon, máquinas virtuales o hardware especial, confirma primero el soporte oficial del launcher, del kernel y de la plataforma. Si solo existe Windows en el equipo, no es necesario instalar Linux para jugar la versión nativa y no debes reparticionar por inferencia.

Fuentes: [anuncio de Epic](https://onlineservices.epicgames.com/news/eac-linux-v2-brings-fortnite-to-linux-in-beta), [asistencia de Fortnite](https://www.epicgames.com/help/c-34254770/c-38015632/can-i-play-fortnite-on-linux-a22610900) y [pasos oficiales EAC](https://www.easy.ac/support/articles#linux-setup).

## 02. Requisitos comunes y cadena de confianza

La política de EAC combina kernel y módulos admitidos, TPM 2.0, Secure Boot, medición del arranque, IOMMU, lockdown de integridad, kexec desactivado desde el inicio y BPF LSM activo.

| Elemento | Qué hay que comprobar |
| --- | --- |
| Kernel y módulos | Procedencia y firmas aceptadas por la solución EAC de tu distribución. |
| TPM 2.0 | Presente, habilitado y capaz de registrar el arranque. |
| Secure Boot | Activo con la cadena de firmas correcta; ON en una pantalla no prueba toda la cadena. |
| Measured Boot | El registro TPM refleja los componentes que realmente se ejecutaron. |
| IOMMU | Habilitada en firmware y operativa en la sesión protegida. |
| Lockdown | Modo de integridad efectivo, no solo un parámetro escrito en un archivo. |
| kexec | Desactivado desde el arranque protegido. |
| BPF LSM | Disponible en el kernel y activo en la sesión. |

Una clave local puede servir para tus kernels normales y tu cargador, pero eso no convierte en admitido por Epic un kernel firmado personalmente. La cadena que ejecuta EAC necesita las firmas reconocidas. Tampoco se debe asumir que una MOK personal para NVIDIA sea válida para esta política.

Fuente: [descripción técnica de Epic](https://onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2).

## 03. Inventario: conoce el equipo antes de cambiarlo

En Linux, comienza con lecturas. Algunos comandos opcionales pueden no estar instalados:

```bash
cat /etc/os-release
uname -r
lscpu
lspci -nnk
lsblk -o NAME,TYPE,FSTYPE,SIZE,MOUNTPOINTS
findmnt /
findmnt /boot
bootctl status --no-pager
efibootmgr -v
cat /proc/cmdline
```

Anota distribución y versión, CPU, todas las GPU, kernel actual, cargador, partición EFI o ESP, raíz, cifrado y otros sistemas instalados. Identifica el modelo exacto y el firmware mediante DMI o la herramienta de tu fabricante. Evita publicar números de serie.

El archivo `/proc/cmdline` puede contener identificadores de tus discos. Consérvalo localmente para preparar el arranque, pero revísalo antes de compartirlo en un issue.

Este repositorio incluye `scripts/diagnostico.sh`, un resumen de lectura que no instala programas ni escribe variables. Sus resultados no equivalen a una aprobación de EAC. Una lectura denegada se informa como desconocida, no como un fallo de compatibilidad confirmado.

## 04. Elige una ruta por distribución

| Instalación | Ruta de esta edición |
| --- | --- |
| Bazzite | Ajustes de argumentos con rpm-ostree; revisar además Flatpak. |
| Fedora tradicional | Grubby y los componentes firmados de la distribución. |
| Debian / Ubuntu 26.10 o posterior | Drop-in de GRUB y actualización de su configuración. |
| Ubuntu 26.04 o anterior | Drop-in de GRUB con la lista LSM que conserva AppArmor. |
| CachyOS | Herramientas eac-setup/eac-status y paquetes específicos EAC. |
| Omarchy / Arch adaptado | Diagnóstico previo; el caso de UKI y Limine se trata como ruta avanzada. |
| Otras o derivadas | Confirmar sus firmas, kernel y documentación; no aplicar recetas por semejanza del nombre. |

Una imagen inmutable basada en Fedora no se trata automáticamente como Fedora tradicional. No ejecutes `pacman` en Ubuntu ni `rpm-ostree` en una instalación que no lo utilice.

Las recetas de las secciones siguientes se contrastaron en [EAC Linux v2 Setup Steps](https://www.easy.ac/support/articles#linux-setup). Ajustan opciones de arranque: no proporcionan por sí solas un kernel admitido o los controladores adecuados.

## 05. Respaldos, cifrado y dual boot

Antes de modificar archivos de arranque, conserva la configuración del cargador, el contenido de la ESP que cambiarás, el orden EFI y los certificados públicos del firmware. Un snapshot de la raíz no cubre necesariamente la ESP ni las variables EFI.

Ejemplo para sistemas con systemd y una ESP identificable:

```bash
F_EAC_ESP="$(sudo bootctl --print-esp-path)"
F_EAC_BACKUP="/var/backups/fortnite-$(date +%Y%m%d-%H%M%S)"
sudo install -d -m700 "$F_EAC_BACKUP"
sudo cp -a "$F_EAC_ESP" "$F_EAC_BACKUP/esp"
sudo efibootmgr -v \
  | sudo tee "$F_EAC_BACKUP/efibootmgr.txt" >/dev/null
```

Verifica espacio suficiente y que `F_EAC_ESP` identifica la partición correcta antes de copiar. Registra la ruta de respaldo y vuelve a definir las variables si cambias de terminal o reinicias. Guarda también los archivos de configuración que vayas a editar.

Si usas sbctl, exporta los certificados y respalda sus claves existentes con acceso restringido. La exportación pública no sustituye el respaldo de una clave privada local necesaria para futuras actualizaciones.

```bash
sudo sbctl --disable-landlock export-enrolled-keys \
  --dir "$F_EAC_BACKUP/firmware-keys"
```

Confirma que conoces la contraseña LUKS y tienes disponible la recuperación de BitLocker si corresponde. En Windows puedes consultar el cifrado con `manage-bde -status`. No pegues contraseñas o claves de recuperación en chats o issues. Conserva Windows Boot Manager y su carpeta EFI; no formatees la ESP ni limpies el TPM para resolver un arranque rechazado.

## 06. Firmware sin asumir fabricante

Busca en el manual de tu placa o portátil Secure Boot, TPM 2.0 y la función IOMMU. Intel puede usar los nombres VT-d y PTT; AMD puede presentar AMD-Vi/IOMMU y fTPM. Los nombres y las operaciones disponibles cambian entre modelos.

Usa los componentes firmados propios de tu distribución cuando ya cumplen los requisitos. No hace falta reemplazar PK/KEK por rutina en equipos que ya tienen una cadena admitida y funcional.

Si una ruta avanzada necesita cambiar la confianza del firmware, prepara primero archivos firmados, respaldos, propuesta de certificados y recuperación. La operación debe contar con autorización explícita de la persona responsable del equipo.

No cambies RAID/AHCI, MUX, particiones, contraseñas del firmware o el contenido del TPM como parte automática de este procedimiento. Una actualización de BIOS se considera solo si resuelve una necesidad documentada del modelo, con la alimentación y recuperación correspondientes.

## 07. Bazzite

Antes de cambiar argumentos, guarda la salida actual de `rpm-ostree kargs` y la información de despliegues. Verifica Secure Boot y la firma de la imagen según la documentación de Bazzite.

La receta de EAC añade estos parámetros de forma condicional:

```bash
sudo rpm-ostree kargs \
  --append-if-missing="lockdown=integrity" \
  --append-if-missing="iommu.passthrough=0" \
  --append-if-missing="intel_iommu=on" \
  --append-if-missing="sysctl.kernel.kexec_load_disabled=1"
```

Después reinicia cuando hayas guardado tu trabajo y comprueba `/proc/cmdline` y el estado efectivo. El argumento Intel aparece en la receta oficial; no configura la IOMMU de AMD. La plataforma AMD debe tener su propia IOMMU operativa.

Si el launcher se ejecuta en Flatpak, revisa también la sección del servicio auxiliar. Un sandbox puede necesitar ese componente aunque los parámetros del kernel ya sean correctos.

Para revertir, compara con los argumentos guardados y retira únicamente las opciones añadidas por este cambio. No elimines opciones preexistentes de seguridad porque aparezcan en una receta de desinstalación.

Fuente: [receta oficial EAC](https://www.easy.ac/support/articles#linux-setup).

## 08. Fedora tradicional

Guarda la configuración actual de las entradas del kernel antes de modificarlas. Esta ruta corresponde a una instalación que utiliza `grubby`, no a todas las imágenes derivadas de Fedora.

```bash
sudo grubby --update-kernel=ALL \
  --args="lockdown=integrity iommu.passthrough=0 intel_iommu=on \
sysctl.kernel.kexec_load_disabled=1"
```

El comando afecta a las entradas de kernel administradas por grubby. Revisa ese alcance y conserva una recuperación antes de aplicarlo. Reinicia y verifica los valores efectivos, no solamente el archivo generado.

Mantén SELinux y el resto de las protecciones de tu instalación. Si el kernel no ofrece una función requerida, añadir texto a la línea de arranque no la implementa. Resuelve la versión o paquete apropiados con la documentación de Fedora y EAC.

En NVIDIA, conserva un conjunto de controlador y bibliotecas compatible con la política EAC. Un módulo que funciona con una MOK local no debe darse por aceptado sin comprobar los requisitos de firmas de Epic.

Si necesitas revertir, restaura la configuración previa o elimina únicamente argumentos que esta operación haya añadido. Después valida los arranques que quieras conservar.

Fuente: [receta oficial EAC](https://www.easy.ac/support/articles#linux-setup).

## 09. Debian y Ubuntu 26.10 o posterior

Confirma la versión real con `/etc/os-release` y que esta instalación usa el flujo GRUB indicado. Revisa si el archivo de destino ya existe; respáldalo antes de reemplazarlo.

La siguiente escritura es equivalente a la receta oficial, con continuaciones de línea para facilitar la lectura:

```bash
sudo mkdir -p /etc/default/grub.d
sudo tee /etc/default/grub.d/eac.cfg >/dev/null <<'EOF'
GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT \
lockdown=integrity iommu.passthrough=0 intel_iommu=on \
sysctl.kernel.kexec_load_disabled=1"
EOF
sudo update-grub
```

La expansión de la variable se conserva dentro del archivo para que GRUB agregue las opciones al procesar su configuración. No se debe sustituir la lista anterior de opciones por las de otro equipo.

Reinicia y comprueba la línea del kernel y los requisitos efectivos. La presencia del drop-in no demuestra que se haya iniciado esa entrada.

Para revertir, restaura el archivo anterior si existía o retira el drop-in que creaste; vuelve a ejecutar `update-grub`. No borres un archivo previo cuya procedencia no hayas comprobado.

Fuente: [receta oficial EAC](https://www.easy.ac/support/articles#linux-setup).

## 10. Ubuntu 26.04 o anterior

La receta publicada para estas versiones incluye una lista LSM explícita que conserva AppArmor. No uses en su lugar la lista observada en un caso Arch/Omarchy.

```bash
sudo mkdir -p /etc/default/grub.d
sudo tee /etc/default/grub.d/eac.cfg >/dev/null <<'EOF'
GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT \
lsm=landlock,lockdown,yama,integrity,apparmor,bpf \
lockdown=integrity iommu.passthrough=0 intel_iommu=on \
sysctl.kernel.kexec_load_disabled=1"
EOF
sudo update-grub
```

Aplica las mismas precauciones del apartado anterior sobre el archivo existente y sus opciones. Reinicia después de guardar el trabajo y comprueba que BPF LSM y el resto de requisitos estén activos.

Si el kernel de una versión antigua no contiene las funciones necesarias, conserva una ruta funcional y resuelve la actualización compatible; no desactives controles del sistema ni asumas que el parámetro hace aparecer una capacidad no compilada.

No cambies claves de Secure Boot solo porque una receta CachyOS de otro equipo lo haya requerido. La cadena de firmas propia de Ubuntu es una decisión distinta de la adaptación Arch.

Fuente: [receta oficial EAC](https://www.easy.ac/support/articles#linux-setup).

## 11. CachyOS y la ruta de eac-setup

En una instalación compatible y actualizada de CachyOS, prioriza sus herramientas. Revisa versión, documentación, controladores y efectos del configurador antes de ejecutarlo:

```bash
command -v eac-setup eac-status
pacman -Q cachyos-settings
sudo eac-setup
```

El configurador instala y coordina componentes EAC, prepara el arranque y solicita las intervenciones de firmware que correspondan. No lo copies como un script universal sobre otra distribución.

Después de preparar la confianza del firmware y activar Secure Boot cuando proceda, la selección de una sesión EAC puede hacerse con:

```bash
sudo eac-setup boot
```

Ese comando reinicia: úsalo solo después de guardar tu trabajo. Al regresar:

```bash
sudo eac-status
```

La ruta de CachyOS utiliza el kernel `linux-cachyos-eac` y un cargador firmado de su proveedor. Los módulos necesarios se eligen para el hardware real. Mantén los kernels normales y sus opciones de recuperación.

Consulta los pasos completos y las limitaciones del cargador en la [guía de CachyOS](https://wiki.cachyos.org/configuration/easy_anti_cheat/). La integración GRUB de esa ruta se documenta como experimental; esto no significa que todo GRUB nativo de otra distribución esté excluido.

## 12. Arch y Omarchy: adaptación avanzada

Omarchy puede generar UKI locales para sus kernels habituales. En el caso documentado se conservaron esos UKI y se preparó una entrada EAC independiente con el kernel original firmado y un initramfs separado. No se convirtió el UKI local en un componente admitido por Epic.

Antes de adoptar esta adaptación, comprueba si las versiones actuales de los paquetes y herramientas ya resuelven tu instalación. No instales `cachyos-settings` completo sobre Omarchy sin revisar sus cambios del sistema. No fuerces dependencias ni actualizaciones parciales.

Si faltan repositorios, sigue el procedimiento oficial compatible y verifica su keyring; no copies un `pacman.conf` ajeno. El nombre de un paquete no demuestra la autenticidad de su contenido.

La ruta manual se compone de:

- Kernel EAC original y módulos precompilados admitidos.
- Initramfs adaptado al cifrado, almacenamiento, teclado, sistema de archivos y GPU de este equipo.
- Cargador EAC firmado en una carpeta propia de la ESP.
- Entrada EFI independiente y una selección correcta en el firmware.
- Firmas locales para los kernels normales, con hashes de Limine coherentes.
- Mantenimiento de los archivos y entradas tras cada actualización.

El [caso técnico](caso-omarchy-limine.md) explica la evidencia y la adaptación. Para la incorporación de repositorios consulta [CachyOS](https://wiki.cachyos.org/features/optimized_repos/). Una solución manual exige conservar la procedencia y planear sus actualizaciones.

## 13. AMD, NVIDIA, Intel y gráficos híbridos

Identifica todas las GPU y qué controlador se usa. No supongas que un portátil tiene el mismo hardware que otro de la misma familia:

```bash
lspci -nnk
nvidia-smi
```

El segundo comando solo corresponde a NVIDIA con sus herramientas instaladas. Para cualquier GPU comprueba Vulkan, la selección del dispositivo de render y los registros de carga de módulos en la sesión EAC.

En la ruta CachyOS, existen módulos EAC precompilados para NVIDIA. La documentación actual distingue `linux-cachyos-eac-nvidia-open` para Turing y posteriores y `linux-cachyos-eac-nvidia-580xx` para generaciones anteriores cubiertas por esa familia. Verifica la selección vigente y su versión antes de instalar.

Los módulos, el kernel y las bibliotecas de usuario deben coincidir. Un error NVML puede ser un desacuerdo de versiones, no necesariamente un problema del BIOS. No trates un módulo DKMS autofirmado como sustituto de la cadena exigida por EAC.

En equipos híbridos, comprueba qué GPU renderiza el juego y conserva una ruta de vídeo para el kernel normal. No cambies el MUX por rutina. Un nombre descriptivo como “Build time autogenerated kernel key” no basta para declarar inválido un módulo: revisa paquete, confianza del kernel y diagnóstico real.

Fuente para los paquetes específicos: [CachyOS EAC](https://wiki.cachyos.org/configuration/easy_anti_cheat/).

## 14. Flatpak y el servicio auxiliar de EAC

Si el launcher/juego funciona dentro de Flatpak u otro contenedor, revisa el apartado oficial dedicado al servicio EAC. Los parámetros correctos del kernel no sustituyen ese componente de comunicación con el sistema.

La página oficial enlaza el instalador siguiente. Descárgalo en una carpeta de trabajo nueva y continúa solo si la descarga finaliza correctamente:

```bash
curl --fail --location \
  https://modules-cdn.eac-prod.on.epicgames.com/service/linux_x64/easyanticheat_eos_setup \
  --output easyanticheat_eos_setup
chmod +x easyanticheat_eos_setup
sudo ./easyanticheat_eos_setup install standalone
```

Comprueba el dominio y los mecanismos de integridad que publique el proveedor. Registrar un hash local ayuda a identificar una descarga, pero no autentica su origen por sí solo. No reemplaces el instalador por un archivo de una web no relacionada.

Cuando corresponda retirarlo, el instalador oficial ofrece `uninstall standalone`. Revisa el uso por otros juegos antes de desinstalar un servicio compartido.

Este es un paso condicional: no ejecutes instaladores adicionales si la ruta nativa y el servicio del juego ya están correctamente gestionados. Fuente: [EAC, sección If using Flatpak](https://www.easy.ac/support/articles#linux-setup).

## 15. Firmas, kernels e initramfs

Trabaja con dos funciones distintas: tu arranque normal puede usar una clave local; la sesión EAC necesita la firma admitida de su proveedor. No agregues una segunda firma local a imágenes EAC que deban conservar únicamente su firma original.

En una ruta CachyOS, un ejemplo de comprobación es:

```bash
sudo sbverify --cert /usr/share/cachyos-eac/cachyos-eac-ca.crt \
  <IMAGEN_EAC_REAL>
sudo sbverify --list <IMAGEN_EAC_REAL>
```

Usa las rutas y certificados propios de la distribución correspondiente. No presupongas que todos los kernels admitidos deben llevar la CA de CachyOS.

Para generar un initramfs separado, utiliza la versión del kernel EAC instalado, no `uname -r` si estás ejecutando otro kernel. Verifica sus controladores y, si hay cifrado, los componentes de desbloqueo. Un initramfs que incorpora una clave de disco no debe copiarse a una ESP sin cifrar sin revisar su contenido y el diseño de seguridad.

Las firmas alteran los bytes de los archivos. Si tu cargador verifica hashes, actualízalos después de firmar. Si inscribiste un hash de la configuración en Limine, sigue sus hooks de reenrolamiento antes de reiniciar con una nueva configuración.

Los scripts de refirma automática deben dejar fuera los componentes que EAC exige conservar con firma de proveedor. `sbctl verify` no es una invitación a volver a firmar todo con la clave personal.

## 16. Cambiar claves solo cuando la ruta lo necesita

No todos los lectores necesitan esta etapa. Si la cadena firmada de tu distribución ya funciona, conserva su mecanismo. Si ya tienes una KEK local confiable puede existir una actualización autenticada que evite entrar en Setup Mode.

Cuando una adaptación requiere modificar PK/KEK/db, primero presenta el conjunto exacto y compara sus certificados con los actuales. Guarda los anteriores y confirma la recuperación de discos. No basta con revisar nombres: usa contenido o huellas verificables.

Con sbctl se puede exportar una propuesta sin escribirla en el firmware. Se debe hacer en una carpeta protegida porque escribe archivos de revisión:

```bash
sudo sbctl enroll-keys --export esl --microsoft --custom
```

La incorporación de certificados integrados del firmware depende del equipo y la ruta. En algunas placas ASUS y Gigabyte la documentación CachyOS advierte de duplicados con `--firmware-builtin`. En el caso de referencia de otra plataforma sí se utilizó esa opción. No generalices una orden de un fabricante a todos.

La propuesta debe incluir las CA necesarias para Windows y los dispositivos del equipo, además de la ruta EAC requerida. Si el conjunto exportado omite algún certificado necesario, resuélvelo antes de registrar. No uses un indicador de fuerza para saltarte advertencias de posible daño.

Fuentes: [sbctl](https://github.com/Foxboron/sbctl) y [consideraciones de CachyOS](https://wiki.cachyos.org/configuration/easy_anti_cheat/).

## 17. Setup Mode y registro desde Linux

Esta etapa es manual y depende del firmware. Algunos equipos permiten borrar únicamente PK para entrar en Setup Mode; otros tienen una operación explícita de configuración. Consulta el manual exacto y no conviertas “Delete All Keys” en una instrucción universal.

Mantén Secure Boot desactivado durante la preparación cuando la ruta así lo requiera. Conserva las demás bases y los certificados necesarios. Después vuelve a un Linux funcional y lee el estado real:

```bash
sudo sbctl status
F_EAC_GLOBAL=8be4df61-93ca-11d2-aa0d-00e098032b8c
for F_EAC_VAR in SecureBoot SetupMode AuditMode; do
  printf '%s=' "$F_EAC_VAR"
  od -An -j4 -tu1 \
    "/sys/firmware/efi/efivars/$F_EAC_VAR-$F_EAC_GLOBAL"
done
```

Una variable ausente o una lectura denegada necesita diagnóstico adicional. Para el registro no autenticado de la ruta sbctl, exige SetupMode=1; no lo deduzcas de una etiqueta visual del BIOS.

Aplica únicamente el conjunto ya revisado y autorizado, con las opciones apropiadas para la plataforma. Si Linux informa que KEK o db son inmutables, anota los atributos de esas variables, retira temporalmente `i` solo donde bloquee la operación y restáuralo incluso si hay fallo. No uses comodines contra todas las variables EFI.

Tras registrar, exporta otra vez y compara PK, KEK y db con la propuesta y con los certificados anteriores necesarios. Verifica SetupMode=0 y AuditMode=0. Si hay escritura parcial, inspecciona el resultado antes de reiniciar.

## 18. Activar y comprobar Secure Boot

Antes de activarlo, el cargador y los archivos que vas a usar deben estar firmados correctamente y su cadena debe estar confiada por el firmware. Mantén una recuperación disponible.

Activa el ajuste correspondiente sin restablecer claves por rutina. Algunos cambios de modo o de valores predeterminados pueden reponer certificados de fábrica; comprueba lo que ocurrió después del reinicio.

En la sesión protegida revisa:

```bash
cat /proc/cmdline
cat /sys/kernel/security/lockdown
cat /sys/kernel/security/lsm
sysctl kernel.kexec_load_disabled
cat /sys/module/module/parameters/sig_enforce
ls /sys/kernel/iommu_groups
```

Los valores esperados se contrastan con la política y herramientas de la distribución. En CachyOS, utiliza además `sudo eac-status`. En otras rutas, sigue las comprobaciones que publique EAC y tu distribución; no presentes el script de este repositorio como una certificación equivalente.

Comprueba medición del arranque y firma efectiva. Un parámetro visible, un certificado en una carpeta o una opción ON no prueban por sí solos el resultado completo.

## 19. Launcher oficial y prueba con una partida

Instala el launcher actual de Epic desde la fuente oficial admitida para Linux y su distribución. Inicia sesión en la interfaz del launcher y deja las credenciales fuera de archivos de diagnóstico o chats.

Instala o actualiza Fortnite y los componentes EAC de la ruta elegida. Comprueba espacio libre suficiente. No ejecutes el launcher o el juego como root.

Abre el juego, entra a una partida y registra el resultado. Comprueba la GPU de render y conserva los diagnósticos del mismo arranque. Abrir el launcher no demuestra que el anti-cheat ni la partida estén funcionando.

Si hay un error, anota su texto exacto, versión del kernel, distribución y ruta de arranque. Revisa primero el requisito concreto que falta; no desactives EAC ni simules requisitos para aparentar compatibilidad.

La página oficial de descarga enlazada por Epic es [Epic Games Launcher](https://launcher.epicgames.com/). Para incidencias de cuenta o del juego, usa el soporte correspondiente y no publiques tokens de sesión.

## 20. Limine como menú con EAC automático

Esta sección es opcional y corresponde a la ruta independiente CachyOS EAC. Haz funcionar primero su entrada directa desde el firmware. Una carga directa del UKI EAC local desde Limine no reproduce la sesión protegida.

Limine 12 documenta `efi_boot_entry`: selecciona una entrada EFI por nombre, establece BootNext y reinicia. Esa transición permite llegar al cargador verificado a través de un nuevo arranque.

Plantilla del menú:

```text
timeout: 5
quiet: no
default_entry: CachyOS EAC
remember_last_entry: no

/CachyOS EAC
comment: Arranque compatible con Fortnite
protocol: efi_boot_entry
entry: CachyOS EAC
```

Los ajustes van en la cabecera global y la entrada antes de los kernels alternativos. `entry` debe coincidir con una etiqueta EFI real, única e incluida en BootOrder. En el firmware, conserva Limine como primero si ese es el menú que quieres usar.

Mantén Windows y los kernels de respaldo. Al escoger EAC es normal observar un reinicio breve; una entrada que solo encadena ejecutables EFI no equivale a este protocolo.

Fuentes: [configuración Limine](https://github.com/limine-bootloader/limine/blob/v12.x/CONFIG.md) e [implementación](https://github.com/limine-bootloader/limine/blob/v12.x/common/protos/efi_boot_entry.c).

## 21. Entradas EFI y otros cargadores

Lee las entradas y su orden antes de cambiarlos:

```bash
sudo efibootmgr -v
```

Crear una entrada con `--create-only` no garantiza que quede dentro de BootOrder. Comprueba las dos cosas. Para el protocolo de Limine, su implementación busca el nombre dentro de ese orden.

Si preparas una entrada EAC secundaria, identifica la partición y disco reales de la ESP. No copies números Boot#### ni nombres de dispositivos de ejemplos de Internet.

No ejecutes `bootctl install` por rutina si quieres mantener Limine: puede cambiar el cargador principal y el archivo EFI de respaldo. Conserva las carpetas de Windows y cualquier otra instalación que use la ESP.

Para systemd-boot, rEFInd o GRUB, sigue la integración documentada de la distribución y respalda la configuración existente. La ruta experimental CachyOS con GRUB tiene condiciones distintas de un GRUB firmado nativo de Ubuntu o Fedora.

Un menú que enumera Windows todavía necesita una prueba real de su arranque. Conserva los números anteriores para recuperación y registra cualquier cambio de orden.

## 22. Actualizaciones y persistencia

La configuración debe mantenerse después de actualizar el kernel, sus módulos, el initramfs, el firmware o el cargador.

| Componente | Qué mantener |
| --- | --- |
| Kernel y GPU EAC | Versiones compatibles y firmas admitidas; evitar que una refirma local cambie la cadena. |
| Initramfs | Regenerado para la versión correcta con almacenamiento, cifrado y GPU necesarios. |
| Copias en la ESP | Publicadas solo después de generar y validar sus archivos. |
| Menú | Una regeneración no debe eliminar EAC, Windows o los kernels de respaldo. |
| Firmware | Después de cambios, volver a comprobar certificados y entradas. |

Usa preferentemente mecanismos oficiales. Si el diseño manual necesita un actualizador propio, documéntalo, prueba una regeneración real y evita que un hook invoque una herramienta inexistente.

En Limine puedes usar hooks soportados antes del que firma o enrola la configuración. Exige idempotencia: ejecutar dos veces no debe duplicar entradas. Comprueba hashes, firmas y conservación de Windows antes del siguiente reinicio.

Una instalación manual de un binario EFI extraído de un paquete no se mantiene automáticamente por el mero hecho de que el paquete exista en el repositorio. Registra su procedencia y su política de actualización.

## 23. Diagnóstico de problemas frecuentes

| Síntoma | Qué comprobar |
| --- | --- |
| Linux arranca solo con Secure Boot OFF | Firmas del cargador y kernel, contenido real de db y ruta seleccionada. |
| El BIOS permitió elegir un certificado pero sigue faltando | Exportar db y comparar contenido; la acción visual no es prueba de registro. |
| Falla kexec aunque se aplicó un sysctl | Verificar el parámetro desde el arranque y la entrada realmente iniciada. |
| EAC funciona desde F12 pero no desde el menú | Comprobar BootNext, etiqueta EFI, BootOrder y protocolo del cargador. |
| Mensaje de servicio EAC ausente en Flatpak | Revisar el apartado oficial del helper y su instalación. |
| Módulo NVIDIA rechazado | Origen, firma, versión del kernel, bibliotecas y política de la ruta EAC. |
| Un archivo EAC tiene una firma local extra | Restaurar el original del proveedor y corregir el hook que lo refirma. |
| No aparece EAC en el firmware | Verificar Boot#### y su inclusión en BootOrder. |
| Vuelve a pedir recuperación de Windows | Usar la recuperación guardada y revisar cambios de la cadena TPM; no borrar el TPM. |

Las incidencias del repositorio deben ocultar UUID, números de serie, direcciones privadas y secretos. No publiques volcados completos de claves, cuentas o registros de sesión del launcher.

## 24. Recuperación y reversión

Si un cambio de Secure Boot impide iniciar Linux, usa el firmware para desactivarlo temporalmente y selecciona un cargador o kernel de respaldo conocido. Conserva las bases de certificados hasta inspeccionar el problema.

Si falla el menú nuevo, una entrada EFI independiente puede permitir iniciar Linux o Windows desde el menú del firmware. Restaura configuraciones y binarios desde un respaldo coherente. No combines un hash de configuración inscrito con un archivo de otra revisión.

En rutas GRUB, restaura el drop-in previo y regenera la configuración. En Bazzite, usa el estado de argumentos y los mecanismos de despliegue documentados por el sistema. Retira únicamente lo que añadió esta configuración.

Si Windows pide recuperación de BitLocker, usa la clave guardada. No formatees su partición, no borres la ESP y no limpies el TPM para intentar omitir esa recuperación.

Restablecer claves de fábrica puede recuperar una cadena original y retirar las claves de Linux. Planifica ambas consecuencias antes de hacerlo. Una operación de restauración de firmware no se presenta como un arreglo inocuo o universal.

## 25. Lista final y nivel de evidencia

- [ ] Identificaste distribución, versión, CPU, GPU y firmware.
- [ ] Identificaste ESP, cargador, otros sistemas y cifrado.
- [ ] Conservaste respaldos y recuperación de disco.
- [ ] Elegiste la receta de tu instalación, no la de un nombre parecido.
- [ ] Verificaste kernel, módulos, firmas y confianza efectiva.
- [ ] Comprobaste Secure Boot, TPM, IOMMU, lockdown, kexec y BPF en la sesión EAC.
- [ ] Si cambiaste claves, comprobaste los certificados reales y la conservación de los necesarios.
- [ ] Probaste una partida y la GPU usada por el juego.
- [ ] Probaste Windows y un kernel de respaldo cuando existan.
- [ ] Probaste el recorrido automático real del menú, si lo configuraste.
- [ ] Probaste una regeneración de entradas y documentaste las actualizaciones.
- [ ] Separaste lo comprobado de lo pendiente de un reinicio físico.

Este proyecto recoge fuentes oficiales y un caso real de Omarchy/CachyOS EAC. Ese caso no valida todas las distribuciones o equipos. Las pruebas realizadas se detallan en el documento del caso y no se amplían por inferencia.

## 26. Usar el prompt de Codex

Abre Codex en el Linux destino, adjunta el PDF o indica esta guía y pega `prompts/codex-fortnite-linux.txt`.

El prompt empieza por inventario y respaldos, escoge la distribución real, verifica los requisitos actuales y pide una autorización específica antes de cambiar PK/KEK/db cuando ese cambio sea necesario. No presupone un fabricante ni transfiere secretos desde otro equipo.

Guarda el registro de progreso para continuar después de cada intervención del firmware. La contraseña local se introduce en la ventana de autenticación del sistema, no en el chat. El inicio de sesión de Epic se hace en su interfaz.

El objetivo del asistente es llegar a una prueba real conservando las rutas alternativas. Cuando se requiera una acción física, debe indicar el paso concreto y reanudar la verificación al volver.

## 27. Fuentes y mantenimiento de esta edición

Fuentes primarias consultadas el 2 de diciembre de 2026:

- [Epic: Fortnite en Linux](https://www.epicgames.com/help/c-34254770/c-38015632/can-i-play-fortnite-on-linux-a22610900).
- [Epic: anuncio de EAC Linux v2 y Fortnite](https://onlineservices.epicgames.com/news/eac-linux-v2-brings-fortnite-to-linux-in-beta).
- [Epic: requisitos técnicos de EAC Linux v2](https://onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2).
- [Easy Anti-Cheat: pasos por distribución y Flatpak](https://www.easy.ac/support/articles#linux-setup).
- [CachyOS: Easy Anti-Cheat](https://wiki.cachyos.org/configuration/easy_anti_cheat/).
- [CachyOS: eac-setup](https://github.com/CachyOS/CachyOS-Settings/blob/master/usr/bin/eac-setup).
- [CachyOS: repositorios](https://wiki.cachyos.org/features/optimized_repos/).
- [sbctl: documentación y código](https://github.com/Foxboron/sbctl).
- [Limine: opciones de configuración](https://github.com/limine-bootloader/limine/blob/v12.x/CONFIG.md).
- [Limine: efi_boot_entry](https://github.com/limine-bootloader/limine/blob/v12.x/common/protos/efi_boot_entry.c).
- [Linux: parámetros del kernel](https://www.kernel.org/doc/html/latest/admin-guide/kernel-parameters.html).
- [UEFI: especificaciones](https://uefi.org/specifications).

Antes de publicar una actualización, contrasta versiones y recetas, conserva los límites de la evidencia y vuelve a generar y revisar visualmente el PDF. El repositorio es una guía comunitaria independiente; no redefine qué acepta Epic.
