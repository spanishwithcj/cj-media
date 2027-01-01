# Resultados de la LVBP sin IA: lo corre GitHub Actions. Uso: python3 auto.py <carpeta_publica> [AAAA-MM-DD]
# Escribe imágenes, reel y textos en <carpeta_publica>/<fecha>/ y un aviso_*.md por cada publicación lista.
import json, sys, pathlib, datetime, subprocess, shutil, tempfile
from zoneinfo import ZoneInfo
HERE = pathlib.Path(__file__).parent; PUB = pathlib.Path(sys.argv[1]); now = datetime.datetime.now(ZoneInfo('America/Caracas'))
DEMO = len(sys.argv) > 2
DATE = sys.argv[2] if DEMO else (now - datetime.timedelta(hours=6)).date().isoformat()
RAW = 'https://raw.githubusercontent.com/spanishwithcj/cj-media/auto-lvbp'
D = PUB/DATE; ST = D/'estado.json'
run = lambda *a: subprocess.run([str(x) for x in a], cwd=HERE, check=True, capture_output=True, text=True).stdout
data = json.loads(subprocess.run(['curl', '-sf', '-m', '30', f'https://statsapi.mlb.com/api/v1/schedule?sportId=17&leagueId=135&date={DATE}'], capture_output=True, text=True, check=True).stdout)
games = [g for dd in data.get('dates', []) for g in dd['games'] if g['status']['detailedState'] not in ('Postponed', 'Cancelled', 'Suspended')]
if not games: print('Sin juegos hoy'); sys.exit(0)
D.mkdir(parents=True, exist_ok=True); tmp = pathlib.Path(tempfile.mkdtemp())
dd, mm = DATE[8:], DATE[5:7]
CIERRE = ("Muchas gracias por leer, y recuerda que si estás fuera de Venezuela y quieres estar al tanto de la LVBP, sígueme en @deportesconcj ⚾\n\n"
          "📘 LVBP · El libro de los datos: récords, estadísticas y curiosidades de la historia de la liga. Link en mi perfil (desde Venezuela, escríbeme por DM y pagas por Pago Móvil)\n\n")
TAG = {'Leones':'#LeonesDelCaracas','Tigres':'#TigresDeAragua','Cardenales':'#CardenalesDeLara','Aguilas':'#AguilasDelZulia','Caribes':'#Caribes','Navegantes':'#Magallanes','Tiburones':'#Tiburones','Bravos':'#BravosDeMargarita'}
def para_tiktok(jpg):   # TikTok: la imagen va como video de 10 s con tu tema (Buffer no pone música)
    mp4 = jpg.with_suffix('.mp4'); m = HERE/'kit/assets/theme2.mp3'
    run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-t', '10', '-i', jpg.resolve(), '-t', '10', '-i', m, '-filter_complex',
        '[0]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.3[f];[f][b]overlay=0:(H-h)/2-60,format=yuv420p[v];[1]afade=t=in:d=0.4,afade=t=out:st=8.5:d=1.5[a1]',
        '-map', '[v]', '-map', '[a1]', '-c:v', 'libx264', '-crf', '20', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', '10', mp4.resolve())
    return mp4.name
def aviso(nombre, titulo, archivos, texto):
    video = next((a for a in archivos if a.endswith('.mp4')), None); foto = next((a for a in archivos if a.endswith('.jpg')), None)
    u = lambda a: f'{RAW}/{DATE}/{a}' if a else None
    (PUB/f'aviso_{nombre}.json').write_text(json.dumps({'titulo': titulo, 'texto': texto, 'video': u(video), 'foto': u(foto), 'tiktok': u(video or para_tiktok(D/foto))}, ensure_ascii=False))
    md = [f'@spanishwithcj **{titulo}**', '']
    for a in archivos:
        u = f'{RAW}/{DATE}/{a}'; md.append(f'![]({u})' if a.endswith('.jpg') else f'🎬 [Descargar el reel]({u})'); md.append('')
    md += ['**Descripción para copiar:**', '```', texto, '```']
    (PUB/f'aviso_{nombre}.md').write_text('\n'.join(md)); (PUB/f'aviso_{nombre}.titulo').write_text(titulo); print('LISTO', titulo)
# ---- en vivo (3er y 6to inning) ----
if not DEMO:
    res = run(sys.executable, 'envivo.py', HERE, (D/'envivo.json').resolve(), tmp/'v').strip().splitlines()[-1]; print('en vivo:', res)
    if res == 'PUBLICAR':
        n = f"envivo_{now:%H%M}.jpg"; shutil.copy(tmp/'v/envivo.jpg', D/n); aviso('1_envivo', f'EN VIVO LVBP {dd}-{mm} {now:%H:%M}', [n], (tmp/'v/envivo.txt').read_text())
