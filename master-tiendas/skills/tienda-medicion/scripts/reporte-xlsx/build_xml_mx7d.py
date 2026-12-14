# -*- coding: utf-8 -*-
"""
Growth Guide MX 7 dias · POR ADSET · via CIRUGIA XML (metodo probado de build_xml.py).
Parte del master original (Downloads) y SOLO reemplaza filas de datos; el resto del
zip se re-empaqueta byte-identico -> estilos, desplegables y formato quedan INTACTOS.
"""
import json, os, re, sys, zipfile, shutil
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
import bz_knowledge as K

BASE = os.path.dirname(os.path.abspath(__file__))
SRC  = r"C:/Users/<usuario>/Downloads/MARCA2 CHILE - Growth Guide '26.xlsx"
OUT  = os.environ.get('GG_OUT') or os.path.join(BASE, 'MARCA3 - Growth Guide MX 7dias.xlsx')
WORK = os.path.join(BASE, '_xmlbuild_mx7d')

def load(fn): return json.load(open(os.path.join(BASE, fn), encoding='utf-8'))
ads    = load('_mx_ads_7d.json')
ADSETS = load('_mx_adsets_7d.json')

def fmt(n, dec=2): return ('%.*f' % (dec, n)).replace('.', ',')
def money(n): return '$' + fmt(n)
NA = {'Not available', None, ''}

# ---------------- rango de fechas real ----------------
MESES = {'enero':1,'febrero':2,'marzo':3,'abril':4,'mayo':5,'junio':6,'julio':7,
         'agosto':8,'septiembre':9,'setiembre':9,'octubre':10,'noviembre':11,'diciembre':12}
def parse_es(d):
    if not d: return None
    m = re.search(r'(\d{1,2})\s+de\s+([a-záéíóú]+)', str(d).lower())
    return (MESES.get(m.group(2), 0), int(m.group(1))) if m else None
def dm(t): return '%d/%d' % (t[1], t[0]) if t else '?'
_st = [parse_es(a.get('date_start')) for a in ads if parse_es(a.get('date_start'))]
_sp = [parse_es(a.get('date_stop'))  for a in ads if parse_es(a.get('date_stop'))]
RANGO = '(Análisis 7 días %s–%s)' % (dm(min(_st)) if _st else '?', dm(max(_sp)) if _sp else '?')

# ---------------- clasificacion (fallbacks del builder por-adset) ----------------
AVATAR_FULL = {
 'A1 Preventivo':'Avatar 1: PREVENTIVO — sano con diabetes en la familia, quiere prevenir',
 'A2 Prediabetico':'Avatar 2: PREDIABÉTICO — azúcar en el límite, ventana abierta para revertir',
 'A3 Recien Dx':'Avatar 3: RECIÉN DIAGNOSTICADO — shock y culpa, busca qué hacer',
 'A4 Diabetes T2':'Avatar 4: DIABÉTICO TIPO 2 — años con metformina, azúcar aún alta, harto de la pastilla',
}
def avatar_full(nm): return AVATAR_FULL.get(K.avatar(nm), AVATAR_FULL['A4 Diabetes T2'])
def aware2(nm):
    n = nm.strip()
    if n.startswith('AN'):  return 'Most Aware'
    if n.startswith('SO1'): return 'Solution Aware'
    return K.aware(nm)
def ad_format2(nm):
    n = nm.strip()
    if n.startswith('AN'): return '🖼️ Static'
    return K.ad_format(nm)
def batch2(nm):
    n = nm.strip()
    if n.startswith('hf_'):
        u = K.hf_uuid(n)[:8]; return K.uuid2sub.get(u, 'B18')
    if n.startswith('AN'):  return 'AN'
    if n.startswith('SO1'): return 'SO1'
    return K.batch(nm)
