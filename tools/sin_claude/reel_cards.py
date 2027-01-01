# Tarjetas verticales 1080x1920 para el reel LVBP: portada, un juego por tarjeta (grande) y cierre.
# Uso: python3 reel_cards.py out   (lee out/datos.json; escribe out/reel_00.png, reel_01.png, ...)
import json, sys, base64, pathlib, datetime
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUTD = pathlib.Path(sys.argv[1])
D = json.load(open(OUTD/'datos.json'))
TEAMS = {
 'Leones del Caracas': ('Leones', 'CCS', '#1f3f8f', '#14285c'),
 'Tigres de Aragua': ('Tigres', 'ARA', '#d2142b', '#8e0d1d'),
 'Cardenales de Lara': ('Cardenales', 'LAR', '#2a2d33', '#0e0f12'),
 'Aguilas del Zulia': ('Águilas', 'ZUL', '#ec6a17', '#a8460a'),
 'Caribes de Anzoategui': ('Caribes', 'CAR', '#f07a1f', '#ab500c'),
 'Navegantes del Magallanes': ('Navegantes', 'MAG', '#1f56b5', '#123677'),
 'Tiburones de La Guaira': ('Tiburones', 'LAG', '#d71f2a', '#8f121a'),
 'Bravos de Margarita': ('Bravos', 'MAR', '#127a8a', '#0a4a55')}
CITY = {'Antonio Herrera': 'Barquisimeto', 'Jose Bernardo': 'Valencia', 'Nueva Esparta': 'Margarita',
        'Jose Perez Colmenares': 'Maracay', 'Simon Bolivar': 'Caracas', 'Luis Aparicio': 'Maracaibo',
        'Chico Carrasquel': 'Puerto La Cruz', 'Garcia Carneiro': 'La Guaira', 'Universitario': 'Caracas'}
def city(v):
    for k, c in CITY.items():
        if k.lower() in v.lower().replace('é', 'e').replace('í', 'i').replace('ó', 'o'): return c
    return v
def score(x): return x['h'] + 3*x['hr'] + 1.5*x['rbi'] + .5*x['r'] + .7*x['d2'] + 1.5*x['d3'] + .5*x['sb']
def line(x):
    p = [f"{x['ab']}-{x['h']}"]
    if x['hr']: p.append(f"{x['hr']} HR" if x['hr'] > 1 else 'HR')
    if x['d3']: p.append('3B')
    if x['d2']: p.append(f"{x['d2']} 2B" if x['d2'] > 1 else '2B')
    if x['rbi']: p.append(f"{x['rbi']} CI")
    if x['sb']: p.append(f"{x['sb']} BR")
    return ' · '.join(p)
def dec(t, k):
    for p in t['pits']:
        if k == 'W' and '(W' in p['note']: return f"{p['n']} ({p['w']}-{p['l']})"
        if k == 'L' and '(L' in p['note']: return f"{p['n']} ({p['w']}-{p['l']})"
        if k == 'S' and '(S' in p['note']: return f"{p['n']} ({p['sv']})"
def b64(p, mime='image/png'): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def font(p): return b64(HERE/'fonts'/p, 'font/woff2')
def ic(n): return open(HERE/f'ic_{n}.txt').read().strip()
def logo(code, cls='lg'):
    img = f"<img class='{cls}' src='{b64(HERE/'kit/assets'/f'logo_{code}.png')}'>"
    return f"<div class='disc {cls}'>{img}</div>" if code == 'LAR' else img
