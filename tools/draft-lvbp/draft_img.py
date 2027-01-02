# Imágenes del Draft de Adiciones y Sustituciones de la LVBP (1080x1350, JPG)
# Uso: python3 draft_img.py picks.json ronda <n> salida.jpg | ... final salida.jpg | ... pick <EQUIPO> <ronda> salida.jpg
# picks.json: {"fecha":"30 DE DICIEMBRE","picks":[{"ronda":1,"equipo":"LAR","jugador":"Nombre","pos":"RP","de":"CAR","por":null}]}
#   "por": a quién sustituye (null si es adición). "pasa": true si el equipo pasó su turno.
import sys, json, base64, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
H = pathlib.Path(__file__).parent/'kit'
D = json.load(open(sys.argv[1])); MODE = sys.argv[2]; OUT = sys.argv[-1]
T = {'LAR':('Cardenales','#2a2d33','#0e0f12'),'CCS':('Leones','#1f3f8f','#14285c'),'ARA':('Tigres','#d2142b','#8e0d1d'),
     'ZUL':('Águilas','#ec6a17','#a8460a'),'LAG':('Tiburones','#17508f','#0c2c54'),'CAR':('Caribes','#f07a1f','#ab500c'),
     'MAG':('Magallanes','#1f56b5','#123677'),'MAR':('Bravos','#127a8a','#0a4a55')}
ORDEN = ['LAR','CCS','ARA','ZUL','LAG']
b = lambda f, m='image/png': f'data:{m};base64,'+base64.b64encode((H/f).read_bytes()).decode()
logo = lambda c, k='': f"<div class='lg {k}'><img src='{b(f'logo_{c}.png')}'></div>"
def soc(k):
    s = (H/f'{k}.txt').read_text().strip()
    return s if s.startswith('<svg') else f"<svg viewBox='0 0 24 24'><path fill='#fff' d='{s}'/></svg>"
def pick(e, r): return next((p for p in D['picks'] if p['equipo']==e and p['ronda']==r), None)
rows = ''; extra = ''
if MODE == 'aviso':
    big = ''; tag = 'ÚLTIMA HORA'; h1, h2 = 'DRAFT', 'RETRASADO'
    rows = f"""<div class='av'><div class='vs'><div>{logo('MAG','xxl')}<b>2</b></div><i>FINAL COMODÍN</i><div><b>4</b>{logo('LAG','xxl')}</div></div>
    <div class='pq'><b class='fit'>MAGALLANES PROTESTÓ EL JUEGO</b><span>Reclama un cupo mal inscrito en el roster de Tiburones, en el movimiento con el que entró Maikel García</span></div></div>
    <div class='sc'><div style='--k:#1fa35a'><small>SI LA RECHAZAN</small><b>Tiburones sigue y hay draft</b></div><div style='--k:#d2142b'><small>SI LA ACEPTAN</small><b>Se repite el juego desde cero</b></div></div>
    <div class='wt'>LA LVBP DEBE DECIDIR · DRAFT SIN HORA NUEVA</div>"""
elif MODE == 'pick':
    e, r = sys.argv[3], int(sys.argv[4]); p = pick(e, r); n, c1, c2 = T[e]
    big = ''; tag = 'ADICIÓN' if p.get('adicion') else ('SUSTITUCIÓN' if p.get('por') or r>1 else f'RONDA {r}'); h1, h2 = 'REFUERZO', 'PARA '+n.upper()
    nom = p['jugador'].upper().split(' ', 1)
    chips = [x for x in (p.get('pos'), f"Ronda {r}") if x]
    por = f"<div class='por'><small>{'OCUPA' if p['por'].lower()=='cupo libre' else 'SALE'}</small><b>{p['por'].upper()}</b></div>" if p.get('por') else ''
    rows = f"<div class='card' style='--c1:{c1};--c2:{c2}'><div class='wm'><img src='{b(f'logo_{e}.png')}'></div><div class='nm'>{''.join(f'<b class=fit>{x}</b>' for x in nom)}</div><div class='chips'>{''.join(f'<span>{x.upper()}</span>' for x in chips)}</div>{por}</div><div class='mv'><div>{logo(p['de'],'xl')}<span>{T[p['de']][0].upper()}</span></div><svg viewBox='0 0 120 60'><path d='M0 22h78V4l42 26-42 26V38H0z' fill='#0d1320'/></svg><div>{logo(e,'xl')}<span>{n.upper()}</span></div></div>"
