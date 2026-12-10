# Head mock-up 42 (2026-12-09): variant C as a self-contained hat. Everything (XIAO ESP32-S3 Sense,
# camera, two 5 mm red LED eyes) lives in the hat; the body is unchanged (the Dome part is simply left off;
# the body top is already a closed 2.5 mm plate at z 38). Robot frame: x forward (front face x 92.25),
# y across (body 0..45.5, servo bars y<0 and y>45.5, bar tops z 42.5), z up (body top z 38).
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Ellipse, Circle

PINK, PINKD, PINKL = "#ff5fae", "#d63d8a", "#ff9bcf"
BODY, BODYD, BAR = "#3a3f4b", "#2a2e37", "#5a6070"
BOARD, BOARD2, RED, CAMC, LENS = "#1f7a3a", "#2c5f8a", "#ff2a2a", "#222222", "#3355aa"
BG, TXT, DIM, DIMC = "#16181d", "#e8e8ec", "#9aa0aa", "#7fd3ff"

# ---- the numbers (single source for drawing and table) ----
BODY_TOP, FRONT, BW, BAR_TOP = 38.0, 92.25, 45.5, 42.5
T = dict(x0=56.0, x1=92.25, y0=0.25, y1=45.25, z0=38.0, z1=49.0, wall=1.8, floor=1.6)   # skirt / base tray
BRIM = dict(cx=76.0, cy=22.75, ax=26.0, ay=25.0, z=49.0, t=1.8, curl=6.0)                   # oval brim
CROWN = dict(cx=76.0, cy=22.75, bl=33.6, bw=27.6, tl=29.0, tw=23.0, top=66.0, pinch=3.0, wall=1.8)
STACK = dict(x0=62.0, x1=83.0, y0=13.85, y1=31.65, z0=41.1, z1=55.1)                        # 21 x 17.8 x 14, USB-C/SD end at x0
STANDOFF = 1.5
CAM = dict(x=86.5, s=8.5, lens_z=44.0, lens_d=7.0)                                          # module 8.5 sq, lens hole 7
EYES = dict(y=(13.25, 32.25), z=44.0, d=5.0, proud=3.0)
USBWIN = dict(y=(16.75, 28.75), z=(41.0, 49.0))
MAG = dict(d=6.0, h=2.0, xy=((59.0, 3.5), (59.0, 42.0), (89.0, 3.5), (89.0, 42.0)))

def dim_h(ax, x0, x1, y, text, above=True, col=DIMC, fs=6):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=col, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + (0.8 if above else -2.6), text, color=col, fontsize=fs, ha="center", va="bottom")
def dim_v(ax, x, y0, y1, text, right=True, col=DIMC, fs=6):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=col, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text(x + (0.8 if right else -0.8), (y0 + y1) / 2, text, color=col, fontsize=fs, ha="left" if right else "right", va="center", rotation=0)
def ext(ax, pts, col=DIM):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=0.4, ls=":")

def crown_outline(c_from, c_to, base_l, top_l, z0, z1, pinch):
    h0, h1 = base_l / 2, top_l / 2
    c = (c_from + c_to) / 2
    return [(c - h0, z0), (c - h1, z1 - 0.8), (c - h1 * 0.5, z1), (c, z1 - pinch), (c + h1 * 0.5, z1), (c + h1, z1 - 0.8), (c + h0, z0)]

