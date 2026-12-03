#!/usr/bin/env python3
"""Compare public X509 certificates with a temporary sbctl DB export."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def certificate_der(path):
    for form in ('PEM', 'DER'):
        result = subprocess.run(
            ['openssl', 'x509', '-inform', form, '-in', str(path), '-outform', 'DER'],
            capture_output=True,
        )
        if result.returncode == 0:
            return result.stdout
    raise ValueError(f'No es un certificado X509 PEM/DER válido: {path.name}')


def main():
    parser = argparse.ArgumentParser(
        description='Compara certificados públicos con db; no escribe claves del firmware.'
    )
    parser.add_argument('--certificate', action='append', required=True,
                        type=Path, help='Certificado público PEM/DER; repetible.')
    args = parser.parse_args()
    if not shutil.which('sbctl') or not shutil.which('openssl'):
        parser.exit(2, 'Necesita sbctl y openssl ya instalados; no se instala nada.\n')
    try:
        expected = [(p.name, certificate_der(p)) for p in args.certificate]
        with tempfile.TemporaryDirectory(prefix='fortnite-db-check-') as folder:
            destination = Path(folder)/'keys'
            result = subprocess.run(
                ['sbctl', '--disable-landlock', 'export-enrolled-keys',
                 '--dir', str(destination)], capture_output=True, text=True,
            )
            if result.returncode:
                parser.exit(2, 'No se pudo leer db. Revisa permisos y herramientas locales.\n')
            actual = [p.read_bytes() for p in (destination/'DB').glob('*.der')]
            matches = []
            for name, data in expected:
                found = data in actual
                matches.append(found)
                print(f'{name}: {"PRESENTE" if found else "NO ENCONTRADO"}')
            print('Comparación X509 de db; no certifica la sesión EAC completa.')
            return 0 if all(matches) else 1
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
