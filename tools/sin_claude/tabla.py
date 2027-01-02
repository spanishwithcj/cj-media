# Tabla del Round Robin o marcador de la Serie Final (1080x1350). Uso: python3 tabla.py AAAA-MM-DD salida
# Se calcula juego por juego con la API oficial. Escribe tabla.jpg y tabla.json
import json, sys, pathlib, datetime, subprocess, base64
HERE = pathlib.Path(__file__).parent; DATE = sys.argv[1]; OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
T = {'Leones':('Leones','CCS','#1f3f8f'),'Tigres':('Tigres','ARA','#d2142b'),'Cardenales':('Cardenales','LAR','#8b93a3'),'Aguilas':('Águilas','ZUL','#ec6a17'),
     'Caribes':('Caribes','CAR','#f07a1f'),'Navegantes':('Navegantes','MAG','#1f56b5'),'Tiburones':('Tiburones','LAG','#d71f2a'),'Bravos':('Bravos','MAR','#127a8a')}
k = lambda g, s: g['teams'][s]['team']['name'].split()[0].replace('Á', 'A')
d = datetime.date.fromisoformat(DATE)
url = f"https://statsapi.mlb.com/api/v1/schedule?sportId=17&leagueId=135&startDate={d.year}-01-01&endDate={d.year}-02-10&gameType=L,W"
data = json.loads(subprocess.run(['curl', '-sf', '-m', '30', url], capture_output=True, text=True, check=True).stdout)
G, seen = [], set()
for dd in data.get('dates', []):
    for g in dd['games']:
        if g['gamePk'] in seen or k(g,'away') not in T or k(g,'home') not in T: continue
        if g['status']['detailedState'] in ('Postponed', 'Cancelled'): continue
        seen.add(g['gamePk']); G.append((g['officialDate'], g['gameType'], g))
hoy = [t for f, t, _ in G if f == DATE]
fase = 'W' if 'W' in hoy else 'L'
done = [g for f, t, g in G if t == fase and f <= DATE and g['status']['abstractGameState'] == 'Final']
rest = [(k(g,'away'), k(g,'home')) for f, t, g in G if t == fase and not (f <= DATE and g['status']['abstractGameState'] == 'Final')]
R = {}
for f, t, g in G:
    if t == fase:
        for s in ('away', 'home'): R.setdefault(k(g, s), dict(w=0, l=0, rs=0, ra=0, seq='', h2h={}))
for g in done:
    a, h = k(g,'away'), k(g,'home'); ra, rh = g['teams']['away']['score'], g['teams']['home']['score']
    for x, y, p, q in ((a, h, ra, rh), (h, a, rh, ra)):
        r = R[x]; r['rs'] += p; r['ra'] += q; r['w' if p > q else 'l'] += 1; r['seq'] += 'G' if p > q else 'P'
        r['h2h'][y] = r['h2h'].get(y, 0) + (p > q)
pct = lambda r: r['w'] / (r['w'] + r['l']) if r['w'] + r['l'] else 0
orden = sorted(R, key=lambda c: (-pct(R[c]), -sum(R[c]['h2h'].get(o, 0) for o in R if o != c and pct(R[o]) == pct(R[c])), -(R[c]['rs'] - R[c]['ra'])))
marca = {c: '' for c in R}
if fase == 'L' and len(rest) <= 16:   # todas las combinaciones; un empate no asegura ni elimina
    peor, mejor = {c: 0 for c in R}, {c: 9 for c in R}
    for m in range(1 << len(rest)):
        w = {c: R[c]['w'] for c in R}
        for i, (a, h) in enumerate(rest): w[a if m >> i & 1 else h] += 1
        for c in w:
            peor[c] = max(peor[c], sum(w[o] >= w[c] for o in w if o != c)); mejor[c] = min(mejor[c], sum(w[o] > w[c] for o in w if o != c))
    marca = {c: 'F' if peor[c] <= 1 else 'E' if mejor[c] >= 2 else '' for c in R}
def racha(s):
    if not s: return '—'
    n = 1
    while n < len(s) and s[-n-1] == s[-1]: n += 1
    return f'{s[-1]}{n}'
