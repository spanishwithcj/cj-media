# Resultados LVBP de un día -> imagen 1080x1350 (formato de colores de Deportes con CJ) + datos.json
# Uso: python3 lvbp_resultados.py 2026-10-22 [carpeta_salida]
# Necesita junto al script: kit/assets/*.png, fonts/ (fontsource anton, barlow-condensed), ic_*.txt
import json, sys, base64, pathlib, subprocess, datetime

HERE = pathlib.Path(__file__).parent
DATE = sys.argv[1]
OUTD = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else '.'); OUTD.mkdir(parents=True, exist_ok=True)
API = 'https://statsapi.mlb.com/api/v1'

def get(url, path):
    subprocess.run(['curl', '-s', '-m', '25', '-o', str(path), url], check=True)
    return json.load(open(path))

# nombre API -> (corto, código logo, color principal, color oscuro)
TEAMS = {
 'Leones del Caracas': ('Leones', 'CCS', '#1f3f8f', '#14285c'),
 'Tigres de Aragua': ('Tigres', 'ARA', '#d2142b', '#8e0d1d'),
 'Cardenales de Lara': ('Cardenales', 'LAR', '#2a2d33', '#0e0f12'),
 'Aguilas del Zulia': ('Águilas', 'ZUL', '#ec6a17', '#a8460a'),
 'Caribes de Anzoategui': ('Caribes', 'CAR', '#f07a1f', '#ab500c'),
 'Navegantes del Magallanes': ('Navegantes', 'MAG', '#1f56b5', '#123677'),
 'Tiburones de La Guaira': ('Tiburones', 'LAG', '#d71f2a', '#8f121a'),
 'Bravos de Margarita': ('Bravos', 'MAR', '#127a8a', '#0a4a55')}
ACC = {'Lopez':'López','Suarez':'Suárez','Hernandez':'Hernández','Martinez':'Martínez','Gonzalez':'González',
 'Gomez':'Gómez','Ramirez':'Ramírez','Rodriguez':'Rodríguez','Perez':'Pérez','Jose':'José','Ramon':'Ramón',
 'Angel':'Ángel','Jesus':'Jesús','Nunez':'Núñez','Sanchez':'Sánchez','Fernandez':'Fernández','Diaz':'Díaz',
 'Garcia':'García','Marquez':'Márquez','Yanez':'Yánez','Vazquez':'Vázquez','Marchan':'Marchán','Berrios':'Berríos',
 'Simon':'Simón','Andres':'Andrés','Oscar':'Óscar','Ruben':'Rubén','Hernan':'Hernán','Alvarez':'Álvarez',
 'Velasquez':'Velásquez','Victor':'Víctor','Gutierrez':'Gutiérrez','Benitez':'Benítez','Jimenez':'Jiménez',
 'Martin':'Martín','German':'Germán','Ivan':'Iván','Adrian':'Adrián','Julian':'Julián','Sebastian':'Sebastián'}
import unicodedata
def acc(n): return ' '.join(ACC.get(w, w) for w in unicodedata.normalize('NFC', n).split())

def score(x): return x['h'] + 3*x['hr'] + 1.5*x['rbi'] + .5*x['r'] + .7*x['d2'] + 1.5*x['d3'] + .5*x['sb']
def line(x):
    p = [f"{x['ab']}-{x['h']}"]
    if x['hr']: p.append(f"{x['hr']} HR" if x['hr'] > 1 else 'HR')
    if x['d3']: p.append('3B')
    if x['d2']: p.append(f"{x['d2']} 2B" if x['d2'] > 1 else '2B')
    if x['rbi']: p.append(f"{x['rbi']} CI")
    if x['sb']: p.append(f"{x['sb']} BR")
    return ' · '.join(p)

