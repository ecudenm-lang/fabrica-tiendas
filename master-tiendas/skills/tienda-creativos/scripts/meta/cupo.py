# -*- coding: utf-8 -*-
"""Cupo de la Graph API por cuenta: cuanto queda y cuanto falta para recuperarlo.

POR QUE EXISTE
  El 25-ago dejamos UK-ADC37 al **228% del cupo de llamadas** y estuvo 36 minutos sin
  aceptar nada, justo cuando habia que subir creativos. El cupo de `ads_management` escala
  con el GASTO y la ANTIGUEDAD de la cuenta, y UK-ADC37 llevaba $23,84 en toda su vida: es
  el cupo mas bajo que da Meta.

  Lo que lo quemo no fueron las cargas — subir un anuncio son 3 llamadas — sino las
  LECTURAS PAGINADAS: insights de vida entera y creativos leidos uno por uno. Asi que la
  regla es: **subir primero, auditar despues**, y mirar el cupo antes de empezar.

  Meta lo dice en la cabecera `X-Business-Use-Case-Usage` incluso cuando devuelve el 429:
  `call_count` en porcentaje y `estimated_time_to_regain_access` en minutos.

USO
  python -u _cupo.py                     -> las dos cuentas
  python -u _cupo.py 123456789012345     -> una
  python -u _cupo.py --espera            -> bloquea hasta que haya cupo (techo 45 min)
"""
import io, os
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
TOK = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
G = 'https://graph.facebook.com/v21.0/'
CUENTAS = {'123456789012345': 'UK-ADC37 · ajo UK',
           '1234567890123456': 'campana1 · canela'}
TECHO_MIN = 45          # rendirse antes que colgarse: un 429 sin techo son diez minutos
                        # de espera para devolver cero, y eso ya nos paso


def uso(act):
    """(porcentaje_de_llamadas, minutos_para_recuperar) o (None, None) si no lo dice."""
    u = G + 'act_' + act + '?' + urllib.parse.urlencode(
        {'access_token': TOK, 'fields': 'name'})
    try:
        h = urllib.request.urlopen(u, timeout=60).headers
    except urllib.error.HTTPError as e:
        h = e.headers
    except Exception:
        return None, None
    v = h.get('X-Business-Use-Case-Usage')
    if not v:
        return None, None
    try:
        for filas in json.loads(v).values():
            for f in filas:
                if f.get('type') == 'ads_management':
                    return int(f.get('call_count', 0)), int(
                        f.get('estimated_time_to_regain_access', 0))
    except Exception:
        pass
    return None, None


def hay_cupo(act, margen=70):
    """True si se puede tirar sin riesgo. Por encima de `margen` conviene no empezar."""
    p, _ = uso(act)
    return p is None or p < margen


def espera(act, margen=70):
    """Bloquea hasta que baje del margen. Devuelve False si se rinde."""
    for _ in range(TECHO_MIN // 3 + 1):
        p, mins = uso(act)
        if p is None:
            print('  el cupo no viene en las cabeceras; sigo'); return True
        if p < margen:
            print('  cupo al %d%% · adelante' % p); return True
        m = max(1, min(mins or 3, 10))
        print('  cupo al %d%% · Meta dice %d min · espero %d' % (p, mins or 0, m),
              flush=True)
        time.sleep(m * 60)
    print('  rendido tras %d min con el cupo lleno' % TECHO_MIN)
    return False


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    acts = args or list(CUENTAS)
    if '--espera' in sys.argv:
        for a in acts:
            print('%s' % CUENTAS.get(a, a))
            espera(a)
    else:
        for a in acts:
            p, mins = uso(a)
            if p is None:
                print('%-24s sin datos de cupo' % CUENTAS.get(a, a)); continue
            estado = 'LLENO' if p >= 100 else ('al limite' if p >= 70 else 'bien')
            print('%-24s llamadas %3d%%  %-10s recupera en %d min'
                  % (CUENTAS.get(a, a), p, estado, mins))