L = R[orden[0]]; filas = []
for c in orden:
    r = R[c]; gb = ((L['w'] - r['w']) + (r['l'] - L['l'])) / 2
    filas.append(dict(eq=T[c][0], code=T[c][1], col=T[c][2], w=r['w'], l=r['l'], dif='—' if gb == 0 else f'{gb:g}', avg=f'{pct(r):.3f}'.lstrip('0') if pct(r) < 1 else '1.000', racha=racha(r['seq']), marca=marca[c]))
json.dump(dict(fase=fase, filas=filas, faltan=len(rest)), open(OUT/'tabla.json', 'w'), ensure_ascii=False, indent=1)
b64 = lambda p, m='image/png': f'data:{m};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
F = lambda p: b64(HERE/'fonts'/p, 'font/woff2')
img = lambda c: f"<div class='lg'><img src='{b64(HERE/'kit/assets'/f'logo_{c}.png')}'></div>"
MES = ['enero', 'febrero'][d.month-1] if d.month <= 2 else ''
if fase == 'L':
    emp = len([1 for f in filas if f['dif'] == '—']) > 1
    tit = 'EMPATE<br><em>ARRIBA</em>' if emp else f"{filas[0]['eq'].upper()}<br><em>MANDA</em>"
    body = "<div class='th'><i>#</i><i></i><i class='l'>EQUIPO</i><i>G</i><i>P</i><i>DIF</i><i>AVG</i><i>RACHA</i></div>"
    for i, f in enumerate(filas, 1):
        mk = f"<sup class='{f['marca']}'>{'FINAL' if f['marca']=='F' else 'FUERA'}</sup>" if f['marca'] else ''
        body += f"<div class='tr {'cut' if i==2 else ''} {'out' if f['marca']=='E' else ''}' style='--c:{f['col']}'><b class='y'>{i}</b>{img(f['code'])}<b class='l'>{f['eq'].upper()}{mk}</b><b>{f['w']}</b><b>{f['l']}</b><b class='dim'>{f['dif']}</b><b class='y'>{f['avg']}</b><b><u class='{f['racha'][0]}'>{f['racha']}</u></b></div>"
    body = f"<div class='tbl'>{body}</div><p class='ley'>Los dos primeros van a la Serie Final</p>"
    kick, sub = 'ROUND ROBIN', f'Tras la jornada del {d.day} de {MES}'
else:
    a, b = filas[0], filas[1]; kick = 'SERIE FINAL'
    tit = f"{a['eq'].upper()}<br><em>{'CAMPEÓN' if a['w'] >= 4 else 'ARRIBA'}</em>" if a['w'] != b['w'] else 'SERIE<br><em>EMPATADA</em>'
    sub = f"Al mejor de siete · tras el {d.day} de {MES}"
    body = "<div class='ser'>" + ''.join(f"<div class='box' style='--c:{x['col']}'>{img(x['code'])}<b>{x['eq'].upper()}</b><strong>{x['w']}</strong></div>" for x in (a, b)) + '</div>'
