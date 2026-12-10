#!/bin/bash
# Adds a bloom around the glowing eyes: blurs the eyes-only pass (_glow-<view>.png) and screens it over the render.
# Usage: robot_hat_glow.sh <view> ...   (run in renders/ after robot_hat_render_blender.py)
set -euo pipefail
for v in "$@"; do
  base="2026-12-09-robot-hat-$v.png"; g="_glow-$v.png"
  magick "$base" \
    \( "$g" -blur 0x6 -evaluate multiply 2.2 \) -compose screen -composite \
    \( "$g" -blur 0x22 -evaluate multiply 2.5 \) -compose screen -composite \
    \( "$g" -blur 0x60 -evaluate multiply 2.0 \) -compose screen -composite \
    "${base%.png}-glow.png"
  echo "wrote ${base%.png}-glow.png"
done
