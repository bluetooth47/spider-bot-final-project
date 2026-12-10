# Head mock-up 43 (2026-12-09): mock-up 42 revised.
#  - camera above the brim, bent upright on its ribbon exactly as in ~/Projects/xiao-cam/cad/xiao_esp32s3_sense.FCStd
#    (group CameraUpright: 1.5 flat from the connector, then straight up, 8.5 block, lens forward)
#  - every board outline taken from Seeed's STEP in that file (global bounding boxes, printed by /tmp/xiao_probe2.py)
#  - Ø6 cable hole straight down the body's centre line (x 71, y 22.75) into the arched channel underneath
#  - two prints: a BASE with a flat glue face, and a removable pink HAT SHELL
# Robot frame: x forward (body front 92.25), y across (body 0..45.5, servo bars beyond, bar tops z 42.5), z up (top z 38).
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Ellipse, Circle

PINK, PINKD, PINKL = "#ff5fae", "#d63d8a", "#ff9bcf"
BASEC, BASED = "#c7488a", "#a02e6c"
BODY, BODYD, BAR = "#3a3f4b", "#2a2e37", "#5a6070"
RED, CAMC, LENS, WIRE = "#ff2a2a", "#222222", "#3355aa", "#e0b040"
BG, TXT, DIM, DIMC = "#16181d", "#e8e8ec", "#9aa0aa", "#7fd3ff"

BODY_TOP, FRONT, BW, BAR_TOP = 38.0, 92.25, 45.5, 42.5

# ---- Seeed model, board frame (X along the board, Y up through the stack, Z across) ----
XIAO = {  # name: (X0, X1, Y0, Y1, Z0, Z1, colour)
    "XIAO PCB":       (-8.7, 12.3, -0.2, 1.0, -15.0, 2.8, "#2c5f8a"),
    "USB-C":          (5.9, 13.8, 0.0, 4.2, -10.6, -1.6, "#bbbbbb"),
    "shield":         (-5.0, 5.6, 1.0, 3.0, -12.4, 0.2, "#8a8a8a"),
    "B2B connector":  (-8.4, -5.0, 1.0, 3.9, -8.3, 0.3, "#555555"),
    "Sense PCB":      (-9.0, 5.7, 3.9, 5.2, -14.5, 2.3, "#1f7a3a"),
    "microSD":        (0.3, 15.4, 6.6, 8.3, -13.0, -0.9, "#999999"),
    "cam connector":  (-8.8, -2.8, 5.2, 7.6, -14.2, 2.0, "#444444"),
}
# placement in the robot: camera face (X -9.3) against the badge's inner face, board on 2.5 ribs above the floor
FLOOR, RIBS, FWALL, WALL = 1.6, 2.5, 2.4, 1.8
BADGE_IN = FRONT - FWALL                       # 89.85
XOFF = BADGE_IN + (-9.3)                       # robot x = XOFF - X
YOFF = BODY_TOP + FLOOR + RIBS + 0.2           # robot z = YOFF + Y  (PCB underside at 42.1)
def rx(X): return XOFF - X
def rz(Y): return YOFF + Y
def ry(Z): return 22.75 + (Z + 6.1)
def part_xz(n):
    X0, X1, Y0, Y1, Z0, Z1, c = XIAO[n]; return (rx(X1), rz(Y0), X1 - X0, Y1 - Y0, c)
def part_xy(n):
    X0, X1, Y0, Y1, Z0, Z1, c = XIAO[n]; return (rx(X1), ry(Z0), X1 - X0, Z1 - Z0, c)
def part_yz(n):
    X0, X1, Y0, Y1, Z0, Z1, c = XIAO[n]; return (ry(Z0), rz(Y0), Z1 - Z0, Y1 - Y0, c)

SD_END = rx(15.4)                              # 65.15
BASE = dict(x0=round(SD_END - 0.55 - WALL, 2), x1=FRONT, y0=0.25, y1=45.25, z0=BODY_TOP, z1=52.0)   # 62.8 .. 92.25
LIP = 1.5
CAM_Z0, CAM_Z1 = rz(14.6), rz(23.1)            # 56.9 .. 65.4
# ---- camera, measured off Seeed's model (Camer Module002): 8 x 8 body 2.55 deep, holder lip 7.85 sq to 3.8,
#      barrel Ø6.32 to 4.8, tip tapering to Ø5.1 at 5.76; flex 12 wide leaves the bottom edge at the back ----
CAMW, CAMB, CAMLIP, BARREL_D, BARREL_TO, TIP_D, TIP_TO = 8.0, 2.55, 3.8, 6.32, 4.8, 5.1, 5.76
WALL_IN = FRONT - WALL                         # crown front wall inner face, 90.45
FORK = 2.2                                     # inner layer of the front wall, U-slot open at the bottom (> 1.96 barrel)
LIP_FACE = WALL_IN - FORK                      # 88.25: the camera's lip face rests on the fork
CAM_BACK = LIP_FACE - CAMLIP                   # 84.45
LENS_TIP = CAM_BACK + TIP_TO                   # 90.21, 0.24 behind the outer wall layer
LENS_Z, LENS_Y = 60.0, 22.75
CAM_Z0, CAM_Z1 = LENS_Z - CAMW / 2, LENS_Z + CAMW / 2
SLOT = dict(w=6.6, lead=1.2)
BACK = dict(x1=CAM_BACK - 0.2, t=1.5, notch_w=13.0, notch_top=57.5)
BACK["x0"] = BACK["x1"] - BACK["t"]
CONCHO = dict(d=13.0, proud=1.2, hole_in=4.0, hole_out=9.5)
FOV = 90.0   # what the hole is cut for; the lens itself is ~66
FLEX = dict(stock=8.7)
BRIM = dict(z=52.0, t=1.8, curl=6.0)
CROWN = dict(x0=BASE["x0"], x1=FRONT, y0=9.75, y1=35.75, top=70.5, pinch=2.5, taper=2.0)
CROWN["cx"] = (CROWN["x0"] + CROWN["x1"]) / 2
BRIM.update(cx=CROWN["cx"], cy=22.75, ax=27.0, ay=26.0)
EYES = dict(y=(10.25, 35.25), z=44.5, d=5.0, proud=3.0)
HOLE = dict(x=71.0, d=6.0, arch_top=7.07)
WIN = dict(y0=16.25, y1=29.25, z0=41.0, z1=51.0)    # rear window: USB-C z 42.3-46.5, SD z 48.9-50.6

