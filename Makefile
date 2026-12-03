.PHONY: pdf check

PYTHON ?= python3

pdf:
	$(PYTHON) tools/build_pdf.py

check:
	bash -n scripts/diagnostico.sh
	$(PYTHON) -m py_compile tools/build_pdf.py scripts/verificar-db.py
