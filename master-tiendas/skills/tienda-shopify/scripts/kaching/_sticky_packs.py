# -*- coding: utf-8 -*-
"""Sticky propio de la PDP AR: barra fija abajo que NO agrega al carrito, lleva al bloque de packs de Kaching
(`kaching-bundles-block`) y lo resalta. Aparece cuando el bloque de packs no está a la vista; se oculta cuando sí.
Apaga (disabled) el sticky del tema en la plantilla product.gotas-ar-v3, con respaldo.

  python _sticky_packs.py           -> sube la sección y la engancha en la plantilla
  python _sticky_packs.py --quita   -> vuelve a como estaba (saca la sección propia y reactiva la del tema)
"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import _ar

PLANTILLA = 'templates/product.gotas-ar-v3.json'
SECCION = 'sections/va3-sticky-packs.liquid'
CLAVE = 'va3_sticky_packs'
TEMA_STICKY = 'sticky_add_to_cart_t3Rgf9'

LIQUID = r'''<div class="vsp" id="vsp" aria-hidden="true">
  <div class="vsp__in">
    <div class="vsp__txt">
      <div class="vsp__t">Gotas Marca2</div>
      <div class="vsp__r"><span class="vsp__s">★★★★★</span> 4,7 · +858 reseñas</div>
    </div>
    <button type="button" class="vsp__b" id="vspBtn">ELEGÍ TU PACK<span class="vsp__o">HASTA 60% OFF</span></button>
  </div>
</div>
<style>
  .vsp{position:fixed!important;left:0;right:0;bottom:0;z-index:9950;background:#fff;border-top:1px solid #dfe8e3;
       box-shadow:0 -6px 18px rgba(16,36,28,.10);transform:translateY(110%);transition:transform .28s ease;
       padding:10px 14px calc(10px + env(safe-area-inset-bottom));}
  .vsp.vsp--on{transform:translateY(0)}
  .vsp__in{max-width:1100px;margin:0 auto;display:flex;align-items:center;gap:16px}
  .vsp__txt{flex:1 1 auto;min-width:0}
  .vsp .vsp__t{font-family:Montserrat,Arial,sans-serif!important;font-weight:700!important;font-size:15px!important;
       line-height:1.2!important;color:#10241C!important;letter-spacing:0!important;margin:0!important}
  .vsp .vsp__r{font-family:Poppins,Arial,sans-serif!important;font-weight:400!important;font-size:12px!important;
       line-height:1.3!important;color:#4a5a52!important;letter-spacing:0!important;margin:2px 0 0!important;white-space:normal!important}
  .vsp .vsp__s{color:#f5a623!important;letter-spacing:0!important;white-space:nowrap;margin-right:2px}
  .vsp .vsp__b{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;
       background:#12382C!important;color:#fff!important;border:0!important;border-radius:10px!important;cursor:pointer;
       padding:10px 14px!important;min-width:0;max-width:52%;font-family:Montserrat,Arial,sans-serif!important;font-weight:800!important;
       font-size:15px!important;line-height:1.15!important;letter-spacing:.3px!important;text-transform:none!important}
  .vsp .vsp__o{display:block;font-weight:700!important;font-size:11px!important;color:#9ff0c8!important;letter-spacing:.6px!important;margin-top:2px}
  .vsp .vsp__b:active{transform:scale(.98)}
  @media (min-width:990px){.vsp{padding:12px 24px}.vsp .vsp__b{min-width:240px;font-size:16px!important}}
  kaching-bundles-block.vsp-flash{animation:vspFlash 1.4s ease 1}
  @keyframes vspFlash{0%{box-shadow:0 0 0 0 rgba(25,155,98,.55);border-radius:12px}60%{box-shadow:0 0 0 12px rgba(25,155,98,0)}100%{box-shadow:none}}
</style>
<script>
(function(){
  var bar=document.getElementById('vsp'), btn=document.getElementById('vspBtn');
  if(!bar||!btn) return;
  if(bar.parentNode!==document.body) document.body.appendChild(bar);   /* un transform en un ancestro rompe position:fixed */
  function packs(){return document.querySelector('kaching-bundles-block')||document.querySelector('kaching-bundle')||document.querySelector('product-form, form[action*="/cart/add"]');}
  var visible=false;
  function set(on){ if(on===visible) return; visible=on; bar.classList.toggle('vsp--on',on); bar.setAttribute('aria-hidden',on?'false':'true'); }
  function check(){
    var el=packs(); if(!el){set(false);return;}
    var r=el.getBoundingClientRect(), vh=window.innerHeight||document.documentElement.clientHeight;
    var enVista = r.bottom>80 && r.top<vh-60;
    set(!enVista && window.scrollY>250);
  }
  window.addEventListener('scroll',check,{passive:true}); window.addEventListener('resize',check);
  setInterval(check,700); check();
  btn.addEventListener('click',function(e){
    e.preventDefault(); var el=packs(); if(!el) return;
    var y=el.getBoundingClientRect().top+window.scrollY-90;
    window.scrollTo({top:Math.max(0,y),behavior:'smooth'});
    el.classList.remove('vsp-flash'); void el.offsetWidth; el.classList.add('vsp-flash');
  });
})();
</script>
{% schema %}
{"name":"VA3 Sticky packs","settings":[]}
{% endschema %}
'''


def main():
    shop, tok = _ar.token()
    raw = _ar.asset(shop, tok, PLANTILLA)
    bk = os.path.join(RAIZ, 'backup_tema', '_plantilla_v3_%s.json' % time.strftime('%Y-%m-%d_%H%M'))
    io.open(bk, 'w', encoding='utf-8').write(raw); print('respaldo', bk)
    tp = json.loads(raw)
    if '--quita' in sys.argv:
        tp['sections'].pop(CLAVE, None); tp['order'] = [k for k in tp['order'] if k != CLAVE]
        tp['sections'][TEMA_STICKY].pop('disabled', None)
    else:
        _ar.asset(shop, tok, SECCION, LIQUID); print('subida', SECCION)
        tp['sections'][CLAVE] = {'type': 'va3-sticky-packs', 'settings': {}}
        if CLAVE not in tp['order']: tp['order'].append(CLAVE)
        tp['sections'][TEMA_STICKY]['disabled'] = True
    _ar.asset(shop, tok, PLANTILLA, json.dumps(tp, ensure_ascii=False))
    print('plantilla actualizada · orden:', tp['order'][-3:], '· sticky tema disabled:', tp['sections'][TEMA_STICKY].get('disabled'))


if __name__ == '__main__':
    main()
