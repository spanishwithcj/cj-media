# Imagen "EN VIVO" de la LVBP (1080x1350) con todos los juegos del día y el inning en que va cada uno.
# Uso: python3 lvbp_envivo.py <kit_dir> <estado.json> <carpeta_salida> [--demo]
#   kit_dir: carpeta con kit/assets/logo_*.png, kit/assets/logo_LVBP.png, kit/assets/cj_logo_transparente.png y fonts/
#   estado.json: hitos ya publicados hoy {"gamePk": ["3","6"]} (se crea si no existe)
# Imprime una línea: PUBLICAR | NADA_NUEVO | SIN_JUEGOS_EN_VIVO | SIN_JUEGOS | ERROR_FUENTE
# Si es PUBLICAR, deja <salida>/envivo.jpg, <salida>/envivo.txt (descripción) y actualiza estado.json.
# Regla del hito: un juego en vivo cuenta como "3" desde el 3er inning y como "6" desde el 6to.
# Se publica cuando algún juego en vivo alcanzó un hito que todavía no se había publicado.
import json, sys, base64, pathlib, subprocess, datetime
from zoneinfo import ZoneInfo

KIT = pathlib.Path(sys.argv[1]); STATE = pathlib.Path(sys.argv[2]); OUT = pathlib.Path(sys.argv[3])
DEMO = '--demo' in sys.argv
OUT.mkdir(parents=True, exist_ok=True)
VE = ZoneInfo('America/Caracas')
now = datetime.datetime.now(VE)
DATE = (now - datetime.timedelta(hours=6)).date().isoformat()
if DEMO and len([a for a in sys.argv if a.startswith('20')]):
    DATE = [a for a in sys.argv if a.startswith('20')][0]
API = 'https://statsapi.mlb.com/api/v1'
TEAMS = {
 'Leones del Caracas': ('Leones', 'CCS', '#1f3f8f', '#14285c', '#LeonesDelCaracas'),
 'Tigres de Aragua': ('Tigres', 'ARA', '#d2142b', '#8e0d1d', '#TigresDeAragua'),
 'Cardenales de Lara': ('Cardenales', 'LAR', '#2a2d33', '#0e0f12', '#CardenalesDeLara'),
 'Aguilas del Zulia': ('Águilas', 'ZUL', '#ec6a17', '#a8460a', '#AguilasDelZulia'),
 'Caribes de Anzoategui': ('Caribes', 'CAR', '#f07a1f', '#ab500c', '#Caribes'),
 'Navegantes del Magallanes': ('Navegantes', 'MAG', '#1f56b5', '#123677', '#Magallanes'),
 'Tiburones de La Guaira': ('Tiburones', 'LAG', '#d71f2a', '#8f121a', '#Tiburones'),
 'Bravos de Margarita': ('Bravos', 'MAR', '#127a8a', '#0a4a55', '#BravosDeMargarita')}
ORD = {1: '1ro', 2: '2do', 3: '3ro', 4: '4to', 5: '5to', 6: '6to', 7: '7mo', 8: '8vo', 9: '9no'}
def ordn(n): return ORD.get(n, f'{n}vo')

try:
    r = subprocess.run(['curl', '-s', '-m', '25', f'{API}/schedule?sportId=17&date={DATE}&hydrate=linescore'],
                       capture_output=True, text=True, check=True)
    sched = json.loads(r.stdout)
except Exception:
    print('ERROR_FUENTE'); sys.exit(0)

games = []
for dt in sched.get('dates', []):
    for g in dt['games']:
        a, h = g['teams']['away']['team']['name'], g['teams']['home']['team']['name']
        if a not in TEAMS or h not in TEAMS: continue
        st = g['status']; ls = g.get('linescore', {})
        abstract, detail = st['abstractGameState'], st['detailedState']
        inn = ls.get('currentInning', 0); half = ls.get('inningState', '')
        ra = ls.get('teams', {}).get('away', {}).get('runs', 0); rh = ls.get('teams', {}).get('home', {}).get('runs', 0)
        if DEMO and abstract == 'Final':   # para probar el diseño con un día ya jugado
            abstract, inn, half = 'Live', [4, 6, 3, 7][len(games) % 4], ['Top', 'Bottom', 'Middle', 'End'][len(games) % 4]
        if detail in ('Postponed', 'Cancelled', 'Suspended'): estado, kind = detail.upper(), 'off'
        elif abstract == 'Final': estado, kind = 'FINAL', 'final'
        elif abstract == 'Live' and inn:
            pre = {'Top': 'Alta', 'Bottom': 'Baja', 'Middle': 'Mitad', 'End': 'Fin'}.get(half, '')
            estado, kind = f"{pre} del {ordn(inn)}", 'live'
        else:
            hora = datetime.datetime.fromisoformat(g['gameDate'].replace('Z', '+00:00')).astimezone(VE)
            estado, kind = hora.strftime('%-I:%M %p').replace('AM', 'a. m.').replace('PM', 'p. m.'), 'pre'
        games.append({'pk': str(g['gamePk']), 'away': a, 'home': h, 'ra': ra, 'rh': rh, 'inn': inn,
                      'estado': estado, 'kind': kind, 'venue': g['venue']['name']})

