#!/bin/bash
# 5K sampling. One GPU passage feeds two independent UHD encoders.
set -eo pipefail
source ./env.sh
export STABLE=1
W=${SOURCE_WIDTH:-5120}
H=$((W*9/16)); S=${SHADOW:-6144}
DIR=renders/3840
mkdir -p "$DIR" deliverables qa
"$PY" scripts/captions7.py
F=(0 480 1056 1536 1872 2208 2616 3048 3600)
args=(-an -pix_fmt yuv420p -c:v libx264 -preset veryfast -threads 3 -qp "${QP:-11}" -x264-params 'ipratio=1:pbratio=1:keyint=720:scenecut=0:bframes=2:aq-mode=0'  -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart)
if ! [[ ${START:-1} =~ ^[1-8]$ && ${END:-8} =~ ^[1-8]$ ]] || (( ${START:-1} > ${END:-8} )); then
  echo 'Choose 1 <= START <= END <= 8.' >&2
  exit 2
fi
for ((i=${START:-1};i<=${END:-8};i++));do
  O="$DIR/part$i"
  date -u >"$O.log"
  start=${F[i-1]}
  from=$((start>8?start-8:0))
  vf="[0:v]trim=start_frame=$((start-from)),setpts=PTS-STARTPTS,scale=3840:2160:flags=bicubic+accurate_rnd:param0=0.20:param1=0.40:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,split=2[clean][cc];[cc]setpts=PTS+$start,ass=assets/audio/zh7.ass,setpts=PTS-STARTPTS[text]"
  bin/lens assets/city "$W" "$from" "${F[i]}" 1 "$S" 2>>"$O.log" | "$FF" -y -hide_banner -loglevel error -f rawvideo -pix_fmt bgra -s "${W}x${H}" -r 24 -i - -filter_complex_threads 4 -filter_complex "$vf" -map '[clean]' "${args[@]}" "$O.partial.mp4" -map '[text]' "${args[@]}" "$O.hard.partial.mp4"
  mv "$O.partial.mp4" "$O.mp4"
  mv "$O.hard.partial.mp4" "$O.hard.mp4"
  date -u >>"$O.log"
done
for i in {1..8};do test -f "$DIR/part$i.hard.mp4" || exit 0;done
bash scripts/mux.sh
