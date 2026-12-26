#!/bin/sh
# From the project root. Supply two paths to combine shots from two workers.
set -eu
work=.local/cubefilm
first=${1:-$work/frames}
last=${2:-$first}
mkdir -p "$work/delivery"
ffmpeg -loglevel error -y -framerate 24 -start_number 0 -t 6.25 -i "$first/%04d.jpg" \
  -framerate 24 -start_number 150 -t 2.75 -i "$last/%04d.jpg" -i "$work/audio.wav" \
  -filter_complex '[0:v]scale=1280:720:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[a];[1:v]scale=1280:720:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]' -map '[v]' -map 2:a \
  -af loudnorm=I=-18:TP=-1.4:LRA=7 -ar 48000 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:v libx264 -threads 6 -preset medium -crf 17 -profile:v high -g 48 -c:a aac -b:a 192k -movflags +faststart \
  -metadata title='Cube Mosaic • Assembly simulation' "$work/delivery/cube.mp4"
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$work/delivery/cube.mp4")" = 216
ffmpeg -loglevel error -xerror -i "$work/delivery/cube.mp4" -f null -
ffmpeg -v error -y -i "$last/0215.jpg" -vf scale=1280:720 -q:v 2 -frames:v 1 "$work/delivery/cube.jpg"
cp "$work"/delivery/cube.* .
