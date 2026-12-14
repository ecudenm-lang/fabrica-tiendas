# -*- coding: utf-8 -*-
"""Imágenes de regalos de Tienda2 con nano-banana-2-1 (kie), sobre magenta + recorte por croma (método de la casa):
  portada  — portada del ebook «Ojos en calma» en el molde del libro 3D de Marca4 (2:3, 2K)
  tarjeta  — tarjeta de regalo $20.000 con el logo A (1:1, 1K)
Uso: python genera_imagenes.py [portada] [tarjeta]   (sin argumentos = las dos). ~6 + 4 créditos."""
import io, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, r'D:\Fabricatiendas\.claude\skills\fabrica-videos\scripts')
from comun import kie_api, kie_sube   # usa api.kie.ai o kieai.erweima.ai según resuelva
sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__))
HECHO = json.load(open(os.path.join(AQUI, '..', 'shopify', 'imagenes', 'reemplazos.json'), encoding='utf-8'))
LOGO_A = 'https://cdn.shopify.com/s/files/TIENDA/archivo.png'
MOLDE = r'D:\apify\marca4\assets\regalos_vp\VP_ebook_portada.png'   # solo lectura: la forma del libro

PROMPTS = {
    'portada': ("Book cover mockup brief. Rebuild the FIRST reference image, a 3D hardcover book mockup, keeping its shape, "
                "perspective, slight left angle with the spine and page block visible, cream uncoated-paper cover, thin "
                "double-rule frame, overhead still-life in the lower two thirds and a solid coloured band at the foot. "
                "Change subject and colours as follows. Ink colour and foot band: deep forest green #14281D. "
                "Title, centred in two lines in a high-contrast serif with generous letterspacing: 'OJOS EN' / 'CALMA'. "
                "Subtitle below in italic serif, dark grey: 'El ritual de 5 minutos para el ojo seco'. Spine text in the "
                "same serif: 'OJOS EN CALMA'. Foot band text in widely letterspaced serif capitals, cream: 'TIENDA2'. "
                "Still-life on the cover, seen from above, tidy and premium: the white handheld eye vapor device from the "
                "SECOND reference (keep its exact shape and its small 'Tienda2' panel text) as the hero with a soft wisp of "
                "warm vapor, the black sleep mask with the white 'tienda2' print from the THIRD reference, a small folded "
                "white towel, a clear glass of water, a round ceramic bowl of blueberries, a bowl of walnuts, a small bowl "
                "of chia seeds and one small eucalyptus sprig as accent. No other brand names, no other text. "
                "Background behind the book: perfectly flat solid pure magenta #FF00FF edge to edge, no shadow on it."),
    'tarjeta': ("Studio product photo of ONE premium plastic gift card, credit-card proportions, slight 3D angle. Card face: "
                "deep forest green #14281D with a very subtle darker green wave pattern and one thin sage #A4B8AD line accent. "
                "On the card: the logo from the reference image reproduced EXACTLY (lowercase bold 'tienda2' with the small "
                "sage vapor curl above the letter i) but with the letters in white and the curl in sage; a large bold white "
                "number '$20.000'; below it small white uppercase letters 'TARJETA DE REGALO'. No other text, no chip. "
                "Background: perfectly flat solid pure magenta #FF00FF filling the frame, no gradient, no shadow on the background."),
}

def croma(im):
    im = im.convert('RGBA'); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            m = min(r, b) - g
            if m > 90: px[x, y] = (0, 0, 0, 0)
            elif m > 25: px[x, y] = (min(r, g + 20), g, min(b, g + 20), int(255 * (90 - m) / 65))
            elif m > 0: px[x, y] = (min(r, g + m), g, min(b, g + m), a)
    return im.crop(im.getbbox())

def genera(clave):
    refs = {'portada': [kie_sube(MOLDE, 'tienda2'), HECHO['53'][1], HECHO['9'][1]], 'tarjeta': [LOGO_A]}[clave]
    entrada = {'prompt': PROMPTS[clave], 'image_input': refs, 'output_format': 'png',
               'aspect_ratio': '2:3' if clave == 'portada' else '1:1', 'resolution': '2K' if clave == 'portada' else '1K'}
    tid = kie_api('/jobs/createTask', {'model': 'nano-banana-2-1', 'input': entrada})['data']['taskId']
    for _ in range(120):
        time.sleep(6)
        d = kie_api('/jobs/recordInfo?taskId=' + tid).get('data') or {}
        if d.get('state') == 'success':
            u = json.loads(d['resultJson'])['resultUrls'][0]
            bruta = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=180).read())).convert('RGB')
            bruta.save(os.path.join(AQUI, '%s_bruta.png' % clave))
            c = croma(bruta); c.save(os.path.join(AQUI, '%s.png' % ('portada_ebook' if clave == 'portada' else 'tarjeta_regalo')))
            # versión cuadrada para el bloque de regalos (600x600, centrada)
            lado = max(c.size) + 20; q = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
            q.paste(c, ((lado - c.width) // 2, (lado - c.height) // 2), c)
            q.resize((600, 600), Image.LANCZOS).save(os.path.join(AQUI, '%s_cuadrada.png' % clave))
            return clave, 'ok'
        if d.get('state') == 'fail': return clave, 'falló: %s' % d.get('failMsg')
    return clave, 'sin respuesta'

pedidas = sys.argv[1:] or ['portada', 'tarjeta']
with ThreadPoolExecutor(2) as ex:
    for k, r in ex.map(genera, pedidas): print(k, r, flush=True)