elif MODE == 'ronda':
    r = int(sys.argv[3]); big = str(r); tag = 'DRAFT · ADICIONES' if r==1 else 'DRAFT · SUSTITUCIONES'; h1, h2 = 'RONDA', {1:'UNO',2:'DOS',3:'TRES',4:'CUATRO',5:'CINCO',6:'SEIS'}[r]
    for i, e in enumerate(ORDEN, 1):
        p = pick(e, r); n, c1, c2 = T[e]
        if not p: mid = "<div class='tx'><b class='fit dim'>POR ELEGIR</b></div>"; frm = ''
        elif p.get('pasa'): mid = "<div class='tx'><b class='fit dim'>PASÓ SU TURNO</b></div>"; frm = ''
        else:
            sub = ('Cupo libre' if p['por'].lower()=='cupo libre' else f"Entra por {p['por']}") if p.get('por') else ('Adición' if p.get('adicion') else '')
            mid = f"<div class='tx'><b class='fit'>{p['jugador'].upper()}</b><i>{' · '.join(x for x in (p.get('pos') or '', sub) if x)}</i></div>"
            frm = f"<div class='from'><small>VIENE DE</small>{logo(p['de'],'s')}</div>"
        rows += f"<div class='row' style='--c1:{c1};--c2:{c2}'><div class='tm'>{logo(e)}<span>{n.upper()}</span></div>{mid}{frm}</div>"
else:
    big = ''; tag = 'DRAFT ROUND ROBIN'; h1, h2 = 'TODOS LOS', 'REFUERZOS'
    for e in ORDEN:
        n, c1, c2 = T[e]; ps = sorted([p for p in D['picks'] if p['equipo']==e and not p.get('pasa')], key=lambda p: p['ronda'])
        it = ''.join(f"<div class='it'>{logo(p['de'],'xs')}<div><b class='fit'>{p['jugador'].upper()}</b><i>{(p.get('pos') or '')}{(' · cupo libre' if p['por'].lower()=='cupo libre' else ' · por '+p['por']) if p.get('por') else ''}</i></div></div>" for p in ps) + ("<div class='it'><div><b class='dim'>PASÓ EN LA RONDA 4</b></div></div>" if len(ps)==3 else '') or "<b class='dim'>SIN REFUERZOS</b>"
        rows += f"<div class='row' style='--c1:{c1};--c2:{c2}'><div class='tm'>{logo(e)}<span>{n.upper()}</span></div><div class='grid'>{it}</div></div>"
