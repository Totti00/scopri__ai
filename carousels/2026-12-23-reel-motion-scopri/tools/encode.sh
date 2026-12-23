#!/bin/bash
# PNG frames → MP4 for Instagram. Usage: encode.sh <framesDir> <out.mp4> [--fps 30] [--sub 1] [--ss 1] [--audio a.wav] [--crf 14]
#   --sub k : frames were rendered at fps*k: they are averaged k by k (motion blur) and brought back to fps
#   --ss s  : frames are s times bigger: Lanczos downscale to 1080x1920
set -e
IN="$1"; OUT="$2"; shift 2; FPS=30; SUB=1; SS=1; AUDIO=""; CRF=14
while [ $# -gt 0 ]; do case "$1" in --fps) FPS=$2;; --sub) SUB=$2;; --ss) SS=$2;; --audio) AUDIO=$2;; --crf) CRF=$2;; esac; shift 2; done
RATE=$((FPS*SUB)); VF=""
[ "$SUB" != "1" ] && VF="tmix=frames=$SUB,select='not(mod(n\,$SUB))',setpts=N/($FPS*TB),"
VF="${VF}scale=1080:1920:flags=lanczos,format=yuv420p"
if [ -n "$AUDIO" ]; then
  ffmpeg -hide_banner -loglevel error -y -framerate $RATE -pattern_type glob -i "$IN/f_*.png" -i "$AUDIO" -vf "$VF" -r $FPS \
    -c:v libx264 -preset slow -crf $CRF -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
else
  ffmpeg -hide_banner -loglevel error -y -framerate $RATE -pattern_type glob -i "$IN/f_*.png" -vf "$VF" -r $FPS \
    -c:v libx264 -preset slow -crf $CRF -profile:v high -pix_fmt yuv420p -movflags +faststart "$OUT"
fi
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of compact "$OUT"
