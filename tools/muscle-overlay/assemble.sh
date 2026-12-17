#!/bin/bash
# segments: file start dur
set -e
VO="$1"; OUT="$2"
SEG=( "r_m2.mp4 0 7.2" "r_m1.mp4 0 16.0" "card_hub.mp4 0 8.2" "r_m1.mp4 24.2 7.6" "card_s5.mp4 0 4.7" "r_m1.mp4 31.8 3.8" "card_s7.mp4 0 7.2" "r_m3.mp4 0 12.1" "r_m2.mp4 7.0 5.2" "r_m3.mp4 14.5 10.9" "card_s11.mp4 0 5.2" "r_m3.mp4 25.15 5.5" )
IN=(); FC=""; i=0
for s in "${SEG[@]}"; do set -- $s
  IN+=( -i "$1" )
  FC+="[$i:v]trim=start=$2:duration=$3,setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,setsar=1[v$i];"
  i=$((i+1)); done
CC=""; for k in $(seq 0 $((i-1))); do CC+="[v$k]"; done
FC+="${CC}concat=n=$i:v=1:a=0,fade=t=out:st=92.9:d=0.7[v]"
ffmpeg -loglevel error -y "${IN[@]}" -i "$VO" -filter_complex "$FC" -map "[v]" -map $i:a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
