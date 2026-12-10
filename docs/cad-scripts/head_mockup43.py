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
    "ribbon":         (-2.8, -1.1, 5.6, 14.6, -9.8, -3.8, WIRE),
    "camera":         (-9.3, -1.3, 14.6, 23.1, -11.0, -2.5, CAMC),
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
LENS_Z = (CAM_Z0 + CAM_Z1) / 2                 # 61.15
LENS_Y = ry((-11.0 - 2.5) / 2)
BADGE = dict(y0=17.0, y1=28.5, z1=66.5)        # tower on the base's front wall, fills a slot in the crown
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
    ax.add_patch(Rectangle((b["x1"] - FWALL, b["z0"]), FWALL, BADGE["z1"] - b["z0"], fc=BASEC, ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x0"] - 0.1, WIN["z0"]), WALL + 0.2, WIN["z1"] - WIN["z0"], fc=BG, ec=DIMC, lw=0.5))
    ax.add_patch(Rectangle((b["x1"] - FWALL - 0.1, LENS_Z - 3.5), FWALL + 0.2, 7.0, fc=BG, ec=DIMC, lw=0.5))
    ax.add_patch(Rectangle((rx(-9.3) - 8.0, CAM_Z0 - 1.2), 4.0, 1.2, fc=BASEC, ec=BASED, lw=0.5))       # cradle ledge
    for X in (-7.5, 10.5):
        ax.add_patch(Rectangle((rx(X) - 1.0, b["z0"] + FLOOR), 2.0, RIBS, fc=BASED, ec="none"))
    ax.add_patch(Rectangle((HOLE["x"] - 3, b["z0"]), 6, FLOOR, fc=BG, ec="none"))
    # brim (section) and crown shell, open at the bottom; front wall slot is filled by the badge
    br = BRIM
    ax.add_patch(Rectangle((br["cx"] - br["ax"], br["z"]), 2 * br["ax"], br["t"], fc=PINK, ec=PINKD, lw=0.8))
    co = crown_poly(CROWN["x0"], CROWN["x1"], br["z"] + br["t"], CROWN["top"], CROWN["pinch"], CROWN["taper"], True)
    ci = crown_poly(CROWN["x0"] + WALL, CROWN["x1"] - FWALL, br["z"] + br["t"], CROWN["top"] - WALL, CROWN["pinch"], CROWN["taper"], True)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.6))
    ax.add_patch(Rectangle((CROWN["x0"] + WALL, br["z"] - 0.01), CROWN["x1"] - FWALL - CROWN["x0"] - WALL, br["t"] + 0.03, fc=BG, ec="none"))
    ax.add_patch(Rectangle((b["x1"] - FWALL, br["z"]), FWALL, BADGE["z1"] - br["z"], fc=BASEC, ec=BASED, lw=0.6))
    ax.add_patch(Rectangle((b["x1"] - FWALL - 0.1, LENS_Z - 3.5), FWALL + 0.2, 7.0, fc=BG, ec=DIMC, lw=0.5))
    for n in XIAO:
        x, z, w, h, c = part_xz(n)
        ax.add_patch(Rectangle((x, z), w, h, fc=c, ec="#dddddd" if n == "camera" else "none", lw=0.4, zorder=5))
    ax.add_patch(Rectangle((rx(-9.3) - 1.0, LENS_Z - 2.6), 1.0, 5.2, fc=LENS, ec="none", zorder=6))
    ax.add_patch(Rectangle((rx(-1.1), rz(5.6)), rx(-2.8) - rx(-1.1) + 1.5, 0.4, fc=WIRE, ec="none", zorder=6))  # 1.5 flat run
    ax.text(rx(15.4) + 1.0, rz(8.3) + 0.6, "SD", color="#ddd", fontsize=4.5, zorder=7)
    ax.text(rx(13.8) + 0.6, rz(1.2), "USB-C", color="#ddd", fontsize=4.5, zorder=7)
    ax.text(rx(-2.8) + 0.4, rz(16.5), "camera\n(upright\non ribbon)", color="#ddd", fontsize=4.3, ha="right", zorder=7)
    ax.annotate("lens", (rx(-9.3) + 1.0, LENS_Z), (104, 65.5), color=DIMC, fontsize=5, arrowprops=dict(arrowstyle="-", color=DIMC, lw=0.5))
    # dimensions
    dim_h(ax, b["x0"], b["x1"], 39.2 - 9.0, f"{b['x1'] - b['x0']:.2f} base", above=False)
    dim_h(ax, br["cx"] - br["ax"], br["cx"] + br["ax"], 75.5, f"{2 * br['ax']:.0f} brim")
    dim_h(ax, CROWN["x0"], CROWN["x1"], 72.6, f"{CROWN['x1'] - CROWN['x0']:.2f} crown at the band")
    dim_h(ax, FRONT, br["cx"] + br["ax"], 55.0, f"{br['cx'] + br['ax'] - FRONT:.1f}", fs=5.5)
    dim_v(ax, 114, BODY_TOP, CROWN["top"], f"{CROWN['top'] - BODY_TOP:.1f} total", fs=5.5)
    dim_v(ax, 110, BODY_TOP, br["z"], f"{br['z'] - BODY_TOP:.0f} base", fs=5.5)
    dim_v(ax, 106.5, br["z"] + br["t"], LENS_Z, f"lens {LENS_Z - br['z'] - br['t']:.1f}\nabove brim", fs=5)
    dim_v(ax, 99.5, BODY_TOP, EYES["z"], f"eyes {EYES['z'] - BODY_TOP:.1f}", fs=5)
    dim_v(ax, rx(15.4) - 7.0, rz(-0.2), rz(23.1), f"{23.3:.1f}\nboard\n+ camera", right=False, fs=5)
    dim_h(ax, rx(15.4), rx(-9.3), 33.0, "24.7 board, SD to lens", above=False, fs=5.2)
    ext(ax, [(br["cx"] + br["ax"], 53.8), (br["cx"] + br["ax"], 56.5)]); ext(ax, [(FRONT, 52), (FRONT, 56.5)])
    ax.set_xlim(38, 121); ax.set_ylim(-1, 79)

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
    ax.add_patch(Rectangle((BADGE["y0"], br["z"] + br["t"]), BADGE["y1"] - BADGE["y0"], BADGE["z1"] - br["z"] - br["t"], fc=BASEC, ec=BASED, lw=0.8))
    ax.add_patch(Circle((LENS_Y, LENS_Z), 3.5, fc=CAMC, ec="#888", lw=0.6))
    ax.add_patch(Circle((LENS_Y, LENS_Z), 2.2, fc=LENS, ec="#aaa", lw=0.5))
    for y in EYES["y"]:
        ax.add_patch(Circle((y, EYES["z"]), EYES["d"] / 2, fc=RED, ec="#ff9a9a", lw=0.7))
        ax.add_patch(Circle((y - 0.8, EYES["z"] + 0.8), 0.7, fc="#ffd6d6", ec="none"))
    dim_h(ax, br["cy"] - br["ay"], br["cy"] + br["ay"], 78.0, f"{2 * br['ay']:.0f} brim")
    dim_h(ax, CROWN["y0"], CROWN["y1"], 72.6, f"{CROWN['y1'] - CROWN['y0']:.0f} crown")
    dim_h(ax, BADGE["y0"], BADGE["y1"], 67.4, "11.5 badge", fs=5)
    dim_h(ax, b["y0"], b["y1"], 35.4, "45.0 base (45.5 between the bars)", above=False, fs=5.5)
    dim_h(ax, EYES["y"][0], EYES["y"][1], 41.0, "25.0 eye spacing", above=False, fs=5.5)
    dim_v(ax, -14.5, BODY_TOP, BAR_TOP, "4.5 bar\nabove top", right=False, fs=5)
    dim_v(ax, 52.5, br["z"], br["z"] + br["curl"] + br["t"], "6 curl", fs=5)
    ax.text(br["cy"], 22, "the lens looks out of a 'hat badge': the base's front wall carried up through a slot in the crown", color=DIM, fontsize=5, ha="center")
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
    for n in ("XIAO PCB", "USB-C", "Sense PCB", "microSD", "cam connector", "ribbon", "camera"):
        x, y, w, h, c = part_xy(n)
        ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#dddddd", lw=0.3, alpha=0.85, zorder=3))
    ax.add_patch(Rectangle((b["x1"] - FWALL, BADGE["y0"]), FWALL, BADGE["y1"] - BADGE["y0"], fc=BASED, ec="#ff9bcf", lw=0.5, zorder=4))
    ax.add_patch(Rectangle((b["x0"] - 0.1, WIN["y0"]), WALL + 0.2, WIN["y1"] - WIN["y0"], fc=BG, ec=DIMC, lw=0.6))
    for y in EYES["y"]:
        ax.add_patch(Rectangle((b["x1"] - FWALL - 6.2, y - 2.9), 6.2 + FWALL + EYES["proud"], 5.8, fc=RED, ec="#ff9a9a", lw=0.5, zorder=4))
        ax.plot([b["x1"] - FWALL - 6.2, 78], [y, y], color="#cccccc", lw=0.6)
    ax.text(HOLE["x"] + 0.0, 4.2, "Ø6 cable hole, under the board", color=WIRE, fontsize=5, ha="center")
    ax.annotate("", (HOLE["x"], 19.6), (HOLE["x"], 6.4), arrowprops=dict(arrowstyle="->", color=WIRE, lw=0.6))
    ax.text(b["x0"] - 1.5, 22.75, "USB-C + SD\nwindow 13 x 10", color=DIMC, fontsize=5, ha="right", va="center")
    ax.text(b["x1"] + 4.0, 22.75, "badge\n+ lens", color=DIM, fontsize=5, va="center")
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
    ax.add_patch(Rectangle((FRONT - FWALL, BADGE["y0"]), FWALL, BADGE["y1"] - BADGE["y0"], fc=BASEC, ec=BASED))
    ax.add_patch(Circle((HOLE["x"], 22.75), 3.0, fc="none", ec=WIRE, lw=0.8, ls="--"))
    ax.text(46, -17, f"brim y {br['cy'] - br['ay']:.2f} .. {br['cy'] + br['ay']:.2f}: inside the bars' outer edges (-11.45 .. 56.95)", color=DIM, fontsize=5.5, ha="center")
    ax.set_xlim(-84, 110); ax.set_ylim(-20, 60)