# ---------------- side section (x, z) through the centre line ----------------
def side(ax):
    ax.add_patch(Rectangle((40, 20), FRONT - 40, BODY_TOP - 20, fc=BODY, ec=BODYD, lw=1))
    ax.add_patch(Rectangle((40, 20), 51.75, BAR_TOP - 20, fc=BAR, ec="none", alpha=0.35))
    ax.text(44, 24, "body (unchanged)", color=DIM, fontsize=6)
    ax.text(44, 40.0, "servo bar beyond", color=DIM, fontsize=5)
    # tray walls (section)
    t = T
    ax.add_patch(Rectangle((t["x0"], t["z0"]), t["x1"] - t["x0"], t["floor"], fc=PINKD, ec=PINKD))
    ax.add_patch(Rectangle((t["x0"], t["z0"]), t["wall"], t["z1"] - t["z0"], fc=PINKD, ec=PINKD))
    ax.add_patch(Rectangle((t["x1"] - t["wall"], t["z0"]), t["wall"], t["z1"] - t["z0"], fc=PINKD, ec=PINKD))
    # usb window in the rear wall
    ax.add_patch(Rectangle((t["x0"] - 0.2, USBWIN["z"][0]), t["wall"] + 0.4, USBWIN["z"][1] - USBWIN["z"][0], fc=BG, ec=DIMC, lw=0.5))
    # brim (section: two slabs), crown shell
    b = BRIM
    ax.add_patch(Rectangle((b["cx"] - b["ax"], b["z"]), 2 * b["ax"], b["t"], fc=PINK, ec=PINKD, lw=0.8))
    co = crown_outline(CROWN["cx"] - CROWN["bl"] / 2, CROWN["cx"] + CROWN["bl"] / 2, CROWN["bl"], CROWN["tl"], b["z"] + b["t"], CROWN["top"], CROWN["pinch"])
    ci = crown_outline(CROWN["cx"] - CROWN["bl"] / 2, CROWN["cx"] + CROWN["bl"] / 2, CROWN["bl"] - 3.6, CROWN["tl"] - 3.6, b["z"] + b["t"], CROWN["top"] - 1.8, CROWN["pinch"])
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Polygon(ci, fc=BG, ec=PINKD, lw=0.6))
    ax.add_patch(Rectangle((CROWN["cx"] - (CROWN["bl"] - 3.6) / 2, b["z"]), CROWN["bl"] - 3.6, b["t"] + 0.01, fc=BG, ec="none"))
    # board stack on standoffs
    s = STACK
    for xx in (s["x0"] + 2, s["x1"] - 3):
        ax.add_patch(Rectangle((xx, t["z0"] + t["floor"]), 1.0, STANDOFF, fc="#888", ec="none"))
    ax.add_patch(Rectangle((s["x0"], s["z0"]), s["x1"] - s["x0"], 1.6, fc=BOARD2, ec="#9cc8f0", lw=0.6))
    ax.add_patch(Rectangle((s["x0"], s["z1"] - 1.6), s["x1"] - s["x0"], 1.6, fc=BOARD, ec="#7fe0a0", lw=0.6))
    ax.add_patch(Rectangle((s["x0"] + 1, s["z0"] + 1.6), s["x1"] - s["x0"] - 2, s["z1"] - s["z0"] - 3.2, fc="none", ec="#7fe0a0", lw=0.5, ls="--"))
    ax.add_patch(Rectangle((s["x0"] - 0.5, s["z1"] - 4.8), 3.0, 3.2, fc="#bbbbbb", ec="none"))     # USB-C
    ax.text(s["x0"] + 3.5, s["z1"] - 4.0, "USB-C", color="#ddd", fontsize=4.5)
    ax.add_patch(Rectangle((s["x0"] - 0.3, s["z0"] + 1.6), 2.5, 2.0, fc="#999999", ec="none"))     # SD
    ax.text(s["x0"] + 3.0, s["z0"] + 2.0, "SD", color="#ddd", fontsize=4.5)
    # camera + ribbon
    ax.add_patch(Rectangle((CAM["x"], CAM["lens_z"] - CAM["s"] / 2), 3.5, CAM["s"], fc=CAMC, ec="#888", lw=0.6))
    ax.add_patch(Rectangle((CAM["x"] + 3.5, CAM["lens_z"] - 2.5), 2.4, 5.0, fc=LENS, ec="#aaa", lw=0.5))
    ax.plot([s["x1"] - 1, s["x1"] + 1.5, CAM["x"] - 0.3, CAM["x"]], [s["z0"] + 0.5, s["z0"] - 0.3, CAM["lens_z"] + 1, CAM["lens_z"]], color="#e0b040", lw=1.2)
    ax.text(84.2, 39.8, "ribbon", color="#e0b040", fontsize=4.5)
    # eye (beyond the section plane, drawn dashed)
    ex = t["x1"] - t["wall"]
    ax.add_patch(Polygon([(ex - 3.6, EYES["z"] - 2.5), (ex + t["wall"] + EYES["proud"] - 2.2, EYES["z"] - 2.5),
                          (ex + t["wall"] + EYES["proud"], EYES["z"]), (ex + t["wall"] + EYES["proud"] - 2.2, EYES["z"] + 2.5),
                          (ex - 3.6, EYES["z"] + 2.5)], fc="none", ec=RED, lw=0.8, ls="--"))
    # dimensions
    dim_h(ax, t["x0"], t["x1"], 35.0, "36.25 base tray", above=False)
    dim_h(ax, b["cx"] - b["ax"], b["cx"] + b["ax"], 71.0, "52.0 brim")
    dim_h(ax, CROWN["cx"] - CROWN["bl"] / 2, CROWN["cx"] + CROWN["bl"] / 2, 68.2, "33.6 crown")
    dim_h(ax, FRONT, b["cx"] + b["ax"], 52.6, "9.75", fs=5.5)
    dim_v(ax, 105.5, BODY_TOP, CROWN["top"], "28.0 total\nabove body", fs=5.5)
    dim_v(ax, 101.0, BODY_TOP, b["z"], "11.0 to brim", fs=5.5)
    dim_v(ax, 98.0, BODY_TOP, EYES["z"], "6.0", fs=5.5)
    dim_v(ax, s["x0"] - 3.5, s["z0"], s["z1"], "14.0", right=False, fs=5.5)
    dim_h(ax, s["x0"], s["x1"], 57.5, "21.0 XIAO", fs=5.5)
    ext(ax, [(b["cx"] + b["ax"], 50.8), (b["cx"] + b["ax"], 54)]); ext(ax, [(FRONT, 49), (FRONT, 54)])
    ax.set_xlim(38, 112); ax.set_ylim(18, 76)

