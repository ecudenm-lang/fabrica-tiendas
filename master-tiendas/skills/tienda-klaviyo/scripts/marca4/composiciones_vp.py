# -*- coding: utf-8 -*-
"""Las 21 imagenes de los correos de Marca4 Chile + los 3 logos de cromo.
Cada una conserva el PAPEL de su original de canela (mismo tamano, mismo sitio en el correo)
y cambia lo que era de canela, de Marca3 o simplemente falso para Marca4.
Las fotos vienen de Higgsfield (nano banana, 12 piezas, verificadas una por una); el texto
se compone aqui: nitido, copy exacto, paleta exacta.
"""
import os
import sys
sys.path.insert(0, 'D:/CarpetaAnterior/KLAVIYO_VP')
from PIL import Image, ImageDraw
from compositor_vp import (fuente, escribe, bloque, guarda, velo_inferior, degradado_vertical,
                           pastilla, BLACK, EXTRA, BOLD, VERDE, VERDE_OSC, NARANJA, CREMA,
                           BLANCO, TINTA, CLARO, DEST)

FOTOS = 'D:/CarpetaAnterior/KLAVIYO_VP/fotos'
LOGO = 'D:/apify/marca4/assets/logo/marca4_logo.png'  # MARCA: identidad.logo
LOGO_B = 'D:/apify/marca4/assets/logo/marca4_logo_blanco.png'
PIE = 'Envío gratis a todo Chile  ·  Garantía de 90 días'


def foto(f):
    return Image.open(os.path.join(FOTOS, f + '.png')).convert('RGB')


def encaja(img, W, H, anc='centro'):
    f = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * f) + 1, int(img.height * f) + 1), Image.LANCZOS)
    if anc == 'arriba':
        y = 0
    elif anc == 'centro-alto':
        y = int((img.height - H) * 0.25)
    else:
        y = (img.height - H) // 2
    if anc == 'izq':
        x = 0
    elif anc == 'der':
        x = img.width - W
    else:
        x = (img.width - W) // 2
    return img.crop((x, y, x + W, y + H))


def lado(img, grande, chico, pie=None, lado_texto='izq', color=VERDE, px=None, cx_frac=0.30,
         y_frac=0.24, ancho_frac=0.44):
    d = ImageDraw.Draw(img)
    W, H = img.size
    cx = W * cx_frac if lado_texto == 'izq' else W * (1 - cx_frac)
    an = W * ancho_frac
    y = bloque(d, grande, fuente(BLACK, px or int(W * 0.062)), color, cx, H * y_frac, an, 1.04, 1)
    if chico:
        y = bloque(d, chico, fuente(EXTRA, int(W * 0.030)), NARANJA, cx, y + H * 0.03, an)
    if pie:
        bloque(d, pie, fuente(BOLD, int(W * 0.020)), TINTA, cx, y + H * 0.035, an)
    return img


def sobre_velo(img, grande, chico, desde=0.44):
    img = velo_inferior(img, VERDE, desde)
    d = ImageDraw.Draw(img)
    W, H = img.size
    y = bloque(d, grande, fuente(BLACK, int(W * 0.072)), BLANCO, W / 2, H * (desde + 0.10), W * 0.86, 1.03, 1)
    if chico:
        bloque(d, chico, fuente(EXTRA, int(W * 0.032)), CLARO, W / 2, y + H * 0.025, W * 0.8)
    return img


def boton(img, t, y_frac=0.90, relleno=VERDE, color=BLANCO):
    d = ImageDraw.Draw(img)
    W, H = img.size
    f = fuente(EXTRA, int(W * 0.040))
    w = d.textlength(t, font=f)
    x0, x1 = W / 2 - w / 2 - W * 0.06, W / 2 + w / 2 + W * 0.06
    y0 = H * y_frac
    y1 = y0 + f.size * 2.0
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2, fill=relleno)
    d.text((W / 2, (y0 + y1) / 2), t, font=f, fill=color, anchor='mm')
    return img