css = f"""@font-face{{font-family:A;src:url({b('anton.woff2','font/woff2')})}}@font-face{{font-family:B;font-weight:700;src:url({b('b7.woff2','font/woff2')})}}
@font-face{{font-family:B;font-weight:800;src:url({b('b8.woff2','font/woff2')})}}@font-face{{font-family:C;src:url({b('cp.woff2','font/woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box;font-style:normal}}
body{{width:1080px;height:1350px;overflow:hidden;position:relative;color:#fff;font-family:B;font-weight:800;background:radial-gradient(ellipse at 78% 12%,#244a96,#13285a 38%,#0a1530 70%,#070e20)}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.13) 2px,transparent 2.4px);background-size:14px 14px;-webkit-mask-image:linear-gradient(215deg,#000,transparent 55%)}}
.big{{position:absolute;right:290px;top:-36px;font-family:A;font-size:360px;line-height:1.1;color:#f4c21f}}
.lv{{position:absolute;right:52px;top:92px;width:210px;height:210px;border-radius:30px;background:#fff;padding:14px;transform:rotate(4deg);box-shadow:0 14px 30px rgba(0,0,0,.5)}}.lv img{{width:100%;height:100%;object-fit:contain}}
.hd{{position:absolute;left:52px;top:30px}}.tag{{display:inline-block;background:#f4c21f;color:#0d1320;font-family:A;font-size:40px;padding:4px 18px;transform:rotate(-2deg)}}
h1{{font-family:A;font-weight:400;font-size:{124 if MODE=='ronda' else 112 if MODE=='final' else 104}px;line-height:1.02;margin-top:12px;text-shadow:0 8px 20px rgba(0,0,0,.45)}}h1 em{{color:#f4c21f}}
.ty{{font-family:C;font-size:29px;margin-top:2px}}
.list{{position:absolute;left:36px;right:36px;top:408px;bottom:146px;display:flex;flex-direction:column;gap:12px}}
.row{{flex:1;min-height:0;display:flex;align-items:center;border-radius:20px;overflow:hidden;background:linear-gradient(100deg,var(--c1),var(--c2));box-shadow:0 8px 20px rgba(0,0,0,.4)}}
.tm{{width:190px;align-self:stretch;flex:none;background:rgba(5,9,20,.72);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}}.tm span{{font-family:A;font-size:29px}}
.lg{{width:112px;height:98px;display:flex;align-items:center;justify-content:center;flex:none}}.lg img{{max-width:100%;max-height:100%}}.lg.s{{width:104px;height:92px}}.lg.xs{{width:52px;height:52px}}
.tx{{flex:1;min-width:0;padding:0 22px}}.tx b{{display:block;font-family:A;font-weight:400;font-size:64px;line-height:1.2;white-space:nowrap;width:max-content}}.tx i{{display:block;font-size:35px}}
.dim{{opacity:.55}}.from{{width:150px;flex:none;align-self:stretch;background:rgba(5,9,20,.45);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px}}.from small{{font-size:24px;color:#f4c21f}}
.grid{{flex:1;min-width:0;display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;padding:0 16px;align-items:center}}.it{{display:flex;gap:12px;align-items:center;min-width:0}}.it>div:last-child{{flex:1;min-width:0}}
.it b{{display:block;font-family:A;font-weight:400;font-size:34px;line-height:1.15;white-space:nowrap;width:max-content}}.it i{{display:block;font-size:25px;line-height:1.1;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.card{{flex:1;min-height:0;position:relative;border-radius:26px;overflow:hidden;background:linear-gradient(120deg,var(--c1),var(--c2));box-shadow:0 14px 34px rgba(0,0,0,.5);padding:20px 40px;display:flex;flex-direction:column;justify-content:center}}
.wm{{position:absolute;right:-60px;top:-30px;width:560px;height:560px;opacity:.16}}.wm img{{width:100%;height:100%;object-fit:contain}}
.nm{{position:relative}}.nm b{{display:block;width:max-content;white-space:nowrap;font-family:A;font-weight:400;font-size:165px;line-height:1.1;text-shadow:0 8px 20px rgba(0,0,0,.4)}}.nm b:first-child:not(:last-child){{font-size:92px;color:#f4c21f}}
.chips{{position:relative;display:flex;gap:14px;margin-top:14px}}.chips span{{background:rgba(5,9,20,.7);border-radius:10px;padding:4px 20px;font-size:40px}}
.por{{position:relative;margin-top:16px;display:flex;align-items:center;gap:16px}}.por small{{background:#e3263b;border-radius:8px;padding:2px 14px;font-size:32px}}.por b{{font-size:44px}}
.mv{{height:206px;flex:none;background:#f4c21f;color:#0d1320;border-radius:26px;display:flex;align-items:center;justify-content:space-around}}.mv>div{{display:flex;align-items:center;gap:16px;font-family:A;font-size:44px}}.mv svg{{width:120px}}.lg.xl{{width:160px;height:160px;border-radius:50%;background:#0d1320;padding:22px}}
.av{{flex:1;border-radius:26px;overflow:hidden;background:linear-gradient(100deg,#1f56b5,#123677 48%,#8f121a 52%,#d71f2a);display:flex;flex-direction:column;box-shadow:0 14px 34px rgba(0,0,0,.5)}}
.vs{{flex:1;display:flex;align-items:center;justify-content:space-between;padding:0 44px}}.vs>div{{display:flex;align-items:center;gap:26px}}.vs b{{font-family:A;font-weight:400;font-size:170px;line-height:1.1}}.vs i{{background:#f4c21f;color:#0d1320;font-size:32px;padding:6px 14px;border-radius:8px;text-align:center;width:150px;line-height:1.05}}
.lg.xxl{{width:220px;height:210px}}.pq{{background:rgba(5,9,20,.86);padding:12px 34px 18px}}.pq b{{display:block;font-family:A;font-weight:400;font-size:76px;width:max-content;white-space:nowrap;color:#f4c21f;line-height:1.2}}.pq span{{font-size:38px;line-height:1.1;display:block}}
.sc{{display:flex;gap:12px;height:188px;flex:none}}.sc>div{{flex:1;border-radius:20px;background:var(--k);padding:12px 26px}}.sc small{{display:inline-block;background:rgba(5,9,20,.6);padding:1px 14px;border-radius:8px;font-size:32px}}.sc b{{display:block;font-size:50px;line-height:1.05;margin-top:8px}}
.wt{{flex:none;background:#f4c21f;color:#0d1320;border-radius:16px;font-family:A;font-size:41px;text-align:center;padding:4px}}
footer{{position:absolute;left:0;right:0;bottom:0;height:130px;background:#070c18;border-top:4px solid #f4c21f;display:flex;align-items:center;gap:18px;padding:0 40px}}footer>img{{height:100px;margin-right:8px}}
.so{{width:50px;height:50px;border-radius:10px;display:flex;align-items:center;justify-content:center}}.so svg{{width:32px;height:32px;fill:#fff}}footer b{{margin-left:auto;font-family:A;font-weight:400;font-size:74px}}footer b em{{color:#f4c21f}}"""
socs = ''.join(f"<div class='so' style='background:{c}'>{soc(k)}</div>" for k,c in [('ig','linear-gradient(45deg,#f9a03f,#e1306c,#833ab4)'),('tt','#222'),('yt','#f00'),('fb','#1877f2')])
if MODE == 'aviso':
    css += """.hd{left:36px;right:36px;top:34px}.tag{font-size:46px}.lv{top:30px;right:40px;width:200px;height:200px}
h1{font-size:0;line-height:0;margin-top:8px}h1 br{display:none}h1 u,h1 em{display:block;text-decoration:none;font-size:340px;line-height:1.1;white-space:nowrap;width:max-content}h1 em{font-size:246px;margin-top:-22px}.ty{display:none}
.list{top:712px}.vs{padding:0 60px}.vs b{font-size:92px}.lg.xxl{width:120px;height:112px}.vs i{width:auto;font-size:30px}.pq{padding:4px 30px 10px}.pq b{font-size:54px}.pq span{font-size:31px}
.sc{height:112px}.sc>div{padding:8px 22px}.sc small{font-size:24px}.sc b{font-size:35px;margin-top:3px}.wt{font-size:36px;padding:0}"""
    h1 = f'<u>{h1}</u>'
html = f"""<meta charset=utf-8><style>{css}</style><body><div class=dots></div><div class=big>{big}</div><div class=lv><img src='{b('logo_LVBP.png')}'></div>
<div class=hd><div class=tag>{tag}</div><h1>{h1}<br><em>{h2}</em></h1><div class=ty>Round Robin 2027 · {D['fecha'].lower()}</div></div>
<div class=list>{rows}</div><footer><img src='{b('cj.png')}'>{socs}<b><em>@</em>deportesconcj</b></footer>
<script>document.fonts.ready.then(()=>{{document.querySelectorAll('.fit').forEach(e=>{{const p=e.parentElement,s=getComputedStyle(p),w=p.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);let f=parseFloat(getComputedStyle(e).fontSize);while(e.offsetWidth>w&&f>18){{f--;e.style.fontSize=f+'px'}}}});document.body.dataset.ok=1}})</script>"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width':1080,'height':1350}); pg.set_content(html)
    pg.wait_for_selector('body[data-ok]'); pg.screenshot(path=OUT+'.png'); br.close()
Image.open(OUT+'.png').convert('RGB').save(OUT, quality=92); pathlib.Path(OUT+'.png').unlink()
