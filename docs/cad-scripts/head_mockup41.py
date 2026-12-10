# Head mock-up 41 (2026-12-09): dome removed, XIAO ESP32-S3 Sense lying flat on the body top,
# small pink cowboy hat over it, red 5 mm LED eyes peeking out under the brim. 2D only, nothing modelled.
# Real numbers from spoide_assembly.FCStd: body x 0..92.25 (front +x), y 0..45.5, z 0..38;
# servo bars y -11.45..0 and 45.5..56.95, z 20..42.5; servos y -12.5..58, z 2.5..35.5.
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Ellipse, Circle, FancyBboxPatch

PINK, PINKD = "#ff5fae", "#d63d8a"
BODY, BODYD, BAR = "#3a3f4b", "#2a2e37", "#5a6070"
SERVO, BOARD, RED, LENS = "#23415f", "#1f7a3a", "#ff2a2a", "#111111"
BG, TXT, DIM = "#16181d", "#e8e8ec", "#9aa0aa"

L, W, H = 92.25, 45.5, 38.0
BAR_Z = 42.5
XIAO = (21.0, 17.8, 14.0)        # flat footprint x, y; stack height
CAM = 8.5                         # camera block
FELT = 1.8

VARIANTS = {
 "A": dict(title="A  Hat at the front, brim level",
           hx=76.0, crown=(32.0, 26.0, 21.0), brim=(58.0, 50.0), tilt=0.0, brim_z=45.0,
           cam="fwd", note="Board flat, camera bent up to look forward through the crown band.\n"
                           "Eyes lie on the top at the front edge; tips peek out under the brim."),
 "B": dict(title="B  Hat pulled low over the eyes",
           hx=78.0, crown=(32.0, 26.0, 21.0), brim=(58.0, 50.0), tilt=10.0, brim_z=45.5,
           cam="fwd", note="Same parts, hat tipped forward 10 deg: front brim drops to just\n"
                           "over the eyes. Most character; the lens rides higher in the band."),
 "C": dict(title="C  Camera as a third eye under the brim",
           hx=74.0, crown=(28.0, 24.0, 19.0), brim=(54.0, 48.0), tilt=0.0, brim_z=45.0,
           cam="low", note="Board flat in a smaller crown; the camera hangs on its ribbon\n"
                           "below the brim, between the two red eyes (eye cluster)."),
}

def body_side(ax):
    ax.add_patch(Rectangle((0, 0), L, H, fc=BODY, ec=BODYD, lw=1.2))
    ax.add_patch(Rectangle((0.5, 20), 91.25, BAR_Z - 20, fc=BAR, ec=BODYD, lw=0.8, alpha=0.9))
    for x0 in (-0.72, 24.28, 49.28, 74.28):
        ax.add_patch(Rectangle((x0, 2.5), 18.69, 33.0, fc="none", ec=SERVO, lw=0.8, ls="--"))
    ax.add_patch(Polygon([(0, H), (L, H), (L, 58), (0, 58)], fc="none", ec=DIM, lw=0.8, ls=":"))
    ax.text(46, 50, "old dome (removed)", color=DIM, fontsize=6, ha="center")

def body_front(ax):
    ax.add_patch(Rectangle((0, 0), W, H, fc=BODY, ec=BODYD, lw=1.2))
    ax.add_patch(Rectangle((-11.45, 20), 11.45, BAR_Z - 20, fc=BAR, ec=BODYD, lw=0.8))
    ax.add_patch(Rectangle((45.5, 20), 11.45, BAR_Z - 20, fc=BAR, ec=BODYD, lw=0.8))
    for y0, y1 in ((-12.5, 20.0), (25.5, 58.0)):
        ax.add_patch(Rectangle((y0, 2.5), y1 - y0, 33.0, fc="none", ec=SERVO, lw=0.8, ls="--"))

