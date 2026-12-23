#!/bin/bash
# codifica.sh <framesDir> <out.mp4> [audio.wav]
A=(); [ -f "$3" ] && A=(-i "$3" -map 0:v -map 1:a -c:a aac -b:a 256k -ar 48000)
ffmpeg -y -loglevel error -framerate 30 -i "$1/f_%05d.jpg" "${A[@]}" -vf "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-17} -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart -frames:v 512 "$2" && ls -la "$2"