# ---------- datos ----------
sched = get(f'{API}/schedule?sportId=17&date={DATE}&hydrate=linescore,decisions', OUTD/'sched.json')
games, pendientes = [], []
for dt in sched.get('dates', []):
    for g in dt['games']:
        a, h = g['teams']['away']['team']['name'], g['teams']['home']['team']['name']
        if a not in TEAMS: continue
        if g['status']['abstractGameState'] != 'Final' or g['status']['detailedState'] in ('Postponed', 'Cancelled'):
            pendientes.append(f"{TEAMS[a][0]} vs {TEAMS[h][0]}: {g['status']['detailedState']}"); continue
        box = get(f"{API}/game/{g['gamePk']}/boxscore", OUTD/f"box_{g['gamePk']}.json")
        ls = g['linescore']
        game = {'venue': g['venue']['name'], 'innings': ls.get('currentInning', 9), 'teams': {}}
        recs = {sd: g['teams'][sd].get('leagueRecord', {}) for sd in ('away', 'home')}
        for side in ('away', 'home'):
            t = box['teams'][side]; bats, pits = [], []
            for p in t['players'].values():
                s = p['stats'].get('batting', {})
                if s.get('atBats', 0) or s.get('baseOnBalls', 0):
                    bats.append(dict(n=acc(p['person']['fullName']), ab=s['atBats'], h=s['hits'], hr=s['homeRuns'], rbi=s['rbi'],
                        r=s['runs'], d2=s['doubles'], d3=s['triples'], bb=s['baseOnBalls'], sb=s.get('stolenBases', 0)))
                ps = p['stats'].get('pitching', {})
                if ps.get('inningsPitched'):
                    sp = p.get('seasonStats', {}).get('pitching', {})
                    pits.append(dict(n=acc(p['person']['fullName']), ip=ps['inningsPitched'], h=ps['hits'], r=ps['runs'], er=ps['earnedRuns'],
                        so=ps['strikeOuts'], bb=ps['baseOnBalls'], note=ps.get('note') or '', w=sp.get('wins'), l=sp.get('losses'), sv=sp.get('saves')))
            order = {pid: i for i, pid in enumerate(t.get('battingOrder', []))}
            game['teams'][side] = dict(name=t['team']['name'], R=ls['teams'][side]['runs'], H=ls['teams'][side]['hits'],
                                       E=ls['teams'][side]['errors'], W=recs[side].get('wins'), L=recs[side].get('losses'), bats=bats, pits=pits)
        games.append(game)

json.dump({'fecha': DATE, 'juegos': games, 'pendientes': pendientes}, open(OUTD/'datos.json', 'w'), ensure_ascii=False, indent=1)
if not games:
    print('SIN_JUEGOS', pendientes); sys.exit(0)

def dec(t, k):
    for p in t['pits']:
        if k == 'W' and '(W' in p['note']: return f"{p['n']} ({p['w']}-{p['l']})"
        if k == 'L' and '(L' in p['note']: return f"{p['n']} ({p['w']}-{p['l']})"
        if k == 'S' and '(S' in p['note']: return f"{p['n']} ({p['sv']})"