# ---------------- front view (y, z), looking at the face ----------------
def front(ax):
    ax.add_patch(Rectangle((0, 20), BW, BODY_TOP - 20, fc=BODY, ec=BODYD))
    ax.add_patch(Rectangle((-11.45, 20), 11.45, BAR_TOP - 20, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((45.5, 20), 11.45, BAR_TOP - 20, fc=BAR, ec=BODYD))
    t = T
    ax.add_patch(Rectangle((t["y0"], t["z0"]), t["y1"] - t["y0"], t["z1"] - t["z0"], fc="#c7488a", ec=PINKD, lw=0.8))
    # brim curled up at the sides
    b = BRIM; n = 40; top, bot = [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n; y = b["cy"] + u * b["ay"]; lift = b["curl"] * u ** 4
        top.append((y, b["z"] + b["t"] + lift)); bot.append((y, b["z"] + lift))
    co = crown_outline(CROWN["cy"] - CROWN["bw"] / 2, CROWN["cy"] + CROWN["bw"] / 2, CROWN["bw"], CROWN["tw"], b["z"] + b["t"], CROWN["top"], CROWN["pinch"])
    ax.add_patch(Polygon(co, fc=PINK, ec=PINKD, lw=1))
    ax.add_patch(Rectangle((CROWN["cy"] - CROWN["bw"] / 2 + 0.2, b["z"] + b["t"]), CROWN["bw"] - 0.4, 3.0, fc=PINKD, ec="none"))
    ax.add_patch(Polygon(top + bot[::-1], fc=PINK, ec=PINKD, lw=1))
    for y in EYES["y"]:
        ax.add_patch(Circle((y, EYES["z"]), EYES["d"] / 2, fc=RED, ec="#ff9a9a", lw=0.7))
        ax.add_patch(Circle((y - 0.8, EYES["z"] + 0.8), 0.7, fc="#ffd6d6", ec="none"))
    ax.add_patch(Rectangle((b["cy"] - CAM["s"] / 2, CAM["lens_z"] - CAM["s"] / 2), CAM["s"], CAM["s"], fc=CAMC, ec="#777", lw=0.6))
    ax.add_patch(Circle((b["cy"], CAM["lens_z"]), CAM["lens_d"] / 2 - 1.2, fc=LENS, ec="#aaa", lw=0.6))
    dim_h(ax, b["cy"] - b["ay"], b["cy"] + b["ay"], 60.6, "50.0 brim")
    dim_h(ax, CROWN["cy"] - CROWN["bw"] / 2, CROWN["cy"] + CROWN["bw"] / 2, 67.6, "27.6 crown")
    dim_h(ax, t["y0"], t["y1"], 34.6, "45.0 tray (fits 45.5 between the bars)", above=False, fs=5.5)
    dim_h(ax, EYES["y"][0], EYES["y"][1], 39.2, "19.0 eye spacing", above=False, fs=5.5)
    dim_v(ax, -14.5, BODY_TOP, BAR_TOP, "4.5 bar\nabove top", right=False, fs=5)
    dim_v(ax, 52.0, b["z"], b["z"] + b["curl"] + b["t"], "6 curl", fs=5)
    ax.text(b["cy"], 21.5, "LED eyes Ø5, 3 proud   |   lens Ø7 in a 8.5 sq module", color=DIM, fontsize=5.5, ha="center")
    ax.set_xlim(-22, 64); ax.set_ylim(18, 76)

# ---------------- bottom view of the hat (x, y), seen from below ----------------
def bottom(ax):
    t = T; b = BRIM
    ax.add_patch(Ellipse((b["cx"], b["cy"]), 2 * b["ax"], 2 * b["ay"], fc=PINKL, ec=PINKD, lw=0.8, alpha=0.5))
    ax.add_patch(Rectangle((t["x0"], t["y0"]), t["x1"] - t["x0"], t["y1"] - t["y0"], fc=PINK, ec=PINKD, lw=1))
    s = STACK
    ax.add_patch(Rectangle((s["x0"], s["y0"]), s["x1"] - s["x0"], s["y1"] - s["y0"], fc="none", ec="#7fe0a0", lw=0.8, ls="--"))
    ax.text((s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2, "XIAO stack\n(above floor)", color="#7fe0a0", fontsize=5, ha="center", va="center")
    for (x, y) in MAG["xy"]:
        ax.add_patch(Circle((x, y), MAG["d"] / 2, fc="#bbbbbb", ec="#555", lw=0.5))
    ax.text(59, 8.5, "magnet Ø6x2", color="#333", fontsize=4.5, ha="center")
    for y in EYES["y"]:
        ax.add_patch(Circle((t["x1"] + 1.5, y), 2.5, fc=RED, ec="#ff9a9a", lw=0.6))
    ax.add_patch(Rectangle((CAM["x"], b["cy"] - CAM["s"] / 2), CAM["s"] - 2.0, CAM["s"], fc=CAMC, ec="#777", lw=0.6))
    ax.add_patch(Rectangle((t["x0"] - 0.6, USBWIN["y"][0]), 1.6, USBWIN["y"][1] - USBWIN["y"][0], fc=BG, ec=DIMC, lw=0.6))
    ax.text(t["x0"] - 1.5, b["cy"], "USB-C + SD\nwindow 12x8", color=DIMC, fontsize=5, ha="right", va="center")
    ax.add_patch(Rectangle((t["x0"] - 0.6, 33.5), 1.6, 6.0, fc=BG, ec="#e0b040", lw=0.6))
    ax.text(t["x0"] - 1.5, 38.5, "4-wire cable\nnotch 6x3", color="#e0b040", fontsize=5, ha="right", va="center")
    dim_h(ax, t["x0"], t["x1"], -5.0, "36.25", above=False)
    dim_v(ax, 108.5, t["y0"], t["y1"], "45.0")
    dim_h(ax, b["cx"] - b["ax"], b["cx"] + b["ax"], 50.0, "52.0 brim")
    ax.set_xlim(30, 114); ax.set_ylim(-9, 54)

# ---------------- top view of the robot showing where the hat sits ----------------
def plan(ax):
    ax.add_patch(Rectangle((0, 0), FRONT, BW, fc=BODY, ec=BODYD))
    ax.add_patch(Rectangle((0.5, -11.45), 91.25, 11.45, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((0.5, 45.5), 91.25, 11.45, fc=BAR, ec=BODYD))
    ax.add_patch(Rectangle((-80, -10.3), 80, 66.1, fc="#444a57", ec=BODYD, alpha=0.6))
    ax.text(-40, 22.75, "abdomen", color=DIM, fontsize=6, ha="center")
    b = BRIM
    ax.add_patch(Ellipse((b["cx"], b["cy"]), 2 * b["ax"], 2 * b["ay"], fc=PINK, ec=PINKD, lw=0.8))
    ax.add_patch(Ellipse((CROWN["cx"], CROWN["cy"]), CROWN["bl"], CROWN["bw"], fc=PINKL, ec=PINKD, lw=0.6))
    ax.plot([T["x0"], -5], [36.5, 36.5], color="#e0b040", lw=1.0, ls="--")
    ax.text(25, 38.0, "4 wires to the abdomen (5V, GND, SDA, SCL)", color="#e0b040", fontsize=5)
    for y in EYES["y"]:
        ax.add_patch(Circle((T["x1"] + 1.5, y), 2.5, fc=RED, ec="none"))
    ax.text(46, -16.5, "brim y -2.25 .. 47.75: inside the bars' outer edges (-11.45 .. 56.95)", color=DIM, fontsize=5.5, ha="center")
    ax.set_xlim(-84, 108); ax.set_ylim(-20, 60)

# ---------------- corner view ----------------
def proj(x, y, z):
    return (x * 0.45 - y * 0.85, z * 0.95 - x * 0.22 + y * 0.18)
def corner(ax):
    def quad(pts, fc, ec, z):
        ax.add_patch(Polygon([proj(*p) for p in pts], fc=fc, ec=ec, lw=0.6, zorder=z))
    def box(x0, x1, y0, y1, z0, z1, fc, ec, z):
        quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], fc, ec, z)
        quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], fc, ec, z)
        quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], fc, ec, z)
    box(52, FRONT, 0, BW, 26, BODY_TOP, BODY, BODYD, 1)
    box(52, 91.75, -11.45, 0, 26, BAR_TOP, BAR, BODYD, 3)
    box(52, 91.75, 45.5, 56.95, 26, BAR_TOP, BAR, BODYD, 0)
    t = T
    box(t["x0"], t["x1"], t["y0"], t["y1"], t["z0"], t["z1"], "#c7488a", PINKD, 2)
    for y in EYES["y"]:
        u, v = proj(t["x1"] + 1.5, y, EYES["z"]); ax.add_patch(Circle((u, v), 2.5, fc=RED, ec="#ff9a9a", lw=0.6, zorder=6))
    u, v = proj(t["x1"] + 0.6, BRIM["cy"], CAM["lens_z"]); ax.add_patch(Circle((u, v), 2.2, fc=LENS, ec="#aaa", lw=0.6, zorder=6))
    b = BRIM; n = 60
    rim = [proj(b["cx"] + b["ax"] * math.cos(2 * math.pi * i / n), b["cy"] + b["ay"] * math.sin(2 * math.pi * i / n),
                b["z"] + b["t"] + b["curl"] * math.sin(2 * math.pi * i / n) ** 4) for i in range(n)]
    ax.add_patch(Polygon(rim, fc=PINK, ec=PINKD, lw=0.9, zorder=8))
    for k in range(40):
        f = k / 39; z = b["z"] + b["t"] + f * (CROWN["top"] - b["z"] - b["t"] - 1)
        a = CROWN["bl"] / 2 * (1 - f) + CROWN["tl"] / 2 * f; c = CROWN["bw"] / 2 * (1 - f) + CROWN["tw"] / 2 * f
        ring = [proj(CROWN["cx"] + a * math.cos(2 * math.pi * i / n), CROWN["cy"] + c * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        ax.add_patch(Polygon(ring, fc=PINK if k < 39 else PINKL, ec=PINKD if k in (0, 39) else "none", lw=0.7, zorder=9 + k))
    ring = [proj(CROWN["cx"] + CROWN["bl"] / 2 * math.cos(2 * math.pi * i / n), CROWN["cy"] + CROWN["bw"] / 2 * math.sin(2 * math.pi * i / n), b["z"] + b["t"] + 1.5) for i in range(n)]
    ax.add_patch(Polygon(ring, fc=PINKD, ec="none", zorder=9))
    ax.autoscale_view(); ax.relim(); ax.autoscale()

fig = plt.figure(figsize=(10.8, 19.2), dpi=200, facecolor=BG)
fig.text(0.5, 0.988, "Mock-up 42: variant C as a self-contained hat (ESP32, camera and eyes all in the hat)", color=TXT, ha="center", va="top", fontsize=12.5, weight="bold")
fig.text(0.5, 0.973, "Body unchanged: leave the Dome off, the hat stands on the flat 2.5 mm top between the servo bars. All sizes in mm.", color=DIM, ha="center", va="top", fontsize=8)
panels = [("side section through the centre line (front to the right)", side, [0.03, 0.725, 0.60, 0.225]),
          ("front (the face under the brim)", front, [0.64, 0.725, 0.34, 0.225]),
          ("hat from below", bottom, [0.03, 0.50, 0.50, 0.20]),
          ("corner view", corner, [0.56, 0.50, 0.42, 0.20]),
          ("top view: where it sits on the robot", plan, [0.03, 0.335, 0.94, 0.15])]
for title, fn, rect in panels:
    a = fig.add_axes(rect); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off"); fn(a)
    a.set_title(title, color=DIM, fontsize=7.5)
table = [
 "MEASUREMENTS                                         OPEN QUESTIONS / PROBLEMS",
 "Overall hat     52 L x 50 W x 28 H (z 38 -> 66)      1 Wires: 4 (5V, GND, SDA, SCL) must reach the abdomen. With no body",
 "Brim            oval 52 x 50, 1.8 thick, z 49-50.8      change they run on top of the body, out the tray's rear notch.",
 "                sides curl up 6; front overhang 9.75    A Ø5 hole in the 2.5 mm top would hide them (one tiny change).",
 "Crown           33.6 x 27.6 at the band ->           2 Camera ribbon: connector to lens is ~15 mm of path. Check the",
 "                29 x 23 at the top, 15 tall, pinch 3    stock ribbon reaches; a 24-pin extension if not.",
 "Base tray       36.25 x 45.0 x 11 (z 38-49),          3 Hat retention: 4 magnets Ø6x2 in the tray floor + 4 glued on",
 "                walls 1.8, floor 1.6; drops between     the body top (no print change), or just the snug fit between",
 "                the servo bars (45.5) with 0.25 a side  the bars. Sideways it is located by the bars.",
 "XIAO stack      21 x 17.8 x 14, on 1.5 standoffs,     4 USB-C and SD stay reachable with the hat ON through the rear",
 "                z 41.1-55.1, USB-C/SD end to the rear   window (12 x 8). Flash and swap cards without removing it.",
 "Camera          8.5 sq module, lens Ø7 hole, lens     5 Heat: closed crown over an ESP32-S3 + camera. Vent slots in the",
 "                centre z 44 (6 above the body top)      tray sides, hidden under the brim.",
 "Eyes            2 x 5 mm red LEDs, 19 apart,          6 The tray front is a 45 x 11 'face' under the brim: print it",
 "                centres z 44, 3 proud of the face       pink with the hat, or as a dark separate face plate (looks",
 "USB/SD window   12 x 8, rear wall, z 41-49               more like a spider face; still no multi-colour print).",
 "Cable notch     6 x 3, rear wall at floor             7 Printing: hat upside down on the crown, brim curl needs",
 "Mass (est.)     hat ~14 g PLA + board ~6 g             support or a steam-curl after printing. Brim 1.8 is printable.",
 "Old dome top    z 58  ->  hat top z 66 (8 higher)     8 Leg sweep: brim inside the bars in plan; the front legs' upper",
 "                                                        arms still need a full-motion check against the brim.",
]
fig.text(0.03, 0.31, "\n".join(table), color=TXT, fontsize=7.0, va="top", family="DejaVu Sans Mono", linespacing=1.5)
out = "/home/null/Projects/spider-bot/renders/mockup42-hat-with-esp32.png"
fig.savefig(out, facecolor=BG)
print(out)
