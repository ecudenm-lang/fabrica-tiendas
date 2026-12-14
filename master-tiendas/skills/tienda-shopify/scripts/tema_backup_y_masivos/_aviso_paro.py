# -*- coding: utf-8 -*-
"""12-nov: aviso del PARO DE CAMIONEROS en Marca2 CL, SOLO en (pedido del usuario):
  1) la respuesta «Envíos y Entrega» de las PDP (todas las plantillas que tienen la respuesta nueva de _quita_plazos)
  2) la política de envíos (recuadro arriba + línea en «4. Plazos de Entrega»)
  python _aviso_paro.py pon [--seco]    → agrega el aviso
  python _aviso_paro.py quita [--seco]  → lo saca (lo llama _restaura.py antes de devolver los plazos)
"""
import sys, io, os, re, json, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, 'backup_20261112_155629')
modo = sys.argv[1]; assert modo in ('pon', 'quita'); SECO = '--seco' in sys.argv
AVISO = ('<p><strong>📦 Aviso:</strong> por el paro de camioneros en Chile, algunos despachos pueden tardar unos días más '
         'de lo habitual. Tu pedido sale igual y te avisamos por correo apenas esté en camino.</p>')
ANCLA = '<p>Envío gratis a todo Chile, de Arica a Punta Arenas.'
POL_ARRIBA = ('<div data-aviso-paro style="border:1px solid #e0b252;background:#fff8e6;border-radius:8px;padding:12px 14px;margin:12px 0">'
              '<p><strong>📦 Aviso importante — paro de camioneros:</strong> el paro de camioneros que está afectando a Chile está '
              'generando retrasos en los transportistas. Seguimos preparando y despachando todos los pedidos, pero la entrega '
              'puede tardar algunos días más de lo habitual. Te avisamos por correo, con tu número de seguimiento, apenas tu '
              'pedido esté en camino.</p></div>')
POL_SEC4 = ('<p data-aviso-paro><strong>Mientras dure el paro de camioneros</strong>, los plazos de los transportistas pueden '
            'extenderse más allá de lo indicado.</p>')
shop, tok = _cl.token()
main = next(t for t in _cl.rest(shop, tok, 'themes.json')['themes'] if t['role'] == 'main')
man = json.load(io.open(os.path.join(B, 'MANIFIESTO.json'), encoding='utf-8'))
cuenta = 0


def tx(s):
    global cuenta
    if not isinstance(s, str) or ANCLA not in s:
        return s
    if modo == 'pon' and AVISO not in s:
        cuenta += 1; return s.replace(ANCLA, AVISO + ANCLA, 1)
    if modo == 'quita' and AVISO in s:
        cuenta += 1; return s.replace(AVISO, '')
    return s


def camina(x):
    if isinstance(x, dict):
        return {k: camina(v) for k, v in x.items()}
    if isinstance(x, list):
        return [camina(v) for v in x]
    return tx(x)


# 1) FAQ de las PDP
for k in [k for k in man['archivos'] if k.startswith('templates/product.')]:
    v = _cl.asset(shop, tok, k, tema=main['id'])
    m = re.match(r'\s*/\*.*?\*/\s*', v, re.S); cab = m.group(0) if m else ''
    n0 = cuenta; obj = camina(json.loads(v[len(cab):]))
    if cuenta == n0:
        continue
    print('  %s %s (%d)' % ('+' if modo == 'pon' else '-', k, cuenta - n0))
    if not SECO:
        _cl.asset(shop, tok, k, cab + json.dumps(obj, ensure_ascii=False, indent=2), tema=main['id']); time.sleep(0.6)

# 2) política de envíos
pol = next(p for p in _cl.gql(shop, tok, '{shop{shopPolicies{type body}}}')['data']['shop']['shopPolicies'] if p['type'] == 'SHIPPING_POLICY')
b = pol['body']
if modo == 'pon' and 'data-aviso-paro' not in b:
    b = re.sub(r'(<hr[^>]*>)', POL_ARRIBA + r'\1', b, count=1)                      # tras la fecha de actualización
    b = re.sub(r'(<h3[^>]*>4\. Plazos de Entrega</h3>\s*<p[^>]*>.*?</p>)', r'\1' + POL_SEC4, b, count=1, flags=re.S)
    assert b.count('data-aviso-paro') == 2, 'no encontré dónde poner el aviso en la política'
elif modo == 'quita':
    b = re.sub(r'<div data-aviso-paro.*?</div>', '', b, flags=re.S)
    b = re.sub(r'<p data-aviso-paro>.*?</p>', '', b, flags=re.S)
if b != pol['body']:
    print('  %s política de envíos' % ('+' if modo == 'pon' else '-'))
    if not SECO:
        r = _cl.gql(shop, tok, 'mutation($p:ShopPolicyInput!){shopPolicyUpdate(shopPolicy:$p){shopPolicy{type} userErrors{field message}}}',
                    {'p': {'type': 'SHIPPING_POLICY', 'body': b}})
        e = r.get('errors') or r['data']['shopPolicyUpdate']['userErrors']
        assert not e, e
print('%s · %d respuestas FAQ%s' % (modo, cuenta, ' [seco]' if SECO else ''))