def hat_profile(cx, base_z, crown, brim, tilt, side=True):
    """side view (x,z) or front view (y,z) outline of a cowboy hat as polygons."""
    cl, cw, ch = crown
    bl, bw = brim
    half_c = (cl if side else cw) / 2
    half_b = (bl if side else bw) / 2
    # brim: thin curved band; from the side it dips front and back, from the front it curls up at the sides
    pts_top, pts_bot = [], []
    n = 40
    for i in range(n + 1):
        u = -1 + 2 * i / n
        x = cx + u * half_b
        if side:
            lift = -2.2 * u * u          # dips at front/back
        else:
            lift = 6.0 * u ** 4          # curls up at the sides
        pts_top.append((x, base_z + 1.6 + lift))
        pts_bot.append((x, base_z + lift))
    brim_poly = pts_top + pts_bot[::-1]
    # crown: tapered, with the cattleman pinch on top
    crown_poly = [(cx - half_c, base_z + 1.0), (cx - half_c * 0.86, base_z + ch * 0.92),
                  (cx - half_c * 0.45, base_z + ch), (cx, base_z + ch - (3.0 if not side else 1.5)),
                  (cx + half_c * 0.45, base_z + ch), (cx + half_c * 0.86, base_z + ch * 0.92),
                  (cx + half_c, base_z + 1.0)]
    band = [(cx - half_c * 0.99, base_z + 1.6), (cx + half_c * 0.99, base_z + 1.6),
            (cx + half_c * 0.97, base_z + 4.6), (cx - half_c * 0.97, base_z + 4.6)]
    return brim_poly, crown_poly, band

def rot(poly, cx, cz, deg):
    a = math.radians(-deg)
    return [(cx + (x - cx) * math.cos(a) - (z - cz) * math.sin(a), cz + (x - cx) * math.sin(a) + (z - cz) * math.cos(a)) for x, z in poly]

def draw_hat(ax, v, side):
    cx = v["hx"] if side else W / 2
    brim, crown, band = hat_profile(cx, v["brim_z"], v["crown"], v["brim"], v["tilt"], side)
    if side and v["tilt"]:
        brim, crown, band = (rot(p, cx, v["brim_z"], v["tilt"]) for p in (brim, crown, band))
    ax.add_patch(Polygon(crown, fc=PINK, ec=PINKD, lw=1.2, zorder=5))
    ax.add_patch(Polygon(band, fc=PINKD, ec=PINKD, lw=0.6, zorder=6))
    ax.add_patch(Polygon(brim, fc=PINK, ec=PINKD, lw=1.2, zorder=7))

def draw_insides(ax, v, side):
    """board, camera and eyes (board drawn as a ghost: it is hidden under the hat)."""
    bx = v["hx"] - XIAO[0] / 2 - (2 if v["cam"] == "fwd" else 0)
    if side:
        ax.add_patch(Rectangle((bx, H + 1.0), XIAO[0], 3.0, fc=BOARD, ec="#7fe0a0", lw=0.8, alpha=0.55, zorder=8))
        ax.add_patch(Rectangle((bx + 3, H + 4.0), XIAO[0] - 6, XIAO[2] - 3.0, fc="none", ec="#7fe0a0", lw=0.8, ls="--", zorder=8))
        if v["cam"] == "fwd":
            cxp = bx + XIAO[0] + 1.0
            ax.add_patch(Rectangle((cxp, H + 5.0), 3.5, CAM, fc=LENS, ec="#888", lw=0.8, zorder=9))
            ax.add_patch(Circle((cxp + 4.2, H + 9.2), 1.6, fc="#3355aa", ec="#aaa", lw=0.6, zorder=10))
        else:
            ax.add_patch(Rectangle((L - 6.5, H + 0.2), 8.5, 4.0, fc=LENS, ec="#888", lw=0.8, zorder=9))
            ax.add_patch(Circle((L + 2.6, H + 2.2), 1.5, fc="#3355aa", ec="#aaa", lw=0.6, zorder=10))
        # eyes: LEDs lying on the top surface at the front edge, pointing forward, a touch down
        ex = L - 7.0
        led = [(ex, H + 0.4), (ex + 6.5, H + 0.4), (ex + 8.6, H + 2.9), (ex + 6.5, H + 5.4), (ex, H + 5.4)]
        ax.add_patch(Polygon(led, fc=RED, ec="#ff9a9a", lw=0.8, zorder=11))
        ax.add_patch(Rectangle((ex - 2.0, H), 2.0, 5.8, fc="#aa1d1d", ec="none", zorder=11))
    else:
        cy = W / 2
        ax.add_patch(Rectangle((cy - XIAO[1] / 2, H + 1.0), XIAO[1], XIAO[2], fc="none", ec="#7fe0a0", lw=0.8, ls="--", zorder=8))
        sep = 15.0 if v["cam"] == "fwd" else 19.0
        for y in (cy - sep / 2, cy + sep / 2):
            ax.add_patch(Circle((y, H + 2.9), 2.5, fc=RED, ec="#ff9a9a", lw=0.8, zorder=11))
            ax.add_patch(Circle((y - 0.8, H + 3.7), 0.7, fc="#ffd0d0", ec="none", zorder=12))
        if v["cam"] == "fwd":
            ax.add_patch(Circle((cy, H + 9.2), 1.8, fc="#3355aa", ec="#aaa", lw=0.6, zorder=10))
        else:
            ax.add_patch(Rectangle((cy - 4.25, H + 0.2), 8.5, 4.0, fc=LENS, ec="#888", lw=0.6, zorder=12))
            ax.add_patch(Circle((cy, H + 2.2), 1.5, fc="#3355aa", ec="#aaa", lw=0.6, zorder=13))

