"""Make a dark-mode copy of images/wiring.png for the showcase deck.

The diagram has no source file, so this recolours the picture: lightness is
inverted (hue kept), so white paper becomes the deck's card colour and black
text and the ground wire become the deck's light text colour, while the
coloured wires keep their colour. The product photos are left alone except for
their white backgrounds, which are swapped for the card colour.

Run:  uv run --with pillow --with numpy --with scipy python wiring-dark.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
SRC = HERE / "images" / "wiring.png"
OUT = HERE / "images" / "wiring-dark.png"

CARD = np.array([0x1F, 0x1A, 0x26], float) / 255  # deck HEX.card
WEB = np.array([0xF1, 0xEE, 0xF5], float) / 255   # deck HEX.web

img = np.asarray(Image.open(SRC).convert("RGB"), float) / 255
h, w, _ = img.shape


def invert_lightness(rgb):
    """Invert HSL lightness keeping hue: invert RGB, then rotate hue 180."""
    inv = 1 - rgb
    mx, mn = inv.max(-1, keepdims=True), inv.min(-1, keepdims=True)
    return mx + mn - inv  # hue rotation by 180 degrees in HSL


dark = invert_lightness(img)
# Lift saturated colours a little so they read on a dark background
# (wires, the Wi-Fi label): keep their original lightness where higher.
mx, mn = img.max(-1), img.min(-1)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)[..., None]
lift = np.clip((sat - 0.3) / 0.3, 0, 1)
dark = dark * (1 - lift) + np.maximum(dark, img) * lift
# Grey levels: map black..white onto WEB..CARD rather than white..black.
lum = dark.mean(-1, keepdims=True)
tint = dark - lum
out = CARD + lum * (WEB - CARD) + tint

# Photos, measured on images/wiring.png (x0, x1, y0, y1). Each keeps its
# original pixels; the white backgrounds of the first two kinds become the
# card colour. The PCA9685 photo sits on its own grey and is kept whole.
WHITE_BG = [(141, 400, 76, 225), (183, 458, 504, 737)]
WHITE_BG += [(1811, 1870, 475 + 84 * k, 529 + 84 * k) for k in range(8)]
KEEP_WHOLE = [(1144, 1481, 910, 1075)]

for x0, x1, y0, y1 in KEEP_WHOLE:
    out[y0:y1, x0:x1] = img[y0:y1, x0:x1]

for x0, x1, y0, y1 in WHITE_BG:
    ph = img[y0:y1, x0:x1]
    near_white = ph.min(-1) > 0.88
    lab, _ = ndimage.label(near_white)
    edge_ids = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    bg = np.isin(lab, edge_ids[edge_ids > 0])
    whiteness = np.clip((ph.min(-1) - 0.75) / 0.2, 0, 1)
    ring = ndimage.binary_dilation(bg, iterations=2) & ~bg
    alpha = np.where(bg, 1.0, np.where(ring, whiteness, 0.0))[..., None]
    out[y0:y1, x0:x1] = ph * (1 - alpha) + CARD * alpha

Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8)).save(OUT)
print("wrote", OUT)
