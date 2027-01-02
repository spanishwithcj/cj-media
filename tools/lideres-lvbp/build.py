import json, os, base64, asyncio
from playwright.async_api import async_playwright

B = os.path.abspath('.')
TEAM = {
 'Aguilas del Zulia': ('ZUL', '#F26522', 'Águilas del Zulia'),
 'Tiburones de La Guaira': ('LAG', '#C8102E', 'Tiburones de La Guaira'),
 'Leones del Caracas': ('CCS', '#0B2D6B', 'Leones del Caracas'),
 'Tigres de Aragua': ('ARA', '#D4202A', 'Tigres de Aragua'),
 'Bravos de Margarita': ('MAR', '#00A0AA', 'Bravos de Margarita'),
 'Caribes de Anzoategui': ('CAR', '#F47B20', 'Caribes de Anzoátegui'),
 'Navegantes del Magallanes': ('MAG', '#1452A8', 'Navegantes del Magallanes'),
 'Cardenales de Lara': ('LAR', '#7A0F1A', 'Cardenales de Lara'),
}
FIX = {'Herlis Rodriguez': 'Herlis Rodríguez', 'Victor Arias': 'Víctor Arias', 'Jorge Garcia': 'Jorge García',
       'Victor Bericoto': 'Víctor Bericoto', 'Wuilfredo Antunez': 'Wuilfredo Antúnez', 'Jose Martinez': 'José Martínez',
       'Giussepe Velasquez': 'Giussepe Velásquez', 'Jose Gonzalez': 'José González', 'Gustavo Rodriguez': 'Gustavo Rodríguez',
       'Luis Arejula': 'Luis Aréjula', 'Christian Mejias': 'Christian Mejías', 'Daniel Juarez': 'Daniel Juárez',
       'Pedro Garcia': 'Pedro García', 'Moises Diaz': 'Moisés Díaz', 'Gabriel Gonzalez': 'Gabriel González',
       'Símon Muzziotti': 'Simón Muzziotti', 'Sandy Gaston': 'Sandy Gastón', 'Angel Reyes': 'Ángel Reyes', 'Ramon Santos': 'Ramón Santos', 'Saul Teran': 'Saúl Terán', 'Marlon Franco': 'Marlon Franco'}

def u(p): return 'file://' + os.path.join(B, p)
def icon(n):
    s = open(f'si/package/icons/{n}.svg').read()
    return s.replace('<svg ', '<svg fill="#fff" width="40" height="40" ')

FONTS = f"""
@font-face{{font-family:Anton;src:url({u('fonts/x/package/files/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:BC;font-weight:400;src:url({u('fonts/x/package/files/barlow-condensed-latin-400-normal.woff2')})}}
@font-face{{font-family:BC;font-weight:700;src:url({u('fonts/x/package/files/barlow-condensed-latin-700-normal.woff2')})}}
@font-face{{font-family:SE;src:url({u('fonts/x/package/files/special-elite-latin-400-normal.woff2')})}}
"""
GRAIN = "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>\")"