# ---- isometric -------------------------------------------------------------------------------------
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def iso(x, y, z):   # view from the front-right-top corner
    return ((x - y) * C30, (x + y) * S30 * 0.0 + z + (x + y) * S30 * 0.5 - 0)
def iso2(x, y, z):
    return ((x + y * -1.0) * C30, z + (x + y) * S30 * 0.55)
P = lambda x, y, z: ((y - x) * C30 * -1.0 + 0, z + (x * 0.30 + y * 0.30))

def proj(x, y, z):
    # camera at front (+x) right (+y?) top: screen u along (y - x), v up with a bit of depth
    u = (x * 0.80 + y * -0.60)
    v = z + (x * 0.22 + y * 0.30) * -1 + 40
    return (u, v)

def box(ax, x0, x1, y0, y1, z0, z1, fc, ec, z=1, alpha=1.0):
    p = lambda a, b, c: proj(a, b, c)
    top = [p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)]
    front = [p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), p(x1, y0, z1)]
    side = [p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1)]
    for poly, shade in ((side, 0.75), (front, 0.9), (top, 1.15)):
        ax.add_patch(Polygon(poly, fc=fc, ec=ec, lw=0.7, zorder=z, alpha=alpha))

def iso_view(ax, v):
    box(ax, 0, L, 0, W, 0, H, BODY, BODYD, 1)
    box(ax, 0.5, 91.75, -11.45, 0, 20, BAR_Z, BAR, BODYD, 2)
    box(ax, 0.5, 91.75, 45.5, 56.95, 20, BAR_Z, BAR, BODYD, 0)
    # hat: brim ellipse and crown as stacked ellipses
    cx, cy = v["hx"], W / 2
    bl, bw = v["brim"]; cl, cw, ch = v["crown"]; bz = v["brim_z"]
    def ell(x, y, z, a, b, n=48):
        return [proj(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n),
                     z + (6.0 * (math.sin(2 * math.pi * i / n)) ** 4 - 2.2 * (math.cos(2 * math.pi * i / n)) ** 2 if a == bl / 2 else 0)) for i in range(n)]
    # eyes first (under the brim)
    for y in (cy - 7.5, cy + 7.5) if v["cam"] == "fwd" else (cy - 9.5, cy + 9.5):
        u, w_ = proj(L + 1.2, y, H + 2.9)
        ax.add_patch(Circle((u, w_), 2.5, fc=RED, ec="#ff9a9a", lw=0.7, zorder=20))
    if v["cam"] == "low":
        u, w_ = proj(L + 1.5, cy, H + 2.2); ax.add_patch(Circle((u, w_), 1.6, fc="#3355aa", ec="#aaa", lw=0.6, zorder=21))
    ax.add_patch(Polygon(ell(cx, cy, bz, bl / 2, bw / 2), fc=PINK, ec=PINKD, lw=1.0, zorder=22, alpha=0.97))
    for k in range(10):
        t = k / 9
        ax.add_patch(Polygon(ell(cx, cy, bz + 1.6 + t * (ch - 2), cl / 2 * (1 - 0.14 * t), cw / 2 * (1 - 0.14 * t)),
                             fc=PINK if k < 9 else "#ff86c2", ec=PINKD if k in (0, 9) else "none", lw=0.8, zorder=23 + k))
    ax.add_patch(Polygon(ell(cx, cy, bz + 1.6, cl / 2, cw / 2), fc=PINKD, ec=PINKD, lw=0.6, zorder=23))
    if v["cam"] == "fwd":
        u, w_ = proj(cx + cl / 2 + 0.3, cy, bz + 6.5); ax.add_patch(Circle((u, w_), 1.7, fc="#3355aa", ec="#aaa", lw=0.6, zorder=40))