AN_MSG = {
 'ozempic':("Imagen most-aware 'Ozempic natural': alternativa sin agujas ni receta; el hígado dispara el azúcar y la metformina no llega. Ceilán+MCT.","Aspiración / bolsillo"),
 'metformina':("Imagen most-aware: alternativa/complemento a la metformina sin sus efectos (baño, náuseas). Ceilán+MCT.","Hartazgo de la pastilla"),
 'higado':("Imagen most-aware: de noche el hígado libera azúcar y amaneces alto; Ceilán+MCT cierra la llave.","Mecanismo hígado"),
 'hígado':("Imagen most-aware: de noche el hígado libera azúcar y amaneces alto; Ceilán+MCT cierra la llave.","Mecanismo hígado"),
 'dano':("Imagen most-aware: evita el daño (pies, riñones, vista) del azúcar alta a tiempo. Ceilán+MCT.","Miedo a complicaciones"),
 'daño':("Imagen most-aware: evita el daño (pies, riñones, vista) del azúcar alta a tiempo. Ceilán+MCT.","Miedo a complicaciones"),
 'senales':("Imagen most-aware: las señales tempranas del azúcar descontrolada. Ceilán+MCT.","Señales / alarma"),
 'señales':("Imagen most-aware: las señales tempranas del azúcar descontrolada. Ceilán+MCT.","Señales / alarma"),
 'esposa':("Imagen most-aware: recupera a tu ser querido de la diabetes. Ceilán+MCT en 60 días.","Amor / cuidado"),
}
def resolve2(nm):
    n = nm.strip()
    if n.startswith('hf_'):
        u = K.hf_uuid(n)[:8]
        if u in K.uuid2msg: return (K.uuid2sub[u] + ' · ' + K.uuid2msg[u], K.uuid2emo[u])
    msg, emo = K.resolve(nm)
    if emo == '—' or msg == nm:
        if n.startswith('AN'):
            parts = [p.strip() for p in n.split('|')]
            angle = parts[1].lower() if len(parts) > 1 else ''
            return AN_MSG.get(angle, ('Imagen most-aware (%s): oferta directa a la PDP.' % angle, 'Directo / oferta'))
        if n.startswith('SO1'):
            return ('Video Solución (SO1): la metformina personificada; el apoyo Ceilán+MCT trabaja sobre la causa (hígado que suelta azúcar de noche).', 'Solución / mecanismo')
    return msg, emo
def desire_list(nm):
    n = nm.strip()
    if n.startswith('AN'):
        low = n.lower()
        if 'ozempic' in low: return 'Quiero una alternativa natural tipo Ozempic, sin agujas ni receta'
        if 'metformina' in low: return 'Quiero dejar la metformina o al menos sus efectos secundarios (baño, náuseas)'
        if 'dano' in low or 'daño' in low: return 'Quiero evitar terminar en diálisis, amputación o ceguera'
        if 'higado' in low or 'hígado' in low: return 'Quiero entender por qué mi azúcar no baja aunque me cuido'
        if 'esposa' in low: return 'Quiero recuperar a mi ser querido de la diabetes'
        if 'senales' in low or 'señales' in low: return 'Quiero entender por qué mi azúcar no baja aunque me cuido'
        return 'Quiero controlar mi diabetes sin depender solo de la pastilla'
    if n.startswith('SO1'): return 'Quiero dejar la metformina o al menos sus efectos secundarios (baño, náuseas)'
    if n.startswith(('B7','B6','B8')): return 'Quiero una alternativa natural tipo Ozempic, sin agujas ni receta'
    if n.startswith('B9'): return 'Quiero la canela correcta (Ceilán, no Cassia) que sí funcione'
    if n.startswith(('B2','B18','hf_')): return 'Quiero evitar terminar en diálisis, amputación o ceguera'
    if n.startswith('B3'): return 'No es mi culpa: quiero saber qué me falta para que baje'
    if n.startswith(('V4','pr1','PR1','song','SONG')): return 'Quiero recuperar a mi ser querido de la diabetes'
    if n.startswith('AV1'): return 'Quiero prevenir la diabetes que hay en mi familia'
    if n.startswith('AV2'): return 'Quiero revertir mi prediabetes mientras estoy a tiempo'
    if n.startswith('AV3'): return 'Me acaban de diagnosticar y no sé qué hacer'
    if n[:2] in ('U1','U2','U3','U4','U5','U6'): return 'Quiero entender por qué mi azúcar no baja aunque me cuido'
    return 'Quiero controlar mi diabetes sin depender solo de la pastilla'
def advar(nm): return '🪝Hook' if ad_format2(nm) == '🎬 Video' else '🖼️ Visual'

