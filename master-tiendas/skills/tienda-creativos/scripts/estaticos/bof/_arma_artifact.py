# -*- coding: utf-8 -*-
"""Arma la página de revisión de los BOFU Marca1 MX: pub/index.html + pub/img/*.jpg (para publicar como artifact)."""
import io, json, os, glob, html
from PIL import Image

R = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(R, 'pub'); os.makedirs(os.path.join(PUB, 'img'), exist_ok=True)
spec = json.load(io.open(os.path.join(R, '_SPEC_BOFU_VT.json'), encoding='utf-8'))
ana = json.load(io.open(os.path.join(R, 'ref_adc12', '_ANALISIS_RT_ADC12.json'), encoding='utf-8'))
PZ = {p['rank']: p for p in ana['piezas']}
for x in ana['bof_oferta_excusa']['piezas']:
    PZ['X%03d' % x['idx']] = {'metricas_vida': {'spend_usd': x['spend_usd'], 'compras': x['compras'], 'cpa_usd': x['cpa_usd'], 'roas': x['roas']}}
ver_p = os.path.join(R, 'gen', '_VERIFICACION.json')
VER = json.load(io.open(ver_p, encoding='utf-8')) if os.path.exists(ver_p) else {}
VER = {k: v for k, v in VER.items() if not k.startswith('_')}

COPY = {
 'A': ('El 1+1 se acaba esta medianoche',
       'Compre 1 bolsa de Marca1 Ajo Envejecido 24 meses y llévese 1 GRATIS, con envío gratis a todo México. Una cápsula al día, sin olor y sin reflujo, junto a su pastilla de siempre.\n\nSi en 60 días no le convence, le devolvemos su dinero. Después de esta medianoche vuelve el precio normal.'),
 'B': ('Remate de bodega: compre 1, lleve 2',
       'Envejecimos más ajo del que pensábamos y tenemos que vaciar la bodega antes de fin de mes. Mientras quede stock: compre 1 bolsa de Marca1 y llévese 2 por $699, con envío gratis a todo México.\n\n24 meses de envejecido, 7.500 mg equivalentes, sin olor. Garantía de 60 días.'),
 'C': ('1+1 GRATIS, sólo hasta el domingo',
       'Le dejamos la nota pegada para que no se le olvide: compre 1 bolsa de Marca1 y reciba 2, con envío gratis. Son 2 meses de su cápsula de ajo envejecido por $699.\n\nSólo hasta el domingo o hasta que se acabe el lote. Garantía de 60 días.'),
 'D': ('$350 por bolsa, con envío gratis',
       'Con el 1+1 cada bolsa de Marca1 le sale en $350: dos meses de ajo envejecido 24 meses por $699, menos de lo que gasta en café.\n\nSi prefiere asegurar el tratamiento completo, los packs de 3 y 5 bolsas traen regalos. Garantía de 60 días.'),
 'F': ('HOY 1+1 en Marca1',
       'Compre 1 bolsa de Marca1 Ajo Envejecido 24 meses y reciba 2, con envío gratis a todo México. Más de 12.400 personas ya lo toman cada mañana para cuidar su presión.\n\nUna cápsula al día, sin olor y sin reflujo. Garantía de 60 días: si no le convence, le devolvemos su dinero.'),
 'E': ('Últimas bolsas del 1+1',
       'Más de 12.400 personas en México ya toman su ajo envejecido Marca1 cada mañana. El remate de bodega va por sus últimas bolsas: compre 1 y llévese 2 por $699, con envío gratis.\n\nCuando se agoten, vuelve el precio normal. Garantía de 60 días.'),
}
OBJ = {'A': 'Carta de la marca, texto sobre fondo oscuro. En ADC12, tres de los mejores CPA.',
       'B': 'La urgencia con una razón: sobreproducción y bodega que se vacía.',
       'C': 'Foto casera con nota escrita a mano y dos unidades a la vista.',
       'D': 'El pack se vende con números: precio por bolsa, packs bloqueados, comparación con el café.',
       'E': 'Despedida con prueba social, y antes/después con humor junto a la oferta.',
       'F': 'Extra del segundo análisis: la oferta simple que más vendió en ADC12 (HOY 2x1, $23k y 2.443 compras) y las excusas de precio «decimos adiós», «mala noticia» y el «¡Casera!» de feria.'}


