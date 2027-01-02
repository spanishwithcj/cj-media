# Líderes LVBP (imágenes sueltas para @deportesconcj)
Uso: `cd tools/lideres-lvbp && python3 build.py <día>` (1, 2 o 3). Baja los líderes frescos de statsapi.mlb.com
(sportId 17, leagueId 135), arma 5 imágenes JPG 1080x1350 en out/ (TikTok rechaza PNG) y deja resumen_dia<N>.json con los datos.
Requiere: playwright + /usr/bin/google-chrome, rembg (solo para recortar fotos nuevas).
Plan: día 1 JONRONES, PONCHES, AVERAGE, SALVADOS, IMPULSADAS · día 2 HITS, GANADOS, BASES ROBADAS, EFECTIVIDAD, ANOTADAS ·
día 3 DOBLES, HOLDS, TRIPLES, INNINGS, WHIP.
Fotos: cut/<mlbId>.png = recortes de las fotos oficiales de la LVBP (cdn.tujonron.net/public_photos/custom/<id>.png,
o /photos/<id>.png si no existe). Si un líder nuevo no tiene recorte, la imagen usa el logo del equipo; para sacar su foto:
abrir esa URL en el navegador en la nube, recortar del screenshot (x 454-587, y 396-596), escalar 4x LANCZOS,
UnsharpMask, rembg isnet-general-use, alfa<90→0, getbbox, guardar en cut/<id>.png y volver a correr build.py.
