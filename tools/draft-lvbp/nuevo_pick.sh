#!/bin/bash
# nuevo_pick.sh EQUIPO RONDA "Jugador" "Posición" DE adicion|"Quien sale"|- 
set -e; cd "$(dirname "$0")/../.."; J=deportesconcj/lvbp/draft/picks.json
python3 - "$@" <<'PY'
import json,sys
e,r,j,pos,de,x=sys.argv[1:7]; f='deportesconcj/lvbp/draft/picks.json'; d=json.load(open(f)); r=int(r)
d['picks']=[p for p in d['picks'] if not(p['equipo']==e and p['ronda']==r)]
p={'ronda':r,'equipo':e,'jugador':j,'de':de}
if pos!='-': p['pos']=pos
if x=='adicion': p['adicion']=True
elif x!='-': p['por']=x
d['picks'].append(p); json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
PY
O=deportesconcj/lvbp/draft/pick_$1_r$2.jpg
python3 tools/draft-lvbp/draft_img.py $J pick $1 $2 $O
git add $J $O tools/draft-lvbp; git -c user.name=CJ -c user.email=spanishwithcj@users.noreply.github.com commit -qm "Draft: $1 r$2 $3"
git pull -q --rebase origin main; git -c push.negotiate=true push -q origin main; sleep 2
curl -s -o /dev/null -w "%{http_code} $O\n" https://raw.githubusercontent.com/spanishwithcj/cj-media/main/$O; date +%T