def dim_h(ax, x0, x1, y, text, above=True, col=DIMC, fs=6):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=col, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + (0.8 if above else -2.8), text, color=col, fontsize=fs, ha="center", va="bottom")
def dim_v(ax, x, y0, y1, text, right=True, col=DIMC, fs=6):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=col, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text(x + (0.8 if right else -0.8), (y0 + y1) / 2, text, color=col, fontsize=fs, ha="left" if right else "right", va="center")
def ext(ax, pts, col=DIM):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=0.4, ls=":")

def crown_poly(a0, a1, z0, z1, pinch, taper, front_vertical):
    """outline of the crown in one view; a = x (side) or y (front)"""
    back_top = a0 + taper
    front_top = a1 if front_vertical else a1 - taper
    mid = (back_top + front_top) / 2
    return [(a0, z0), (back_top, z1 - 0.8), ((back_top + mid) / 2, z1), (mid, z1 - pinch),
            ((front_top + mid) / 2, z1), (front_top, z1 - 0.8), (a1, z0)]

def camera_side(ax, z=10):
    """camera in side section, lens facing +x, back face at CAM_BACK"""
    ax.add_patch(Rectangle((CAM_BACK, CAM_Z0), CAMB, CAMW, fc=CAMC, ec="#cfcfcf", lw=0.4, zorder=z))
    ax.add_patch(Rectangle((CAM_BACK + CAMB, LENS_Z - 7.85 / 2), CAMLIP - CAMB, 7.85, fc="#333", ec="#cfcfcf", lw=0.4, zorder=z))
    ax.add_patch(Polygon([(CAM_BACK + CAMLIP, LENS_Z - BARREL_D / 2), (CAM_BACK + BARREL_TO, LENS_Z - BARREL_D / 2),
                          (CAM_BACK + TIP_TO, LENS_Z - TIP_D / 2), (CAM_BACK + TIP_TO, LENS_Z + TIP_D / 2),
                          (CAM_BACK + BARREL_TO, LENS_Z + BARREL_D / 2), (CAM_BACK + CAMLIP, LENS_Z + BARREL_D / 2)], fc="#2a2a2a", ec="#cfcfcf", lw=0.4, zorder=z))
    ax.add_patch(Rectangle((CAM_BACK + TIP_TO - 0.25, LENS_Z - 0.75), 0.25, 1.5, fc=LENS, ec="none", zorder=z + 1))