def metrics_block(sp, r, p, impr, clicks, cpm, cpc, freq, ctr, p25, thru, hv, total):
    rev = (r * sp) if r is not None else 0.0
    cpa = (sp / p) if p else 0.0
    aov = (rev / p) if p else 0.0
    cvr = (100 * p / clicks) if clicks else 0.0
    pos = (100 * sp / total) if total else 0.0
    hook = (100 * p25 / impr) if (impr and hv) else 0.0
    hold = (100 * thru / impr) if (impr and hv) else 0.0
    hookline = ('Hook (p25/impr): %s%%' % fmt(hook)) if hv else 'Hook: s/d (estático)'
    holdline = ('Hold (ThruPlay/impr): %s%%' % fmt(hold)) if hv else 'Hold: s/d (estático)'
    L = [RANGO + ' · TOTAL DEL ADSET', 'Amount Spent: %s' % money(sp),
         'ROAS: %s' % (fmt(r) if r is not None else '0'), 'CPM: %s' % money(cpm),
         'CPA: %s' % (money(cpa) if p else '$0'), 'CVR: %s%%' % fmt(cvr),
         'AOV: %s' % (money(aov) if p else '$0'), 'CPC: %s' % (money(cpc) if cpc else '$0'),
         'Frequency: %s' % fmt(freq), 'CTR: %s%%' % fmt(ctr), hookline, holdline,
         'Impresiones: %d' % int(impr), 'Compras: %d' % p, '%% of spend: %s%%' % fmt(pos)]
    return '\n'.join(L)

# ---------------- filas por adset ----------------
by_adset = defaultdict(list)
for a in ads: by_adset[a['adset_id']].append(a)
total_sp = sum(K.Num(s['spend']) for s in ADSETS)

def build_rows(land):
    rows = []
    for s in sorted(ADSETS, key=lambda s: -K.Num(s['spend'])):
        aid = s['id']; a_name = s['name']
        a_sp = K.Num(s['spend'])
        a_r  = (None if s['roas'] in (None, '') else float(s['roas']))
        a_p  = int(K.Num(s['purchases']))
        group = by_adset.get(aid, [])
        n_ads = len(group)
        top = max(group, key=lambda x: K.Num(x['amount_spent'])) if group else None
        s_impr = sum(K.Num(x['impressions']) for x in group)
        s_clk  = sum(K.Num(x['clicks']) for x in group)
        vids = [x for x in group if x['video_p25_watched_actions'] not in NA or x['video_thruplay_watched_actions'] not in NA]
        hv = len(vids) > 0
        s_p25  = sum(K.Num(x['video_p25_watched_actions']) for x in group if x['video_p25_watched_actions'] not in NA)
        s_thru = sum(K.Num(x['video_thruplay_watched_actions']) for x in group if x['video_thruplay_watched_actions'] not in NA)
        cpm  = (a_sp / s_impr * 1000) if s_impr else 0.0
        cpc  = (a_sp / s_clk) if s_clk else 0.0
        ctr  = (100 * s_clk / s_impr) if s_impr else 0.0
        freq = (sum(K.Num(x['frequency']) * K.Num(x['impressions']) for x in group) / s_impr) if s_impr else 0.0
        cls = top['name'] if top else a_name
        msg, emo = resolve2(cls)
        concept = '[Adset: %s] %s' % (a_name, msg.split('.')[0][:80])
        win = (a_p > 0 and (a_r or 0) >= 1.8)
        res = 'Winning Ad' if win else 'Losing Ad'
        status = 'Working' if a_p > 0 else 'Done'
        if a_r is None:   base = 'Sin ventas del adset (%s gasto).' % money(a_sp)
        elif a_r >= 3:    base = 'ROAS %s · ESCALAR el adset (%d compras).' % (fmt(a_r), a_p)
        elif a_r >= 2:    base = 'ROAS %s · adset rentable (%d compras).' % (fmt(a_r), a_p)
        elif a_r >= 1.5:  base = 'ROAS %s · adset break-even.' % fmt(a_r)
        else:             base = 'ROAS %s · adset bajo; revisar.' % fmt(a_r)
        if top:
            tr = top['purchase_roas']; tr_s = ('s/v' if tr in NA else fmt(K.Num(tr)))
            learn = '%s Top ad: %s ($%s, ROAS %s) · %d ads en el adset.' % (base, top['name'], fmt(K.Num(top['amount_spent'])), tr_s, n_ads)
            link = 'AD ' + top['id']; fmt_col = ad_format2(top['name'])
        else:
            learn = '%s Top ad: s/d (ads del adset fuera del top-100 por gasto).' % base
            link = ''; fmt_col = ad_format2(a_name)
        rows.append([status, batch2(cls), 'AI', concept, avatar_full(cls), desire_list(cls), aware2(cls),
            'Emoción núcleo: %s. Métricas = TOTAL del adset; creativo mostrado = top ad por gasto.' % emo,
            K.ad_type(cls), fmt_col, land, '', link, res,
            metrics_block(a_sp, a_r, a_p, s_impr, s_clk, cpm, cpc, freq, ctr, s_p25, s_thru, hv, total_sp),
            learn, msg, advar(cls if not top else top['name']), res, ''])
    return rows