# ---------------- exploded print parts ----------------
def parts(ax):
    # base, as printed: glue face on the bed
    b = BASE; L = b["x1"] - b["x0"]
    ax.add_patch(Rectangle((0, 0), L, FLOOR, fc=BASEC, ec=BASED))
    ax.add_patch(Rectangle((0, 0), WALL, b["z1"] - b["z0"], fc=BASEC, ec=BASED))
    ax.add_patch(Rectangle((L - FWALL, 0), FWALL, BADGE["z1"] - b["z0"], fc=BASEC, ec=BASED))
    ax.add_patch(Rectangle((L - FWALL - 0.1, LENS_Z - b["z0"] - 3.5), FWALL + 0.2, 7, fc=BG, ec=DIMC, lw=0.5))
    ax.plot([-3, L + 3], [-0.4, -0.4], color=DIMC, lw=1.2)
    ax.text(L / 2, -4.2, "1  BASE: flat face on the bed = glue face\nno supports, glued to the body", color=TXT, fontsize=5.5, ha="center", va="top")
    # shell, printed upright on its brim (FDM) or tilted (resin)
    ox = 48
    ax.add_patch(Rectangle((ox - 12, 0), 54, BRIM["t"], fc=PINK, ec=PINKD))
    co = crown_poly(ox, ox + 29.45, BRIM["t"], CROWN["top"] - BRIM["z"], CROWN["pinch"], CROWN["taper"], True)
    ci = crown_poly(ox + WALL, ox + 29.45 - FWALL, BRIM["t"], CROWN["top"] - BRIM["z"] - WALL, CROWN["pinch"], CROWN["taper"], True)
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD)); ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.5))
    ax.add_patch(Rectangle((ox + WALL, -0.01), 29.45 - WALL - FWALL, BRIM["t"] + 0.03, fc=BG, ec="none"))
    for k in range(6):
        xx = ox + 5 + k * 4; ax.plot([xx, xx], [0, CROWN["top"] - BRIM["z"] - CROWN["pinch"] - 2.2], color="#666", lw=0.5, ls=":")
    ax.plot([ox - 15, ox + 45], [-0.4, -0.4], color=DIMC, lw=1.2)
    ax.text(ox + 15, -4.2, "2  HAT SHELL: open bottom, slides down over the badge\nsupports inside the crown, pulled out the bottom", color=TXT, fontsize=5.5, ha="center", va="top")
    ax.set_xlim(-6, 102); ax.set_ylim(-14, 32)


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
    quad([(FRONT + 0.3, BADGE["y0"], br["z"] + br["t"]), (FRONT + 0.3, BADGE["y1"], br["z"] + br["t"]), (FRONT + 0.3, BADGE["y1"], BADGE["z1"]), (FRONT + 0.3, BADGE["y0"], BADGE["z1"])], BASEC, BASED, 41)
    u, v = proj(FRONT + 0.4, LENS_Y, LENS_Z); ax.add_patch(Ellipse((u, v), 4.6, 6.2, fc=LENS, ec="#aaa", lw=0.6, zorder=42))
    ax.autoscale_view(); ax.relim(); ax.autoscale()