# ---- sheet ------------------------------------------------------------------------------------------
fig = plt.figure(figsize=(10.8, 19.2), dpi=200, facecolor=BG)
fig.text(0.5, 0.985, "Mock-up 41: flat top, ESP32 lying flat, small hat, eyes under the brim", color=TXT,
         ha="center", va="top", fontsize=13, weight="bold")
fig.text(0.5, 0.968, "2D sketch at real scale (mm). Front of the robot is to the RIGHT in side views. Nothing modelled yet.",
         color=DIM, ha="center", va="top", fontsize=8)
rows = list(VARIANTS.items())
for r, (key, v) in enumerate(rows):
    top = 0.94 - r * 0.235
    fig.text(0.04, top + 0.008, v["title"], color=TXT, fontsize=11, weight="bold")
    fig.text(0.04, top - 0.012, v["note"], color=DIM, fontsize=7.5, va="top")
    axs = [fig.add_axes([0.03, top - 0.215, 0.42, 0.17]), fig.add_axes([0.47, top - 0.215, 0.22, 0.17]),
           fig.add_axes([0.70, top - 0.215, 0.28, 0.17])]
    for a in axs:
        a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off")
    a = axs[0]; body_side(a); draw_insides(a, v, True); draw_hat(a, v, True)
    a.set_xlim(-8, 112); a.set_ylim(-4, 72); a.set_title("side", color=DIM, fontsize=7)
    a.plot([0, L], [-2.5, -2.5], color=DIM, lw=0.6); a.text(L / 2, -1.2, "92.25 body", color=DIM, fontsize=5.5, ha="center")
    a = axs[1]; body_front(a); draw_insides(a, v, False); draw_hat(a, v, False)
    a.set_xlim(-16, 62); a.set_ylim(-4, 72); a.set_title("front", color=DIM, fontsize=7)
    a = axs[2]; iso_view(a, v); a.autoscale_view(); a.set_title("corner view", color=DIM, fontsize=7)
    a.relim(); a.autoscale()

probs = [
 "PROBLEMS / THINGS TO DECIDE",
 "1  Camera direction. Flat, the XIAO Sense camera looks straight UP. To see forward it must be bent 90 deg",
 "    on its ribbon (A, B) or hang down in front (C). Earlier we avoided the bend; a tight bend can crack the flex.",
 "2  No room for the eyes INSIDE the front face: the front servos fill it (z 2.5-35.5, only 2.5 mm above them).",
 "    So the LEDs lie ON the top surface at the front edge, and the brim must sit about 7 mm up (z ~45) to clear",
 "    them. That also clears the servo bars (top z 42.5). The hat needs a short collar or posts to stand on.",
 "3  Hat inside room: board 21 x 17.8 x ~14, plus the camera, plus 1.8 felt and clearance -> crown ~32 x 26 x 21.",
 "    'Small' hat is still about 30 mm across, which is fine on a 45.5-wide body.",
 "4  Brim must stay inside the leg sweep: the front legs' B arms rise above the bars near the front. Keep the",
 "    brim within the body width + bars (y -11 .. 57) and check it against the full leg motion before modelling.",
 "5  Brim printability (earlier verdict: 'no printable thickness'). Brim >= 1.6 thick; side curl overhangs if",
 "    printed crown-up. Option: print the hat upside down on its crown pinch, or brim flat and steam-curl it.",
 "6  Removing the dome loses the space it covered: where do the servo cables run to the abdomen now? A flat lid",
 "    over a shallow channel, or along the inside of the servo bars.",
 "7  Hat retention + access: hat lifts off for USB-C / SD (same end). Magnets or a twist-lock in the collar.",
 "8  Heat + Wi-Fi: ESP32-S3 with camera runs warm in a closed hat (vent under the band); u.FL sticker antenna",
 "    goes inside the crown, away from the servos.",
 "9  Weight: a hat at the FRONT helps; the CG sits back near the abdomen (rear feet tipping risk).",
]
fig.text(0.04, 0.215, "\n".join(probs), color=TXT, fontsize=7.6, va="top", family="DejaVu Sans Mono", linespacing=1.45)
out = "/home/null/Projects/spider-bot/renders/mockup41-flat-top-hat.png"
fig.savefig(out, facecolor=BG)
print(out)