def draw_holder_side(ax, labels=True):
    zb = BRIM["z"] + BRIM["t"]; top_in = CROWN["top"] - CROWN["pinch"] - WALL
    # outer front wall with the coned lens hole, concho ring
    ax.add_patch(Rectangle((WALL_IN, zb), WALL, CROWN["top"] - 0.8 - zb, fc=PINK, ec=PINKD, lw=0.6, zorder=6))
    ax.add_patch(Rectangle((FRONT, LENS_Z - CONCHO["d"] / 2), CONCHO["proud"], CONCHO["d"], fc=PINKL, ec=PINKD, lw=0.6, zorder=6))
    fo = FRONT + CONCHO["proud"]
    ax.add_patch(Polygon([(WALL_IN - 0.05, LENS_Z - CONCHO["hole_in"] / 2), (fo + 0.05, LENS_Z - CONCHO["hole_out"] / 2),
                          (fo + 0.05, LENS_Z + CONCHO["hole_out"] / 2), (WALL_IN - 0.05, LENS_Z + CONCHO["hole_in"] / 2)], fc=BG, ec="none", zorder=7))
    # fork layer: in this centre section only the part above the slot top shows; below it, the slot (dashed)
    ax.add_patch(Rectangle((LIP_FACE, LENS_Z + SLOT["w"] / 2), FORK, top_in - LENS_Z - SLOT["w"] / 2, fc="#f07ab8", ec=PINKD, lw=0.6, zorder=6))
    ax.add_patch(Rectangle((LIP_FACE, zb), FORK, LENS_Z + SLOT["w"] / 2 - zb, fc="none", ec="#f07ab8", lw=0.5, ls="--", zorder=6))
    # back plate: full height at its sides, notch for the ribbon in the middle
    ax.add_patch(Rectangle((BACK["x0"], BACK["notch_top"]), BACK["t"], top_in - BACK["notch_top"], fc="#f07ab8", ec=PINKD, lw=0.6, zorder=9))
    ax.add_patch(Rectangle((BACK["x0"], zb), BACK["t"], BACK["notch_top"] - zb, fc="none", ec="#f07ab8", lw=0.5, ls="--", zorder=9))
    t = math.tan(math.radians(FOV / 2)); L = fo + 3 - LENS_TIP
    for sg in (1, -1):
        ax.plot([LENS_TIP, LENS_TIP + L], [LENS_Z + sg * 0.75, LENS_Z + sg * (0.75 + L * t)], color=DIMC, lw=0.4, ls="--", zorder=12)
    camera_side(ax)
    if labels:
        ax.text(fo + 0.8, LENS_Z + CONCHO["d"] / 2 + 0.3, "concho Ø13, 1.2 proud;\nhole coned Ø4 -> Ø9.5", color=PINKL, fontsize=5, va="bottom")
        ax.text(fo + 1.8, LENS_Z - 5.8, f"cut for {FOV:.0f} deg\n(lens is ~66)", color=DIMC, fontsize=4.8, va="top")
        ax.text(BACK["x0"] - 0.6, top_in - 1.0, "back plate 1.5,\npart of the hat", color="#f7a8d2", fontsize=4.8, ha="right", va="top")
        ax.text(LIP_FACE + 1.1, top_in + 0.4, "fork 2.2", color="#f7a8d2", fontsize=4.6, ha="center", va="bottom")
        ax.text(BACK["x0"] - 0.6, BACK["notch_top"] - 1.6, "notch 13 wide:\nthe ribbon\npasses under", color=WIRE, fontsize=4.6, ha="right", va="center")

def draw_flex(ax):
    xs = [rx(-7.2) - 0.5, rx(-2.2), 82.0, 81.9, 82.9, CAM_BACK + 0.4]
    zs = [rz(5.75)] * 2 + [rz(5.75) + 0.6, 50.5, 54.3, CAM_Z0 + 0.2]
    ax.plot(xs, zs, color=WIRE, lw=1.3, zorder=6, solid_capstyle="round")