CSS = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;background:#071226;font-family:BC;color:#fff}
.c{position:relative;width:1080px;height:1350px;overflow:hidden;
 background:radial-gradient(ellipse at 70% 30%,#16305e 0%,#0b1b3a 45%,#050d1d 100%)}
.ht{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 1.6px,transparent 2px);background-size:14px 14px;
 -webkit-mask-image:linear-gradient(160deg,#000 0%,transparent 55%);}
.gr{position:absolute;inset:0;background-image:GRAIN;opacity:.10;mix-blend-mode:overlay;z-index:50;pointer-events:none}
.band{position:absolute;left:-200px;width:1600px;height:250px;transform:rotate(-9deg);top:560px;opacity:.95}
.band2{position:absolute;left:-200px;width:1600px;height:14px;transform:rotate(-9deg);top:540px;background:#FFC72C}
.sw{position:absolute;right:44px;top:178px;z-index:9;background:#FFC72C;color:#0a1630;font-family:Anton;font-size:30px;padding:8px 18px 6px;border-radius:40px;box-shadow:0 6px 16px rgba(0,0,0,.45);letter-spacing:1px}
.tag{position:absolute;left:56px;top:48px;background:#FFC72C;color:#0a1630;font-family:Anton;font-size:30px;letter-spacing:2px;padding:8px 18px 6px;transform:skew(-8deg)}
.lvbp{position:absolute;right:48px;top:34px;width:124px;height:124px;background:#fff;border-radius:22px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px rgba(0,0,0,.4);z-index:5}
.lvbp{overflow:hidden}.lvbp img{width:96px;mix-blend-mode:multiply}
.cat{position:absolute;left:52px;top:112px;font-family:Anton;font-size:132px;line-height:1;text-transform:uppercase;letter-spacing:1px;text-shadow:0 6px 0 rgba(0,0,0,.35);z-index:6}
.type{position:absolute;left:58px;top:250px;font-family:SE;font-size:30px;color:#dfe6f3;z-index:6}
.big{position:absolute;left:30px;top:270px;font-family:Anton;color:#FFC72C;line-height:1;z-index:2;text-shadow:0 10px 0 rgba(0,0,0,.25)}
.pl{position:absolute;right:40px;bottom:500px;z-index:3;-webkit-mask-image:linear-gradient(#000 82%,transparent 100%)}
.tlogo{position:absolute;right:60px;top:300px;width:330px;height:330px;z-index:3;display:flex;align-items:center;justify-content:center}
.tlogo .disk{width:320px;height:320px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 14px 40px rgba(0,0,0,.5)}
.tlogo img{max-width:240px;max-height:240px}
.who{position:absolute;left:52px;top:645px;z-index:7;max-width:640px}
.who .n{font-family:Anton;font-size:74px;line-height:1.02;text-transform:uppercase;text-shadow:0 4px 12px rgba(0,0,0,.6)}
.who .t{display:flex;align-items:center;gap:14px;margin-top:10px;font-weight:700;font-size:38px;text-shadow:0 2px 8px rgba(0,0,0,.6)}
.who .t .d{width:64px;height:64px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}
.who .t img{max-width:52px;max-height:52px}
.list{position:absolute;left:40px;right:40px;top:850px;z-index:8;background:rgba(4,10,24,.82);border-top:6px solid #FFC72C;padding:10px 26px}
.row{display:flex;align-items:center;height:ROWHpx;border-bottom:1px solid rgba(255,255,255,.12)}
.row:last-child{border-bottom:0}
.rk{width:62px;font-family:Anton;font-size:40px;color:#FFC72C}
.row .d{width:52px;height:52px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;margin-right:18px;flex:none}
.row .d img{max-width:42px;max-height:42px}
.nm{flex:1;font-weight:700;font-size:40px;text-transform:uppercase;white-space:nowrap;overflow:hidden}
.v{font-family:Anton;font-size:46px;color:#fff;min-width:120px;text-align:right}
.ft{position:absolute;left:0;right:0;bottom:0;height:108px;background:#030914;display:flex;align-items:center;padding:0 44px;gap:22px;z-index:9;border-top:3px solid #FFC72C}
.ft .cj{height:80px}
.ft .ic{display:flex;gap:14px;align-items:center}
.ft .h{font-family:Anton;font-size:50px;letter-spacing:1px;margin-left:auto;color:#fff}
.ft .h b{color:#FFC72C;font-weight:400}
""".replace('GRAIN', GRAIN)

FOOT = f"""<div class="ft"><img class="cj" src="{u('lg/cj.png')}"><div class="ic">{icon('instagram')}{icon('tiktok')}{icon('youtube')}{icon('facebook')}</div><div class="h"><b>@</b>DEPORTESCONCJ</div></div>"""

def logo(team): return u(f'lg/{TEAM[team][0]}.png')
def name(n): return FIX.get(n, n)

def slide(cat, sub, leaders, fmt, kind, pos='', last=False):
    lead = [l for l in leaders if l['rank'] == 1]
    rest0 = [l for l in leaders if l['rank'] != 1]
    rest, i = [], 0
    while i < len(rest0) and len(rest) < 7:
        g = [x for x in rest0 if x['rank'] == rest0[i]['rank']]
        if len(rest) + len(g) <= 7: rest += g
        else: rest.append({'group': len(g), 'rank': g[0]['rank'], 'value': g[0]['value']}); break
        i += len(g)
    rows = rest
    if len(rows) > 5:
        pass
    first = lead[0]
    photo = next((l for l in lead if os.path.exists(f"cut/{l['person']['id']}.png")), None)
    color = TEAM[(photo or first)['team']['name']][1]
    val = fmt(first['value'])
    tie = len(lead) > 1
    bigsize = 300 if tie else 420 if len(val) <= 2 else (330 if len(val) <= 4 else 290)
    photos = [l for l in lead if os.path.exists(f"cut/{l['person']['id']}.png")]
    if len(photos) >= 2:
        hero = f'<img class="pl" style="height:430px;right:250px;bottom:540px" src="{u("cut/%s.png" % photos[0]["person"]["id"])}"><img class="pl" style="height:470px;right:20px;bottom:500px;z-index:4" src="{u("cut/%s.png" % photos[1]["person"]["id"])}">'
    elif photo:
        hero = f'<img class="pl" style="height:500px;right:60px" src="{u("cut/%s.png" % photo["person"]["id"])}">'
    else:
        hero = f'<div class="tlogo"><div class="disk"><img src="{logo(first["team"]["name"])}"></div></div>'
    if len(lead) > 1:
        nm = '<div style="display:inline-block;background:#FFC72C;color:#0a1630;font-family:Anton;font-size:30px;padding:4px 14px;margin-bottom:8px">CO-LÍDERES</div>' + ''.join(
            f'<div class="t" style="margin-top:6px"><div class="d"><img src="{logo(l["team"]["name"])}"></div><span style="font-family:Anton;font-size:58px;font-weight:400">{name(l["person"]["fullName"]).upper()}</span></div>' for l in lead)
        tm = ''
    else:
        nm = f'<div class="n">{name(first["person"]["fullName"])}</div>'
        tm = f'<div class="t"><div class="d"><img src="{logo(first["team"]["name"])}"></div>{TEAM[first["team"]["name"]][2]}</div>'
    rowh = min(88, 352 // max(len(rows),1))
    def R(r):
        if 'group' in r: return f'<div class="row"><div class="rk">{r["rank"]}</div><div class="nm" style="color:#cfd8ea">{r["group"]} PELOTEROS EMPATADOS</div><div class="v">{fmt(r["value"])}</div></div>'
        return f'<div class="row"><div class="rk">{r["rank"]}</div><div class="d"><img src="{logo(r["team"]["name"])}"></div><div class="nm">{name(r["person"]["fullName"])}</div><div class="v">{fmt(r["value"])}</div></div>'
    rws = ''.join(R(r) for r in rows)
    extra = '.nm{font-size:34px}.v{font-size:38px}.rk{font-size:34px}.row .d{width:42px;height:42px}.row .d img{max-width:34px;max-height:34px}' if rowh < 60 else ''
    return f"""<html><head><style>{CSS.replace('ROWH', str(rowh))}{extra}</style></head><body><div class="c">
<div class="ht"></div><div class="band2"></div><div class="band" style="background:linear-gradient(90deg,{color},{color}cc)"></div>
<div class="tag">LÍDERES DE {kind} · LVBP 2026-27</div>
<div class="lvbp"><img src="{u('lg/LVBP.png')}"></div>
<div class="sw">¿QUIÉN LO ALCANZA? 👀</div>
<div class="cat" style="font-size:{100 if len(cat)>12 else 112 if len(cat)>10 else 132}px">{cat}</div><div class="type">{sub} · al {FECHA}</div>
<div class="big" style="font-size:{bigsize}px">{val}</div>
{hero}
<div class="who" style="{'top:590px' if tie else ''}">{nm}{tm}</div>
<div class="list">{rws}</div>
{FOOT}<div class="gr"></div></div></body></html>"""

def cover(title, kind, ids, color):
    imgs = ''
    n = len(ids)
    for i, pid in enumerate(ids):
        x = 40 + i * (1000 // n) - 30
        h = 600 if i % 2 == 0 else 640
        imgs += f'<img style="position:absolute;left:{x}px;bottom:108px;height:{h}px;z-index:{3+i%2};-webkit-mask-image:linear-gradient(#000 85%,transparent)" src="{u("cut/%s.png" % pid)}">'
    return f"""<html><head><style>{CSS.replace('ROWH','60')}</style></head><body><div class="c">
<div class="ht"></div><div class="band2" style="top:470px"></div><div class="band" style="top:490px;background:{color}"></div>
<div class="tag">TEMPORADA REGULAR · LVBP 2026-27</div>
<div class="lvbp" style="width:170px;height:170px;top:30px"><img style="width:140px" src="{u('lg/LVBP.png')}"></div>
<div style="position:absolute;left:52px;top:110px;font-family:Anton;font-size:96px;line-height:1;z-index:6">LOS LÍDERES</div>
<div style="position:absolute;left:46px;top:200px;font-family:Anton;font-size:200px;line-height:1;color:#FFC72C;z-index:6;text-shadow:0 8px 0 rgba(0,0,0,.35)">{title}</div>
<div class="type" style="top:395px;font-size:34px">Quién manda en cada renglón · al 20-12 · desliza 👉</div>
{imgs}
{FOOT}<div class="gr"></div></div></body></html>"""

import sys, subprocess, datetime
S = lambda v: str(v)
DAY = int(sys.argv[1]) if len(sys.argv) > 1 else 1
API = 'https://statsapi.mlb.com/api/v1/stats/leaders?sportId=17&leagueId=135&season=2026&limit=5&hydrate=person,team'
def get(cats, grp):
    r = subprocess.run(['curl', '-s', '-m', '30', f'{API}&statGroup={grp}&leaderCategories={cats}'], capture_output=True, text=True)
    return {c['leaderCategory']: c['leaders'] for c in json.loads(r.stdout)['leagueLeaders']}
bat = get('battingAverage,hits,homeRuns,runs,runsBattedIn,stolenBases,doubles,triples', 'hitting')
pit = get('earnedRunAverage,strikeouts,wins,saves,holds,inningsPitched,walksAndHitsPerInningPitched', 'pitching')
# fecha del ultimo dia con juegos terminados
today = datetime.date.today()
r = subprocess.run(['curl', '-s', '-m', '30', f'https://statsapi.mlb.com/api/v1/schedule?sportId=17&leagueId=135&startDate={today - datetime.timedelta(days=5)}&endDate={today}'], capture_output=True, text=True)
fin = [d['date'] for d in json.loads(r.stdout)['dates'] if d['games'] and all(g['status']['abstractGameState'] == 'Final' for g in d['games'])]
FECHA = datetime.date.fromisoformat(fin[-1]).strftime('%d-%m')
CATS = {'JONRONES': ('HR · cuadrangulares', 'homeRuns', 'BATEO'), 'AVERAGE': ('AVG · mínimo de turnos', 'battingAverage', 'BATEO'),
 'IMPULSADAS': ('CI · carreras impulsadas', 'runsBattedIn', 'BATEO'), 'HITS': ('Imparables', 'hits', 'BATEO'),
 'ANOTADAS': ('CA · carreras anotadas', 'runs', 'BATEO'), 'BASES ROBADAS': ('BR · el más veloz', 'stolenBases', 'BATEO'),
 'DOBLES': ('2B · tubeyes', 'doubles', 'BATEO'), 'TRIPLES': ('3B · triples', 'triples', 'BATEO'),
 'PONCHES': ('K · abanicados', 'strikeouts', 'PICHEO'), 'SALVADOS': ('JS · juegos salvados', 'saves', 'PICHEO'),
 'GANADOS': ('G · juegos ganados', 'wins', 'PICHEO'), 'EFECTIVIDAD': ('EFE · mínimo de innings', 'earnedRunAverage', 'PICHEO'),
 'HOLDS': ('HLD · preparadores', 'holds', 'PICHEO'), 'INNINGS': ('IP · innings lanzados', 'inningsPitched', 'PICHEO'),
 'WHIP': ('Embasados por inning · mín. de innings', 'walksAndHitsPerInningPitched', 'PICHEO')}
PLAN = {1: ['JONRONES', 'PONCHES', 'AVERAGE', 'SALVADOS', 'IMPULSADAS'],
        2: ['HITS', 'GANADOS', 'BASES ROBADAS', 'EFECTIVIDAD', 'ANOTADAS'],
        3: ['DOBLES', 'HOLDS', 'TRIPLES', 'INNINGS', 'WHIP']}
pages = {'dia%d' % DAY: []}
resumen = []
for i, cat in enumerate(PLAN[DAY]):
    sub, k, kind = CATS[cat]
    L = (bat if kind == 'BATEO' else pit)[k]
    pages['dia%d' % DAY].append(('%d_%s' % (i + 1, cat.replace(' ', '_')), slide(cat, sub, L, S, kind)))
    lead = [l for l in L if l['rank'] == 1]
    resumen.append({'cat': cat, 'kind': kind, 'value': lead[0]['value'],
                    'leaders': [{'id': l['person']['id'], 'name': name(l['person']['fullName']), 'team': TEAM[l['team']['name']][2],
                                 'photo': os.path.exists(f"cut/{l['person']['id']}.png")} for l in lead],
                    'rest': [{'rank': l['rank'], 'name': name(l['person']['fullName']), 'value': l['value']} for l in L if l['rank'] != 1][:4]})
json.dump({'fecha': FECHA, 'items': resumen}, open(f'resumen_dia{DAY}.json', 'w'), ensure_ascii=False, indent=1)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        os.makedirs('out', exist_ok=True)
        for k, lst in pages.items():
            for nm, html in lst:
                f = f'out/{k}_{nm}.html'; open(f, 'w').write(html)
                await pg.goto(u(f)); await pg.wait_for_timeout(400)
                await pg.screenshot(path=f'out/Lideres_{nm}.jpg', type='jpeg', quality=93)  # JPG: TikTok no acepta PNG
        await b.close()
asyncio.run(main())
