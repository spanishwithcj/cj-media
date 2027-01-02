# Publica en Instagram, TikTok y Facebook con Metricool (secreto METRICOOL_TOKEN) o, si no está, con Buffer (BUFFER_KEY). Uso: python3 publicar.py aviso.json   |   python3 publicar.py --probar
# Las claves van en GitHub > Settings > Secrets. Nunca se imprime ni se guarda.
# A TikTok va siempre la imagen como foto: ahí las fotos rinden mucho más que el reel. El reel va a Instagram y Facebook.
# Escribe <aviso>.estado.md con lo que pasó en cada red. Nunca reintenta una publicación: así no salen repetidas.
import json, os, sys, time, urllib.request, urllib.error, pathlib
API = os.environ.get('BUFFER_API', 'https://api.buffer.com'); KEY = os.environ.get('BUFFER_KEY', '').strip()
ESPERA = int(os.environ.get('ESPERA', '15')); REDES = ('instagram', 'tiktok', 'facebook')
# ---------- Metricool ----------
MC = os.environ.get('METRICOOL_API', 'https://app.metricool.com/api'); TOKEN = os.environ.get('METRICOOL_TOKEN', '').strip(); BLOG, USER = '7058133', '5450603'
def mc(metodo, ruta, cuerpo=None):
    u = f"{MC}{ruta}{'&' if '?' in ruta else '?'}blogId={BLOG}&userId={USER}"
    r = urllib.request.Request(u, json.dumps(cuerpo).encode() if cuerpo is not None else None, {'X-Mc-Auth': TOKEN, 'Content-Type': 'application/json', 'User-Agent': 'deportesconcj/1.0'}, method=metodo)
    try: t = urllib.request.urlopen(r, timeout=120).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError('Metricool no aceptó la clave: revisa METRICOOL_TOKEN y que el plan sea Advanced' if e.code in (401, 403) else f'Metricool respondió {e.code}: {e.read().decode(errors="replace")[:300]}')
    d = json.loads(t) if t.strip() else {}
    return d.get('data', d) if isinstance(d, dict) else d
def cuerpo_mc(A, minutos=2, borrador=False, redes=REDES):
    import datetime; from zoneinfo import ZoneInfo
    f = (datetime.datetime.now(ZoneInfo('America/Santiago')) + datetime.timedelta(minutes=minutos)).replace(second=0, microsecond=0)
    v = bool(A['video']); tk = {'privacyOption': 'PUBLIC_TO_EVERYONE', 'title': A['titulo'][:90]}
    if not v: tk['autoAddMusic'] = True
    d = {'autoPublish': True, 'draft': borrador, 'text': A['texto'], 'media': [A['video'] or A['foto']], 'saveExternalMediaFiles': True, 'providers': [{'network': r} for r in redes],
            'publicationDate': {'dateTime': f.strftime('%Y-%m-%dT%H:%M:%S'), 'timezone': 'America/Santiago'},
            'instagramData': {'type': 'REEL', 'showReelOnFeed': True} if v else {'type': 'POST'}, 'facebookData': {'type': 'REEL' if v else 'POST'}, 'tiktokData': tk}
    for r in REDES:
        if r not in redes: d.pop(r + 'Data')
    return d
def esperar(u):
    for _ in range(20):
        try: urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=30); return
        except Exception: time.sleep(ESPERA)
    raise RuntimeError('El archivo no quedó público: ' + u)
def metricool():
    if sys.argv[1] == '--probar':      # crea un borrador para dentro de 2 días y lo borra: no publica nada
        foto = 'https://raw.githubusercontent.com/spanishwithcj/cj-media/main/deportesconcj/lvbp/tabla_final_2026-27.jpg'
        p = mc('POST', '/v2/scheduler/posts', cuerpo_mc({'titulo': 'Prueba de conexión', 'texto': 'Prueba de conexión (borrador)', 'video': None, 'foto': foto}, 2880, True))
        try: assert p.get('media'), 'Metricool guardó la prueba sin la imagen'
        finally: mc('DELETE', f"/v2/scheduler/posts/{p['id']}")
        print('✅ Metricool conectado: aceptó la publicación de prueba con imagen para', ', '.join(x['network'] for x in p['providers']), 'y la borré. No se publicó nada.'); sys.exit(0)
    A = json.load(open(sys.argv[1])); foto = dict(A, video=None)
    envios = [(A, ('instagram', 'facebook')), (foto, ('tiktok',))] if A['video'] and A['foto'] else [(A, REDES)]
    out, ids = [], {}
    for B, redes in envios:
        try:
            esperar(B['video'] or B['foto']); p = mc('POST', '/v2/scheduler/posts', cuerpo_mc(B, redes=redes))
            if not p.get('media'): mc('DELETE', f"/v2/scheduler/posts/{p['id']}"); raise RuntimeError('Metricool no pudo tomar la imagen o el video')
            ids[p['id']] = redes
        except Exception as e: out += [f'- ❌ **{r}**: {e}' for r in redes]
    if ids: time.sleep(0 if ESPERA < 5 else 120)
    est = {}
    for _ in range(40):
        for i, redes in ids.items():
            try: est.update({x['network']: x for x in mc('GET', f'/v2/scheduler/posts/{i}')['providers'] if x['network'] in redes})
            except Exception: pass
        q = [r for v in ids.values() for r in v]
        if all(est.get(r, {}).get('status') in ('PUBLISHED', 'ERROR') for r in q): break
        time.sleep(ESPERA)
    for r in [r for v in ids.values() for r in v]:
        x = est.get(r, {}); e = x.get('status')
        out.append(f"- ✅ **{r}**: [publicado]({x['publicUrl']})" if e == 'PUBLISHED' and x.get('publicUrl') else f'- ✅ **{r}**: publicado' if e == 'PUBLISHED' else f"- ❌ **{r}**: {x.get('detailedStatus')}" if e == 'ERROR' else f'- ⏳ **{r}**: Metricool lo recibió y sigue publicando; revísalo en unos minutos')
    return out
