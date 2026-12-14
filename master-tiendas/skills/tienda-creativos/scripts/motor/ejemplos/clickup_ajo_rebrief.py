# -*- coding: utf-8 -*-
"""Re-apunta el link de «Brief» de las 110 tareas del ajo a los briefs de PRODUCCION.

POR QUE HACE FALTA
  La primera version de los Docs era una ficha de analisis; se reemplazo por el brief de
  produccion de `metodo/04`, y las fichas se fueron a la papelera. Eso dejo las 110 tareas
  apuntando a Docs borrados: un link muerto es peor que ningun link, porque quien lo abre
  cree que el brief no existe.

A QUE APUNTA AHORA
  · el BATCH 1, al Doc nativo ya subido;
  · los otros 21, a la CARPETA de Drive de su grupo, nombrando el fichero exacto. Los .md
    estan en el espejo `_DRIVE_SUBIR`, asi que en cuanto se arrastren aparecen ahi con ese
    nombre. Se apunta a algo que existe o que va a existir por el arrastre pendiente, nunca
    a un id inventado.

  Si mas adelante se suben los 21 como Doc nativo, basta anadir su id a `DOCS` y volver a
  correr: el script REEMPLAZA el bloque, no lo duplica.
"""
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

API = 'https://api.clickup.com/api/v2'
RAIZ = r'D:\CarpetaAnterior\motor-creativos-dtc'
IDS = os.path.join(RAIZ, '_clickup_ajo_ids.json')
MANIFIESTO = r'D:\videos\_manifiesto_batches.json'

# Docs nativos. Los 22 estan subidos, asi que ningun link va ya a carpeta.
DOCS = {
 '1': '1griPIIoGz3F4XvCd9hCy8l-9FXtDI9q-3Wp1v1SahjM',
 '2': '1V7ds5igQcHB5dMnS2w5vfz1NvcH6JDiuGO6-rU5DA1I',
 '3': '1gRKkOYlzSOiwqoR-3m45vtORynWmHA0ElmaJZERk__g',
 '4': '1DqXUrTqhoPK3iFyWervqaMkxWCaFAzKArV3vMoEbbLo',
 '5': '1lN2YhqfVdXi5ir22QoKs3hHjRat_wPgNalCJZj2yifg',
 '6': '15Ad0I29ngDU26lxbrmjQRwO5v5QO74p2HXE6DoLfFXk',
 '7': '1Hs-e9vgoCIQp-C1YfJHZhjRLPyIHOYwlo7DO9PvJ9Ng',
 '8': '1okPf80d2HVIUKyIvS0KyqIafB8TYXwo0x7KkeD8c_Rw',
 '9': '1dXKnhUJjfKZYYEGWnIrBxznDEcJ_pPMbWENCeIxl8Qg',
 '10': '1YaOZG8jq_YCp2aPxx97c96WsviYj5ol52IbEgkvq_0k',
 '11': '1hgTWZr6bfoFkrzHxMHn8QHSTVU0qc5CLu3O-PZd3olw',
 '12': '1Qf40Wti6K_fVxO3SehJBOng27W8luPvrwW5Ur0mS7NU',
 '13': '1PdMUK2vyRbTbeLec6pRtSHV3DjXKyTZUmE9eMZm0JII',
 '14': '16ftN1MVHDKfqhb5zz1gXB5mC60m1Se1YyvH1w6gFOro',
 '15': '1sxemCYP52X8ZWhnNOAb7w67B0ffRNz8fMLkzrCiQy_E',
 '16': '1-T1f8cr3uTlM3TRbbMBwMO7CQL7QPr76ZNrDrtxre8U',
 '17': '1pqYaiKsTt9x7kLdZSPu908ILdHqvepm8nbLIt-1dEF8',
 '18': '1JxEmA38bFY7FQy3NAUUbZbHQ8_2_RmO5KqyGTycCBBw',
 '19': '1LuKvfcrxpNH97r891qLBbChujcwq_QtcfG3x2Wq2VDo',
 '20': '1RnhZNBedaYkjLdlrMF_3f-Pn5avBp6gy6cMENMYzWmc',
 '21': '1d4j9n16LnQeTme8hv0inQCS_Ei18HMENuNeKhxmy-pg',
 '22': '1hXXMlH7mN0vTve8iGxDW0WN5zUTf_HbmV8CBaLD6Pcc',
}
# El anexo tambien es Doc nativo, y es UNO para los 22.
ANEXO = '1Krb6xBEwrXLtcq_cAinCBnwUx3kgqRGfW0EFxcXTpjk'
CARPETA = {
 'C_viejo': ('10hOGq8-a1TVDXRIbpQrlq-VrgZ5NzZW7', '1 - C - BATCH 1-4'),
 'H':       ('1r9XdouIMePHA0vRZx2Gtojt_98t6kbvM', '2 - H - BATCH 5-8'),
 'B':       ('1dvNyFQ1TuxrqYIsacKe2vQmGCPJDCwUt', '3 - B - BATCH 9-12'),
 'G':       ('1Uukuys3UKo1br7D2OAjVTd7hgQ4dsaVs', '4 - G - BATCH 13-16'),
 'C_v2':    ('1jv_FllKQLYeftT0LomILGoknqRr3jUB6', '5 - C v2 - BATCH 17-22'),
}