mx_rows = build_rows('https://ejemplo.com')

# ---------------- resumen para Overview ----------------
def R(s): return None if s['roas'] in (None, '') else float(s['roas'])
tot_rev = sum((R(s) or 0) * K.Num(s['spend']) for s in ADSETS)
tot_p   = sum(int(K.Num(s['purchases'])) for s in ADSETS)
blended = tot_rev / total_sp if total_sp else 0
cpa_b   = total_sp / tot_p if tot_p else 0
winners = [s for s in ADSETS if int(K.Num(s['purchases'])) > 0 and (R(s) or 0) >= 1.8]
losers  = [s for s in ADSETS if s not in winners]
esc = sorted([s for s in ADSETS if (R(s) or 0) >= 3], key=lambda s: -K.Num(s['spend']))[:3]
mat = sorted([s for s in ADSETS if (R(s) is None or R(s) < 1)], key=lambda s: -K.Num(s['spend']))[:3]

summary = [('MARCA3 MX — RESUMEN 7 DÍAS %s · POR ADSET' % RANGO, ''),
 ('Nº de adsets analizados', str(len(ADSETS))),
 ('Gasto total', money(total_sp)),
 ('Revenue estimado (Σ ROAS×gasto)', money(tot_rev)),
 ('ROAS blended (rev÷gasto)', fmt(blended)),
 ('Compras totales', str(tot_p)),
 ('CPA blended', money(cpa_b)),
 ('Adsets Winning (compras>0 y ROAS≥1.8)', str(len(winners))),
 ('Adsets Losing', str(len(losers))),
 ('', ''),
 ('TOP 3 ESCALAR (adset ROAS≥3)', '')]
for s in esc:
    summary.append((s['name'], 'ROAS %s · %s · %d compras' % (fmt(R(s) or 0), money(K.Num(s['spend'])), int(K.Num(s['purchases'])))))
summary.append(('', ''))
summary.append(('TOP 3 MATAR (adset gasto alto + ROAS<1)', ''))
for s in mat:
    r = R(s)
    summary.append((s['name'], 'ROAS %s · %s · %d compras' % (('sin ventas' if r is None else fmt(r)), money(K.Num(s['spend'])), int(K.Num(s['purchases'])))))

# ================================================================ XML SURGERY
COLS = [chr(ord('A') + i) for i in range(20)]  # A..T
def read(p):  return open(os.path.join(WORK, p), 'rb').read().decode('utf-8')
def write(p, s): open(os.path.join(WORK, p), 'wb').write(s.encode('utf-8'))
def esc_xml(s):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return s.replace('\r\n', '\n').replace('\n', '&#10;')

def col_styles(sheetxml, row=3):
    m = re.search(r'<row r="%d"[^>]*?>(.*?)</row>' % row, sheetxml, re.S)
    st = {}
    if m:
        for cm in re.finditer(r'<c r="([A-Z]+)%d"([^>]*?)(?:/>|>)' % row, m.group(1)):
            sm = re.search(r'\bs="(\d+)"', cm.group(2))
            st[cm.group(1)] = sm.group(1) if sm else None
    return st

