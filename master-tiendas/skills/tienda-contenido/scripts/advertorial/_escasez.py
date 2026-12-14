# -*- coding: utf-8 -*-
"""24-oct (pedido del usuario): los CTA de los advertoriales dejan de nombrar la oferta «2+1 gratis» y pasan a escasez
(«pocas unidades disponibles»); la hipótesis del usuario es que el 2+1 asusta porque suena caro. La oferta sigue viva en
la PDP (Kaching), solo sale del advertorial.

ESCASEZ se aplica DESPUÉS de OFERTA en build_adv_ar_ajo.construye (así un rebuild no vuelve a meter el 2+1) y este script
la aplica directo sobre las páginas vivas, con respaldo:
  python _escasez.py            → revisa las dos páginas vivas y dice qué cambiaría
  python _escasez.py --push     → respalda y sube adv-pared y adv-arterias-tapadas
"""
import io, json, os, re, sys, time, html
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))

ESCASEZ = [
 ('<span class="font-bold">Asegura tu 2+1 GRATIS</span> antes de que se termine.',
  '<span class="font-bold">Quedan pocas unidades disponibles</span> de este lote.'),
 ('Compra 2 y llévate 1 GRATIS + Envío Gratis + Garantía de 60 días',
  'Pocas unidades disponibles + Envío Gratis + Garantía de 60 días'),
 ('Compra 2 y llévate 1 GRATIS + Envío Gratis a todo México', 'Últimas unidades del lote + Envío Gratis a todo México'),
 ('QUIERO MI 2+1 GRATIS AHORA →', 'QUIERO EL MÍO ANTES DE QUE SE AGOTE →'),
 ('¡QUIERO MI 2+1 GRATIS AHORA!', '¡QUIERO EL MÍO ANTES DE QUE SE AGOTE!'),
 ('Bajo (2+1 gratis)', 'Bajo'),
 ('Oferta Especial Para Lectores de Este Artículo', 'Pide el Tuyo Antes de Que Se Agote'),
 ('alt="Marca1 2+1 gratis"', 'alt="Marca1 ajo envejecido 24 meses"'),
 ('Yo lo compré cuando no había promoción y ahora sale el 2+1 😤😂',
  'La primera vez que lo pedí ya estaba agotado y me tocó esperar 😤😂'),
 ('Toca abajo y pide tu oferta especial hoy mismo', 'Toca abajo y revisa si todavía quedan unidades'),
 ('Toca abajo y pide tu precio especial hoy mismo', 'Toca abajo y revisa si todavía quedan unidades'),
 ('Asegura tu 2+1 mientras puedas', 'Quedan pocas unidades disponibles'),
 ('aria-label="Quiero la oferta especial"', 'aria-label="Quiero el mío antes de que se agote"'),
 ('aria-label="Quiero mi 2+1 gratis"', 'aria-label="Quiero el mío antes de que se agote"'),
]
# lo que no puede quedar en el texto ni en los atributos después del cambio
SIN_OFERTA = ('2+1', '2 + 1', 'Compra 2', 'llévate 1', 'oferta especial', 'precio especial')
PAGINAS = {'adv-pared': 123456789012, 'adv-arterias-tapadas': 123456789012}


def aplica(h, estricto=False):
    """Reemplaza lo que esté; en estricto, cada literal tiene que aparecer al menos una vez en ALGUNA página (lo revisa main)."""
    usados = []
    for a, b in ESCASEZ:
        if a in h:
            h = h.replace(a, b); usados.append(a)
    return h, usados


def restos(h):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    vis = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return [x for x in SIN_OFERTA if x.lower() in vis.lower() or x in h]


def main():
    sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
    import _vs
    shop, tok = _vs.token()
    todos = set()
    nuevos = {}
    for handle, pid in PAGINAS.items():
        p = _vs.rest(shop, tok, 'pages/%d.json' % pid)['page']
        h, usados = aplica(p['body_html'])
        todos.update(usados)
        quedan = restos(h)
        print('%-22s %2d cambios · quedan: %s' % (handle, len(usados), quedan or 'nada'))
        if quedan:
            raise SystemExit('NO publico: quedan restos de la oferta en %s' % handle)
        nuevos[handle] = (p, h)
    sin_uso = [a for a, _ in ESCASEZ if a not in todos]
    if sin_uso:
        raise SystemExit('literales que no aparecen en ninguna página: %s' % sin_uso)
    if '--push' not in sys.argv:
        return
    os.makedirs(os.path.join(AQUI, 'build'), exist_ok=True)
    for handle, (p, h) in nuevos.items():
        io.open(os.path.join(AQUI, 'build', '_%s_antes_escasez_%s.json' % (handle, time.strftime('%Y-%m-%d_%H%M'))), 'w',
                encoding='utf-8').write(json.dumps(p, ensure_ascii=False))
        _vs.rest(shop, tok, 'pages/%d.json' % p['id'], {'page': {'id': p['id'], 'body_html': h}}, 'PUT')
        print('subida https://ejemplo.com' % handle)


if __name__ == '__main__':
    main()
