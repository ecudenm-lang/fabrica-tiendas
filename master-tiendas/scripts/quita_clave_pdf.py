# -*- coding: utf-8 -*-
"""Saca la clave de un PDF tuyo (estado de cuenta, cartola) y guarda una copia sin clave al lado.
La clave se escribe en la terminal sin que se vea y no se guarda en ningún lado.
Uso: python quita_clave_pdf.py "C:\\ruta\\al\\archivo.pdf"
Sale: el mismo nombre terminado en _sin_clave.pdf (el original no se toca)."""
import getpass, os, sys
import pymupdf

if len(sys.argv) < 2:
    sys.exit('Uso: python quita_clave_pdf.py "ruta\\archivo.pdf"')
ruta = sys.argv[1].strip('"')
doc = pymupdf.open(ruta)
if not doc.needs_pass:
    sys.exit('Este PDF no tiene clave de apertura: ya lo puedes subir tal cual.')
for intento in range(3):
    if doc.authenticate(getpass.getpass('Clave del PDF (no se ve al escribir): ')):
        break
    print('Clave incorrecta.')
else:
    sys.exit('No se pudo abrir con esa clave.')
salida = os.path.splitext(ruta)[0] + '_sin_clave.pdf'
doc.save(salida, encryption=pymupdf.PDF_ENCRYPT_NONE, garbage=0)
print('Listo:', salida)