def row_xml(rn, values, styles):
    parts = []
    for i, val in enumerate(values):
        col = COLS[i]; s = styles.get(col)
        sattr = (' s="%s"' % s) if s else ''
        if val is None or val == '':
            parts.append('<c r="%s%d"%s/>' % (col, rn, sattr))
        else:
            parts.append('<c r="%s%d"%s t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (col, rn, sattr, esc_xml(val)))
    return '<row r="%d">%s</row>' % (rn, ''.join(parts))

def drop_rows_gt(sheetxml, keep_upto):
    return re.sub(r'<row r="(\d+)"[^>]*?(?:/>|>.*?</row>)',
                  lambda m: m.group(0) if int(m.group(1)) <= keep_upto else '', sheetxml, flags=re.S)

def replace_roadmap(fname, rows):
    xml = read(fname)
    styles = col_styles(xml, 3)
    xml = drop_rows_gt(xml, 2)                       # conserva headers (1) y COUNTIFS (2)
    newrows = ''.join(row_xml(3 + i, r, styles) for i, r in enumerate(rows))
    xml = xml.replace('</sheetData>', newrows + '</sheetData>', 1)
    write(fname, xml)

def set_cell(fname, ref, value):
    xml = read(fname)
    pat = re.compile(r'<c r="%s"([^>]*?)(?:/>|>.*?</c>)' % re.escape(ref), re.S)
    m = pat.search(xml)
    sm = re.search(r'\bs="(\d+)"', m.group(1)) if m else None
    s = sm.group(1) if sm else None
    sattr = (' s="%s"' % s) if s else ''
    if value in (None, ''):
        rep = '<c r="%s"%s/>' % (ref, sattr)
    else:
        rep = '<c r="%s"%s t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, sattr, esc_xml(value))
    if m:
        xml = xml[:m.start()] + rep + xml[m.end():]
        write(fname, xml)

def clear_below(fname, keep_upto):
    write(fname, drop_rows_gt(read(fname), keep_upto))

def append_rows_2col(fname, start_row, pairs):
    """Agrega filas nuevas (A=texto, B=valor) al final de sheetData (filas que no existían)."""
    xml = read(fname)
    chunks = []
    for i, (a, b) in enumerate(pairs):
        rn = start_row + i
        cells = ''
        if a not in (None, ''):
            cells += '<c r="A%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (rn, esc_xml(a))
        if b not in (None, ''):
            cells += '<c r="B%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (rn, esc_xml(b))
        if cells:
            chunks.append('<row r="%d">%s</row>' % (rn, cells))
    xml = xml.replace('</sheetData>', ''.join(chunks) + '</sheetData>', 1)
    write(fname, xml)

# -------- ejecutar --------
if os.path.isdir(WORK): shutil.rmtree(WORK)
os.makedirs(WORK)
with zipfile.ZipFile(SRC) as z: z.extractall(WORK)

edited = set()

# 1) hoja MX (VT2 = sheet6): filas por adset
replace_roadmap('xl/worksheets/sheet6.xml', mx_rows); edited.add('xl/worksheets/sheet6.xml')

# 2) hoja ES (VT1 = sheet5): vaciar datos (queda como tab vacia renombrada)
clear_below('xl/worksheets/sheet5.xml', 2); edited.add('xl/worksheets/sheet5.xml')

# 3) renombrar hojas en workbook.xml + en cualquier formula que las cite
OLD_MX = 'VT2 CLOROFILA -  Creative Roadm'; NEW_MX = 'MARCA3 MX - Canela'
OLD_ES = 'VT1 - Linfatico';                 NEW_ES = 'ES (pausada)'
for root, _, files in os.walk(os.path.join(WORK, 'xl')):
    for f in files:
        if not f.endswith('.xml'): continue
        rel = os.path.relpath(os.path.join(root, f), WORK).replace('\\', '/')
        x = read(rel)
        if OLD_MX in x or OLD_ES in x:
            x = x.replace(OLD_MX, NEW_MX).replace(OLD_ES, NEW_ES)
            write(rel, x); edited.add(rel)

# 4) Overview (sheet1): titulo + resumen
set_cell('xl/worksheets/sheet1.xml', 'H1', 'MARCA3 MX — Canela de Ceilán 12:1 + MCT')
for c in ['H12', 'H16', 'H20', 'H24']: set_cell('xl/worksheets/sheet1.xml', c, '—')
append_rows_2col('xl/worksheets/sheet1.xml', 28, summary)
edited.add('xl/worksheets/sheet1.xml')

# 5) Avatars (sheet7)
set_cell('xl/worksheets/sheet7.xml', 'B1', AVATAR_FULL['A1 Preventivo'])
set_cell('xl/worksheets/sheet7.xml', 'C1', AVATAR_FULL['A2 Prediabetico'])
set_cell('xl/worksheets/sheet7.xml', 'D1', AVATAR_FULL['A3 Recien Dx'])
set_cell('xl/worksheets/sheet7.xml', 'E1', AVATAR_FULL['A4 Diabetes T2'])
set_cell('xl/worksheets/sheet7.xml', 'F1', None)
edited.add('xl/worksheets/sheet7.xml')

# 6) Mass Desires (sheet8)
DESIRES = ['Quiero controlar mi diabetes sin depender solo de la pastilla','Quiero bajar mi azúcar de raíz, no solo el número del día',
 'Quiero dejar la metformina o al menos sus efectos secundarios (baño, náuseas)','Quiero una alternativa natural tipo Ozempic, sin agujas ni receta',
 'Quiero entender por qué mi azúcar no baja aunque me cuido','No es mi culpa: quiero saber qué me falta para que baje',
 'Quiero evitar terminar en diálisis, amputación o ceguera','Quiero frenar el hormigueo/ardor en mis pies',
 'Quiero dormir sin levantarme 3-4 veces al baño','Quiero dejar de sentir fatiga y sueño después de comer',
 'Quiero proteger mis riñones, mi vista y mis nervios','Quiero revertir mi prediabetes mientras estoy a tiempo',
 'Quiero prevenir la diabetes que hay en mi familia','Me acaban de diagnosticar y no sé qué hacer',
 'Quiero la canela correcta (Ceilán, no Cassia) que sí funcione','Quiero recuperar a mi ser querido de la diabetes',
 'Quiero dejar de tener miedo a las complicaciones','Quiero energía estable sin bajones de azúcar',
 'Quiero cuidar mi A1C sin sumar más pastillas','Quiero una solución simple: una cápsula al día, sin dietas imposibles',
 'Quiero dejar de sentirme un cliente "tratado" y no sano','Quiero controlar mis antojos de dulce',
 'Quiero comprar en un lugar seguro y con garantía','Quiero resultados en semanas, no en años']
md = 'xl/worksheets/sheet8.xml'
mdx = read(md); mdst = col_styles(mdx, 3)
mdx = drop_rows_gt(mdx, 2)
mdrows = ''.join(row_xml(3 + i, [d], {'A': mdst.get('A')}) for i, d in enumerate(DESIRES))
mdx = mdx.replace('</sheetData>', mdrows + '</sheetData>', 1)
write(md, mdx); edited.add(md)
set_cell(md, 'A2', 'Market\'s Desire - "Quiero..."   ·   No creamos deseos, solo los canalizamos (Marca3 · diabetes)')

# 7) Awareness (sheet9)
aw = 'xl/worksheets/sheet9.xml'
awvals = ['Marca3 (Canela de Ceilán + MCT)',
 '¿Cuál es la mejor oferta de Marca3 y qué garantía tiene?',
 '¿Marca3 con MCT funciona de verdad? ¿Ceilán vs Cassia?',
 '¿Sirve la canela de Ceilán para bajar el azúcar? ¿Es mejor alternativa que la metformina/Ozempic?',
 'Me cuido y tomo mi pastilla pero mi A1C no baja, ¿qué me falta?',
 '¿Por qué amanezco con el azúcar alta si no comí nada? (el hígado la produce de noche)']
for i, v in enumerate(awvals): set_cell(aw, chr(ord('A') + i) + '3', v)
awx = read(aw); awx = re.sub(r'<row r="([4-7])"[^>]*?(?:/>|>.*?</row>)', '', awx, flags=re.S)
write(aw, awx); edited.add(aw)

# 8) Features to Benefits (sheet10)
fbf = 'xl/worksheets/sheet10.xml'
fbx = read(fbf); fbst = col_styles(fbx, 3)
feats = [('Marca3','Canela de Ceilán 12:1 concentrada','apoyar el equilibrio del azúcar desde la raíz (el hígado)','Controlar mi diabetes sin más pastillas'),
 ('Marca3','Aceite MCT como vehículo','que el principio activo se absorba y llegue a donde se necesita','Que el suplemento de verdad funcione'),
 ('Marca3','Ceilán sin cumarina (no Cassia)','tomarla a diario de forma segura sin estresar el hígado','Cuidar mi hígado y mi salud'),
 ('Marca3','1 softgel al día','una rutina simple sin dietas imposibles','Una solución fácil de sostener'),
 ('Marca3','Pouch de 60 días','mes y medio de tratamiento continuo','Ver resultados en semanas'),
 ('Marca3','Complemento (no reemplaza medicación)','usarlo junto a tu médico, no en su lugar','Tranquilidad y respaldo')]
fbx = drop_rows_gt(fbx, 2)
fbrows = ''.join(row_xml(3 + i, list(f) + [''] * 16, fbst) for i, f in enumerate(feats))
fbx = fbx.replace('</sheetData>', fbrows + '</sheetData>', 1)
write(fbf, fbx); edited.add(fbf)

# 9) vaciar registros Marca2 (CRO=sheet2, CRO Roadmap=sheet3, Creators=sheet11)
clear_below('xl/worksheets/sheet2.xml', 2);  edited.add('xl/worksheets/sheet2.xml')
clear_below('xl/worksheets/sheet3.xml', 2);  edited.add('xl/worksheets/sheet3.xml')
clear_below('xl/worksheets/sheet11.xml', 3); edited.add('xl/worksheets/sheet11.xml')

# 10) FIX DESPLEGABLES: Excel NO acepta referencias cross-hoja directas en
#     dataValidation (herencia de Google Sheets) -> las descarta en silencio.
#     Solucion legal: nombres definidos en workbook.xml + referenciarlos.
DEFINED = ('<definedNames>'
           '<definedName name="AvatarsList">Avatars!$B$1:$E$1</definedName>'
           '<definedName name="AvatarsRow2">Avatars!$B$2:$N$2</definedName>'
           "<definedName name=\"DesiresList\">'Mass Desires'!$A$3:$A$26</definedName>"
           '</definedNames>')
wbx = read('xl/workbook.xml')
if '<definedNames>' not in wbx:
    wbx = wbx.replace('</sheets>', '</sheets>' + DEFINED, 1)
    write('xl/workbook.xml', wbx); edited.add('xl/workbook.xml')

VAL_FIX = [
    ('<formula1>Avatars!$B$1:$F$1</formula1>',            '<formula1>AvatarsList</formula1>'),
    ('<formula1>Avatars!$B$2:$N$2</formula1>',            '<formula1>AvatarsRow2</formula1>'),
    ("<formula1>'Mass Desires'!$A$3:$B$100</formula1>",   '<formula1>DesiresList</formula1>'),
    ("<formula1>'Mass Desires'!$A$3:$B$14</formula1>",    '<formula1>DesiresList</formula1>'),
]
for sh in ['xl/worksheets/sheet2.xml', 'xl/worksheets/sheet5.xml',
           'xl/worksheets/sheet6.xml', 'xl/worksheets/sheet10.xml']:
    x = read(sh); x0 = x
    for old, new in VAL_FIX:
        x = x.replace(old, new)
    if x != x0:
        write(sh, x); edited.add(sh)

# verificacion: no debe quedar ninguna formula1 cross-hoja
_left = []
for root, _, files in os.walk(os.path.join(WORK, 'xl', 'worksheets')):
    for f in files:
        if f.endswith('.xml'):
            rel = os.path.relpath(os.path.join(root, f), WORK).replace('\\', '/')
            _left += [(rel, m) for m in re.findall(r'<formula1>([^<&]*![^<]*)</formula1>', read(rel))]
if _left:
    print('⚠️ QUEDAN refs cross-hoja sin arreglar:', _left)

# -------- rezip verbatim --------
if os.path.exists(OUT): os.remove(OUT)
with zipfile.ZipFile(SRC) as zin, zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = open(os.path.join(WORK, item.filename), 'rb').read() if item.filename in edited else zin.read(item.filename)
        zout.writestr(item, data)

print('OK ->', OUT)
print(RANGO)
print('adsets:', len(ADSETS), '| gasto', money(total_sp), '| ROAS blended', fmt(blended),
      '| compras', tot_p, '| winners', len(winners), '| losers', len(losers))
print('archivos editados:', len(edited))
for e in sorted(edited): print('  ', e)