def logo_en(wh, ruta, nombre, margen=0.12):
    """El wordmark centrado en un lienzo transparente del MISMO tamano que el PNG viejo,
    para que la maqueta del correo no se mueva."""
    W, H = wh
    lg = Image.open(ruta).convert('RGBA')
    lg = lg.crop(lg.getchannel('A').getbbox())
    f = min(W * (1 - 2 * margen) / lg.width, H * (1 - 2 * margen) / lg.height)
    lg = lg.resize((int(lg.width * f), int(lg.height * f)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
    os.makedirs(DEST, exist_ok=True)
    r = os.path.join(DEST, nombre)
    out.save(r, 'PNG', optimize=True)
    print('  %-30s %dx%d' % (nombre, W, H))
    return r


import math


def estrella(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def estrellas(d, cx, cy, r, n=5, color=NARANJA, sep=None):
    sep = sep or r * 2.5
    x0 = cx - sep * (n - 1) / 2
    for i in range(n):
        estrella(d, x0 + i * sep, cy, r, color)


def velo_lateral(img, desde=0.48, opacidad=215, color=BLANCO):
    """Blanco translucido que crece hacia la derecha: para leer texto sobre una foto con fondo."""
    w, h = img.size
    capa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    r, g, b = Image.new('RGB', (1, 1), color).getpixel((0, 0))
    x0 = int(w * desde)
    for x in range(x0, w):
        t = min(1.0, (x - x0) / max(1, (w - x0) * 0.45))
        d.line([(x, 0), (x, h)], fill=(r, g, b, int(opacidad * t)))
    return Image.alpha_composite(img.convert('RGBA'), capa).convert('RGB')


print('COMPOSICIONES MARCA4')
# ═══ CROMO ═════════════════════════════════════════════════════════════════════
logo_en((1520, 372), LOGO, 'L1_logo_verde.png', 0.06)        # 7af4a499 · logo oscuro de cabecera
logo_en((4000, 979), LOGO_B, 'L2_logo_blanco_pie.png', 0.12)  # 1ae51d6c y af9f4d66 · pie blanco sobre verde
logo_en((3537, 757), LOGO_B, 'L3_logo_blanco_b.png', 0.06)   # fabced42 · era el de Marca1 en blanco


# ═══ A · solo tipografia ═══════════════════════════════════════════════════════
def a1():
    """¿TIENES ALGUNA DUDA? · 0750f9a5 913x274 · CART-E1, E2"""
    img = degradado_vertical(1400, 420, CREMA, BLANCO)
    d = ImageDraw.Draw(img)
    y = bloque(d, '¿TIENES ALGUNA DUDA?', fuente(BLACK, 92), VERDE, 700, 100, 1300, 1.0, 1)
    bloque(d, 'Estamos aquí para responderte', fuente(EXTRA, 48), NARANJA, 700, y + 16, 1200)
    return guarda(img, 'A1_duda.jpg')


def a2():
    """¿TE QUEDÓ ALGO EN EL CARRITO? · d875e9e1 913x319 · CART-E2, E4"""
    img = degradado_vertical(1400, 490, CREMA, BLANCO)
    d = ImageDraw.Draw(img)
    y = bloque(d, '¿TE QUEDÓ ALGO EN EL CARRITO?', fuente(BLACK, 92), VERDE, 700, 95, 1250, 1.0, 1)
    bloque(d, 'Tu selección sigue guardada', fuente(EXTRA, 48), NARANJA, 700, y + 18, 1200)
    return guarda(img, 'A2_carrito.jpg')


def a6():
    """TU BIENVENIDA 10% VENCE MAÑANA · 448c924e 971x971 · WELCOME-E7"""
    img = degradado_vertical(1200, 1200, CREMA, BLANCO)
    d = ImageDraw.Draw(img)
    y = bloque(d, 'TU BIENVENIDA', fuente(BLACK, 96), VERDE, 600, 150, 1100, 1.0, 1)
    escribe(d, (600, y + 20), '10%', fuente(BLACK, 360), NARANJA, 0, 'ma')
    y += 20 + 360 * 1.02
    y = bloque(d, 'VENCE MAÑANA', fuente(BLACK, 96), VERDE, 600, y, 1100, 1.0, 1)
    bloque(d, 'Usa el código MARCACLUB10 antes de que se desactive.', fuente(BOLD, 34), TINTA, 600, y + 50, 1000)
    return guarda(img, 'A6_vence_manana.jpg')


def c4():
    """5 COSAS QUE CONVIENE SABER · 5a8f143d 600x1400 · PP-E4, E5, E6"""
    W, H = 1000, 2333
    img = degradado_vertical(W, H, CREMA, BLANCO)
    d = ImageDraw.Draw(img)
    escribe(d, (70, 70), '5', fuente(BLACK, 300), NARANJA)
    x, y = 330, 110
    y = bloque(d, 'COSAS QUE CONVIENE', fuente(BLACK, 62), VERDE, x, y, 600, 1.0, 0, False)
    y = bloque(d, 'saber sobre tu', fuente(BOLD, 40), TINTA, x, y + 6, 600, 1.0, 0, False)
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.crop(lg.getchannel('A').getbbox())
    lg = lg.resize((560, int(lg.height * 560 / lg.width)), Image.LANCZOS)
    img.paste(lg, (x, int(y) + 8), lg)
    y = 470
    items = [
        ('LUTEÍNA DE FLOR DE CALÉNDULA', 'El pigmento que tu mácula usa como filtro natural frente a la luz azul y las pantallas.'),
        ('SE APLICA SOBRE EL PÁRPADO CERRADO', 'Dos sprays al día. No va dentro del ojo y no pasa por el estómago.'),
        ('SIN GOTAS QUE ARDEN, SIN PASTILLAS', 'Frescor del mentol al instante. Apto con lentes de contacto.'),
        ('VITAMINA E Y EXTRACTO DE CALÉNDULA', 'Protección antioxidante para la superficie ocular, cada día.'),
        ('GARANTÍA DE 90 DÍAS', 'Si no te convence, te devolvemos el dinero. Sin preguntas.'),
    ]
    ft, fb = fuente(EXTRA, 34), fuente(BOLD, 30)
    for t, b in items:
        y = pastilla(d, W / 2, y, t, ft, VERDE, BLANCO, 40, 18)
        y = bloque(d, b, fb, TINTA, W / 2, y + 22, 820, 1.2) + 46
    y += 20
    escribe(d, (W / 2, y), '+10.000', fuente(BLACK, 120), NARANJA, 0, 'ma')
    y += 130
    y = bloque(d, 'personas ya cuidan su vista con Marca4', fuente(EXTRA, 36), VERDE, W / 2, y, 900)
    boton(img, 'Ver la tienda', (y + 50) / H)
    escribe(d, (W / 2, H - 70), PIE, fuente(BOLD, 26), TINTA, 0, 'ma')
    return guarda(img, 'C4_cinco_cosas.jpg')


def c6():
    """El FAQ de 4 tarjetas · ae423b29 600x768 · PP-E1, E2"""
    W, H = 1200, 1536
    img = degradado_vertical(W, H, CREMA, BLANCO)
    d = ImageDraw.Draw(img)
    cards = [
        ('¿CUÁNDO LLEGA?', 'Procesamos tu pedido en 24 a 48 horas hábiles. La entrega tarda entre 3 y 7 días hábiles según tu región.'),
        ('¿ES SEGURO PAGAR?', 'Procesamos con plataforma certificada. Tu compra queda registrada con confirmación al correo.'),
        ('¿CÓMO LOS CONTACTO?', 'Escríbenos a correo@ejemplo.com Somos personas reales y respondemos en horario laboral.'),
        ('¿Y SI HAY UN PROBLEMA?', 'Si hay cualquier incidencia con tu envío, lo resolvemos o te devolvemos el dinero. Garantía de 90 días.'),
    ]
    y = 90
    ft, fb = fuente(EXTRA, 40), fuente(BOLD, 34)
    for t, b in cards:
        d.rounded_rectangle([90, y, W - 90, y + 92], radius=46, fill=VERDE)
        d.text((W / 2, y + 46), t, font=ft, fill=BLANCO, anchor='mm')
        y = bloque(d, b, fb, VERDE_OSC, W / 2, y + 118, 980, 1.25) + 70
    return guarda(img, 'C6_faq.jpg')


def a3():
    """SIGUE DISPONIBLE · 19e08985 971x971 · CART-E4 · la caja de marca"""
    src = foto('F02').resize((980, 980), Image.LANCZOS)
    img = Image.new('RGB', (1200, 1200), src.getpixel((5, 5)))
    img.paste(src, (110, 300))
    img = Image.blend(img, Image.new('RGB', img.size, BLANCO), 0.10)
    d = ImageDraw.Draw(img)
    y = bloque(d, 'SIGUE DISPONIBLE', fuente(BLACK, 122), NARANJA, 600, 90, 1080, 1.0, 1)
    bloque(d, 'Tu pedido te espera para completarse', fuente(EXTRA, 56), VERDE, 600, y + 20, 980)
    escribe(d, (600, 1130), PIE, fuente(BOLD, 28), TINTA, 0, 'ma')
    return guarda(img, 'A3_sigue_disponible.jpg')


def a4():
    """GRACIAS POR TU PEDIDO · 05e914d9 971x971 · PP-E1 · la bolsa"""
    img = encaja(foto('F01'), 1200, 1200, 'centro')
    img = Image.blend(img, Image.new('RGB', img.size, BLANCO), 0.08)
    d = ImageDraw.Draw(img)
    bloque(d, 'GRACIAS POR TU PEDIDO', fuente(BLACK, 112), VERDE, 600, 70, 1080, 1.02, 1)
    boton(img, 'Ver el estado de mi pedido', 0.855)
    return guarda(img, 'A4_gracias.jpg')


def a5():
    """¿QUIERES CONTINUAR TU RUTINA? · 41ffb8ec 971x971 · PP-E8"""
    img = encaja(foto('F01'), 1200, 1200, 'centro')
    img = Image.blend(img, Image.new('RGB', img.size, BLANCO), 0.08)
    d = ImageDraw.Draw(img)
    y = bloque(d, '¿QUIERES CONTINUAR TU RUTINA?', fuente(BLACK, 100), VERDE, 600, 60, 1080, 1.02, 1)
    bloque(d, '5% en tu siguiente pedido', fuente(EXTRA, 54), NARANJA, 600, y + 16, 980)
    boton(img, 'Código: GRACIAS5', 0.855)
    return guarda(img, 'A5_continuar_rutina.jpg')


# ═══ B · marca, foto + tipo ════════════════════════════════════════════════════
def b1():
    """TU MARCA4 VA EN CAMINO · 1245c33d 800x724 · PP-E4, E5, E6"""
    img = encaja(foto('F03'), 1200, 1086, 'centro')
    img = sobre_velo(img, 'TU MARCA4 VA EN CAMINO',
                     'Lo preparamos con cuidado y ya viaja a tu casa. Llegada estimada: 3 a 7 días hábiles.', 0.50)
    return guarda(img, 'B1_en_camino.jpg')


def b2():
    """+10.000 PERSONAS COMO TÚ · 34ad7e73 913x319 · PP-E7, WB-E1, E2"""
    img = encaja(foto('F04'), 1400, 490, 'centro')
    img = velo_lateral(img, 0.40, 225)
    d = ImageDraw.Draw(img)
    cx = 1400 * 0.70
    estrellas(d, cx, 78, 22)
    y = bloque(d, '+10.000 PERSONAS COMO TÚ', fuente(BLACK, 82), VERDE, cx, 125, 720, 1.0, 1)
    bloque(d, 'ya cuidan su vista con Marca4', fuente(EXTRA, 36), NARANJA, cx, y + 14, 700)
    return guarda(img, 'B2_personas_como_tu.jpg')


def b3():
    """QUÉ BUENO VERTE DE NUEVO · ab01d0b6 971x971 · PP-E2"""
    img = encaja(foto('F05'), 1200, 1200, 'centro-alto')
    img = sobre_velo(img, 'QUÉ BUENO VERTE DE NUEVO', 'Gracias por seguir confiando en Marca4', 0.56)
    return guarda(img, 'B3_verte_de_nuevo.jpg')


def b4():
    """CÍRCULO VIP · 0f758769 698x698 · PP-E3"""
    img = encaja(foto('F12'), 1200, 1200, 'centro')
    d = ImageDraw.Draw(img)
    y = bloque(d, 'ERES PARTE DE NUESTRO', fuente(BLACK, 88), VERDE, 600, 80, 1060, 1.02, 1)
    bloque(d, 'CÍRCULO VIP', fuente(EXTRA, 108), NARANJA, 600, y + 6, 1060, 1.0, 2)
    escribe(d, (600, 940), '10% permanente', fuente(BLACK, 68), VERDE, 0, 'ma')
    boton(img, 'Código: VIP10', 0.865)
    return guarda(img, 'B4_vip.jpg')


def b5():
    """Un detalle para ti y quienes te importan · eee96df2 971x971 · PP-E7"""
    img = encaja(foto('F06'), 1200, 1200, 'centro-alto')
    img = velo_inferior(img, VERDE, 0.46)
    d = ImageDraw.Draw(img)
    y = bloque(d, 'Un detalle para ti y quienes te importan', fuente(BLACK, 82), BLANCO, 600, 640, 1040, 1.06)
    escribe(d, (600, y + 24), '5% DE DESCUENTO', fuente(EXTRA, 58), CLARO, 0, 'ma')
    boton(img, 'Código: GRACIAS5', 0.875, BLANCO, VERDE)
    return guarda(img, 'B5_detalle.jpg')


def b6():
    """MÁS DE 10.000 · 4,8 sobre 5 · 72bebfa9 y b6e8147c 913x514 · PP-E3, WEL-E2, WEL-E6.
    Las cifras son las que ya declara la PDP («Excelente 4.8 | +10.000 opiniones»)."""
    img = encaja(foto('F07'), 1400, 788, 'centro')
    d = ImageDraw.Draw(img)
    cx = 1400 * 0.74
    y = bloque(d, 'MÁS DE 10.000', fuente(BLACK, 112), VERDE, cx, 160, 640, 1.02, 1)
    y = bloque(d, 'personas ya confían en Marca4', fuente(EXTRA, 42), VERDE_OSC, cx, y + 18, 600)
    f = fuente(BLACK, 46)
    t = '4,8 sobre 5'
    w = d.textlength(t, font=f) + 130
    d.rounded_rectangle([cx - w / 2, y + 40, cx + w / 2, y + 40 + 96], radius=48, fill=NARANJA)
    estrella(d, cx - w / 2 + 62, y + 88, 26, BLANCO)
    d.text((cx + 22, y + 88), t, font=f, fill=BLANCO, anchor='mm')
    return guarda(img, 'B6_mas_de_10000.jpg')


# ═══ C · producto y mensaje de MARCA4 ══════════════════════════════════════
def c1():
    """ENVÍO GRATIS · ce266d02 913x456 · 8 correos. El original decia «en packs de dos frascos
    o mas»: en Marca4 el envio es gratis en TODOS los pedidos a Chile."""
    img = encaja(foto('F03'), 1400, 700, 'centro')
    img = Image.blend(img, Image.new('RGB', img.size, BLANCO), 0.45)
    d = ImageDraw.Draw(img)
    r = 66
    d.ellipse([700 - r, 100 - r, 700 + r, 100 + r], fill=VERDE)
    d.line([(670, 102), (692, 128), (734, 74)], fill=BLANCO, width=15, joint='curve')
    y = bloque(d, 'ENVÍO GRATIS', fuente(BLACK, 150), NARANJA, 700, 230, 1300, 1.0, 1)
    bloque(d, 'A TODO CHILE, EN TODOS LOS PEDIDOS', fuente(BLACK, 54), VERDE, 700, y + 14, 1300, 1.0, 2)
    return guarda(img, 'C1_envio_gratis.jpg')


def c2():
    """EL HERO · 289fc270 913x514 · 6 correos. Era «TU AZÚCAR EN EQUILIBRIO · Canela de Ceilán».
    Aqui el beneficio primero (regla de la casa): el titular de la PDP."""
    img = encaja(foto('F04'), 1400, 788, 'centro')
    img = velo_lateral(img, 0.42, 225)
    img = lado(img, 'VUELVE A VER NÍTIDO', 'Sin cirugía, sin gotas y sin pastillas', None, 'der', VERDE, 92, 0.30, 0.22, 0.46)
    d = ImageDraw.Draw(img)
    bloque(d, 'Luteína de caléndula  ·  dos sprays al día sobre el párpado cerrado', fuente(BOLD, 30), TINTA, 1400 * 0.70, 610, 600)
    return guarda(img, 'C2_hero.jpg')


def c3():
    """LO QUE MÁS ESTÁN ELIGIENDO · 42db5399 913x639 · 4 correos"""
    img = encaja(foto('F09'), 1400, 980, 'centro')
    img = lado(img, 'LO QUE MÁS ESTÁN ELIGIENDO', 'Quienes ya están con nosotros',
               'Para quienes cuidan su vista cada día  ·  10 mL, un mes de uso', 'izq', VERDE, 100, 0.30, 0.26, 0.48)
    return guarda(img, 'C3_mas_eligen.jpg')


def c5():
    """SIGUE AQUÍ ESPERÁNDOTE · f5c45c40 y f222c7b9 913x319 · BROWSE-E1, CART-E1"""
    img = encaja(foto('F10'), 1400, 490, 'centro')
    d = ImageDraw.Draw(img)
    cx = 1400 * 0.30
    escribe(d, (cx, 70), 'Lo que estabas mirando', fuente(EXTRA, 34), NARANJA, 0, 'ma')
    y = bloque(d, 'SIGUE AQUÍ ESPERÁNDOTE', fuente(BLACK, 84), VERDE, cx, 125, 700, 1.0, 1)
    bloque(d, 'Con 90 días de garantía y envío gratis a todo Chile', fuente(BOLD, 30), TINTA, cx, y + 22, 640)
    return guarda(img, 'C5_sigue_esperandote.jpg')


def c7():
    """10% EN TU PRIMERA COMPRA · d6c2c4c6 698x698 · WELCOME-E1 · la mujer con el frasco.
    Sujeto a la DERECHA y tipo a la IZQUIERDA sobre el fondo liso de la propia foto, que se
    extiende estirando su primera columna (asi no se ve costura)."""
    src = foto('F08')
    W, H = 1200, 1200
    sub = src.resize((H, H), Image.LANCZOS)
    x = W - int(W * 0.66) - (sub.width - int(W * 0.66)) // 2
    img = Image.new('RGB', (W, H))
    if x > 0:
        img.paste(sub.crop((0, 0, 1, H)).resize((x, H), Image.LANCZOS), (0, 0))
    img.paste(sub, (x, 0))
    d = ImageDraw.Draw(img)
    cx, an = W * 0.22, W * 0.38
    escribe(d, (cx, 150), 'Bienvenida', fuente(EXTRA, 44), CLARO, 0, 'ma')
    y = bloque(d, '10% DE DESCUENTO EN TU PRIMERA COMPRA', fuente(BLACK, 74), BLANCO, cx, 230, an, 1.04, 1)
    y = bloque(d, 'Vuelve a ver nítido, sin gotas ni pastillas. Dos sprays al día sobre el párpado cerrado.',
               fuente(BOLD, 30), CLARO, cx, y + 34, an)
    fb = fuente(EXTRA, 34)
    t = 'Recibir mi descuento'
    w = d.textlength(t, font=fb)
    d.rounded_rectangle([cx - w / 2 - 46, y + 70, cx + w / 2 + 46, y + 70 + 92], radius=46, fill=BLANCO)
    d.text((cx, y + 116), t, font=fb, fill=VERDE, anchor='mm')
    return guarda(img, 'C7_bienvenida_10.jpg')


def c8():
    """TU CARRITO ESTÁ POR CERRARSE · 94cb31d0 891x594 · CART-E3"""
    img = encaja(foto('F11'), 1400, 933, 'centro')
    img = lado(img, 'TU CARRITO ESTÁ POR CERRARSE',
               'Si ahora no es el momento, está bien. Cuando quieras retomarlo, aquí seguimos.',
               PIE, 'izq', VERDE, 88, 0.30, 0.22, 0.48)
    return guarda(img, 'C8_carrito_cerrarse.jpg')


def c9():
    """90 DÍAS PARA DECIDIR · e844aa38 971x971 · WINBACK-E2. El original decia «te sumamos
    envio gratis, valido 48 h»: aqui el envio YA es gratis siempre, asi que se cambia el gancho
    por la garantia, que es la verdadera."""
    src = foto('F09')
    src = src.resize((1200, int(src.height * 1200 / src.width)), Image.LANCZOS)
    img = Image.new('RGB', (1200, 1200), src.getpixel((5, 5)))
    img.paste(src, (0, 1200 - src.height))
    img = Image.blend(img, Image.new('RGB', img.size, BLANCO), 0.12)
    d = ImageDraw.Draw(img)
    escribe(d, (600, 70), 'Para que no te quedes con la duda', fuente(EXTRA, 42), VERDE_OSC, 0, 'ma')
    y = bloque(d, '90 DÍAS PARA DECIDIR', fuente(BLACK, 112), NARANJA, 600, 140, 1080, 1.0, 1)
    bloque(d, 'Si no te convence, te devolvemos el dinero. Sin preguntas.', fuente(EXTRA, 38), VERDE_OSC, 600, y + 20, 1000)
    escribe(d, (600, 1130), PIE, fuente(BOLD, 28), TINTA, 0, 'ma')
    return guarda(img, 'C9_90_dias.jpg')


if __name__ == '__main__':
    for fn in (a1, a2, a6, c4, c6, a3, a4, a5, b1, b2, b3, b4, b5, b6, c1, c2, c3, c5, c7, c8, c9):
        fn()
    print('listas')
