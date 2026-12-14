# Baja de Meta un video por (grupo, duracion distinta) y lo pasa por Scribe. Resumible.
import sys; sys.argv=['x','none']
exec(open('_inventario.py',encoding='utf-8').read().split("modo =")[0])
import os, subprocess, uuid
KEY = os.environ['ELEVENLABS_API_KEY']  # SECRETO
for d in ('videos','_mp3','_transcripts'): os.makedirs(d, exist_ok=True)
Gs=json.load(io.open('_grupos.json',encoding='utf-8'))
META='_videos_meta.json'
meta=json.load(io.open(META,encoding='utf-8')) if os.path.exists(META) else {}
for g in Gs:
    for v in g['videos']:
        if v in meta: continue
        try: meta[v]=get(v,{'fields':'source,length,created_time,picture,permalink_url'})
        except BaseException as e: meta[v]={"error":str(e)[:100]}
        json.dump(meta,io.open(META,'w',encoding='utf-8'),ensure_ascii=False)
print('meta ok',len(meta),flush=True)

def scribe(path):
    bnd='----el'+uuid.uuid4().hex; body=b''
    for k,v in [('model_id','scribe_v1'),('language_code','es'),('timestamps_granularity','word')]:
        body+=('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'%(bnd,k,v)).encode()
    body+=('--%s\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'%bnd).encode()
    body+=io.open(path,'rb').read()+b'\r\n'+('--%s--\r\n'%bnd).encode()
    r=urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text',data=body,headers={'xi-api-key':KEY,'Content-Type':'multipart/form-data; boundary='+bnd})
    with urllib.request.urlopen(r,timeout=300) as f: return json.loads(f.read())

segundos=0
for g in Gs:
    vistos=set()
    vs=sorted(g['videos'],key=lambda v:-(meta.get(v,{}).get('length') or 0))
    for v in vs:
        m=meta.get(v,{})
        if not m.get('source'): continue
        L=round(m.get('length') or 0)
        if L in vistos: continue
        vistos.add(L)
        mp4='videos/%s.mp4'%v; mp3='_mp3/%s.mp3'%v; js='_transcripts/%s.json'%v
        if not os.path.exists(mp4):
            try: urllib.request.urlretrieve(m['source'],mp4)
            except Exception as e: print('fallo baja',v,e,flush=True); continue
        if not os.path.exists(mp3):
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mp4,'-vn','-ac','1','-ar','22050','-b:a','64k',mp3])
        if not os.path.exists(mp3): print('sin audio',v); continue
        if not os.path.exists(js):
            for i in range(3):
                try:
                    r=scribe(mp3); io.open(js,'w',encoding='utf-8').write(json.dumps(r,ensure_ascii=False)); break
                except Exception as e:
                    print('scribe err',v,repr(e)[:150],flush=True); time.sleep(8)
        segundos+=L
        print('ok %s %4ds %s'%(v,L,g['ads'][0]['nombre'][:50]),flush=True)
print('FIN segundos',segundos)
