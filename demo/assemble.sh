#!/bin/bash
# Assemble per-segment recordings + narration into demo-video.mp4
set -e
cd ~/workspace/kiroween-trend-radar/demo
mkdir -p parts
for n in 1 2 3 4 5 6 7; do
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 narr/seg$n.mp3)
  out=$(python3 -c "print(f'{$dur + 0.9:.3f}')")
  ffmpeg -y -v error -i rec/seg$n.webm -i narr/seg$n.mp3 \
    -filter_complex "[0:v]scale=1600:900,fps=30,tpad=stop_mode=clone:stop_duration=300,trim=0:$out,setpts=PTS-STARTPTS[v]" \
    -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 20 -c:a aac -ar 48000 -ac 2 parts/part$n.mp4
  echo "part$n done ($out s)"
done
printf "file 'part1.mp4'\nfile 'part2.mp4'\nfile 'part3.mp4'\nfile 'part4.mp4'\nfile 'part5.mp4'\nfile 'part6.mp4'\nfile 'part7.mp4'\n" > parts/list.txt
ffmpeg -y -v error -f concat -safe 0 -i parts/list.txt -c copy demo-video.mp4
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 demo-video.mp4