# ---------- Buffer ----------
def gql(q, v=None):
    r = urllib.request.Request(API, json.dumps({'query': q, 'variables': v or {}}).encode(), {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + KEY, 'User-Agent': 'deportesconcj/1.0'})
    try: d = json.loads(urllib.request.urlopen(r, timeout=60).read())
    except urllib.error.HTTPError as e: raise RuntimeError(f'Buffer respondió {e.code}: {e.read().decode(errors="replace")[:300]}')
    if d.get('errors'): raise RuntimeError('; '.join(x.get('message', '?') for x in d['errors']))
    return d['data']
def canales():
    c = {}
    for o in gql('query { account { organizations { id } } }')['account']['organizations']:
        for x in gql('query($i: ChannelsInput!) { channels(input: $i) { id name service type } }', {'i': {'organizationId': o['id']}})['channels']:
            if x['service'] in c and x['service'] in REDES: raise RuntimeError(f"Hay dos canales de {x['service']} en Buffer: deja solo el de Deportes con CJ")
            c[x['service']] = x
    return c
def main():
    if TOKEN: return metricool()
    if not KEY:
        if sys.argv[1] == '--probar': raise RuntimeError('Falta el secreto METRICOOL_TOKEN en GitHub')
        print('Sin clave: solo aviso'); return None
    C = canales(); falta = [r for r in REDES if r not in C]
    if sys.argv[1] == '--probar':
        for r in REDES: print(f"{r}: {C[r]['name']} ({C[r]['type']})" if r in C else f'{r}: NO CONECTADO')
        sys.exit(1 if falta else 0)
    A = json.load(open(sys.argv[1])); out = []; ids = {}
    for u in {x for x in (A['video'], A['foto']) if x}:    # el archivo tiene que estar público antes
        for _ in range(20):
            try: urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=30); break
            except Exception: time.sleep(ESPERA)
        else: raise RuntimeError('El archivo no quedó público: ' + u)
    for r in REDES:
        if r in falta: out.append(f'- ❌ **{r}**: no está conectado en Buffer'); continue
        v = None if r == 'tiktok' else A['video']
        i = {'text': A['texto'], 'channelId': C[r]['id'], 'schedulingType': 'automatic', 'mode': 'shareNow', 'assets': [{'video': {'url': v}} if v else {'image': {'url': A['foto']}}]}
        t = 'reel' if v else 'post'
        if r == 'instagram': i['metadata'] = {'instagram': {'type': t, 'shouldShareToFeed': True}}
        if r == 'facebook': i['metadata'] = {'facebook': {'type': t}}
        try:
            x = gql('mutation($i: CreatePostInput!) { createPost(input: $i) { __typename ... on PostActionSuccess { post { id } } ... on MutationError { message } } }', {'i': i})['createPost']
            if x.get('post'): ids[r] = x['post']['id']
            else: out.append(f"- ❌ **{r}**: {x.get('message')}")
        except Exception as e: out.append(f'- ❌ **{r}**: {e}')
    for _ in range(24):
        for r in list(ids):
            try: p = gql('query($i: PostInput!) { post(input: $i) { status error { message } } }', {'i': {'id': ids[r]}})['post']
            except Exception: continue
            if p['status'] == 'sent': out.append(f'- ✅ **{r}**: publicado'); ids.pop(r)
            elif p['status'] == 'error': out.append(f"- ❌ **{r}**: {(p.get('error') or {}).get('message', 'error')}"); ids.pop(r)
        if not ids: break
        time.sleep(ESPERA)
    out += [f'- ⏳ **{r}**: Buffer lo recibió y sigue publicando; revísalo en unos minutos' for r in ids]
    return out
try: R = main()
except Exception as e:
    print('ERROR', e); R = [f'- ❌ No se publicó en ninguna red: {e}']
    if sys.argv[1] == '--probar': sys.exit(1)
if R is not None:
    ok = all('✅' in x for x in R); print('\n'.join(R))
    pathlib.Path(sys.argv[1]).with_suffix('.estado.md').write_text('\n'.join(R) + ('\n\nNo tienes que hacer nada.\n\n' if ok else '\n\n**Donde haya ❌, publícalo a mano con lo de abajo.**\n\n'))
    pathlib.Path(sys.argv[1]).with_suffix('.marca').write_text('✅' if ok else '⚠️')
