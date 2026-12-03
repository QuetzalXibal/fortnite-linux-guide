#!/usr/bin/env bash
# Lectura local: no instala, descarga, cambia archivos ni escribe variables EFI.
set -u

section() { printf '\n%s\n' "$1"; }
read_value() {
  local label=$1 path=$2 value
  if [[ -r "$path" ]]; then
    value=$(cat -- "$path" 2>/dev/null) || value="NO DISPONIBLE"
    printf '%s: %s\n' "$label" "$value"
  else
    printf '%s: NO DISPONIBLE (ausente o sin permiso de lectura)\n' "$label"
  fi
}

printf 'Fortnite en Linux | diagnóstico preliminar de lectura\n'
printf 'Este informe no certifica compatibilidad ni envía datos a Internet.\n'
section 'Sistema'
if [[ -r /etc/os-release ]]; then
  awk -F= '$1 == "PRETTY_NAME" {print $0}' /etc/os-release
fi
printf 'Kernel: %s\n' "$(uname -r)"

section 'Firmware UEFI'
if [[ -d /sys/firmware/efi ]]; then
  printf 'Arranque UEFI: sí\n'
  f_eac_global=8be4df61-93ca-11d2-aa0d-00e098032b8c
  for f_eac_var in SecureBoot SetupMode AuditMode; do
    f_eac_path="/sys/firmware/efi/efivars/$f_eac_var-$f_eac_global"
    if [[ -r "$f_eac_path" ]]; then
      f_eac_value=$(od -An -j4 -N1 -tu1 "$f_eac_path" 2>/dev/null)
      printf '%s: %s\n' "$f_eac_var" "${f_eac_value// /}"
    else
      printf '%s: NO DISPONIBLE\n' "$f_eac_var"
    fi
  done
else
  printf 'Arranque UEFI: no detectado\n'
fi

section 'Valores efectivos del kernel'
read_value 'TPM, versión mayor' /sys/class/tpm/tpm0/tpm_version_major
read_value 'Lockdown' /sys/kernel/security/lockdown
read_value 'LSM' /sys/kernel/security/lsm
read_value 'kexec_load_disabled' /proc/sys/kernel/kexec_load_disabled
read_value 'module.sig_enforce' /sys/module/module/parameters/sig_enforce
if [[ -r /sys/kernel/iommu_groups ]]; then
  f_eac_groups=$(find /sys/kernel/iommu_groups -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)
  printf 'Grupos IOMMU visibles: %s\n' "${f_eac_groups// /}"
else
  printf 'Grupos IOMMU: NO DISPONIBLE\n'
fi

section 'Siguiente comprobación'
printf 'Contrasta estos valores con la ruta oficial de tu distribución.\n'
printf 'No se revisan aquí las firmas ni la medición TPM completa.\n'
printf 'Revisa los datos antes de compartir el informe en un issue público.\n'
