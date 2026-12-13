#!/bin/bash
# Hard captions are already in the 4K picture. Copy the picture stream once.
set -eo pipefail
source ./env.sh
DIR=renders/3840
mkdir -p deliverables
movie="deliverables/山河初定_V8_中文字幕_3840x2160.mp4"
for i in {1..8};do
  test -s "$DIR/part$i.hard.mp4"
  echo "file 'part$i.hard.mp4'"
done >"$DIR/hard.txt"
"$FF" -nostdin -v error -xerror -y -f concat -safe 0 -i "$DIR/hard.txt" \
  -i assets/audio/mix_v7.wav -i assets/audio/music_v7.wav -f ffmetadata -i assets/chapters.ffmeta \
  -map 0:v:0 -map 1:a:0 -map 2:a:0 -map_metadata 3 -map_chapters 3 -sn \
  -c:v copy -c:a aac -b:a 320k -ar 48000 -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -metadata:s:a:0 language=zho -metadata:s:a:0 handler_name='普通话旁白' -disposition:a:0 default \
  -metadata:s:a:1 language=zxx -metadata:s:a:1 handler_name='环境与配乐' -disposition:a:1 0 \
  -movie_timescale 1000 -video_track_timescale 24000 -movflags +faststart "$movie.partial.mp4"
mv "$movie.partial.mp4" "$movie"