DIAS = ['LUNES','MARTES','MIÉRCOLES','JUEVES','VIERNES','SÁBADO','DOMINGO']
MESES = ['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
d = datetime.date.fromisoformat(D['fecha'])
FECHA = f"{DIAS[d.weekday()]} {d.day} DE {MESES[d.month-1]}"
N = len(D['juegos'])

CSS = f"""
@font-face{{font-family:A;src:url({font('fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:B;font-weight:700;src:url({font('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-700-normal.woff2')})}}
@font-face{{font-family:B;font-weight:800;src:url({font('fontsource-barlow-condensed-5.3.0/files/barlow-condensed-latin-800-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:#0b1222;color:#fff;font-family:B;font-weight:700;position:relative}}
.flag{{position:absolute;left:0;right:0;height:10px;background:linear-gradient(90deg,#f5c518 0 33.3%,#1f4fbf 33.3% 66.6%,#d7192d 66.6%)}}
header{{position:absolute;top:110px;left:70px;right:70px;display:flex;align-items:center;gap:26px}}
header .lv{{width:120px;height:120px;background:#fff;border-radius:20px;display:flex;align-items:center;justify-content:center;transform:rotate(-4deg)}}
header .lv img{{width:96px}}
header h2{{font-family:A;font-weight:400;font-size:84px;line-height:.95;letter-spacing:1px}}
header h2 em{{font-style:normal;color:#f5c518}}
header small{{display:block;font-size:34px;letter-spacing:5px;color:#9fb0d4;font-weight:800;margin-top:6px}}
.cnt{{margin-left:auto;font-family:A;font-size:44px;background:#f5c518;color:#0b1222;padding:8px 22px;border-radius:10px;transform:skew(-8deg)}}
.city{{position:absolute;top:275px;left:0;right:0;text-align:center;font-size:48px;letter-spacing:10px;color:#f5c518;font-weight:800}}
.team{{position:absolute;left:60px;right:60px;height:420px;border-radius:34px;overflow:hidden;
  background:linear-gradient(135deg,var(--c1),var(--c2));display:flex;align-items:center;gap:34px;padding:0 44px;
  box-shadow:0 20px 50px rgba(0,0,0,.45)}}
.team:after{{content:'';position:absolute;inset:0;background:repeating-linear-gradient(-55deg,rgba(255,255,255,.05) 0 26px,transparent 26px 60px)}}
.team .lg{{width:250px;height:250px;object-fit:contain;position:relative;z-index:1;filter:drop-shadow(0 8px 14px rgba(0,0,0,.4))}}
.disc.lg{{background:#0b1222;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.disc.lg img{{width:200px;height:200px;object-fit:contain}}
.team .nm{{position:relative;z-index:1;flex:1;min-width:0}}
.team .nm b{{display:block;font-family:A;font-weight:400;font-size:112px;line-height:1;white-space:nowrap}}
.team .nm i{{font-style:normal;display:inline-block;margin-top:14px;background:rgba(0,0,0,.35);padding:4px 20px;border-radius:10px;font-size:46px;letter-spacing:3px}}
.team .r{{position:relative;z-index:1;font-family:A;font-size:220px;line-height:1;min-width:150px;text-align:center}}
.team.lose .r{{color:rgba(255,255,255,.55)}}
.team.win .r{{color:#f5c518;text-shadow:0 6px 0 rgba(0,0,0,.35)}}
.t1{{top:360px}} .t2{{top:800px}}
.vs{{position:absolute;top:752px;left:50%;transform:translateX(-50%);z-index:3;background:#0b1222;border:5px solid #f5c518;color:#f5c518;
  font-family:A;font-size:44px;padding:4px 30px;border-radius:40px;letter-spacing:3px}}
.figs{{position:absolute;top:1255px;left:60px;right:60px;display:flex;flex-direction:column;gap:18px}}
.fig{{background:#16203a;border-radius:22px;padding:22px 30px;border-left:12px solid var(--c1)}}
.fig .s{{font-size:46px;color:#f5c518;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.fig .s span{{color:#fff}}
.fig .p{{font-size:38px;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.fig .p b{{display:inline-block;color:#fff;border-radius:8px;padding:0 12px;margin-right:10px;font-weight:800}}
footer{{position:absolute;bottom:200px;left:0;right:0;text-align:center;font-family:A;font-size:64px}}
footer em{{font-style:normal;color:#f5c518}}
.cover h1{{position:absolute;top:470px;left:0;right:0;text-align:center;font-family:A;font-weight:400;font-size:180px;line-height:.9}}
.cover h1 em{{font-style:normal;color:#f5c518;display:block;font-size:330px;margin-top:10px}}
.cover .dt{{position:absolute;top:1120px;left:0;right:0;text-align:center;font-size:66px;letter-spacing:8px;font-weight:800;color:#9fb0d4}}
.cover .lvb{{position:absolute;top:150px;left:50%;transform:translateX(-50%) rotate(-4deg);width:260px;height:260px;background:#fff;border-radius:40px;display:flex;align-items:center;justify-content:center}}
.cover .lvb img{{width:210px}}
.cover .row{{position:absolute;top:1240px;left:40px;right:40px;display:flex;justify-content:center;gap:12px;flex-wrap:nowrap}}
.cover .row img{{width:100px;height:100px;object-fit:contain}}
.cover .cj{{position:absolute;bottom:330px;left:50%;transform:translateX(-50%);width:220px}}
"""
def page(body, cls=''):
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body class='{cls}'><div class='flag' style='top:0'></div>{body}<div class='flag' style='bottom:0'></div></body></html>"

htmls = []
# portada
codes = []
for g in D['juegos']:
    for s in ('away', 'home'): codes.append(TEAMS[g['teams'][s]['name']][1])
cover = f"""<div class='lvb'><img src='{b64(HERE/'kit/assets/logo_LVBP.png')}'></div>
<h1>RESULTADOS<em>LVBP</em></h1><div class='dt'>{FECHA}</div>
<div class='row'>{''.join(f"<img src='{b64(HERE/'kit/assets'/f'logo_{c}.png')}'>" for c in codes)}</div>
<img class='cj' src='{b64(HERE/'kit/assets/cj_logo_transparente.png')}'>
<footer><em>@</em>deportesconcj</footer>"""
htmls.append(page(cover, 'cover'))
# un juego por tarjeta
for i, g in enumerate(D['juegos'], 1):
    a, h = g['teams']['away'], g['teams']['home']
    win = 'away' if a['R'] > h['R'] else 'home'
    teams, figs = '', ''
    for k, (side, t) in enumerate((('away', a), ('home', h)), 1):
        short, code, c1, c2 = TEAMS[t['name']]
        st = 'win' if side == win else 'lose'
        teams += f"""<div class='team t{k} {st}' style='--c1:{c1};--c2:{c2}'>{logo(code)}
          <div class='nm'><b style='font-size:{min(112, int(400/(0.47*len(short))))}px'>{short.upper()}</b><i>{t['W']}-{t['L']}</i></div><div class='r'>{t['R']}</div></div>"""
        best = max(t['bats'], key=score)
        pit = [('G', dec(t, 'W'), '#1fb45a'), ('SV', dec(t, 'S'), '#2f6fe0')] if side == win else [('P', dec(t, 'L'), '#e3263b')]
        pits = ' &nbsp;'.join(f"<b style='background:{c}'>{kk}</b>{v}" for kk, v, c in pit if v)
        figs += f"<div class='fig' style='--c1:{c1}'><div class='s'>★ {best['n']} <span>{line(best)}</span></div><div class='p'>{pits}</div></div>"
    xi = f" · {g['innings']} INNINGS" if g['innings'] > 9 else ''
    body = f"""<header><div class='lv'><img src='{b64(HERE/'kit/assets/logo_LVBP.png')}'></div>
      <h2>RESULTADOS <em>LVBP</em><small>{FECHA}</small></h2><div class='cnt'>{i}/{N}</div></header>
      <div class='city'>📍 {city(g['venue']).upper()}{xi}</div>{teams}<div class='vs'>FINAL</div>
      <div class='figs'>{figs}</div><footer><em>@</em>deportesconcj</footer>"""
    htmls.append(page(body))

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    for j, html in enumerate(htmls):
        f = OUTD/f'reel_{j:02d}.html'; f.write_text(html)
        pg.goto('file://' + str(f.resolve())); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUTD/f'reel_{j:02d}.png'))
    b.close()
print('OK', len(htmls), 'tarjetas')