fig = plt.figure(figsize=(10.8, 19.2), dpi=200, facecolor=BG)
fig.text(0.5, 0.988, "Mock-up 43: the hat with the real XIAO ESP32-S3 Sense inside, camera above the brim", color=TXT, ha="center", va="top", fontsize=12.5, weight="bold")
fig.text(0.5, 0.973, "Board outlines from Seeed's STEP; camera bent upright on its ribbon as in xiao_esp32s3_sense.FCStd. All sizes in mm. Robot: x forward, z up, body top z 38.", color=DIM, ha="center", va="top", fontsize=7.5)
panels = [("side section on the centre line (front to the right)", side, [0.02, 0.69, 0.62, 0.262]),
          ("front", front, [0.645, 0.72, 0.345, 0.22]),
          ("base from above, hat shell off", base_top, [0.02, 0.505, 0.52, 0.17]),
          ("the two prints, as they sit on the bed", parts, [0.55, 0.53, 0.43, 0.14]),
          ("top view: where it sits, and where the wires go", plan, [0.03, 0.355, 0.94, 0.14]),
          ("corner view", corner, [0.66, 0.03, 0.33, 0.27])]
for title, fn, rect in panels:
    a = fig.add_axes(rect); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off"); fn(a)
    a.set_title(title, color=DIM, fontsize=7.5)