def token():
    return os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía del .env de motor-creativos-dtc


TOK = token()
CAB = {'Authorization': TOK, 'Content-Type': 'application/json'}


def pide(path, payload=None, metodo='GET'):
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(API + path, data=data, method=metodo, headers=CAB)
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 502, 503) and i < 3:
                time.sleep(4 * (i + 1)); continue
            raise SystemExit('FALLO %s %s\n%s' % (metodo, path, cuerpo[:400]))
    raise SystemExit('sin reintentos en %s' % path)


def grupo(b):
    if b['nuevo']:
        return 'C_v2'
    return 'C_viejo' if b['avatar'] == 'C' else b['avatar']


def bloque(b):
    k = str(b['batch'])
    fich = 'BRIEF_%02d_%s.md' % (b['batch'], b['angulo'])
    gid, gnom = CARPETA[grupo(b)]
    L = []
    L.append('**Brief de produccion (metodo/04):**')
    if k in DOCS:
        L.append('https://ejemplo.com' % DOCS[k])
    else:
        L.append('`%s` en la carpeta **%s** de Drive: '
                 'https://ejemplo.com' % (fich, gnom, gid))
    L.append('')
    L.append('Lleva la ficha estrategica con el arco troncal y las reglas de compliance, la '
             'produccion base, y por cada uno de los 4 anuncios: Meta, script verbatim (el '
             'texto que va DENTRO de la pieza), storyboard de 8 columnas con paridad '
             'emocional, arco, direccion de arte y **los prompts de generacion, que son los '
             'reales sacados del `_hf_*.py` que produjo la pieza**.')
    L.append('')
    L.append('**Anexo tecnico** (cascarones de prompt por formato y bloques inmutables, uno '
             'para los 22): https://ejemplo.com' % ANEXO)
    return '\n'.join(L)


def main():
    s = json.load(io.open(IDS, encoding='utf-8'))
    m = {str(b['batch']): b for b in json.load(io.open(MANIFIESTO, encoding='utf-8'))}
    ensayo = not os.environ.get('TIRAR')
    print('RE-APUNTANDO el brief de %d batches%s'
          % (len(s), '  [ENSAYO]' if ensayo else ''))
    n = 0
    for k in sorted(s, key=int):
        nuevo = bloque(m[k])
        for tid in [s[k]['id']] + list(s[k]['subs'].values()):
            t = pide('/task/%s?include_markdown_description=true' % tid)
            desc = t.get('markdown_description') or ''
            # fuera el bloque viejo de «Brief:» (apuntaba a un Doc en la papelera)
            limpio = re.sub(r'\n*\*\*Brief[^\n]*\n?(?:(?!\n#|\n\*\*)[^\n]*\n?)*', '\n',
                            desc).rstrip()
            # y la linea del anexo aparte: el regex de arriba NO se la lleva, porque para
            # al llegar a una linea que empieza por `**` y esa lo hace. Sin esto se
            # acumulaba una copia de la linea por cada pasada del script.
            limpio = re.sub(r'\n*\*\*Anexo tecnico\*\*[^\n]*\n?', '\n', limpio).rstrip()
            final = limpio + '\n\n' + nuevo + '\n'
            if not ensayo:
                pide('/task/%s' % tid, {'markdown_description': final}, 'PUT')
            n += 1
        print('  BATCH %-3s  5 tareas  %s' % (k, 'Doc' if k in DOCS else 'carpeta'))
    print('')
    print('%d tareas %s' % (n, 'actualizadas' if not ensayo else 'a actualizar'))
    if ensayo:
        print('ensayo. Para escribir:  TIRAR=1 python -u clickup_ajo_rebrief.py')


if __name__ == '__main__':
    main()
