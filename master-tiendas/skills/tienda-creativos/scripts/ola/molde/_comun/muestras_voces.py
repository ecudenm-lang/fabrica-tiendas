# -*- coding: utf-8 -*-
"""Muestras de voz de la Ola 1: cada personaje dice SU línea con 4 voces de la cuenta de ElevenLabs.
Salida: _comun/voces/<personaje>__<nombre>.mp3 + voces.json. Llave por ELEVENLABS_API_KEY. Uso: python -u muestras_voces.py"""
import io, json, os, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'voces'); os.makedirs(OUT, exist_ok=True)
KEY = os.environ['ELEVENLABS_API_KEY']
P = {
 'medico': ("¿Ves esos rayones en tu sartén? Ese recubrimiento no desapareció: terminó en tu comida. Soy médico, y dejé de cocinar en esto hace años.",
            [('Arturo Casares', 'N2HSRirbsHTZ8DE2WqjB'), ('Enrique M. Nieto', 'gbTn1bmCvNgk0QEAVyfM'),
             ('Mauricio', '94zOad0g7T7K4oa7zhDq'), ('Hombre sereno 55', 'CqazG2LXDX3inxKdkTUH')]),
 'abuela': ("Hoy tiré todas mis sartenes, y esta es la razón. Ya veremos. Tiene garantía de por vida… un día va a ser suya.",
            [('Azu', 'D3ws14YxTqcjPaXEOehR'), ('Aurora', 'aYQAm4rWuigkeuRA5i92'),
             ('Regina', 'eBthAb30UYbt2nojGXeA'), ('Rosa (Gabiyoya)', 'iBGVhgcEZS6A5gTOjqSJ')]),
 'hombre': ("Sumé todas las sartenes que compré desde mil novecientos noventa y cinco. No hagan esta cuenta. La más barata me salió la más cara.",
            [('Francisco', 'tI1Rufka5gOIKze9KhpE'), ('Alberto', 'wL6Hwp3E71wGlj2GZKGK'),
             ('Marto', 'ojGau167OE7nUATM1xDa'), ('Roberto', 'gUzzwyvvop8GQmnl2Akf')]),
 'esposa': ("¿Otra sartén? ¿De veinte dólares? ¡Qué ganga!",
            [('Laura D', '0TMU0XAYky7JI2rdHId5'), ('Paloma', 'j3pzCmrdzkT5DUtyT61a'),
             ('Ximena', '22dcXdsgE2CBQsk9cnTY'), ('Verónica', '4abYcAPVNYAKZqvRRSE0')]),
 'empleada': ("Le robé la sartén favorita a la esposa de un millonario. Resulta que los ricos no cocinan en antiadherente. Y esta es la razón.",
              [('Lucía', 'akOBlaKhFd59YlK6xz9u'), ('Gabriela', 'hHjbwzYZW17oh0p05AKv'),
               ('Esme', 'dZtUsFRKkioPsu9syJF6'), ('Maya', 'nbcvT3C2tyOd2OsRAtUf')]),
}
res = {}
for per, (linea, voces) in P.items():
    res[per] = {'linea': linea, 'voces': []}
    modelo = 'eleven_v3' if per == 'empleada' else 'eleven_multilingual_v2'   # la empleada es narradora (modo B, v3)
    for nombre, vid in voces:
        f = '%s__%s.mp3' % (per, vid)
        dst = os.path.join(OUT, f)
        if not os.path.exists(dst):
            body = {'text': linea, 'model_id': modelo, 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}
            r = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128' % vid,
                                       data=json.dumps(body).encode(), headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
            try:
                open(dst, 'wb').write(urllib.request.urlopen(r, timeout=120).read())
            except Exception as ex:
                print('FALLA', per, nombre, str(ex)[:120]); continue
        res[per]['voces'].append({'nombre': nombre, 'id': vid, 'archivo': 'voces/' + f})
        print(per, nombre, 'ok', flush=True)
io.open(os.path.join(AQUI, 'voces.json'), 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