# ---------------- side section through the centre line ----------------
def side(ax):
    ax.add_patch(Rectangle((40, 0), FRONT - 40, BODY_TOP, fc=BODY, ec=BODYD, lw=1))
    # arched channel along the bottom (y 18..27.5 at the bottom, crown of the arch z 7.07 on the centre line)
    ax.add_patch(Rectangle((40, 0), FRONT - 40, HOLE["arch_top"], fc=BG, ec=BODYD, lw=0.6))
    ax.text(44, 2.4, "arched cable channel (to the abdomen)", color=WIRE, fontsize=5)
    for x0 in (56, 78):   # servo pocket zones either side of the hole on the centre line (z 7.5 .. 30.5 at y 19-26.5)
        ax.add_patch(Rectangle((x0 - 1.5 if x0 == 56 else x0, 7.5), 9.5 if x0 == 56 else 14.25, 23.0, fc="#2b2f38", ec="#555b68", lw=0.5, ls="--"))
    ax.text(50.0, 19, "servo\npockets", color=DIM, fontsize=4.5, ha="center")
    ax.text(85.5, 19, "servo\npockets", color=DIM, fontsize=4.5, ha="center")
    ax.add_patch(Rectangle((HOLE["x"] - 3, HOLE["arch_top"]), 6, BODY_TOP - HOLE["arch_top"], fc=BG, ec=WIRE, lw=0.6))
    ax.plot([HOLE["x"]] * 2, [1.0, BODY_TOP + FLOOR + 1.2], color=WIRE, lw=1.4)
    ax.plot([HOLE["x"], HOLE["x"] - 22], [1.0, 1.0], color=WIRE, lw=1.4)
    ax.text(HOLE["x"] + 3.6, 22, "Ø6 hole\n(half-round\ngroove in\neach half)", color=WIRE, fontsize=4.8)
    b = BASE
    ax.add_patch(Rectangle((b["x0"], b["z0"]), b["x1"] - b["x0"], FLOOR, fc=BASEC, ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x0"], b["z0"]), WALL, b["z1"] - b["z0"], fc=BASEC, ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x1"] - FWALL, b["z0"]), FWALL, b["z1"] - b["z0"], fc=BASEC, ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x0"] - 0.1, WIN["z0"]), WALL + 0.2, WIN["z1"] - WIN["z0"], fc=BG, ec=DIMC, lw=0.5))
    for X in (-7.5, 10.5):
        ax.add_patch(Rectangle((rx(X) - 1.0, b["z0"] + FLOOR), 2.0, RIBS, fc=BASED, ec="none"))
    ax.add_patch(Rectangle((HOLE["x"] - 3, b["z0"]), 6, FLOOR, fc=BG, ec="none"))
    # brim (section) and crown shell, open at the bottom; front wall slot is filled by the badge
    br = BRIM
    ax.add_patch(Rectangle((br["cx"] - br["ax"], br["z"]), 2 * br["ax"], br["t"], fc=PINK, ec=PINKD, lw=0.8))
    co = crown_poly(CROWN["x0"], CROWN["x1"], br["z"] + br["t"], CROWN["top"], CROWN["pinch"], CROWN["taper"], True)
    ci = crown_poly(CROWN["x0"] + WALL, CROWN["x1"] - WALL, br["z"] + br["t"], CROWN["top"] - WALL, CROWN["pinch"], CROWN["taper"], True)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.6))
    ax.add_patch(Rectangle((CROWN["x0"] + WALL, br["z"] - 0.01), CROWN["x1"] - WALL - CROWN["x0"] - WALL, br["t"] + 0.03, fc=BG, ec="none"))
    draw_holder_side(ax, labels=False)
    for n in XIAO:
        x, z, w, h, c = part_xz(n)
        ax.add_patch(Rectangle((x, z), w, h, fc=c, ec="none", lw=0.4, zorder=5))
    draw_flex(ax)
    ax.text(rx(15.4) + 1.0, rz(8.3) + 0.6, "SD", color="#ddd", fontsize=4.5, zorder=7)
    ax.text(rx(13.8) + 0.6, rz(1.2), "USB-C", color="#ddd", fontsize=4.5, zorder=7)
    ax.annotate("camera captured by the hat:\nfork in front, plate behind", (CAM_BACK - 1.0, LENS_Z), (50, 66.0), color="#ddd", fontsize=4.6, ha="center", arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.5))
    ax.annotate("stock camera ribbon,\nstill plugged in", (82.0, 52.0), (50, 59.0), color=WIRE, fontsize=4.6, ha="center", arrowprops=dict(arrowstyle="-", color=WIRE, lw=0.5))
    # dimensions
    dim_h(ax, b["x0"], b["x1"], 39.2 - 9.0, f"{b['x1'] - b['x0']:.2f} base", above=False)
    dim_h(ax, br["cx"] - br["ax"], br["cx"] + br["ax"], 75.5, f"{2 * br['ax']:.0f} brim")
    dim_h(ax, CROWN["x0"], CROWN["x1"], 72.6, f"{CROWN['x1'] - CROWN['x0']:.2f} crown at the band")
    dim_h(ax, FRONT, br["cx"] + br["ax"], 55.0, f"{br['cx'] + br['ax'] - FRONT:.1f}", fs=5.5)
    dim_v(ax, 114, BODY_TOP, CROWN["top"], f"{CROWN['top'] - BODY_TOP:.1f} total", fs=5.5)
    dim_v(ax, 110, BODY_TOP, br["z"], f"{br['z'] - BODY_TOP:.0f} base", fs=5.5)
    dim_v(ax, 106.5, br["z"] + br["t"], LENS_Z, f"lens {LENS_Z - br['z'] - br['t']:.1f}\nabove brim", fs=5)
    dim_v(ax, 99.5, BODY_TOP, EYES["z"], f"eyes {EYES['z'] - BODY_TOP:.1f}", fs=5)
    dim_v(ax, rx(15.4) - 7.0, rz(-0.2), rz(8.3), "8.5\nboard\nstack", right=False, fs=5)
    dim_h(ax, rx(15.4), rx(-9.0), 33.0, "24.4 board, SD to front", above=False, fs=5.2)
    ext(ax, [(br["cx"] + br["ax"], 53.8), (br["cx"] + br["ax"], 56.5)]); ext(ax, [(FRONT, 52), (FRONT, 56.5)])
    ax.set_xlim(38, 121); ax.set_ylim(-1, 79)

def holder_detail(ax):
    draw_holder_side(ax, labels=True)
    draw_flex(ax)
    for n in ("Sense PCB", "cam connector", "XIAO PCB"):
        x, z, w, h, c = part_xz(n); ax.add_patch(Rectangle((x, z), w, h, fc=c, ec="none", zorder=5))
    zb = BRIM["z"] + BRIM["t"]
    ax.plot([70, WALL_IN], [zb] * 2, color=PINKD, lw=0.6, ls=":")
    ax.text(70.5, zb + 0.4, "brim top (the shell)", color=DIM, fontsize=4.6)
    dim_v(ax, FRONT + 12.5, zb, LENS_Z, f"{LENS_Z - zb:.1f}", fs=5)
    dim_h(ax, CAM_BACK, LENS_TIP, 45.0, "5.76 camera", above=False, fs=5)
    dim_h(ax, BACK["x0"], LIP_FACE, 47.6, f"{LIP_FACE - BACK['x1']:.2f} pocket", above=False, fs=5)
    dim_v(ax, 76.5, rz(5.75), CAM_Z0, f"{CAM_Z0 - rz(5.75):.1f} rise\n(ribbon {FLEX['stock']})", right=False, fs=4.8)
    ax.set_xlim(64, 112); ax.set_ylim(42, 70)

