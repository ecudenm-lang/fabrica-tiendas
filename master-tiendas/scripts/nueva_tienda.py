"""Crea la carpeta de una tienda nueva desde plantillas/tienda/.

    python nueva_tienda.py <slug> --nombre "Mi Marca" --ref https://ejemplo.com

Deja tiendas/<slug>/ con LEEME, FICHA, DIARIO, ESTADO.json, marca.json, CHECKLIST_HUMANO y las carpetas de cada fase.
No pisa nada: si la carpeta ya existe, se detiene.
"""
import argparse, datetime, json, re, shutil, sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
PLANTILLA = PLUGIN / 'plantillas' / 'tienda'
TIENDAS = PLUGIN.parent / 'tiendas'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--nombre', default='')
    ap.add_argument('--ref', default='—')
    a = ap.parse_args()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.slug):
        sys.exit('slug inválido: solo minúsculas, números y guiones')
    destino = TIENDAS / a.slug
    if destino.exists():
        sys.exit('ya existe: %s (no se toca)' % destino)

    shutil.copytree(PLANTILLA, destino)
    vals = {'{{SLUG}}': a.slug, '{{NOMBRE}}': a.nombre or a.slug,
            '{{FECHA}}': datetime.date.today().isoformat(), '{{REF}}': a.ref}
    for f in destino.rglob('*'):
        if f.is_file() and f.suffix in ('.md', '.json'):
            t = f.read_text(encoding='utf-8')
            for k, v in vals.items():
                t = t.replace(k, v)
            f.write_text(t, encoding='utf-8')

    m = json.loads((destino / 'marca.json').read_text(encoding='utf-8'))
    m['marca']['slug'] = a.slug
    m['marca']['nombre'] = a.nombre or a.slug
    m['shopify']['creds'] = '~/shopify_data/%s/creds.json' % a.slug
    (destino / 'marca.json').write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding='utf-8')
    json.loads((destino / 'ESTADO.json').read_text(encoding='utf-8'))  # que quede JSON válido

    for d in ('lanzamientos', 'entregables/videos', 'entregables/marca', 'entregables/fotos',
              'ref', 'shopify', 'marca/redes', 'research/ads', 'creativos'):
        (destino / d).mkdir(parents=True, exist_ok=True)
    print('creada:', destino)


if __name__ == '__main__':
    main()
