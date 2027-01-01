# Conteo diario del Salón de la Fama 2027, sin IA. Uso: python3 salon.py <carpeta_publica>
# Lee el conteo de Ryan Thibodaux, comprueba las cifras, arma la imagen con el kit de salon-fama y deja aviso_hof.* para publicar.py
import json, re, html, sys, pathlib, subprocess, datetime, shutil, tempfile
from zoneinfo import ZoneInfo
HERE = pathlib.Path(__file__).parent; PUB = pathlib.Path(sys.argv[1]).resolve(); KIT = HERE.parent.parent/'deportesconcj/salon-fama/kit'
hoy = datetime.datetime.now(ZoneInfo('America/Santiago')).date(); DATE = hoy.isoformat(); D = PUB/DATE; ST = PUB/'estado_hof.json'
def falla(m): print('ERROR', m); sys.exit(1)
if hoy >= datetime.date(2027, 1, 19): print('El conteo terminó: hoy o después salen los resultados oficiales'); sys.exit(0)
antes = json.loads((ST if ST.exists() else KIT/'estado.json').read_text())
if antes.get('publicado') == DATE: print('El conteo de hoy ya se hizo'); sys.exit(0)
r = subprocess.run(['curl', '-sfL', '-m', '40', '-A', 'Mozilla/5.0', 'https://www.tracker.fyi/summary/2027'], capture_output=True, text=True)
if r.returncode: falla('no se pudo leer tracker.fyi')
t = re.sub(r'<(script|style).*?</\1>', ' ', r.stdout, flags=re.S); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '|', t))); t = re.sub(r'(\| ?)+', '|', t)
m = re.search(r'Public Ballot Count: ?\|(\d+)\|', t)
if not m: falla('cambió la página del conteo')
N = int(m[1]); V = {}
for k, n in (('felix', 'Félix Hernández'), ('abreu', 'Bobby Abreu'), ('vizquel', 'Omar Vizquel'), ('krod', 'Francisco Rodríguez'), ('sandoval', 'Pablo Sandoval'), ('asdrubal', 'Asdrúbal Cabrera')):
    x = re.search(re.escape(n) + r'\|\d+(?:st|nd|rd|th)\|([\d.]+)%\|(\d+)\|', t)
    if not x: falla('no aparece ' + n)
    V[k] = int(x[2])
    if abs(V[k]/N*100 - float(x[1])) > .06: falla(f'las cifras de {n} no cuadran')
if N < antes['boletas']: falla(f"hay menos boletas ({N}) que en el último conteo ({antes['boletas']})")
D.mkdir(parents=True, exist_ok=True); k = pathlib.Path(tempfile.mkdtemp())/'kit'; shutil.copytree(KIT, k); (k/'estado.json').write_text(json.dumps(antes))
fecha = hoy.strftime('%d-%m-%Y'); subprocess.run([sys.executable, str(k/'hof_img.py'), fecha, str(N), *[str(v) for v in V.values()], str(D/'hof.jpg')], check=True)
if not (D/'hof.jpg').exists(): falla('no se creó la imagen')
pc = lambda v, n=N: f'{v/n*100:.1f}'.replace('.', ',') + '%'
d = V['felix']/N*100 - antes['votos']['felix']/antes['boletas']*100; nb = N - antes['boletas']
mov = ('Hoy no hubo boletas públicas nuevas.' if nb == 0 else f"{'Entró una boleta' if nb == 1 else f'Entraron {nb} boletas'} desde la última actualización y " + ('se mantiene igual.' if abs(d) < .05 else f"{'subió' if d > 0 else 'bajó'} {abs(d):.1f} puntos.".replace('.', ',', 1)))
Q = ['¿Entra este año el Rey? ', '¿Le alcanza cuando abran todas las boletas? ', '¿Tú le darías el voto? ', '¿Qué fue lo mejor de la carrera de Félix? ', '¿Quién de ellos merece más estar en Cooperstown? ']
otros = 'Pablo Sandoval y Asdrúbal Cabrera todavía no reciben votos públicos.' if V['sandoval'] == V['asdrubal'] == 0 else f"Pablo Sandoval tiene {V['sandoval']} y Asdrúbal Cabrera {V['asdrubal']}."
txt = f"""👑 El Rey Félix va en {pc(V['felix'])}: {V['felix']} votos en las primeras {N} boletas públicas. {mov} Para entrar se necesita el 75%.

🇻🇪 Los demás venezolanos:
Bobby Abreu: {pc(V['abreu'])} ({V['abreu']} votos)
Omar Vizquel, en su último año en la boleta: {pc(V['vizquel'])} ({V['vizquel']})
Francisco Rodríguez: {pc(V['krod'])} ({V['krod']})
{otros}

Se conocen {N} de unas 412 boletas. El año pasado Félix terminó con 46,1%. Los resultados salen el 19 de enero.

{Q[hoy.day % len(Q)]}Te leo 👇

Sígueme en @deportesconcj, que voy actualizando el conteo ⚾

📊 Conteo de boletas: Ryan Thibodaux (consultado el {hoy:%d-%m})

📘 Mi libro «LVBP · El libro de los datos» (PDF) trae récords, estadísticas e historia de la pelota venezolana. Capítulo 1 gratis, link en mi perfil.

#FelixHernandez #SalonDeLaFama #MLB #BobbyAbreu #BeisbolVenezolano"""
assert len(txt) < 2200
(D/'hof.txt').write_text(txt)
tk = D/'hof.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-t', '10', '-i', str(D/'hof.jpg'), '-t', '10', '-i', str(HERE/'kit/assets/theme2.mp3'), '-filter_complex', '[0]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.3[f];[f][b]overlay=0:(H-h)/2-60,format=yuv420p[v];[1]afade=t=in:d=0.4,afade=t=out:st=8.5:d=1.5[z]', '-map', '[v]', '-map', '[z]', '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', '10', str(tk)], check=True)
U = f'https://raw.githubusercontent.com/spanishwithcj/cj-media/auto-lvbp/{DATE}/'; tit = f"El Rey Félix va en {pc(V['felix'])} rumbo a Cooperstown"
(PUB/'aviso_hof.json').write_text(json.dumps({'titulo': tit, 'texto': txt, 'video': None, 'foto': U + 'hof.jpg', 'tiktok': U + 'hof.mp4'}, ensure_ascii=False))
(PUB/'aviso_hof.titulo').write_text(f'SALÓN DE LA FAMA {hoy:%d-%m}'); (PUB/'aviso_hof.md').write_text(f"@spanishwithcj **Conteo del Salón de la Fama**\n\n![]({U}hof.jpg)\n\n**Descripción para copiar:**\n```\n{txt}\n```")
ST.write_text(json.dumps({'fecha': DATE, 'publicado': DATE, 'boletas': N, 'votos': V})); print('LISTO', N, V)