def holder_inside(ax):
    """inside the crown looking forward, back plate shown as a see-through outline"""
    zb = BRIM["z"] + BRIM["t"]; top_in = CROWN["top"] - CROWN["pinch"] - WALL
    y0, y1 = CROWN["y0"] + WALL, CROWN["y1"] - WALL
    ax.add_patch(Polygon([(y0, zb), (y0 + CROWN["taper"], top_in + 2), (y1 - CROWN["taper"], top_in + 2), (y1, zb)], fc="#7a2c58", ec=PINKD, lw=0.6))
    # fork: the inner layer across the front with a U-slot from the bottom to the lens, with a lead-in
    sw, ld = SLOT["w"] / 2, SLOT["lead"]
    fork = [(y0, zb), (LENS_Y - sw - ld, zb), (LENS_Y - sw, zb + ld), (LENS_Y - sw, LENS_Z)]
    fork += [(LENS_Y + sw * math.cos(a), LENS_Z + sw * math.sin(a)) for a in [math.pi - k * math.pi / 16 for k in range(17)]]
    fork += [(LENS_Y + sw, zb + ld), (LENS_Y + sw + ld, zb), (y1, zb), (y1 - CROWN["taper"], top_in + 2), (y0 + CROWN["taper"], top_in + 2)]
    ax.add_patch(Polygon(fork, fc="#f07ab8", ec=PINKD, lw=0.7))
    ax.add_patch(Circle((LENS_Y, LENS_Z), CONCHO["hole_in"] / 2, fc=BG, ec="none"))
    ax.add_patch(Rectangle((LENS_Y - CAMW / 2, CAM_Z0), CAMW, CAMW, fc=CAMC, ec="#cfcfcf", lw=0.5, alpha=0.55))
    ax.add_patch(Rectangle((LENS_Y - 6.0, zb - 2.0), 12.0, CAM_Z0 - zb + 2.0, fc=WIRE, ec="none", alpha=0.55))
    # back plate outline with its ribbon notch
    nw = BACK["notch_w"] / 2
    ax.plot([y0, LENS_Y - nw, LENS_Y - nw, LENS_Y + nw, LENS_Y + nw, y1], [zb, zb, BACK["notch_top"], BACK["notch_top"], zb, zb],
            color="#ffe0f0", lw=0.8, ls="--")
    ax.text(LENS_Y, BACK["notch_top"] + 0.5, "back plate notch", color="#ffe0f0", fontsize=4.5, ha="center", va="bottom")
    ax.text(y0 + 0.6, top_in - 0.5, "fork, looking forward\n(back plate dashed)", color="#ffe0f0", fontsize=4.5, va="top")
    dim_h(ax, LENS_Y - sw, LENS_Y + sw, 50.8, "6.6 slot", above=False, fs=5)
    dim_h(ax, LENS_Y - nw, LENS_Y + nw, 48.0, "13 notch, 12 ribbon", above=False, fs=5)
    dim_v(ax, y1 + 2.0, zb, BACK["notch_top"], f"{BACK['notch_top'] - zb:.1f}", fs=5)
    ax.set_xlim(y0 - 3, y1 + 7); ax.set_ylim(45, 70)

def photo(ax):
    import matplotlib.image as mpimg
    img = mpimg.imread("/tmp/camimg/xiaoesp32s3sense.jpg")
    ax.imshow(img[430:900, 650:1150]); ax.set_aspect("equal")
    ax.text(250, 490, "the real camera as it ships (Seeed photo): square body,\nround lens barrel, short orange flex into the white connector", color=DIM, fontsize=4.8, ha="center", va="top")