# ---- final de la jornada ----
if any(g['status']['abstractGameState'] != 'Final' for g in games): print('Faltan juegos por terminar'); sys.exit(0)
if ST.exists(): print('Resultados listos desde antes'); sys.exit(0)
o = tmp/'r'; run(sys.executable, 'resultados.py', DATE, o)
J = json.load(open(o/'datos.json'))['juegos']
run(sys.executable, 'reel_cards.py', o); run('bash', 'build_reel.sh', o, HERE/'kit/assets/theme2.mp3', f'{dd}-{mm}'); run(sys.executable, 'tabla.py', DATE, tmp/'t')
from PIL import Image
Image.open(o/f'resultados_lvbp_{dd}-{mm}.png').convert('RGB').save(D/'resultados.jpg', quality=92)
shutil.copy(o/f'reel_lvbp_{dd}-{mm}.mp4', D/'reel.mp4'); shutil.copy(tmp/'t/tabla.jpg', D/'tabla.jpg')
sys.argv = ['x', str(o)]
LARGO = {'Leones':'los Leones del Caracas','Tigres':'los Tigres de Aragua','Cardenales':'los Cardenales de Lara','Aguilas':'las Águilas del Zulia','Caribes':'los Caribes de Anzoátegui','Navegantes':'los Navegantes del Magallanes','Tiburones':'los Tiburones de La Guaira','Bravos':'los Bravos de Margarita'}
CITY = {'Herrera':'Barquisimeto','Bernardo':'Valencia','Esparta':'Margarita','Colmenares':'Maracay','Bolivar':'Caracas','Bolívar':'Caracas','Aparicio':'Maracaibo','Carrasquel':'Puerto La Cruz','Carneiro':'La Guaira','Universitario':'Caracas'}
def fig(t):
    x = max(t['bats'], key=lambda x: x['h'] + 3*x['hr'] + 1.5*x['rbi'] + .5*x['r'] + .7*x['d2'] + 1.5*x['d3'] + .5*x['sb'])
    p = []
    if x['hr']: p.append('un jonrón' if x['hr'] == 1 else f"{x['hr']} jonrones")
    if x['d3']: p.append('un triple' if x['d3'] == 1 else f"{x['d3']} triples")
    if x['d2']: p.append('un doble' if x['d2'] == 1 else f"{x['d2']} dobles")
    if x['rbi']: p.append('una impulsada' if x['rbi'] == 1 else f"{x['rbi']} impulsadas")
    s = f"{x['n']} se fue de {x['ab']}-{x['h']}"
    return s + (' con ' + (', '.join(p[:-1]) + ' y ' + p[-1] if len(p) > 1 else p[0]) if p else '')
def pit(t, c): return next((p for p in t['pits'] if f'({c}' in p['note']), None)
par, tags = [], []
for i, g in enumerate(J):
    a, h = g['teams']['away'], g['teams']['home']; W, P = (a, h) if a['R'] > h['R'] else (h, a)
    kw, kp = W['name'].split()[0], P['name'].split()[0]; tags += [TAG[kw], TAG[kp]]
    c = next((v for q, v in CITY.items() if q in g['venue']), g['venue'])
    s = f"En {c}, {LARGO[kw]} derrotaron a {LARGO[kp]} con pizarra de {W['R']} por {P['R']}" + (f" en {g['innings']} innings" if g['innings'] > 9 else '') + f". {fig(W)}."
    w, l, sv = pit(W, 'W'), pit(P, 'L'), pit(W, 'S')
    if w: s += f" La victoria fue para {w['n']}" + (f" y el salvado para {sv['n']}" if sv else '') + '.'
    s += f"\n\nPor los derrotados, {fig(P)}" + (f"; perdió {l['n']}." if l else '.')
    par.append(s)
uno = lambda q: list(dict.fromkeys(q))[:3]
intro = f"¡Buenas noches! Estos fueron los resultados del {dd}-{mm}:" if len(J) > 1 else f"¡Buenas noches! Este fue el resultado del {dd}-{mm}:"
txt = intro + "\n\n" + "\n\n".join(par) + "\n\n" + CIERRE + ' '.join(['#LVBP', '#BeisbolVenezolano'] + uno(tags))
T = json.load(open(tmp/'t/tabla.json')); f = T['filas']
if T['fase'] == 'L':
    arr = [x['eq'] for x in f if x['dif'] == '—']; lider = LARGO[f[0]['eq'].replace('Á', 'A')]
    s = f"{lider[0].upper() + lider[1:]} mandan con récord de {f[0]['w']}-{f[0]['l']}." if len(arr) == 1 else f"{', '.join(arr[:-1])} y {arr[-1]} comparten el primer lugar."
    for m, t in (('F', 'Con boleto a la final: '), ('E', 'Sin opciones: ')):
        q = [x['eq'] for x in f if x['marca'] == m]
        if q: s += f" {t}{', '.join(q)}."
    t2 = f"¡Buenas noches! Así quedó la tabla del Round Robin tras la jornada del {dd}-{mm}:\n\n{s} Los dos primeros van a la Serie Final.\n\n¿Quiénes crees que llegan? Te leo 👇"; tt = 'TABLA del Round Robin'
else:
    a, b = f[:2]; tt = 'SERIE FINAL'
    s = f"{a['eq']}, ¡campeón de la LVBP! La serie terminó {a['w']}-{b['w']} sobre {b['eq']}." if a['w'] >= 4 else f"La Serie Final está {a['w']}-{b['w']}" + (f" a favor de {a['eq']}." if a['w'] > b['w'] else f", empatada entre {a['eq']} y {b['eq']}.")
    t2 = f"¡Buenas noches! {s}\n\n¿Qué te pareció el juego de hoy? Te leo 👇"
t2 += "\n\n" + CIERRE + ' '.join(['#LVBP', '#BeisbolVenezolano'] + uno([TAG[x['eq'].replace('Á', 'A')] for x in f]))
for n, t in (('resultados', txt), ('tabla', t2)): (D/f'{n}.txt').write_text(t); assert len(t) < 2200, len(t)
aviso('2_resultados', f'RESULTADOS LVBP {dd}-{mm}', ['resultados.jpg', 'reel.mp4'], txt); aviso('3_tabla', f'{tt} {dd}-{mm}', ['tabla.jpg'], t2)
ST.write_text(json.dumps({'resultados': True}))