if not games: print('SIN_JUEGOS'); sys.exit(0)
live = [g for g in games if g['kind'] == 'live']
if not live: print('SIN_JUEGOS_EN_VIVO'); sys.exit(0)

state = json.loads(STATE.read_text()) if STATE.exists() else {}
def hito(g): return '6' if g['inn'] >= 6 else ('3' if g['inn'] >= 3 else None)
nuevos = [g for g in live if hito(g) and hito(g) not in state.get(g['pk'], [])]
if not nuevos: print('NADA_NUEVO'); sys.exit(0)

# ---------- imagen ----------
HERE = KIT
def b64(p, mime='image/png'): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def font(p): return b64(HERE/'fonts'/p, 'font/woff2')
def logo(code):
    img = f"<img src='{b64(HERE/'kit/assets'/f'logo_{code}.png')}'>"
    return f"<div class='lg disc'>{img}</div>" if code == 'LAR' else f"<div class='lg'>{img}</div>"
shown = [g for g in games if g['kind'] != 'off']
order = {'live': 0, 'pre': 1, 'final': 2}
shown.sort(key=lambda g: order[g['kind']])
n = len(shown)
rowh = min(205, int(820 / n) - 18)
rows = ''
def fs(name): return min(50, int(205 / (0.45 * len(name))))
for g in shown:
    sa, ca, c1a, c2a, _ = TEAMS[g['away']]; sh, chh, c1h, c2h, _ = TEAMS[g['home']]
    sc = '' if g['kind'] == 'pre' else f"<b>{g['ra']}</b><i>-</i><b>{g['rh']}</b>"
    badge_cls = {'live': 'lv', 'final': 'fn', 'pre': 'pr'}[g['kind']]
    rows += f"""<div class='row' style='height:{rowh}px;--a1:{c1a};--a2:{c2a};--h1:{c1h};--h2:{c2h}'>
      <div class='side a'>{logo(ca)}<span style='font-size:{fs(sa)}px'>{sa.upper()}</span></div>
      <div class='mid'><div class='sc'>{sc}</div><div class='bd {badge_cls}'>{'● ' if g['kind']=='live' else ''}{g['estado'].upper()}</div></div>
      <div class='side h'><span style='font-size:{fs(sh)}px'>{sh.upper()}</span>{logo(chh)}</div></div>"""