# ---------------- front view ----------------
def front(ax):
    ax.add_patch(Rectangle((0, 20), BW, BODY_TOP - 20, fc=BODY, ec=BODYD))
    ax.add_patch(Rectangle((-11.45, 20), 11.45, BAR_TOP - 20, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((45.5, 20), 11.45, BAR_TOP - 20, fc=BAR, ec=BODYD))
    b = BASE
    ax.add_patch(Rectangle((b["y0"], b["z0"]), b["y1"] - b["y0"], b["z1"] - b["z0"], fc=BASEC, ec=BASED, lw=0.8))
    br = BRIM; n = 40; top, bot = [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n; y = br["cy"] + u * br["ay"]; lift = br["curl"] * u ** 4
        top.append((y, br["z"] + br["t"] + lift)); bot.append((y, br["z"] + lift))
    co = crown_poly(CROWN["y0"], CROWN["y1"], br["z"] + br["t"], CROWN["top"], CROWN["pinch"], CROWN["taper"], False)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Rectangle((CROWN["y0"] + 0.3, br["z"] + br["t"]), CROWN["y1"] - CROWN["y0"] - 0.6, 3.0, fc=PINKD, ec="none"))
    ax.add_patch(Polygon(top + bot[::-1], fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Circle((LENS_Y, LENS_Z), CONCHO["d"] / 2, fc=PINKL, ec=PINKD, lw=0.8))
    ax.add_patch(Circle((LENS_Y, LENS_Z), CONCHO["hole_out"] / 2, fc=CAMC, ec="#888", lw=0.6))
    ax.add_patch(Circle((LENS_Y, LENS_Z), TIP_D / 2, fc="#2a2a2a", ec="#666", lw=0.4))
    ax.add_patch(Circle((LENS_Y, LENS_Z), 0.75, fc=LENS, ec="none"))
    for y in EYES["y"]:
        ax.add_patch(Circle((y, EYES["z"]), EYES["d"] / 2, fc=RED, ec="#ff9a9a", lw=0.7))
        ax.add_patch(Circle((y - 0.8, EYES["z"] + 0.8), 0.7, fc="#ffd6d6", ec="none"))
    dim_h(ax, br["cy"] - br["ay"], br["cy"] + br["ay"], 78.0, f"{2 * br['ay']:.0f} brim")
    dim_h(ax, CROWN["y0"], CROWN["y1"], 72.6, f"{CROWN['y1'] - CROWN['y0']:.0f} crown")
    dim_h(ax, LENS_Y - CONCHO["d"] / 2, LENS_Y + CONCHO["d"] / 2, 68.0, "Ø13 concho", fs=5)
    dim_h(ax, b["y0"], b["y1"], 35.4, "45.0 base (45.5 between the bars)", above=False, fs=5.5)
    dim_h(ax, EYES["y"][0], EYES["y"][1], 41.0, "25.0 eye spacing", above=False, fs=5.5)
    dim_v(ax, -14.5, BODY_TOP, BAR_TOP, "4.5 bar\nabove top", right=False, fs=5)
    dim_v(ax, 52.5, br["z"], br["z"] + br["curl"] + br["t"], "6 curl", fs=5)
    ax.text(br["cy"], 22, "the lens looks out through a round concho on the crown; the hat's own fork and back plate hold the camera", color=DIM, fontsize=5, ha="center")
    ax.set_xlim(-24, 66); ax.set_ylim(18, 82)

# ---------------- base from above (shell off) ----------------
def base_top(ax):
    b = BASE
    ax.add_patch(Rectangle((b["x0"], b["y0"]), b["x1"] - b["x0"], b["y1"] - b["y0"], fc=BASEC, ec=BASED, lw=1))
    ax.add_patch(Rectangle((b["x0"] + WALL, b["y0"] + WALL), b["x1"] - b["x0"] - WALL - FWALL, b["y1"] - b["y0"] - 2 * WALL, fc="#7a2c58", ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x0"] + WALL - 0.01, b["y0"] + WALL), LIP * 0, 0, fc="none"))
    for X in (-7.5, 10.5):
        ax.add_patch(Rectangle((rx(X) - 1.0, ry(-15.0) - 0.5), 2.0, 18.8, fc=BASED, ec="#ff9bcf", lw=0.4))
    ax.add_patch(Circle((HOLE["x"], 22.75), 3.0, fc=BG, ec=WIRE, lw=0.8, zorder=1))
    ax.add_patch(Rectangle((CAM_BACK, LENS_Y - CAMW / 2), TIP_TO, CAMW, fc=CAMC, ec="#ddd", lw=0.4, alpha=0.8, zorder=6))
    ax.text(CAM_BACK + 2.9, LENS_Y + CAMW / 2 + 1.2, "camera (on its ribbon)", color="#ddd", fontsize=4.5, ha="center")
    for n in ("XIAO PCB", "USB-C", "Sense PCB", "microSD", "cam connector"):
        x, y, w, h, c = part_xy(n)
        ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#dddddd", lw=0.3, alpha=0.85, zorder=3))
    ax.add_patch(Rectangle((b["x0"] - 0.1, WIN["y0"]), WALL + 0.2, WIN["y1"] - WIN["y0"], fc=BG, ec=DIMC, lw=0.6))
    for y in EYES["y"]:
        ax.add_patch(Rectangle((b["x1"] - FWALL - 6.2, y - 2.9), 6.2 + FWALL + EYES["proud"], 5.8, fc=RED, ec="#ff9a9a", lw=0.5, zorder=4))
        ax.plot([b["x1"] - FWALL - 6.2, 78], [y, y], color="#cccccc", lw=0.6)
    ax.text(HOLE["x"] + 0.0, 4.2, "Ø6 cable hole, under the board", color=WIRE, fontsize=5, ha="center")
    ax.annotate("", (HOLE["x"], 19.6), (HOLE["x"], 6.4), arrowprops=dict(arrowstyle="->", color=WIRE, lw=0.6))
    ax.text(b["x0"] - 1.5, 22.75, "USB-C + SD\nwindow 13 x 10", color=DIMC, fontsize=5, ha="right", va="center")
    ax.text(rx(-5.8), ry(-6.1), "cam\nconn.", color="#eee", fontsize=4.3, ha="center", va="center", zorder=5)
    ax.text(77, 42.2, "board ribs 2.5 tall (wires pass under the board)", color="#ff9bcf", fontsize=4.6, ha="center")
    dim_h(ax, b["x0"], b["x1"], -4.0, f"{b['x1'] - b['x0']:.2f}", above=False)
    dim_v(ax, 106, b["y0"], b["y1"], "45.0")
    dim_v(ax, 100.5, ry(-15.0), ry(2.8), "17.8", fs=5)
    ax.set_xlim(40, 112); ax.set_ylim(-8, 50)

# ---------------- top view on the robot ----------------
def plan(ax):
    ax.add_patch(Rectangle((0, 0), FRONT, BW, fc=BODY, ec=BODYD))
    ax.add_patch(Rectangle((0.5, -11.45), 91.25, 11.45, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((0.5, 45.5), 91.25, 11.45, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((-80, -10.3), 80, 66.1, fc="#444a57", ec=BODYD, alpha=0.6))
    ax.text(-40, 22.75, "abdomen", color=DIM, fontsize=6, ha="center")
    ax.plot([-60, HOLE["x"]], [22.75, 22.75], color=WIRE, lw=1.0, ls="--")
    ax.text(-20, 25, "4 wires in the channel underneath (5V, GND, SDA, SCL)", color=WIRE, fontsize=5)
    br = BRIM
    ax.add_patch(Ellipse((br["cx"], br["cy"]), 2 * br["ax"], 2 * br["ay"], fc=PINK, ec=PINKD, lw=0.8, alpha=0.92))
    ax.add_patch(Rectangle((CROWN["x0"], CROWN["y0"]), CROWN["x1"] - CROWN["x0"], CROWN["y1"] - CROWN["y0"], fc=PINKL, ec=PINKD, lw=0.6))
    ax.add_patch(Circle((HOLE["x"], 22.75), 3.0, fc="none", ec=WIRE, lw=0.8, ls="--"))
    ax.text(46, -17, f"brim y {br['cy'] - br['ay']:.2f} .. {br['cy'] + br['ay']:.2f}: inside the bars' outer edges (-11.45 .. 56.95)", color=DIM, fontsize=5.5, ha="center")
    ax.set_xlim(-84, 110); ax.set_ylim(-20, 60)

# ---------------- exploded print parts ----------------
def parts(ax):
    # base, as printed: glue face on the bed
    b = BASE; L = b["x1"] - b["x0"]
    ax.add_patch(Rectangle((0, 0), L, FLOOR, fc=BASEC, ec=BASED))
    ax.add_patch(Rectangle((0, 0), WALL, b["z1"] - b["z0"], fc=BASEC, ec=BASED))
    ax.add_patch(Rectangle((L - FWALL, 0), FWALL, b["z1"] - b["z0"], fc=BASEC, ec=BASED))
    ax.plot([-3, L + 3], [-0.4, -0.4], color=DIMC, lw=1.2)
    ax.text(L / 2, -4.2, "1  BASE: glue face on the bed,\nno supports, nothing tall", color=TXT, fontsize=5.5, ha="center", va="top")
    # shell, printed upright on its brim (FDM) or tilted (resin)
    ox = 48
    ax.add_patch(Rectangle((ox - 12, 0), 54, BRIM["t"], fc=PINK, ec=PINKD))
    co = crown_poly(ox, ox + 29.45, BRIM["t"], CROWN["top"] - BRIM["z"], CROWN["pinch"], CROWN["taper"], True)
    ci = crown_poly(ox + WALL, ox + 29.45 - FWALL, BRIM["t"], CROWN["top"] - BRIM["z"] - WALL, CROWN["pinch"], CROWN["taper"], True)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD)); ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + WALL, -0.01), 29.45 - WALL - FWALL, BRIM["t"] + 0.03, fc=BG, ec="none"))
    ax.add_patch(Rectangle((ox + 29.45, LENS_Z - BRIM["z"] - 6.5), CONCHO["proud"], 13, fc=PINKL, ec=PINKD, lw=0.5))
    tz = CROWN["top"] - CROWN["pinch"] - WALL - BRIM["z"]
    ax.add_patch(Rectangle((ox + 29.45 - WALL - FORK, BRIM["t"]), FORK, tz - BRIM["t"], fc="#f07ab8", ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + BACK["x0"] - BASE["x0"], BRIM["t"]), BACK["t"], tz - BRIM["t"], fc="#f07ab8", ec=PINKD, lw=0.5))
    for k in range(3):
        xx = ox + 5 + k * 4; ax.plot([xx, xx], [0, CROWN["top"] - BRIM["z"] - CROWN["pinch"] - 2.2], color="#666", lw=0.5, ls=":")
    ax.plot([ox - 15, ox + 45], [-0.4, -0.4], color=DIMC, lw=1.2)
    ax.text(ox + 15, -4.2, "2  HAT SHELL with fork and back plate: both stand on the\nbrim and rise as walls; notch and slot tops bridge", color=TXT, fontsize=5.5, ha="center", va="top")
    ax.set_xlim(-6, 106); ax.set_ylim(-14, 32)


