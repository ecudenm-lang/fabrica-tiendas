# -*- coding: utf-8 -*-
"""Pasa la home de /en-uk de canela a ajo, SIN tocar la home espanola.

El texto de la home vive una sola vez, en espanol, dentro de templates/index.json
del tema. La version inglesa que se ve en /en-uk sale de las traducciones de
Shopify (locale 'en'). Asi que todo el cambio se hace registrando traducciones:
la fuente espanola queda intacta y la tienda ES sigue vendiendo canela.

Lo que resulto traducible y no me esperaba: las imagenes (hero_image,
review_image, stats_section.image) y el enlace del boton. Eso permite cambiar
foto y destino solo para UK, que de otro modo habria hecho falta un truco de CSS
por idioma.

Cambia tambien el angulo: el ajo es para presion arterial y la home hablaba de
azucar en sangre. Y la garantia pasa de 90 a 60 dias, que es la real del ajo.

  python home_uk_ajo.py            -> simula
  python home_uk_ajo.py --apply
"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'D:\apify\marca1\nativos')
import shop

HERE = os.path.dirname(os.path.abspath(__file__))
RID = 'gid://shopify/OnlineStoreThemeJsonTemplate/index?theme_id=123456789012'  # MARCA: shopify.tema_id
LOCALE = 'en'

PROD = 'shopify://products/marca3-aged-garlic-extract'
IMG = 'shopify://shop_images/%s'

# Claves por su nombre corto (lo que va tras '.json.' y antes del ':hash').
# Solo se listan las que cambian; el resto de la home se queda como esta.
NUEVO = {
    # ---------------- hero
    'new_hero_homepage.heading_main.heading': 'THE NATURAL WAY TO SUPPORT',
    'new_hero_homepage.heading_main.heading_accent': 'YOUR BLOOD PRESSURE.',
    'new_hero_homepage.subtitle_desc.subtitle':
        '<p>Aged 24 months in the dark, not dried in a fortnight. That slow '
        'ageing is what creates S-allyl cysteine: the compound behind the '
        'research on healthy blood pressure.</p>',
    'new_hero_homepage.button_cta.button_text': 'I want to support my blood pressure',
    'new_hero_homepage.button_cta.button_link': PROD,
    'new_hero_homepage.subtitle_guarantee.subtitle':
        '<p>&#10003; 60-day guarantee &mdash; if your own monitor does not back '
        'us up, we refund every penny</p>',
    # el grafico del ebook, ya existe en ingles y con el pouch de ajo
    'new_hero_homepage.hero_image': IMG % 'bz_gal_uk_1_v2.png',

    # ---------------- resenas
    'reviews_carousel.description_text':
        'Honest experiences with Marca3 Odourless Aged Garlic Extract',

    'reviews_carousel.review_linda.review_image': IMG % 'bz_ugc_uk_02.png',
    'reviews_carousel.review_linda.review_text':
        'Two tablets a day for four years and my readings still sat at 151/94. '
        'Eleven weeks after adding this I am averaging 129/82. Same '
        'prescription, nothing else changed.',
    'reviews_carousel.review_linda.product_title':
        'Odourless Aged Garlic Extract, aged 24 months',
    'reviews_carousel.review_linda.product_price': '\u00a339.99',
    'reviews_carousel.review_linda.product_compare_price': ' ',

    'reviews_carousel.review_patricia.review_image':
        IMG % 'adv-uk-garlic-BZ_UK_E3_N093.jpg',
    'reviews_carousel.review_patricia.review_text':
        'I had tried garlic from the chemist twice and written the whole idea '
        'off. Neither tub stated an ageing time anywhere on the label. This one '
        'does, and my morning readings finally stopped climbing.',
    'reviews_carousel.review_patricia.product_title':
        'Odourless Aged Garlic Extract, aged 24 months',
    'reviews_carousel.review_patricia.product_price': '\u00a339.99',
    'reviews_carousel.review_patricia.product_compare_price': ' ',

    'reviews_carousel.review_david.review_image': IMG % 'bz_ugc_uk_01.png',
    'reviews_carousel.review_david.review_text':
        'My GP asked what I had changed. I showed him the pack and the '
        'notebook: 158/96 in January, 128/82 by April, on exactly the same '
        'repeat prescription. He wrote the name down.',
    'reviews_carousel.review_david.product_title':
        'Odourless Aged Garlic Extract, aged 24 months',
    'reviews_carousel.review_david.product_price': '\u00a339.99',
    'reviews_carousel.review_david.product_compare_price': ' ',

    # ---------------- cifras
    'stats_section.heading': 'Marca3 Aged Garlic Works',
    'stats_section.subtitle':
        '<p>Garlic aged for 24 months and carried in MCT oil produces S-allyl '
        'cysteine, the stable compound that survives your stomach and actually '
        'arrives in the bloodstream. That is the whole difference.</p>',
    'stats_section.stat_94.title':
        'Reported steadier blood pressure readings within 8 weeks',
    'stats_section.stat_91.title': 'Say their morning readings stopped climbing',
    'stats_section.stat_50k.title': 'Happy customers trust Marca3 Aged Garlic',
    'stats_section.stat_90.number': '60',
    'stats_section.stat_90.title':
        'Days of full guarantee &mdash; if your monitor does not back us up, we '
        'refund every penny',
    # el grafico de "Take ONE softgel a day", version ajo en ingles
    'stats_section.image': IMG % 'bz_garlic_4.png',

    # ---------------- tabla comparativa
    # la absorcion 3X era el argumento de la canela; en ajo el eje son los meses
    'comparison_vs.row_absorption.feature_name': '24-Month Ageing, Stated In Months',
    'comparison_vs.row_absorption.text_value_2': '"Aged" With No Number',
    # la cumarina es problema de la canela cassia, no del ajo
    'comparison_vs.row_pure.feature_name': 'S-Allyl Cysteine Declared Per Softgel',
    'comparison_vs.row_pure.text_value_2': 'Heat-Dried Garlic Powder',
    'comparison_vs.row_guarantee.feature_name': '60-Day Guarantee',
}

MUT = '''
mutation($id:ID!, $tr:[TranslationInput!]!){
  translationsRegister(resourceId:$id, translations:$tr){
    userErrors{ field message }
    translations{ key value }
  }
}'''


def gql(q, v):
    s, d = shop.req('bz', 'graphql.json', 'POST', {'query': q, 'variables': v})
    if s != 200:
        raise RuntimeError('HTTP %s %s' % (s, str(d)[:300]))
    if 'errors' in d:
        raise RuntimeError(str(d['errors'])[:500])
    return d['data']


def corto(k):
    return k.split('.json.')[-1].split(':')[0]


if __name__ == '__main__':
    aplicar = '--apply' in sys.argv
    campos = json.load(open(os.path.join(HERE, '_home_i18n.json'), encoding='utf-8'))
    porcorto = {corto(c['key']): c for c in campos}

    faltan = [k for k in NUEVO if k not in porcorto]
    if faltan:
        print('CLAVES QUE NO EXISTEN (abortando):')
        for k in faltan:
            print('   ', k)
        sys.exit(1)

    tr = []
    print('%-52s %s' % ('campo', 'valor nuevo'))
    print('-' * 108)
    for k, v in NUEVO.items():
        c = porcorto[k]
        tr.append({'key': c['key'], 'locale': LOCALE, 'value': v,
                   'translatableContentDigest': c['digest']})
        antes = (c['en'] or '(sin traducir)')
        print('%-52s %s' % (k[-52:], ' '.join(v.split())[:54] or '(vacio)'))
        print('%-52s   antes: %s' % ('', ' '.join(antes.split())[:54]))

    print('\n%d campos' % len(tr))
    if not aplicar:
        print('SIMULACION, no se toca nada. La home espanola no se toca en ningun caso.')
        sys.exit()

    d = gql(MUT, {'id': RID, 'tr': tr})
    r = d['translationsRegister']
    if r['userErrors']:
        print('ERRORES:')
        for e in r['userErrors']:
            print('   ', e)
    print('registradas: %d traducciones' % len(r['translations']))
