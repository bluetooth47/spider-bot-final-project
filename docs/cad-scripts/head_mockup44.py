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
CAM_BACK = WALL_IN - CAMLIP                    # 86.65
LENS_Z, LENS_Y = 60.0, 22.75
CAM_Z0, CAM_Z1 = LENS_Z - CAMW / 2, LENS_Z + CAMW / 2
HOLDER = dict(gap=8.2, rail=1.5, depth=5.5, z0=55.5, ledge=0.9, groove=0.8, keeper_t=1.2, keeper_h=6.5)
HOLDER["z1"] = CAM_Z1 + 0.1 + HOLDER["ledge"]
CONCHO = dict(d=13.0, proud=1.2, hole=6.6)
FLEX = dict(stock=8.7, need=40)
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
    h = HOLDER
    # crown front wall with the lens hole and the concho ring
    ax.add_patch(Rectangle((WALL_IN, BRIM["z"] + BRIM["t"]), WALL, CROWN["top"] - 0.8 - BRIM["z"] - BRIM["t"], fc=PINK, ec=PINKD, lw=0.6, zorder=6))
    ax.add_patch(Rectangle((FRONT, LENS_Z - CONCHO["d"] / 2), CONCHO["proud"], CONCHO["d"], fc=PINKL, ec=PINKD, lw=0.6, zorder=6))
    ax.add_patch(Rectangle((WALL_IN - 0.05, LENS_Z - CONCHO["hole"] / 2), WALL + CONCHO["proud"] + 0.1, CONCHO["hole"], fc=BG, ec="none", zorder=7))
    # side rail (beyond the section plane, outline), its groove and the top ledge
    ax.add_patch(Rectangle((WALL_IN - h["depth"], h["z0"]), h["depth"], h["z1"] - h["z0"], fc="#c94f90", ec=PINKD, lw=0.5, zorder=4, alpha=0.75))
    ax.add_patch(Rectangle((CAM_BACK - h["keeper_t"] - 0.1, h["z0"]), h["keeper_t"] + 0.2, CAM_Z1 + 0.1 - h["z0"], fc="none", ec="#ffd0e8", lw=0.4, ls="--", zorder=8))
    ax.add_patch(Rectangle((WALL_IN - h["depth"], h["z1"] - h["ledge"]), h["depth"], h["ledge"], fc=PINK, ec=PINKD, lw=0.5, zorder=9))
    camera_side(ax)
    # keeper plate (separate print) slid up behind the camera, with its bump
    kz0 = CAM_Z1 + 0.1 - h["keeper_h"]
    ax.add_patch(Rectangle((CAM_BACK - h["keeper_t"], kz0), h["keeper_t"], h["keeper_h"], fc="#ffd0e8", ec=PINKD, lw=0.5, zorder=11))
    ax.add_patch(Rectangle((CAM_BACK - 0.05, LENS_Z + 0.6 - 0.8), 0.35, 1.6, fc="#ffd0e8", ec="none", zorder=11))
    ax.add_patch(Rectangle((CAM_BACK - h["keeper_t"] - 1.6, kz0), 1.6, 1.0, fc="#ffd0e8", ec=PINKD, lw=0.5, zorder=11))   # pull tab
    if labels:
        ax.text(FRONT + CONCHO["proud"] + 0.6, LENS_Z + CONCHO["d"] / 2 - 0.5, "concho ring Ø13, 1.2 proud\nlens hole Ø6.6", color=PINKL, fontsize=5, va="top")
        ax.text(WALL_IN - h["depth"] - 0.5, h["z1"] + 0.6, "top ledge (stop)", color=PINKL, fontsize=5, ha="left")
        ax.text(CAM_BACK - h["keeper_t"] - 2.0, kz0 + 3.0, "keeper plate\n1.2 thick, slides\nup the rail grooves,\nbump presses the\ncamera forward", color="#ffd0e8", fontsize=4.8, ha="right", va="center")
        ax.text(WALL_IN - h["depth"] - 1.0, h["z0"] - 0.4, "rails open at the bottom:\nthe flex leaves here", color=WIRE, fontsize=4.8, ha="right", va="top")

