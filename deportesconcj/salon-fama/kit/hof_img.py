#!/usr/bin/env python3
"""Conteo del Salon de la Fama 2027 (Deportes con CJ).
Uso: hof_img.py DD-MM-AAAA N felix abreu vizquel krod sandoval asdrubal SALIDA.jpg [--forzar]
Lee estado.json (ultimo corte PUBLICADO). Desde el 29 dic 2026 siempre imprime PUBLICAR (actualizacion diaria)."""
import sys,json,os
from playwright.sync_api import sync_playwright
K=os.path.dirname(os.path.abspath(__file__))
forzar='--forzar' in sys.argv; A=[a for a in sys.argv[1:] if a!='--forzar']
fecha,N=A[0],int(A[1]); V=list(map(int,A[2:8])); out=os.path.abspath(A[8])
assert N>0 and all(0<=v<=N for v in V),'votos fuera de rango'
e=json.load(open(K+'/estado.json')); N0=e['boletas']; F0=e['votos']['felix']
assert N>=N0,'hay menos boletas que en el ultimo corte publicado: revisar datos'
p0,p1=F0/N0*100,V[0]/N*100; d=p1-p0
toca=True # CJ, 29 dic 2026: se publica TODOS los dias, sin minimo
print(f"antes {p0:.1f}% ({F0}/{N0}) ahora {p1:.1f}% ({V[0]}/{N}) cambio {d:+.1f} boletas +{N-N0}")
print('PUBLICAR' if toca else 'NO_PUBLICAR')
if not (toca or forzar): sys.exit()
pc=lambda v:f"{v/N*100:.1f}".replace('.',',')+'%' if v else '0%'
verbo='va subiendo' if d>=.5 else 'va bajando' if d<=-.5 else 'se mantiene'
rows=[("FÉLIX HERNÁNDEZ",V[0]),("BOBBY ABREU",V[1]),("OMAR VIZQUEL",V[2]),("FRANCISCO RODRÍGUEZ",V[3])]
rows+=[("SANDOVAL Y A. CABRERA",0)] if V[4]==V[5]==0 else [("PABLO SANDOVAL",V[4]),("ASDRÚBAL CABRERA",V[5])]
rh=260/len(rows)
def ic(f):
    s=open(f'{K}/{f}.txt').read().strip()
    return s if s.startswith('<svg') else f'<svg viewBox="0 0 24 24"><path d="{s}"/></svg>'
bars=''.join(f'<div class="r {"f" if i==0 else ""}"><div class=n>{n}</div><div class=t><i style="width:{v/N*100:.2f}%"></i></div><div class=p>{pc(v)}</div></div>' for i,(n,v) in enumerate(rows))
W=880;S=W/1092
html=f'''<meta charset=utf8><base href="file://{K}/"><style>
@font-face{{font-family:An;src:url(anton.woff2)}}@font-face{{font-family:Ba;font-weight:700;src:url(b7.woff2)}}@font-face{{font-family:Ba;font-weight:800;src:url(b8.woff2)}}@font-face{{font-family:Co;src:url(cp.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;position:relative;overflow:hidden;color:#fff;font-family:Ba;background:radial-gradient(circle at 72% 24%,#17508f 0,#0b2a55 38%,#061633 78%)}}
body>div{{position:absolute}}
.ht{{inset:0;background:radial-gradient(#fff 2px,transparent 2.6px) 0 0/15px 15px;opacity:.13;-webkit-mask:linear-gradient(215deg,#000 0,transparent 48%)}}
.tag{{left:56px;top:50px;background:#ffd21f;color:#061633;font-weight:800;font-size:44px;padding:6px 22px;letter-spacing:1px;z-index:3}}
.dt{{right:56px;top:56px;font-weight:700;font-size:38px;z-index:3}}
.big{{left:44px;top:106px;font:400 372px/1 An;color:#ffd21f;letter-spacing:-6px;text-shadow:8px 8px 0 #e3202b;white-space:nowrap}}
.ph{{left:440px;top:240px;width:{W}px;height:{1011*S:.0f}px;overflow:hidden;filter:drop-shadow(0 0 14px #04102a) drop-shadow(0 0 2px #04102a)}}
.ph img{{position:absolute;left:{-385*S:.1f}px;top:0;width:{1800*S:.1f}px}}
.fd{{left:0;right:0;top:745px;height:620px;background:linear-gradient(transparent,#061633 100px)}}
.h{{left:56px;top:516px;font:400 132px/1.2 An;text-transform:uppercase;z-index:4;text-shadow:5px 5px 0 #061633}}.h em{{font-style:normal;color:#ffd21f}}
.tw{{left:40px;right:40px;top:860px;font:400 33px/1.2 Co;text-align:center;white-space:nowrap}}
.box{{left:56px;right:56px;top:908px}}
.r{{display:flex;align-items:center;height:{rh:.1f}px}}.n{{width:378px;font-weight:800;font-size:41px;white-space:nowrap}}.t{{flex:1;height:{rh*.62:.0f}px;background:#ffffff26;position:relative}}.t i{{position:absolute;left:0;top:0;bottom:0;background:#4fa3ff}}.p{{width:150px;text-align:right;font:400 {min(42,rh*.86):.0f}px/1 An}}.f i{{background:#ffd21f}}.f .p,.f .n{{color:#ffd21f}}
.ln{{position:absolute;left:708px;top:4px;height:252px;border-left:5px dashed #ff3b45}}
.lb{{position:absolute;left:578px;top:254px;width:260px;text-align:center;font-weight:800;font-size:31px;color:#ff6a72}}
.ft{{left:0;right:0;bottom:0;height:118px;background:#030b1c;border-top:6px solid #ffd21f;display:flex;align-items:center;padding:0 46px;gap:24px}}.ft img{{height:92px}}.s{{display:flex;gap:16px}}.ft svg{{width:42px;height:42px;fill:#fff;display:block}}.u{{font:400 54px An;margin-left:auto;color:#ffd21f}}
</style><div class=ht></div><div class=tag>SALÓN DE LA FAMA 2027</div><div class=dt>CORTE {fecha}</div>
<div class=big>{pc(V[0])}</div><div class=ph><img src=felix_cut.png></div><div class=fd></div>
<div class=h>El Rey<br><em>{verbo}</em></div><div class=tw>{V[0]} votos en las primeras {N} boletas públicas</div>
<div class=box>{bars}<div class=ln></div><div class=lb>75% PARA ENTRAR</div></div>
<div class=ft><img src=cj.png><div class=s>{ic('ig')}{ic('tt')}{ic('yt')}{ic('fb')}</div><div class=u>@deportesconcj</div></div>'''
tmp=K+'/_tmp.html'; open(tmp,'w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1350));g.goto('file://'+tmp);g.wait_for_timeout(800)
    g.screenshot(path=out,type='jpeg',quality=93);b.close()
os.remove(tmp)
if toca:
    json.dump({"fecha":'-'.join(reversed(fecha.split('-'))),"boletas":N,"votos":dict(zip(["felix","abreu","vizquel","krod","sandoval","asdrubal"],V))},open(K+'/estado.json','w'))
