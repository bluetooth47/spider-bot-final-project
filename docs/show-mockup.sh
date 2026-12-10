#!/bin/bash
# Open an image full screen on the rightmost monitor: show.sh /abs/path.png
set -euo pipefail
img=$1
name=$(basename "$img")
mon=$(hyprctl monitors -j | python3 -c "import json,sys; print(max(json.load(sys.stdin), key=lambda m: m['x'])['name'])")
ws=$(hyprctl monitors -j | python3 -c "import json,sys; print([m for m in json.load(sys.stdin) if m['name']=='$mon'][0]['activeWorkspace']['id'])")
systemd-run --user --collect --quiet --unit="mockup-view-$(date +%s%N)" xdg-open "$img"
addr=""
for _ in $(seq 1 20); do
  addr=$(hyprctl clients -j | python3 -c "import json,sys; c=[c for c in json.load(sys.stdin) if c['title']=='$name']; print(c[-1]['address'] if c else '')")
  [ -n "$addr" ] && break
  sleep 0.25
done
[ -n "$addr" ] || { echo "window for $name never appeared" >&2; exit 1; }
hyprctl dispatch "hl.dsp.window.move({ workspace = \"$ws\", follow = true, window = \"address:$addr\" })" >/dev/null
hyprctl dispatch "hl.dsp.focus({ window = \"address:$addr\" })" >/dev/null
hyprctl dispatch "hl.dsp.window.fullscreen({ mode = \"fullscreen\", action = \"set\", window = \"address:$addr\" })" >/dev/null
hyprctl clients -j | python3 -c "import json,sys; c=[c for c in json.load(sys.stdin) if c['address']=='$addr'][0]; print('shown', c['title'], 'monitor', c['monitor'], 'ws', c['workspace']['name'], 'fullscreen', c['fullscreen'])"
