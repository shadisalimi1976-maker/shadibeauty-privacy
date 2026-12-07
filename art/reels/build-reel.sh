#!/bin/bash
# usage: build.sh DIR "Name" "years"   (expects DIR/s1.mp4..s8.mp4 and DIR/music.mp3)
set -e
D=$1; NAME=$2; YEARS=$3
DUR=(2 2 2 2 2 2 1.5 1.5)
CX=(0.5 0.5 0.5 0.72 0.5 0.5 0.5 0.5)
FONT=/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf
FONTI=/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf
for i in 1 2 3 4 5 6 7 8; do
  d=${DUR[$((i-1))]}
  VF="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*${CX[$((i-1))]}:0,setsar=1,fps=30,eq=saturation=0.92:contrast=1.03"
  if [ $i = 3 ]; then
    VF="$VF,drawbox=x=0:y=ih*0.77:w=iw:h=ih*0.23:color=black@0.5:t=fill,drawtext=fontfile=$FONT:text='$NAME':fontcolor=0xF3EEE4:fontsize=76:x=(w-tw)/2:y=h*0.83:alpha='min(1,t/0.4)':shadowcolor=black@0.6:shadowx=2:shadowy=2,drawtext=fontfile=$FONTI:text='$YEARS':fontcolor=0xC9A96E:fontsize=46:x=(w-tw)/2:y=h*0.83+95:alpha='min(1,t/0.4)':shadowcolor=black@0.6:shadowx=2:shadowy=2"
  fi
  ffmpeg -v error -y -ss 0.3 -t $d -i $D/s$i.mp4 -an -vf "$VF" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p $D/c$i.mp4
done
printf "file 'c%s.mp4'\n" 1 2 3 4 5 6 7 8 > $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -c copy $D/v.mp4
ffmpeg -v error -y -i $D/v.mp4 -i $D/music.mp3 -map 0:v -map 1:a -af "afade=t=in:d=0.3,afade=t=out:st=14.0:d=1.0" -c:v copy -c:a aac -b:a 192k -shortest $D/final.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $D/final.mp4