def draw_flex(ax):
    # 40 mm flex: out of the connector toward the rear, a slack loop down, then up the front to the camera's bottom edge
    xs = [rx(-2.2), 80.0, 77.5, 77.5, 79.5, 84.0, 86.4, CAM_BACK + 0.6]
    zs = [rz(5.75), rz(5.9), 50.5, 53.5, 55.5, 55.0, 55.4, CAM_Z0 + 0.3]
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
    ax.annotate("camera held in the crown,\nkeeper plate behind it", (CAM_BACK - 1.0, LENS_Z), (50, 66.0), color="#ddd", fontsize=4.6, ha="center", arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.5))
    ax.annotate("40 mm camera flex,\nslack loop", (77.6, 52.0), (50, 59.0), color=WIRE, fontsize=4.6, ha="center", arrowprops=dict(arrowstyle="-", color=WIRE, lw=0.5))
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
    h = HOLDER
    ax.add_patch(Rectangle((70, BRIM["z"]), WALL_IN - 70, BRIM["t"], fc="none", ec="none"))
    ax.plot([72, WALL_IN], [BRIM["z"] + BRIM["t"]] * 2, color=PINKD, lw=0.6, ls=":")
    ax.text(73, BRIM["z"] + BRIM["t"] + 0.4, "brim top", color=DIM, fontsize=4.6)
    dim_v(ax, FRONT + 9.5, BRIM["z"] + BRIM["t"], LENS_Z, f"{LENS_Z - BRIM['z'] - BRIM['t']:.1f}", fs=5)
    dim_v(ax, FRONT + 6.5, CAM_Z0, CAM_Z1, "8.0", fs=5)
    dim_h(ax, CAM_BACK, CAM_BACK + TIP_TO, 50.6, "5.76 camera", above=False, fs=5)
    dim_h(ax, WALL_IN - h["depth"], WALL_IN, h["z1"] + 2.6, f"{h['depth']} rails", fs=5)
    ax.set_xlim(66, 112); ax.set_ylim(43, 70)

def holder_back(ax):
    """looking forward at the inside of the crown's front wall (y to the left = robot's left side when seen from behind)"""
    h = HOLDER; g0, g1 = LENS_Y - h["gap"] / 2, LENS_Y + h["gap"] / 2
    ax.add_patch(Rectangle((LENS_Y - 14, BRIM["z"] + BRIM["t"]), 28, CROWN["top"] - 0.8 - BRIM["z"] - BRIM["t"], fc="#b23f7c", ec=PINKD, lw=0.6))
    ax.text(LENS_Y - 13.5, BRIM["z"] + BRIM["t"] + 0.6, "inside of the\ncrown front wall", color=PINKL, fontsize=4.5, ha="left")
    for y0 in (g0 - h["rail"], g1):
        ax.add_patch(Rectangle((y0, h["z0"]), h["rail"], h["z1"] - h["z0"], fc=PINK, ec=PINKD, lw=0.6))
    ax.add_patch(Rectangle((g0, h["z1"] - h["ledge"]), h["gap"], h["ledge"], fc=PINK, ec=PINKD, lw=0.6))
    ax.add_patch(Rectangle((LENS_Y - CAMW / 2, CAM_Z0), CAMW, CAMW, fc=CAMC, ec="#cfcfcf", lw=0.5))
    ax.add_patch(Rectangle((LENS_Y - 6.0, CAM_Z0 - 2.4), 12.0, 2.4, fc=WIRE, ec="none", alpha=0.9))
    ax.text(LENS_Y + 6.5, CAM_Z0 - 1.6, "flex\n12 wide", color=WIRE, fontsize=4.5, ha="left", va="center")
    kz0 = CAM_Z1 + 0.1 - h["keeper_h"]
    ax.add_patch(Rectangle((g0 - h["groove"], kz0), h["gap"] + 2 * h["groove"], h["keeper_h"], fc="#ffd0e8", ec=PINKD, lw=0.6, alpha=0.9))
    ax.text(LENS_Y, kz0 + h["keeper_h"] / 2, "keeper", color="#7a2c58", fontsize=5, ha="center", va="center")
    dim_h(ax, g0, g1, h["z1"] + 0.8, "8.2 gap", fs=5)
    dim_h(ax, g0 - h["rail"], g1 + h["rail"], h["z1"] + 3.4, f"{h['gap'] + 2 * h['rail']:.1f} over the rails", fs=5)
    dim_h(ax, g0 - h["groove"], g1 + h["groove"], kz0 - 6.2, f"{h['gap'] + 2 * h['groove']:.1f} x {h['keeper_h']} keeper", above=False, fs=5)
    ax.set_xlim(LENS_Y - 15, LENS_Y + 15); ax.set_ylim(46, 72)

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
    ax.add_patch(Circle((LENS_Y, LENS_Z), CONCHO["hole"] / 2, fc=CAMC, ec="#888", lw=0.6))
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
    ax.text(br["cy"], 22, "the lens looks out through a round concho on the crown; the camera is held from behind inside the crown", color=DIM, fontsize=5, ha="center")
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
    ax.text(L / 2, -4.2, "1  BASE: flat face on the bed = glue face\nno supports, glued to the body", color=TXT, fontsize=5.5, ha="center", va="top")
    # shell, printed upright on its brim (FDM) or tilted (resin)
    ox = 48
    ax.add_patch(Rectangle((ox - 12, 0), 54, BRIM["t"], fc=PINK, ec=PINKD))
    co = crown_poly(ox, ox + 29.45, BRIM["t"], CROWN["top"] - BRIM["z"], CROWN["pinch"], CROWN["taper"], True)
    ci = crown_poly(ox + WALL, ox + 29.45 - FWALL, BRIM["t"], CROWN["top"] - BRIM["z"] - WALL, CROWN["pinch"], CROWN["taper"], True)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD)); ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + WALL, -0.01), 29.45 - WALL - FWALL, BRIM["t"] + 0.03, fc=BG, ec="none"))
    ax.add_patch(Rectangle((ox + 29.45 - WALL - HOLDER["depth"], LENS_Z - BRIM["z"] - 4.6), HOLDER["depth"], HOLDER["z1"] - HOLDER["z0"], fc=PINK, ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + 29.45, LENS_Z - BRIM["z"] - 6.5), CONCHO["proud"], 13, fc=PINKL, ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + 44, 0), 9.8, 1.2, fc="#ffd0e8", ec=PINKD)); ax.text(ox + 48.9, 2.0, "3 keeper", color=TXT, fontsize=5, ha="center")
    for k in range(4):
        xx = ox + 5 + k * 4; ax.plot([xx, xx], [0, CROWN["top"] - BRIM["z"] - CROWN["pinch"] - 2.2], color="#666", lw=0.5, ls=":")
    ax.plot([ox - 15, ox + 45], [-0.4, -0.4], color=DIMC, lw=1.2)
    ax.text(ox + 15, -4.2, "2  HAT SHELL with the camera rails: open bottom, supports\ninside the crown come out the bottom   3  KEEPER: flat", color=TXT, fontsize=5.5, ha="center", va="top")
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
fig.text(0.5, 0.988, "Mock-up 44: the camera held from behind, inside the crown", color=TXT, ha="center", va="top", fontsize=12.5, weight="bold")
fig.text(0.5, 0.973, "Mock-up 43 unchanged except the camera. Camera and board sizes from Seeed's STEP. All sizes in mm. Robot: x forward, z up, body top z 38.", color=DIM, ha="center", va="top", fontsize=7.5)
panels = [("side section on the centre line (front to the right)", side, [0.02, 0.69, 0.62, 0.262]),
          ("front", front, [0.645, 0.72, 0.345, 0.22]),
          ("base from above, hat shell off", base_top, [0.02, 0.505, 0.52, 0.17]),
          ("the two prints, as they sit on the bed", parts, [0.55, 0.53, 0.43, 0.14]),
          ("camera holder, side section (zoomed)", holder_detail, [0.02, 0.345, 0.45, 0.16]),
          ("holder from behind, inside the crown", holder_back, [0.47, 0.345, 0.25, 0.16]),
          ("reference photo", photo, [0.73, 0.36, 0.26, 0.14]),
          ("corner view", corner, [0.66, 0.03, 0.33, 0.27])]
