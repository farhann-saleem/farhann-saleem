#!/usr/bin/env bash
# Turn the full startup videos in videos/ into looping, autoplaying images for the README.
# GitHub does not autoplay .mp4 files, but it does play animated .webp. Needs ffmpeg and Pillow.
set -euo pipefail
cd "$(dirname "$0")/.."

encode() { # input output fps quality height filter
  local mask; mask="$(mktemp --suffix=.png)"
  python3 -c "
from PIL import Image, ImageDraw
w, h, k = 800, $5, 4
m = Image.new('L', (w * k, h * k), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=22 * k, fill=255)
m.resize((w, h), Image.LANCZOS).save('$mask')"
  ffmpeg -v error -y -i "$1" -loop 1 -i "$mask" -filter_complex \
    "[0:v]fps=$3,$6scale=800:$5:flags=lanczos,format=yuv420p[v];[1:v]format=gray[m];[v][m]alphamerge=shortest=1" \
    -c:v libwebp_anim -q:v "$4" -compression_level 5 -cr_threshold 0 -loop 0 -an "$2"
  rm "$mask"
}

encode videos/RapidFetchTrailer-v3-flow.mp4 assets/rapidfetch.webp 10 58 450 ""
encode videos/medigify.mp4 assets/medigify.webp 15 60 414 "crop=440:228:20:302,"  # trims the black bars only
