#!/bin/bash
# Uso: bash build_reel.sh out musica.mp3 DD-MM   -> out/reel_lvbp_DD-MM.mp4
# Portada 2.5 s, cada juego 5.5 s (grande, uno a la vez, para que se alcance a leer), tabla 6 s; transición slideleft 0.4 s; música con fade.
set -e
O=$1; M=$(realpath "$2"); D=$3; T=0.4
cd "$O"
cards=(reel_*.png); n=${#cards[@]}
inputs=(); durs=()
for i in "${!cards[@]}"; do
  d=5.5; [ $i -eq 0 ] && d=2.5
  ffmpeg -y -v error -loop 1 -t $d -framerate 30 -i "${cards[$i]}" -vf "format=yuv420p" -r 30 -c:v libx264 -crf 18 seg_$i.mp4
  durs+=($d)
done
args=(); for i in $(seq 0 $((n-1))); do args+=(-i seg_$i.mp4); done
f=""; prev="[0]"; off=0
for i in $(seq 1 $((n-1))); do
  off=$(python3 -c "print(round($off+${durs[$((i-1))]}-$T,3))")
  f+="$prev[$i]xfade=transition=slideleft:duration=$T:offset=$off[v$i];"; prev="[v$i]"
done
total=$(python3 -c "print(round($off+${durs[$((n-1))]},3))")
fo=$(python3 -c "print(round($total-1.5,3))")
f+="[$n]atrim=0:$total,afade=t=in:d=0.4,afade=t=out:st=$fo:d=1.5[a]"
ffmpeg -y -v error "${args[@]}" -i "$M" -filter_complex "$f" -map "$prev" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t $total reel_lvbp_$D.mp4
rm -f seg_*.mp4
echo "OK reel_lvbp_$D.mp4 $total s"