# ---------- imagen ----------
def b64(p, mime='image/png'): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def font(p): return b64(HERE/'fonts'/p, 'font/woff2')
def ic(n): return open(HERE/f'ic_{n}.txt').read().strip()
DIAS = ['LUNES','MARTES','MIÉRCOLES','JUEVES','VIERNES','SÁBADO','DOMINGO']
MESES = ['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
d = datetime.date.fromisoformat(DATE)
fecha_txt = f"{DIAS[d.weekday()]} {d.day} DE {MESES[d.month-1]} · {d.year}"

n = len(games)
BH = {1: 470, 2: 440, 3: 300, 4: 222}[min(n, 4)]   # alto del bloque de cada juego
LOGO = {1: 240, 2: 210, 3: 128, 4: 92}[min(n, 4)]
SC = {1: 170, 2: 150, 3: 108, 4: 84}[min(n, 4)]
DISC = {'LAR'}
def logo_html(code, size=None):
    img = f"<img class='logo' src='{b64(HERE/'kit/assets'/f'logo_{code}.png')}'>"
    return f"<div class='disc'>{img}</div>" if code in DISC else img
figura = None
blocks = ''
for g in games:
    a, h = g['teams']['away'], g['teams']['home']
    win = 'away' if a['R'] > h['R'] else 'home'
    halves, rows = '', ''
    for side, t in (('away', a), ('home', h)):
        short, code, c1, c2 = TEAMS[t['name']]
        best = max(t['bats'], key=score)
        if figura is None or score(best) > score(figura[0]): figura = (best, short, c1)
        halves += f'''<div class="half {side}" style="--c1:{c1};--c2:{c2}">
          {logo_html(code)}
          <div class="nmrow"><div class="tn">{short.upper()}</div><div class="he">{t['W']}-{t['L']}</div></div></div>'''
        pit = []
        if side == win:
            pit.append(('G', dec(t, 'W'), '#1fb45a'))
            if dec(t, 'S'): pit.append(('SV', dec(t, 'S'), '#2f6fe0'))
        else:
            pit.append(('P', dec(t, 'L'), '#e3263b'))
        pits = '<div class="pl">' + ' &nbsp;'.join(f'<b style="background:{c}">{k}</b>{v}' for k, v, c in pit if v) + '</div>'
        rows += f'''<div class="row {side}"><div class="star">★ {best['n']} <span>{line(best)}</span></div>{pits}</div>'''
    xi = f'<div class="xi">{g["innings"]} INNINGS</div>' if g['innings'] > 9 else ''
    wa, wh = ('w', 'l') if win == 'away' else ('l', 'w')
    blocks += f'''<div class="game"><div class="top">{halves}
      <div class="sb"><span class="{wa}">{a['R']}</span><i>-</i><span class="{wh}">{h['R']}</span>{xi}</div></div>
      <div class="rows">{rows}</div></div>'''

fb, fteam, fcol = figura
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({font('fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:B;font-weight:700;src:url({font('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-700-normal.woff2')})}}
@font-face{{font-family:B;font-weight:800;src:url({font('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-800-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;background:#0d1320;color:#fff;font-family:B;display:flex;flex-direction:column}}
header{{height:168px;display:flex;align-items:center;gap:24px;padding:0 40px;position:relative}}
header:after{{content:"";position:absolute;left:0;right:0;bottom:0;height:7px;background:linear-gradient(90deg,#f4c21f 33.3%,#1f4fb5 33.3% 66.6%,#d8202f 66.6%)}}
.lv{{width:130px;height:118px;background:#fff;border-radius:18px;padding:8px;transform:rotate(-3deg);box-shadow:6px 6px 0 #d8202f}}
.lv img{{width:100%;height:100%;object-fit:contain}}
h1{{font-family:A;font-size:84px;line-height:1}} h1 em{{font-style:normal;color:#f4c21f}}
.dt{{font-weight:800;font-size:31px;letter-spacing:4px;color:#b9c3d8;margin-top:4px}}
.fin{{margin-left:auto;background:#f4c21f;color:#0d1320;font-family:A;font-size:40px;padding:6px 24px;transform:skew(-10deg)}}
main{{flex:1;display:flex;flex-direction:column;gap:{14 if n>=3 else 22}px;padding:{20 if n>=3 else 30}px 36px 0}}
.game{{border-radius:18px;overflow:hidden;background:#161e2e}}
.top{{height:{BH-70}px;display:flex;position:relative}}
.half{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;
  background:repeating-linear-gradient(-55deg,transparent 0 22px,rgba(255,255,255,.06) 22px 44px),linear-gradient(135deg,var(--c1),var(--c2))}}
  .half.away{{padding-right:150px}} .half.home{{padding-left:150px}}
.half.away{{clip-path:polygon(0 0,100% 0,calc(100% - 70px) 100%,0 100%);margin-right:-40px}}
.half.home{{clip-path:polygon(70px 0,100% 0,100% 100%,0 100%);margin-left:-40px}}
.logo{{height:{LOGO}px;max-width:{int(LOGO*1.35)}px;object-fit:contain;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))}}
.disc{{width:{int(LOGO*(1.0 if n>=4 else 1.22))}px;height:{int(LOGO*(1.0 if n>=4 else 1.22))}px;border-radius:50%;background:#0d1320;border:4px solid rgba(255,255,255,.85);display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.45)}}
.disc .logo{{height:{int(LOGO*.72)}px;max-width:{int(LOGO*.9)}px}}
.nmrow{{display:flex;flex-direction:{'row' if n>=4 else 'column'};align-items:center;gap:{12 if n>=4 else 0}px}}
.tn{{font-family:A;font-size:{40 if n>=4 else 44 if n>=3 else 56}px;line-height:1;margin-top:4px;text-shadow:0 3px 0 rgba(0,0,0,.35)}}
.he{{font-weight:800;font-size:{28 if n>=4 else 30 if n>=3 else 38}px;letter-spacing:3px;background:rgba(0,0,0,.35);padding:0 14px;border-radius:6px;margin-top:4px}}
.sb{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) skew(-8deg);background:#0d1320;border:4px solid #f4c21f;border-radius:16px;
  padding:0 30px;display:flex;align-items:center;gap:22px;font-family:A;font-size:{SC}px;line-height:1.25;box-shadow:0 8px 20px rgba(0,0,0,.5)}}
.sb .w{{color:#fff}} .sb .l{{color:#7f8aa3}} .sb i{{font-style:normal;color:#f4c21f;font-size:{int(SC*.45)}px}}
.xi{{position:absolute;bottom:-18px;left:50%;transform:translateX(-50%);background:#e3263b;font-family:B;font-weight:800;font-size:22px;padding:0 10px;border-radius:5px;white-space:nowrap;line-height:1.4}}
.rows{{height:70px;display:flex}}
.row{{flex:1;padding:6px 18px;display:flex;flex-direction:column;justify-content:center;gap:2px}}
.row.away{{border-right:3px solid #0d1320}} .row.home{{align-items:flex-end;text-align:right}}
.star{{font-weight:800;font-size:23px;color:#f4c21f;line-height:1}} .star span{{color:#fff;font-weight:700}}
.pl{{font-weight:700;font-size:23px;line-height:1.05}} .pl b{{display:inline-block;min-width:30px;text-align:center;border-radius:5px;margin-right:7px;padding:0 4px;font-weight:800}}
.fig{{margin:{14 if n>=3 else 22}px 36px 0;height:74px;display:flex;align-items:center;gap:18px;background:#f4c21f;color:#0d1320;border-radius:14px;padding:0 20px;border-left:14px solid {fcol}}}
.fig .k{{font-family:A;font-size:34px;background:#0d1320;color:#f4c21f;padding:2px 12px;border-radius:7px;transform:skew(-8deg)}}
.fig .v{{font-weight:800;font-size:34px;line-height:1}} .fig .v span{{font-weight:700;font-size:28px;margin-left:8px}}
footer{{height:140px;margin-top:auto;display:flex;align-items:center;gap:24px;padding:0 40px;background:#0a0f1a}}
footer img{{height:104px}}
.soc{{display:flex;gap:16px}}
.soc div{{width:52px;height:52px;border-radius:12px;display:flex;align-items:center;justify-content:center}}
.soc svg{{width:32px;height:32px;fill:#fff}}
.hd{{margin-left:auto;font-family:A;font-size:76px}} .hd em{{font-style:normal;color:#f4c21f}}
</style></head><body>
<header><div class="lv"><img src="{b64(HERE/'kit/assets/logo_LVBP.png')}"></div>
<div><h1>RESULTADOS <em>LVBP</em></h1><div class="dt">{fecha_txt}</div></div><div class="fin">FINAL</div></header>
<main>{blocks}</main>
<div class="fig"><div class="k">FIGURA DEL DÍA</div><div class="v">{fb['n']}<span>{fteam} · {line(fb)}</span></div></div>
<footer><img src="{b64(HERE/'kit/assets/cj_logo_transparente.png')}">
<div class="soc">{''.join(f'<div style="background:{bg}"><svg viewBox="0 0 24 24"><path d="{ic(k)}"/></svg></div>' for k,bg in [('instagram','linear-gradient(45deg,#f9a03f,#e1306c,#833ab4)'),('tiktok','#111'),('youtube','#ff0000'),('facebook','#1877f2')])}</div>
<div class="hd"><em>@</em>deportesconcj</div></footer></body></html>'''
(OUTD/'page.html').write_text(html)
from playwright.sync_api import sync_playwright
out = OUTD/f'resultados_lvbp_{d.strftime("%d-%m")}.png'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    pg.goto('file://' + str((OUTD/'page.html').resolve())); pg.wait_for_timeout(600)
    pg.screenshot(path=str(out)); b.close()
print('OK', out, 'pendientes:', pendientes)

# ---------- tabla de posiciones (estilo El Replay / Aparicio) ----------
SHORT2CODE = {'Leones': 'CCS', 'Tigres': 'ARA', 'Cardenales': 'LAR', 'Aguilas': 'ZUL', 'Águilas': 'ZUL', 'Caribes': 'CAR',
              'Navegantes': 'MAG', 'Tiburones': 'LAG', 'Bravos': 'MAR'}
CODE2 = {v[1]: v for v in TEAMS.values()}
st = get(f'{API}/standings?leagueId=135&season={d.year}&date={DATE}', OUTD/'standings.json')
rows = []
for r in st.get('records', []):
    for t in r['teamRecords']:
        code = SHORT2CODE.get(t['team']['name'].split()[0]) or SHORT2CODE.get(acc(t['team']['name']).split()[0])
        rows.append(dict(code=code, w=t['wins'], l=t['losses'], pct=t['winningPercentage'],
                         streak=(t.get('streak') or {}).get('streakCode', ''),
                         rs=t.get('runsScored', 0), ra=t.get('runsAllowed', 0)))
# --- orden con los criterios de desempate de la LVBP (Condiciones de Campeonato, cláusula 1.04.1) ---
# b) serie particular entre los empatados, c) diferencia de carreras entre ellos, d) carreras anotadas entre ellos,
# e) diferencia de carreras general, f) carreras anotadas general.
H2H = {}  # (a, b) -> [victorias de a sobre b, carreras de a vs b, carreras de b vs a]
try:
    _ss = get(f'{API}/schedule?sportId=17&leagueId=135&startDate={d.year}-09-01&endDate={DATE}&gameType=R', OUTD/'temporada.json')
    for _dd in _ss.get('dates', []):
        for _g in _dd['games']:
            if _g.get('gameType') != 'R' or _g['status'].get('abstractGameState') != 'Final': continue
            _A, _B = _g['teams']['away'], _g['teams']['home']
            _ca = SHORT2CODE.get(acc(_A['team']['name']).split()[0]) or SHORT2CODE.get(_A['team']['name'].split()[0])
            _cb = SHORT2CODE.get(acc(_B['team']['name']).split()[0]) or SHORT2CODE.get(_B['team']['name'].split()[0])
            if not _ca or not _cb: continue
            for _x, _y, _X, _Y in ((_ca, _cb, _A, _B), (_cb, _ca, _B, _A)):
                h = H2H.setdefault((_x, _y), [0, 0, 0])
                h[0] += 1 if _X.get('isWinner') else 0; h[1] += _X.get('score', 0); h[2] += _Y.get('score', 0)
except Exception as _e:
    print('aviso: sin serie particular', _e)
def _desempate(grupo):
    def k(x):
        c = x['code']; otros = [y['code'] for y in grupo if y['code'] != c]
        hw = sum(H2H.get((c, o), [0, 0, 0])[0] for o in otros)
        hrs = sum(H2H.get((c, o), [0, 0, 0])[1] for o in otros); hra = sum(H2H.get((c, o), [0, 0, 0])[2] for o in otros)
        return (-hw, -(hrs - hra), -hrs, -(x['rs'] - x['ra']), -x['rs'])
    return sorted(grupo, key=k)
rows.sort(key=lambda x: (-float(x['pct']), -x['w']))
_orden = []
for _p in sorted({x['pct'] for x in rows}, key=lambda v: -float(v)):
    _orden += _desempate([x for x in rows if x['pct'] == _p])
rows = _orden
lw, ll = rows[0]['w'], rows[0]['l']
for x in rows:
    gb = ((lw - x['w']) + (x['l'] - ll)) / 2
    x['gb'] = '—' if gb == 0 else (str(int(gb)) if gb == int(gb) else f'{gb:.1f}')
    s_ = x['streak']
    x['rk'] = ('G' + s_[1:]) if s_.startswith('W') else ('P' + s_[1:]) if s_.startswith('L') else s_
# --- clasificación matemática (56 juegos; 1-4 directo al Round Robin, 5-6 Serie del Comodín, 7-8 fuera) ---
# Usa el calendario real de los juegos que faltan y prueba todas las combinaciones de resultados.
# Un empate en el último puesto clasificatorio NO asegura nada: el 6to lugar empatado se resuelve en el terreno (cláusula 1.04.3)
# y el 4to por criterios de desempate; por eso, para marcar RR/C se cuentan también los que podrían igualarlo.
# Para la E (eliminado) solo cuentan los que lo superarían, porque con un empate todavía tendría opción.
JUEGOS = 56
def _code(n):
    t = TEAMS.get(n) or TEAMS.get(unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode())
    return t[1] if t else None
_fin = (d + datetime.timedelta(days=45)).isoformat()
_sig = (d + datetime.timedelta(days=1)).isoformat()
try:
    rs = get(f'{API}/schedule?sportId=17&leagueId=135&startDate={_sig}&endDate={_fin}&gameType=R', OUTD/'resto.json')
    RESTO = [(_code(g['teams']['away']['team']['name']), _code(g['teams']['home']['team']['name']))
             for dd in rs.get('dates', []) for g in dd['games'] if g.get('gameType') == 'R']
    RESTO = [g for g in RESTO if g[0] and g[1]]
    print('juegos restantes LVBP:', len(RESTO))
except Exception:
    RESTO = None
W0 = {x['code']: x['w'] for x in rows}
peor = {c: 0 for c in W0}; mejor = {c: 9 for c in W0}
if RESTO is not None and len(RESTO) <= 22:
    n = len(RESTO)
    for m in range(1 << n):
        w = dict(W0)
        for i, (a_, h_) in enumerate(RESTO): w[a_ if m >> i & 1 else h_] += 1
        for c in w:
            ge = sum(1 for u in w if u != c and w[u] >= w[c])
            gt = sum(1 for u in w if u != c and w[u] > w[c])
            if ge > peor[c]: peor[c] = ge
            if gt < mejor[c]: mejor[c] = gt
else:  # muchos juegos por delante: cota simple con el máximo de victorias posibles
    MX = {x['code']: x['w'] + max(0, JUEGOS - x['w'] - x['l']) for x in rows}
    for c in W0:
        peor[c] = sum(1 for u in W0 if u != c and MX[u] >= W0[c])
        mejor[c] = sum(1 for u in W0 if u != c and W0[u] > MX[c])
for x in rows:
    c = x['code']
    x['clasif'] = 'RR' if peor[c] <= 3 else 'C' if peor[c] <= 5 else 'E' if mejor[c] >= 6 else ''
# Ronda regular terminada: el orden final ya trae aplicados los desempates, así que manda el puesto.
FINAL_RR = RESTO == [] and all(x['w'] + x['l'] >= JUEGOS for x in rows)
if FINAL_RR:
    for i, x in enumerate(rows): x['clasif'] = 'RR' if i < 4 else 'PI' if i < 6 else 'E'
lead = CODE2[rows[0]['code']]
tied = [x for x in rows if x['gb'] == '—']
titulo = f"{lead[0].upper()}<br><em>MANDA</em>" if len(tied) == 1 else "EMPATE<br><em>ARRIBA</em>"
def big_logo(code):
    img = f"<img src='{b64(HERE/'kit/assets'/f'logo_{code}.png')}'>"
    return f"<div class='bdisc'>{img}</div>" if code in DISC else img
tr = ''
for i, x in enumerate(rows, 1):
    short, code, c1, c2 = CODE2[x['code']]
    hot = x['rk'].startswith('G')
    tr += f"""<div class="tr{' first' if i==1 else ''}{' cut' if i in (4, 6) else ''}{' out' if x['clasif']=='E' else ''}">
      <div class="pos">{i}</div><div class="bar" style="background:{c1}"></div>
      <div class="lg">{logo_html(code)}</div><div class="nm">{short.upper()}{f'<sup class="q {x["clasif"]}">{x["clasif"]}</sup>' if x['clasif'] else ''}</div>
      <div class="c">{x['w']}</div><div class="c">{x['l']}</div><div class="c dim">{x['gb']}</div>
      <div class="c avg">{x['pct']}</div><div class="c"><b class="{'hot' if hot else 'cold'}">{x['rk']}</b></div></div>"""
F = lambda f: font(f)
html2 = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({F('fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:B;font-weight:700;src:url({F('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-700-normal.woff2')})}}
@font-face{{font-family:B;font-weight:800;src:url({F('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-800-normal.woff2')})}}
@font-face{{font-family:T;src:url({F('fontsource-courier-prime-5.3.0/files/courier-prime-latin-700-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;color:#fff;font-family:B;position:relative;
 background:radial-gradient(ellipse at 78% 12%,#244a96 0%,#13285a 38%,#0a1530 70%,#070e20 100%)}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(120,160,255,.22) 1.7px,transparent 1.9px);background-size:13px 13px;
 -webkit-mask-image:radial-gradient(ellipse at 80% 15%,#000 0%,transparent 60%)}}
.grain{{position:absolute;inset:0;opacity:.22;mix-blend-mode:overlay;pointer-events:none;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence baseFrequency='.85' numOctaves='3'/></filter><rect width='220' height='220' filter='url(%23n)'/></svg>")}}
.hero{{position:relative;height:530px}}
.one{{position:absolute;right:150px;top:-10px;font-family:A;font-size:540px;line-height:1;color:#f4c21f;letter-spacing:-10px}}
.hl{{position:absolute;right:40px;top:150px;width:360px;height:330px;display:flex;align-items:center;justify-content:center;filter:drop-shadow(0 18px 22px rgba(0,0,0,.55))}}
.hl img{{max-width:100%;max-height:100%;object-fit:contain}}
.bdisc{{width:300px;height:300px;border-radius:50%;background:#0d1320;border:7px solid #fff;display:flex;align-items:center;justify-content:center}}
.bdisc img{{width:72%;height:72%}}
.kick{{position:absolute;left:56px;top:56px;display:flex;align-items:center;gap:14px;font-family:A;font-size:40px;letter-spacing:1px}}
.kick .lv{{width:74px;height:74px;background:#fff;border-radius:12px;padding:5px}} .kick .lv img{{width:100%;height:100%;object-fit:contain}}
.kick small{{display:block;font-family:B;font-weight:800;font-size:24px;letter-spacing:4px;color:#f4c21f}}
.tag{{position:absolute;left:56px;top:172px;background:#f4c21f;color:#0a1530;font-family:A;font-size:40px;padding:2px 16px;transform:rotate(-2deg);box-shadow:5px 5px 0 rgba(0,0,0,.35)}}
h1{{position:absolute;left:52px;top:240px;font-family:A;font-size:128px;line-height:.9;text-shadow:0 8px 18px rgba(0,0,0,.5)}}
h1 em{{font-style:normal;color:#f4c21f}}
.type{{position:absolute;left:58px;top:484px;font-family:T;font-size:28px;color:#e6ebf5}}
.tbl{{position:relative;margin:14px 34px 0;background:rgba(6,12,28,.72);border:2px solid rgba(255,255,255,.12);border-radius:18px;padding:6px 18px 10px;backdrop-filter:blur(2px)}}
.th,.tr{{display:grid;grid-template-columns:58px 10px 84px 1fr 78px 78px 96px 120px 112px;align-items:center;column-gap:10px}}
.th{{height:52px;font-family:T;font-size:24px;color:#f4c21f;border-bottom:2px solid rgba(244,194,31,.6)}}
.th div:nth-child(n+5){{text-align:center}}
.tr{{height:70px;border-bottom:1px solid rgba(255,255,255,.09)}} .tr:last-child{{border-bottom:0}}
.tr.cut{{border-bottom:3px dashed rgba(244,194,31,.75)}} .tr.out{{opacity:.5}}
.q{{font-family:B;font-weight:800;font-size:22px;vertical-align:top;position:relative;top:4px;margin-left:6px;padding:1px 7px;border-radius:5px;letter-spacing:1px}}
.q.RR{{background:#f4c21f;color:#0a1530}} .q.C{{background:#1fb45a;color:#fff}} .q.PI{{background:#1fb45a;color:#fff}} .q.E{{background:#6b7280;color:#fff}}
.ley{{display:flex;justify-content:center;gap:18px;white-space:nowrap;padding:8px 0 0;font-family:B;font-weight:800;font-size:21px;color:#c9d2e6;letter-spacing:.5px}}
.ley span{{display:inline-block;padding:0 6px;border-radius:4px;margin-right:6px}}
.ley .dl{{border-bottom:3px dashed rgba(244,194,31,.75);width:26px;height:12px;display:inline-block;margin-right:6px}}
.tr.first{{background:linear-gradient(90deg,rgba(244,194,31,.22),transparent 70%)}}
.pos{{font-family:A;font-size:44px;text-align:center;color:#c9d2e6}} .first .pos{{color:#f4c21f}}
.bar{{height:52px;border-radius:3px}}
.lg{{display:flex;justify-content:center}} .lg .logo{{height:58px;max-width:82px;object-fit:contain}}
.lg .disc{{width:62px;height:62px;border-width:3px}} .lg .disc .logo{{height:38px;max-width:46px}}
.disc{{border-radius:50%;background:#0d1320;border:3px solid #fff;display:flex;align-items:center;justify-content:center}}
.nm{{font-family:A;font-size:44px;letter-spacing:.5px}}
.c{{text-align:center;font-family:A;font-size:44px}} .c.dim{{color:#9fb0cf}} .c.avg{{color:#f4c21f}}
.c b{{font-family:B;font-weight:800;font-size:32px;padding:0 12px;border-radius:6px;display:inline-block;min-width:66px}}
.hot{{background:#1fb45a}} .cold{{background:#e3263b}}
footer{{position:absolute;bottom:0;left:0;right:0;height:132px;display:flex;align-items:center;gap:24px;padding:0 40px;background:rgba(0,0,0,.4);border-top:4px solid #f4c21f}}
footer img{{height:98px}} .soc{{display:flex;gap:16px}}
.soc div{{width:50px;height:50px;border-radius:12px;display:flex;align-items:center;justify-content:center}} .soc svg{{width:30px;height:30px;fill:#fff}}
.hd{{margin-left:auto;font-family:A;font-size:72px}} .hd em{{font-style:normal;color:#f4c21f}}
</style></head><body><div class="dots"></div>
<div class="hero"><div class="one">1</div><div class="hl">{big_logo(lead[1])}</div>
<div class="kick"><div class="lv"><img src="{b64(HERE/'kit/assets/logo_LVBP.png')}"></div><div>LVBP<small>TEMPORADA {d.year}-{str(d.year+1)[2:]}</small></div></div>
<div class="tag">TABLA DE POSICIONES</div><h1>{titulo}</h1>
<div class="type">Tras la jornada del {fecha_txt.split(' · ')[0].lower()}</div></div>
<div class="tbl"><div class="th"><div style="text-align:center">#</div><div></div><div></div><div>EQUIPO</div><div>G</div><div>P</div><div>DIF</div><div>AVG</div><div>RACHA</div></div>{tr}<div class="ley"><div><span style="background:#f4c21f;color:#0a1530">RR</span>Clasif. Round Robin</div><div><span style="background:#1fb45a">{'PI' if FINAL_RR else 'C'}</span>{'Play-in' if FINAL_RR else 'Clasif. postemporada'}</div><div><span style="background:#6b7280">E</span>Eliminado</div><div><i class="dl"></i>1-4: Round Robin · 5-6: Comodín</div></div></div>
<footer><img src="{b64(HERE/'kit/assets/cj_logo_transparente.png')}">
<div class="soc">{''.join(f'<div style="background:{bg}"><svg viewBox="0 0 24 24"><path d="{ic(k)}"/></svg></div>' for k,bg in [('instagram','linear-gradient(45deg,#f9a03f,#e1306c,#833ab4)'),('tiktok','#111'),('youtube','#ff0000'),('facebook','#1877f2')])}</div>
<div class="hd"><em>@</em>deportesconcj</div></footer><div class="grain"></div></body></html>"""
(OUTD/'page2.html').write_text(html2)
out2 = OUTD/f'posiciones_lvbp_{d.strftime("%d-%m")}.png'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    pg.goto('file://' + str((OUTD/'page2.html').resolve())); pg.wait_for_timeout(600)
    pg.screenshot(path=str(out2)); b.close()
json.dump(rows, open(OUTD/'posiciones.json', 'w'), ensure_ascii=False, indent=1)
print('OK', out2)
