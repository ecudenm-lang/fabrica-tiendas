# -*- coding: utf-8 -*-
"""Pausa (--pausa) o enciende (--enciende) a nivel CAMPAÑA las 4 copias del 05-nov (DLG ONE/RT/ZOMBIE + PANDA 5).
La tarea programada «Marca1_enciende_6am_MX» corre --enciende el 06-nov 06:00 México. Log en _log_on_off.txt."""
import io, os, sys, time, datetime
sys.argv = [sys.argv[0], 'DLG_ONE'] + sys.argv[1:]
import _copia_cuenta as C
CAMPANAS = {'DLG_ONE': '123456789012345678', 'DLG_RT': '123456789012345678', 'DLG_ZOMBIE': '123456789012345678', 'PANDA5': '123456789012345678'}
estado = 'ACTIVE' if '--enciende' in sys.argv else 'PAUSED'
log = io.open(os.path.join(C.RAIZ, '_log_on_off.txt'), 'a', encoding='utf-8')
for tag, cid in CAMPANAS.items():
    for i in range(5):
        try:
            C.req(cid, {'status': estado}); s = C.req('%s?fields=status,effective_status' % cid)
            msg = '%s %s %s → %s / %s' % (datetime.datetime.now().isoformat(timespec='seconds'), tag, cid, s['status'], s['effective_status']); break
        except Exception as e:
            msg = '%s %s %s ERROR %s' % (datetime.datetime.now().isoformat(timespec='seconds'), tag, cid, str(e)[:200]); time.sleep(30)
    print(msg, flush=True); log.write(msg + '\n')