for title, fn, rect in panels:
    a = fig.add_axes(rect); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off"); fn(a)
    a.set_title(title, color=DIM, fontsize=7.5)
table = [
 "CAMERA (measured off Seeed's model)              HOW IT IS HELD",
 "Body         8.0 x 8.0, 2.55 deep, lip 7.85 sq     1 Lens forward through a Ø6.6 hole in the crown's front wall",
 "Lens         barrel Ø6.32 to 4.8, tip Ø5.1;          (wall 1.8), inside a Ø13 concho ring 1.2 proud. The lens",
 "             5.76 from back face to lens tip         tip sits 1 mm behind the ring face, so it is protected.",
 f"Lens centre  z {LENS_Z:.1f}, {LENS_Z - BRIM['z'] - BRIM['t']:.1f} above the brim top, on    2 Two rails 1.5 thick, 5.5 deep, 8.2 apart, z 55.5-65, with a",
 "             the centre line (y 22.75)                top ledge as the stop. Rails print upright with the shell.",
 "Flex         12 wide, leaves the bottom edge     3 From behind: a keeper plate 9.8 x 6.5 x 1.2 slides up 0.8",
 "             at the back                             grooves in the rails; a 0.35 bump pushes the camera into",
 "                                                     the wall. Pull tab at the bottom; a dab of glue if loose.",
 "THE ONE CHANGE THIS FORCES                      4 Install: shell upside down, camera in from behind, keeper up.",
 f"Stock flex is only ~{FLEX['stock']} mm free. With the camera  5 Bottom of the rails left open: the flex leaves there.",
 "in the shell, the shell could not lift off without  6 Crown could drop 1.5 (camera top is now z 64, was 65.4).",
 "unplugging it first, and the plug sits under the    7 Base loses the badge tower: front wall stops at z 52.",
 "camera. Use a 24-pin camera with a 40 mm flex      8 To check: the long-flex camera matches Seeed's pinout (the",
 "(OV2640 / OV3660 / OV5640 come in 21, 40 and 75):     OV5640 is sold for the Sense; generic ESP32-CAM ones share",
 "slack folds behind the camera, the shell lifts       the 24-pin layout) and the flip lock is reachable with the",
 "and tips back, then flip the lock and unplug.        shell tipped back.",
]
fig.text(0.02, 0.325, "\n".join(table), color=TXT, fontsize=6.9, va="top", family="DejaVu Sans Mono", linespacing=1.5)
out = "/home/null/Projects/spider-bot/renders/mockup44-camera-holder.png"
fig.savefig(out, facecolor=BG)
print(out)