def proj(x, y, z):
    return (x * 0.45 - y * 0.85, z * 0.95 - x * 0.22 + y * 0.18)
def corner(ax):
    def quad(pts, fc, ec, z):
        ax.add_patch(Polygon([proj(*p) for p in pts], fc=fc, ec=ec, lw=0.6, zorder=z))
    def box(x0, x1, y0, y1, z0, z1, fc, ec, z):
        quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], fc, ec, z)
        quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], fc, ec, z)
        quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], fc, ec, z)
    box(50, FRONT, 0, BW, 26, BODY_TOP, BODY, BODYD, 1)
    box(50, 91.75, 45.5, 56.95, 26, BAR_TOP, BAR, BODYD, 0)
    box(50, 91.75, -11.45, 0, 26, BAR_TOP, BAR, BODYD, 3)
    b = BASE
    box(b["x0"], b["x1"], b["y0"], b["y1"], b["z0"], b["z1"], BASEC, BASED, 4)
    for y in EYES["y"]:
        u, v = proj(b["x1"] + 1.5, y, EYES["z"]); ax.add_patch(Circle((u, v), 2.5, fc=RED, ec="#ff9a9a", lw=0.6, zorder=5))
    br = BRIM; n = 72
    rim = [proj(br["cx"] + br["ax"] * math.cos(2 * math.pi * i / n), br["cy"] + br["ay"] * math.sin(2 * math.pi * i / n),
                br["z"] + br["t"]) for i in range(n)]
    ax.add_patch(Polygon(rim, fc=PINK, ec=PINKD, lw=0.9, zorder=6))
    for k in range(30):
        f = k / 29; z = br["z"] + br["t"] + f * (CROWN["top"] - br["z"] - br["t"] - 1)
        x0 = CROWN["x0"] + f * CROWN["taper"]; y0 = CROWN["y0"] + f * CROWN["taper"]; y1 = CROWN["y1"] - f * CROWN["taper"]
        quad([(x0, y0, z), (FRONT, y0, z), (FRONT, y1, z), (x0, y1, z)], PINK if k < 29 else PINKL, PINKD if k in (0, 29) else PINK, 7 + k)
    quad([(FRONT, CROWN["y0"], br["z"] + br["t"]), (FRONT, CROWN["y1"], br["z"] + br["t"]), (FRONT, CROWN["y1"], CROWN["top"] - 1), (FRONT, CROWN["y0"], CROWN["top"] - 1)], "#f04f9f", PINKD, 40)
    u, v = proj(FRONT + 0.4, LENS_Y, LENS_Z); ax.add_patch(Ellipse((u, v), 9.0, 12.0, fc=PINKL, ec=PINKD, lw=0.6, zorder=42)); ax.add_patch(Ellipse((u, v), 3.8, 5.2, fc=CAMC, ec="#888", lw=0.5, zorder=43))
    ax.autoscale_view(); ax.relim(); ax.autoscale()