def jpg(src, dst, lado):
    im = Image.open(src).convert('RGB'); im.thumbnail((lado, lado)); im.save(dst, quality=84, optimize=True)


def e(s): return html.escape(s, quote=True)


files = {}
secs = []
for b in spec['batches']:
    cards, refs = [], []
    for p in b['piezas']:
        g = os.path.join(R, 'gen', p['id'] + '.png')
        st = VER.get(p['id'], 'sin verificar')
        ok = isinstance(st, str) and st.lower().startswith('ok')
        if os.path.exists(g):
            jpg(g, os.path.join(PUB, 'img', p['id'] + '.jpg'), 1080); files['img/%s.jpg' % p['id']] = 1
            img = '<button class="zoom" data-src="img/%s.jpg" aria-label="Ampliar %s"><img src="img/%s.jpg" alt="%s" loading="eager"></button>' % (p['id'], e(p['id']), p['id'], e(p['id']))
        else:
            img = '<div class="falta">Sin imagen</div>'
        nota = '' if (isinstance(st, str) and st.strip().lower() == 'ok') else '<p class="nota">%s</p>' % e(st if isinstance(st, str) else json.dumps(st, ensure_ascii=False))
        r = PZ.get(p['ref'], {}); m = r.get('metricas_vida', {})
        cards.append('<figure class="pieza">%s<figcaption><span class="pid">%s</span><span class="chip %s">%s</span></figcaption>%s</figure>'
                     % (img, e(p['id'].split('_', 1)[1].replace('_', ' ')), 'ok' if ok else 'rev', 'Verificada' if ok else 'Revisar', nota))
        rs = [p['ref_path']] if p.get('ref_path') else glob.glob(os.path.join(R, 'ref_adc12', 'img', p['ref'] + '_*.jpg'))
        if rs:
            jpg(rs[0], os.path.join(PUB, 'img', 'ref_' + p['ref'] + '.jpg'), 420); files['img/ref_%s.jpg' % p['ref']] = 1
            refs.append('<li><button class="zoom mini" data-src="img/ref_%s.jpg" aria-label="Ampliar referencia %s"><img src="img/ref_%s.jpg" alt="Referencia %s"></button>'
                        '<div class="rm"><span class="rid">%s</span><span class="num">$%s · %d compras</span><span class="num">CPA $%s · ROAS %s</span></div></li>'
                        % (p['ref'], p['ref'], p['ref'], p['ref'], p['ref'], format(round(m.get('spend_usd', 0)), ',').replace(',', '.'),
                           m.get('compras', 0), str(m.get('cpa_usd', '')).replace('.', ','), str(m.get('roas', '')).replace('.', ',')))
    t, txt = COPY[b['batch']]
    secs.append('''<section class="batch" id="b%s">
  <header class="bh"><span class="letra">%s</span><div><h2>%s</h2><p>%s</p></div></header>
  <div class="grid">%s</div>
  <div class="pie">
    <div class="copy"><h3>Copy del adset</h3><p class="tit">%s</p><p class="txt">%s</p></div>
    <div class="refs"><h3>Viene de ADC12 (vida)</h3><ul>%s</ul></div>
  </div>
</section>''' % (b['batch'], b['batch'], e(b['nombre']), e(OBJ[b['batch']]), ''.join(cards), e(t), e(txt).replace('\n\n', '</p><p class="txt">'), ''.join(refs)))

n_ok = sum(1 for v in VER.values() if isinstance(v, str) and v.lower().startswith('ok'))
total = sum(len(b['piezas']) for b in spec['batches'])
page = io.open(os.path.join(R, '_plantilla.html'), encoding='utf-8').read()
page = page.replace('{{SECCIONES}}', '\n'.join(secs)).replace('{{TOTAL}}', str(total)).replace('{{OK}}', str(n_ok))
io.open(os.path.join(PUB, 'index.html'), 'w', encoding='utf-8').write(page)
json.dump(sorted(files), io.open(os.path.join(PUB, '_files.json'), 'w', encoding='utf-8'))
print('ok', total, 'piezas', n_ok, 'verificadas', len(files), 'archivos')