big = max(len(x) for x in tit.replace('<em>', '').replace('</em>', '').split('<br>'))
css = f"""@font-face{{font-family:A;src:url({F('fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2')})}}@font-face{{font-family:B;src:url({F('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-800-normal.woff2')})}}@font-face{{font-family:C;src:url({F('fontsource-courier-prime-5.3.0/files/courier-prime-latin-700-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1350px;overflow:hidden;color:#fff;font-family:A;position:relative;background:radial-gradient(ellipse at 80% 10%,#244a96,#13285a 38%,#0a1530 70%,#070e20)}}
.dots{{position:absolute;inset:0;background:radial-gradient(rgba(120,160,255,.25) 1.7px,transparent 1.9px) 0 0/13px 13px;-webkit-mask-image:radial-gradient(ellipse at 80% 12%,#000,transparent 62%)}}
.hero{{position:relative;height:500px;padding:50px 54px}}.lv{{position:absolute;right:54px;top:96px;width:300px;height:300px;background:#fff;border-radius:44px;transform:rotate(4deg);display:flex;align-items:center;justify-content:center;box-shadow:12px 12px 0 #d7192d}}.lv img{{width:240px}}
.tag{{display:inline-block;background:#f4c21f;color:#0a1530;font-size:48px;padding:4px 22px;transform:rotate(-2deg)}}h1{{font-weight:400;font-size:{min(138, int(590/(.47*big)))}px;line-height:1.02;margin-top:28px}}h1 em{{font-style:normal;color:#f4c21f}}.sub{{font-family:C;font-size:31px;margin-top:20px}}
.tbl{{position:relative;margin:0 34px;background:rgba(6,12,28,.74);border:2px solid rgba(255,255,255,.14);border-radius:20px;padding:8px 18px}}.th,.tr{{display:grid;grid-template-columns:50px 96px minmax(0,1fr) 76px 76px 92px 126px 116px;align-items:center;text-align:center;column-gap:8px}}
.th{{height:54px;border-bottom:2px solid #f4c21f}}.th i{{font:normal 25px C;color:#f4c21f}}.l{{text-align:left}}.tr{{height:104px;border-bottom:1px solid rgba(255,255,255,.12)}}.tr:last-child{{border:0}}.tr b{{font-weight:400;font-size:52px;white-space:nowrap}}.tr .l{{font-size:43px;border-left:9px solid var(--c);padding-left:14px;line-height:1.3}}.tr.cut{{border-bottom:4px dashed #f4c21f}}.out{{opacity:.5}}
.lg{{width:88px;height:88px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;margin:auto}}.lg img{{width:72px;height:72px;object-fit:contain}}.y{{color:#f4c21f}}.dim{{color:#9fb0cf}}u{{text-decoration:none;font:37px B;padding:2px 12px;border-radius:8px;background:#6b7280}}u.G{{background:#1fb45a}}u.P{{background:#e3263b}}
sup{{font:20px B;padding:1px 6px;border-radius:6px;margin-left:6px;background:#6b7280;vertical-align:middle}}sup.F{{background:#1fb45a}}.ley{{position:relative;text-align:center;font:32px B;margin-top:14px;color:#f4c21f}}
.ser{{position:relative;display:flex;gap:28px;margin:10px 50px}}.box{{flex:1;height:640px;border-radius:30px;background:linear-gradient(160deg,var(--c),#0a1530 88%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}}.box .lg{{width:250px;height:250px;margin:0}}.box .lg img{{width:196px;height:196px}}.box b{{font-weight:400;font-size:66px}}.box strong{{font-weight:400;font-size:230px;line-height:1;color:#f4c21f}}
footer{{position:absolute;left:0;right:0;bottom:0;height:128px;background:rgba(0,0,0,.45);border-top:5px solid #f4c21f;display:flex;align-items:center;justify-content:space-between;padding:0 44px;font-size:64px}}footer img{{height:98px}}footer em{{font-style:normal;color:#f4c21f}}.soc{{display:flex;gap:12px}}.soc div{{width:48px;height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center}}.soc svg{{width:30px;fill:#fff}}"""
ic = lambda n: open(HERE/f'ic_{n}.txt').read().strip()
soc = ''.join(f"<div style='background:{c}'><svg viewBox='0 0 24 24'><path d='{ic(n)}'/></svg></div>" for n, c in (('instagram','#e1306c'),('tiktok','#111'),('youtube','#f00'),('facebook','#1877f2')))
html = f"<meta charset='utf-8'><style>{css}</style><div class='dots'></div><div class='hero'><div class='tag'>{kick}</div><h1>{tit}</h1><div class='sub'>{sub}</div><div class='lv'><img src='{b64(HERE/'kit/assets/logo_LVBP.png')}'></div></div>{body}<footer><img src='{b64(HERE/'kit/assets/cj_logo_transparente.png')}'><div class='soc'>{soc}</div><span><em>@</em>deportesconcj</span></footer>"
(OUT/'tabla.html').write_text(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350}); pg.goto('file://' + str((OUT/'tabla.html').resolve())); pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT/'tabla.png')); b.close()
from PIL import Image
Image.open(OUT/'tabla.png').convert('RGB').save(OUT/'tabla.jpg', quality=92); print('OK tabla', fase)