fig = plt.figure(figsize=(10.8, 19.2), dpi=200, facecolor=BG)
fig.text(0.5, 0.988, "Mock-up 46: the hat holds the stock camera: fork in front, plate behind", color=TXT, ha="center", va="top", fontsize=12.5, weight="bold")
fig.text(0.5, 0.973, "Mock-up 43 except the camera holder. Sizes from Seeed's STEP. All in mm. Robot: x forward, z up, body top z 38.", color=DIM, ha="center", va="top", fontsize=7.5)
panels = [("side section on the centre line (front to the right)", side, [0.02, 0.69, 0.62, 0.262]),
          ("front", front, [0.645, 0.72, 0.345, 0.22]),
          ("base from above, hat shell off", base_top, [0.02, 0.505, 0.52, 0.17]),
          ("the two prints, as they sit on the bed", parts, [0.55, 0.53, 0.43, 0.14]),
          ("camera holder, side section (zoomed)", holder_detail, [0.02, 0.345, 0.45, 0.16]),
          ("inside the crown, looking forward", holder_inside, [0.47, 0.345, 0.25, 0.16]),
          ("reference photo", photo, [0.73, 0.36, 0.26, 0.14]),
          ("corner view", corner, [0.66, 0.03, 0.33, 0.27])]
for title, fn, rect in panels:
    a = fig.add_axes(rect); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off"); fn(a)
    a.set_title(title, color=DIM, fontsize=7.5)
table = [
 "THE HOLDER IS ALL IN THE HAT                      HOW IT GOES TOGETHER",
 f"Fork         inner layer of the front wall, {FORK} thick,  1 Plug the camera in as it ships and stand it up on its",
 f"             U-slot {SLOT['w']} wide open at the bottom with a        ribbon. Nothing to tape, nothing to slide in.",
 f"             {SLOT['lead']} lead-in, round top = lens height     2 Lower the hat straight down. The lens barrel rides up",
 f"Back plate   {BACK['t']} thick across the crown, {LIP_FACE - BACK['x1']:.2f} behind      the slot and seats in its round top; the plate comes",
 f"             the fork ({CAMLIP} camera + 0.2 play), notch        down behind the camera and holds it from the back.",
 f"             {BACK['notch_w']:.0f} wide up to z {BACK['notch_top']} for the ribbon        3 Lift the hat off the same way: the camera stays plugged in.",
 f"Camera       lens centre z {LENS_Z:.0f}, {LENS_Z - BRIM['z'] - BRIM['t']:.1f} above the brim;      PRINTING",
 f"             lens tip {WALL_IN - LENS_TIP:.2f} behind the outer wall   4 Fork and plate are walls standing on the brim level, so",
 f"Lens hole    coned Ø4 -> Ø9.5 through wall + concho:     they print upright with the shell. Slot top is a round",
 f"             clears {FOV:.0f} deg; the ~66 deg lens never        arch, notch top a 13 mm bridge: no supports for either.",
 "             sees the hat                              5 Base is back to a plain box (no posts). Crown back to 26.",
 "Ribbon       rises 7.9 of its ~8.7 to the camera;      OPEN",
 "             leans 1.7 forward to the new position      6 If the camera sits low on its ribbon, the slot lifts it",
 "                                                          up to z 60 as the hat comes down; check it is not strained.",
 "                                                        7 LED legs and the base are as in mock-up 43.",
]
fig.text(0.02, 0.325, "\n".join(table), color=TXT, fontsize=6.9, va="top", family="DejaVu Sans Mono", linespacing=1.5)
out = "/home/null/Projects/spider-bot/renders/mockup46-hat-holds-camera.png"
fig.savefig(out, facecolor=BG)
print(out)