DIAS = ['LUNES','MARTES','MIÉRCOLES','JUEVES','VIERNES','SÁBADO','DOMINGO']
MESES = ['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
d = datetime.date.fromisoformat(DATE)
FECHA = f"{DIAS[d.weekday()]} {d.day} DE {MESES[d.month-1]}"
css = f"""
@font-face{{font-family:A;src:url({font('fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:B;font-weight:800;src:url({font('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-800-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;background:#0b1222;color:#fff;font-family:B;font-weight:800;position:relative}}
.flag{{position:absolute;left:0;right:0;height:10px;background:linear-gradient(90deg,#f5c518 0 33.3%,#1f4fbf 33.3% 66.6%,#d7192d 66.6%)}}
header{{position:absolute;top:58px;left:60px;right:60px;display:flex;align-items:center;gap:24px}}
header .lv{{width:118px;height:118px;background:#fff;border-radius:20px;display:flex;align-items:center;justify-content:center;transform:rotate(-4deg)}}
header .lv img{{width:94px}}
header h1{{font-family:A;font-weight:400;font-size:86px;line-height:.95}}
header h1 em{{font-style:normal;color:#ff3b4a}}
header small{{display:block;font-size:34px;letter-spacing:5px;color:#9fb0d4;margin-top:6px}}
.live{{margin-left:auto;background:#e3263b;color:#fff;font-family:A;font-size:46px;padding:8px 26px;border-radius:12px;transform:skew(-8deg);box-shadow:0 0 30px rgba(227,38,59,.6)}}
.list{{position:absolute;top:235px;left:50px;right:50px;bottom:150px;display:flex;flex-direction:column;justify-content:center;gap:18px}}
.row{{display:flex;align-items:stretch;border-radius:26px;overflow:hidden;box-shadow:0 14px 34px rgba(0,0,0,.45)}}
.side{{flex:1;display:flex;align-items:center;gap:14px;padding:0 18px;min-width:0}}
.side span{{font-family:A;font-size:50px;white-space:nowrap}}
.side.a{{background:linear-gradient(135deg,var(--a1),var(--a2))}}
.side.h{{background:linear-gradient(225deg,var(--h1),var(--h2));justify-content:flex-end}}
.lg{{width:96px;height:96px;flex:none;display:flex;align-items:center;justify-content:center}}
.lg img{{max-width:100%;max-height:100%;object-fit:contain;filter:drop-shadow(0 6px 10px rgba(0,0,0,.4))}}
.lg.disc{{background:#0b1222;border-radius:50%}} .lg.disc img{{width:76px;height:76px}}
.mid{{width:250px;flex:none;background:#0f1830;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px}}
.sc{{font-family:A;font-size:84px;line-height:1;display:flex;gap:14px;color:#fff}}
.sc i{{font-style:normal;color:#5d6d93}}
.bd{{font-size:28px;letter-spacing:1px;padding:3px 14px;border-radius:8px}}
.bd.lv{{background:#e3263b}} .bd.fn{{background:#2b3a5e;color:#c9d4ee}} .bd.pr{{background:#f5c518;color:#0b1222}}
footer{{position:absolute;bottom:52px;left:60px;right:60px;display:flex;align-items:center;justify-content:space-between}}
footer img{{height:78px}} footer b{{font-family:A;font-weight:400;font-size:60px}} footer b em{{font-style:normal;color:#f5c518}}
"""
html = f"""<html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='flag' style='top:0'></div>
<header><div class='lv'><img src='{b64(HERE/'kit/assets/logo_LVBP.png')}'></div><h1>ASÍ <em>VAN</em><small>{FECHA}</small></h1><div class='live'>● EN VIVO</div></header>
<div class='list'>{rows}</div>
<footer><img src='{b64(HERE/'kit/assets/cj_logo_transparente.png')}'><b><em>@</em>deportesconcj</b></footer>
<div class='flag' style='bottom:0'></div></body></html>"""
(OUT/'envivo.html').write_text(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    pg.goto('file://' + str((OUT/'envivo.html').resolve())); pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT/'envivo.png')); b.close()
from PIL import Image
Image.open(OUT/'envivo.png').convert('RGB').save(OUT/'envivo.jpg', quality=92)

# ---------- descripción ----------
lines = []
for g in shown:
    sa = TEAMS[g['away']][0]; sh = TEAMS[g['home']][0]
    if g['kind'] == 'live': lines.append(f"🔴 {sa} {g['ra']}, {sh} {g['rh']} ({g['estado'].lower()})")
    elif g['kind'] == 'final': lines.append(f"✅ Final: {sa} {g['ra']}, {sh} {g['rh']}")
    else: lines.append(f"🕒 {sa} vs. {sh} ({g['estado']}, hora de Venezuela)")
tags = []
for g in sorted(live, key=lambda g: -(g['ra'] + g['rh'])):
    for t in (g['away'], g['home']):
        if TEAMS[t][4] not in tags: tags.append(TEAMS[t][4])
txt = ("¡Así van los juegos de la LVBP! ⚾\n\n" + "\n".join(lines) +
       "\n\n¿Quién se lo lleva? Te leo en los comentarios 👇\n\n"
       "Si estás fuera de Venezuela y quieres estar al tanto de la LVBP, sígueme en @deportesconcj\n\n"
       + " ".join(['#LVBP', '#BeisbolVenezolano'] + tags[:3]))
(OUT/'envivo.txt').write_text(txt)
for g in live:
    h = hito(g)
    if h:
        s = set(state.get(g['pk'], [])); s.add(h)
        if h == '6': s.add('3')
        state[g['pk']] = sorted(s)
if not DEMO: STATE.write_text(json.dumps(state))
print('PUBLICAR')
