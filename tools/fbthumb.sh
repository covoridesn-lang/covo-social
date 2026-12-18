#!/bin/sh
# Facebook ignores Buffer's thumbnailOffset and our videos start on a blank frame.
# Usage: tools/fbthumb.sh videos/<name>.mp4  ->  videos/<name>-fb.mp4
# Replaces the first 0.1 s with the frame at 1.5 s (hook visible) so Facebook's thumbnail shows the hook.
set -e
f="$1"; out="${f%.mp4}-fb.mp4"; tmp=$(mktemp --suffix=.png)
ffmpeg -v error -y -ss 1.5 -i "$f" -frames:v 1 "$tmp"
ffmpeg -v error -y -i "$f" -i "$tmp" -filter_complex "[0:v][1:v]overlay=enable='lt(t,0.1)'" \
  -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$out"
rm -f "$tmp"; echo "$out"