table = [
 "MEASUREMENTS                                        PRINTING AND OPEN POINTS",
 f"Overall      54 L x 52 W x {CROWN['top'] - BODY_TOP:.1f} H (z 38 -> {CROWN['top']})       1 Base: prints glue-face down, no supports. Eye holes Ø5 and the",
 f"Base         {BASE['x1'] - BASE['x0']:.2f} x 45.0 x 14 (z 38-52), walls 1.8,        lens hole Ø7 run sideways: teardrop tops so they print clean.",
 "             front wall 2.4, floor 1.6, 1.5 lip on the   Window 13 wide bridges fine. Badge is a 2.4 x 11.5 tower, 28.5",
 "             rim; badge tower to z 66.5                   tall from the bed: print slow at the top or add a side rib.",
 f"Brim         oval 54 x 52, 1.8 thick, z 52-53.8,      2 Shell: upright on the brim, open bottom, tree supports inside",
 f"             overhang {BRIM['cx'] + BRIM['ax'] - FRONT:.1f} past the face, sides curl 6       the crown come out the bottom. The 6 mm curl is the hard part:",
 "Crown        29.45 x 26 at the band, 2 taper, top       print it flat and warm-curl it, or supports under the curl.",
 f"             {CROWN['top']} with a 2.5 pinch, 1.8 felt, front      Resin: tilt 30-45 deg so the open bottom is not a suction cup.",
 "             wall vertical with an 11.9 slot              3 The shell lifts straight off the badge: board, camera and SD",
 "Board        XIAO + Sense, 24.7 SD-to-lens x 17.8,         stay put on the base. Press-fit on the lip, no glue.",
 "             23.3 tall with the camera upright;          4 Cable hole: Ø6 at x 71 on the centre line, 31 deep to the arch",
 "             on two 2.5 ribs, PCB underside z 42.1           of the channel. The halves split at y 22.75, so it is a",
 f"Camera       8.5 block z {CAM_Z0:.1f}-{CAM_Z1:.1f}, lens centre z {LENS_Z:.2f}      half-round groove in each half: no drilling. Solid there; the",
 f"             = {LENS_Z - BRIM['z'] - BRIM['t']:.1f} above the brim top; rests on a ledge      servo pockets start at x 64 and x 78.",
 "             on the badge, Ø7 lens hole                  5 Wires come up under the board (2.5 gap) to the edge pads.",
 "Eyes         2 x 5 mm red LEDs, 25 apart (they flank     Solder after threading: a Dupont plug does not fit Ø6.",
 f"             the 17.8 board), centres z {EYES['z']}, 3 proud      6 Eyes moved from 19 to 25 apart: at 19 they hit the board.",
 "USB/SD       window 13 x 10 in the rear wall, z 41-51    7 Hat top is 12.5 above the old dome. Ribs at 1.0 save 1.5.",
 "             (USB-C z 42.3-46.5, SD z 48.9-50.6)         8 Still open: antenna sticker inside the crown; heat vents;",
 "Cable hole   Ø6, x 71, y 22.75, z 7 -> 39.6                 front legs' sweep against the brim.",
]
fig.text(0.02, 0.335, "\n".join(table), color=TXT, fontsize=6.9, va="top", family="DejaVu Sans Mono", linespacing=1.5)
out = "/home/null/Projects/spider-bot/renders/mockup43-hat-real-xiao.png"
fig.savefig(out, facecolor=BG)
print(out, "XOFF", XOFF, "base", BASE, "lens", LENS_Z, "cam", CAM_Z0, CAM_Z1)
