#!/usr/bin/env bash
# Turn the full startup videos in videos/ into what the profile needs:
#   assets/*.avif  smooth 30 fps previews that autoplay in the README (dark and light corners)
#   assets/*.webp  fallback for browsers without AVIF
#   docs/media/    versions with sound for the watch page
# GitHub does not play .mp4 files in a README. Needs ffmpeg (SVT-AV1) and Pillow.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p docs/media
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

overlay() { # output height r,g,b label
  python3 - "$@" <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFont
out, h, bg, label = sys.argv[1], int(sys.argv[2]), tuple(map(int, sys.argv[3].split(","))), sys.argv[4]
w, k = 800, 4
corner = Image.new("L", (w * k, h * k), 255)
ImageDraw.Draw(corner).rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=22 * k, fill=0)
img = Image.new("RGBA", (w * k, h * k), bg + (0,))
img.putalpha(corner)
font = ImageFont.truetype("scripts/src/fonts/outfit-500.woff2", 21 * k)
text = font.getlength(label)
pw, ph = int(text + 62 * k), 44 * k
x, y = (w - 18) * k - pw, (h - 18) * k - ph
pill = Image.new("RGBA", img.size, (0, 0, 0, 0))
d = ImageDraw.Draw(pill)
d.rounded_rectangle((x, y, x + pw, y + ph), radius=ph // 2, fill=(16, 16, 18, 214), outline=(255, 255, 255, 90), width=k)
d.polygon([(x + 20 * k, y + 13 * k), (x + 20 * k, y + 31 * k), (x + 35 * k, y + 22 * k)], fill=(255, 255, 255, 255))
d.text((x + 45 * k, y + ph / 2), label, font=font, fill=(255, 255, 255, 255), anchor="lm")
Image.alpha_composite(pill, img).resize((w, h), Image.LANCZOS).save(out)
PY
}

preview() { # video name height crop label crf
  overlay "$tmp/$2-dark.png" "$3" 13,17,23 "$5"
  overlay "$tmp/$2-light.png" "$3" 255,255,255 "$5"
  for theme in dark light; do
    ffmpeg -nostdin -v error -y -i "$1" -i "$tmp/$2-$theme.png" -filter_complex \
      "[0:v]fps=30,$4scale=800:$3:flags=lanczos[v];[v][1:v]overlay,format=yuv420p" \
      -c:v libsvtav1 -preset 6 -crf "$6" -g 150 -an -loop 0 "assets/$2-$theme.avif"
  done
  ffmpeg -nostdin -v error -y -i "assets/$2-dark.avif" -vf "fps=8,scale=640:-2" \
    -c:v libwebp_anim -q:v 45 -compression_level 5 -loop 0 -an "assets/$2.webp"
}

sound() { # video name filter crf
  ffmpeg -nostdin -v error -y -i "$1" -vf "$3" -c:v libx264 -preset slow -crf "$4" -pix_fmt yuv420p \
    -c:a aac -b:a 160k -movflags +faststart "docs/media/$2.mp4"
  ffmpeg -nostdin -v error -y -ss 1 -i "docs/media/$2.mp4" -frames:v 1 -q:v 4 "docs/media/$2.jpg"
}

rapidfetch=videos/RapidFetchTrailer-v3-flow.mp4
medigify=videos/medigify.mp4
bars="crop=440:228:20:302,"  # trims Medigify's black bars only

sound "$rapidfetch" rapidfetch "scale=1280:720:flags=lanczos" 23
sound "$medigify" medigify "${bars}scale=880:456:flags=lanczos" 22
preview "$medigify" medigify 414 "$bars" "Watch" 36
preview "$rapidfetch" rapidfetch 450 "" "Watch with sound" 40
