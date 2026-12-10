"""Pictures of the real hat solids, part 1 (FreeCAD + matplotlib):
  renders/hat-build-sections.png   filled sections cut from the solids with shape.slice
  /tmp/hat/c/stl/*.stl             meshes for the Blender views (hat_render_blender.py)

Run:
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
      freecadcmd /home/null/Projects/spider-bot/docs/cad-scripts/hat_render.py 2>&1 | grep -v '%)'
Env HAT_RENDER=sections or stl to do only one part.
"""
import os
import sys
import math

sys.dont_write_bytecode = True
sys.path.insert(0, "/home/null/Projects/spider-bot/docs/cad-scripts")
from hat_chk_lib import *          # noqa: F401,F403
import hat_chk_lib as LIB

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch

OUT = os.path.join(LIB.PROJECT, "renders/hat-build-sections.png")
STL = os.path.join(WORK, "stl")
BG = "#15151a"
FG = "#e8e8ee"
COL = {"base": "#c7488a", "shell": "#ff5fae", "board": "#2f9e44", "camera": "#9a9aa2", "tail": "#d9b44a",
       "leds": "#e03131", "body": "#3d3d44", "bars": "#7d7d86", "legs": "#c8c8cc"}


# ------------------------------------------------------------------ sections
def section_faces(shape, axis, pos):
    n = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)][axis]
    out = []
    for so in (shape.Solids or [shape]):
        bb = so.BoundBox
        lo, hi = [(bb.XMin, bb.XMax), (bb.YMin, bb.YMax), (bb.ZMin, bb.ZMax)][axis]
        if not (lo < pos < hi):
            continue
        w = so.slice(n, pos)
        if not w:
            continue
        try:
            f = Part.makeFace(w, "Part::FaceMakerBullseye")
            out.extend(f.Faces)
        except Exception:
            pass
    return out


def uv(p, axis):
    return {0: (p.y, p.z), 1: (p.x, p.z), 2: (p.x, p.y)}[axis]


def face_path(f, axis):
    verts, codes = [], []
    for w in f.Wires:
        pts = [uv(p, axis) for p in w.discretize(Deflection=0.005)]
        if len(pts) < 3:
            continue
        a = 0.5 * sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))
        outer = w.isSame(f.OuterWire)
        if (a < 0) == outer:      # outer counter-clockwise, holes clockwise
            pts = pts[::-1]
        verts += pts + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes) if verts else None


def draw(ax, shape, axis, pos, color, alpha=1.0, lw=0.4, z=1):
    for f in section_faces(shape, axis, pos):
        p = face_path(f, axis)
        if p is not None:
            ax.add_patch(PathPatch(p, facecolor=color, edgecolor="#000000", lw=lw, alpha=alpha, zorder=z))


def style(ax, title, xl, yl, lims):
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.set_xlim(*lims[:2])
    ax.set_ylim(*lims[2:])
    ax.set_title(title, color=FG, fontsize=13, loc="left")
    ax.tick_params(colors="#9a9aa5", labelsize=8)
    for s in ax.spines.values():
        s.set_color("#55555f")
    ax.set_xlabel(xl, color="#9a9aa5", fontsize=9)
    ax.set_ylabel(yl, color="#9a9aa5", fontsize=9)
    ax.grid(True, color="#2a2a33", lw=0.5, zorder=0)


def ribbon_xy(r=0.5):
    S, E = (82.75, 48.0), (84.20, 56.0)
    Cx, Cz = S[0], S[1] + r
    ex, ez = E[0] - Cx, E[1] - Cz
    d = math.hypot(ex, ez)
    phi = math.atan2(ez, ex) + math.acos(r / d)
    sweep = (-math.pi / 2 - phi) % (2 * math.pi)
    a = np.linspace(-math.pi / 2, -math.pi / 2 - sweep, 40)
    xs = list(Cx + r * np.cos(a)) + [E[0]]
    zs = list(Cz + r * np.sin(a)) + [E[1]]
    return xs, zs


def dim(ax, p0, p1, text, color="#ffe066", off=(0, 0), fs=9):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color=color, lw=1.0), zorder=20)
    ax.text(0.5 * (p0[0] + p1[0]) + off[0], 0.5 * (p0[1] + p1[1]) + off[1], text, color=color, fontsize=fs, zorder=21,
            ha="center", va="center")


def sections(H, A):
    shell, base = H["Hat_Shell"], H["Hat_Base"]
    parts = [("body", A["HalfA_placed"], 0.9), ("body", A["HalfB"], 0.9), ("bars", A["ServoBar_A"], 1), ("bars", A["ServoBar_B"], 1),
             ("base", base, 1), ("shell", shell, 1), ("board", H["Ref_Board"], 1), ("camera", H["Ref_Camera"], 1),
             ("tail", H["Ref_Tail"], 1), ("leds", H["Ref_LEDs"], 1)]
    fig = plt.figure(figsize=(32, 20), dpi=100, facecolor=BG)
    gs = fig.add_gridspec(3, 4, left=0.03, right=0.99, top=0.95, bottom=0.04, wspace=0.12, hspace=0.22)
    fig.suptitle("Hat (mock-up 46) as built: sections cut from the real solids in cad/spoide_hat.FCStd (FreeCAD shape.slice)",
                 color=FG, fontsize=18, x=0.03, ha="left")
    # side section
    ax = fig.add_subplot(gs[0, 0:2])
    for k, s, a in parts:
        draw(ax, s, 1, P.CL_Y, COL[k], a)
    xs, zs = ribbon_xy(0.5)
    ax.plot(xs, zs, color="#ffffff", lw=1.6, zorder=15, label="ribbon path r 0.5 (8.54)")
    ax.legend(loc="upper left", facecolor=BG, labelcolor=FG, fontsize=9)
    style(ax, "side section y 22.75 (board, camera, tail, ribbon path)", "x", "z", (48, 108, 34, 74))
    # cross sections
    for col, (x, title, lims) in enumerate([(89.3, "x 89.3: fork and slot", (8, 37.5, 36, 72)),
                                            (83.3, "x 83.3: back plate and notch", (8, 37.5, 36, 72))]):
        ax = fig.add_subplot(gs[0, 2 + col])
        for k, s, a in parts:
            draw(ax, s, 0, x, COL[k], a)
        if abs(x - 83.3) < 1e-6:
            # ribbon strip crossing this plane (path z at x 83.3)
            T = (82.266, 48.627)
            z = T[1] + (56.0 - T[1]) * (83.3 - T[0]) / (84.2 - T[0])
            ax.plot([19.75, 25.75], [z, z], color="#ffffff", lw=2.5, zorder=15)
            ax.text(22.75, z - 1.1, "ribbon z %.2f" % z, color="#ffffff", ha="center", fontsize=8, zorder=16)
        style(ax, title, "y", "z", lims)
    ax = fig.add_subplot(gs[1, 0])
    for k, s, a in parts:
        draw(ax, s, 0, 64.0, COL[k], a)
    style(ax, "x 64.0: rear wall, window, lip", "y", "z", (-14, 60, 18, 72))
    for i, (z, lims) in enumerate([(60.0, (48, 108, -6, 52)), (55.0, (48, 108, -6, 52)), (52.8, (48, 108, -6, 52))]):
        ax = fig.add_subplot(gs[1, 1 + i])
        for k, s, a in parts:
            draw(ax, s, 2, z, COL[k], a)
        style(ax, "plan z %.1f" % z, "x", "y", lims)
    for i, (z, lims) in enumerate([(44.5, (58, 98, -2, 48)), (41.0, (58, 98, -2, 48))]):
        ax = fig.add_subplot(gs[2, i])
        for k, s, a in parts:
            draw(ax, s, 2, z, COL[k], a)
        style(ax, "plan z %.1f" % z, "x", "y", lims)
    # camera pocket detail
    ax = fig.add_subplot(gs[2, 2:4])
    for k, s, a in parts:
        draw(ax, s, 1, P.CL_Y, COL[k], a, lw=0.6)
    xs, zs = ribbon_xy(0.5)
    ax.plot(xs, zs, color="#ffffff", lw=1.4, zorder=15)
    x0, r0 = 90.01, 0.75
    for sgn in (1, -1):
        ax.plot([x0, 98.5], [60 + sgn * r0, 60 + sgn * (r0 + 98.5 - x0)], color="#74c0fc", lw=1.0, ls="--", zorder=16)
    ax.text(95.4, 66.6, "90 deg cone from the 1.5 aperture", color="#74c0fc", fontsize=9, zorder=17)
    dim(ax, (84.05, 61.0), (84.25, 61.0), "0.20 play", off=(0, 0.6))
    dim(ax, (90.45, 61.19), (90.45, 62.0), "", color="#ffe066")
    ax.text(90.6, 62.3, "0.81 at x 90.45", color="#ffe066", fontsize=9, zorder=21)
    dim(ax, (93.45, 64.19), (93.45, 64.75), "", color="#ffe066")
    ax.text(93.6, 65.15, "0.56 at x 93.45", color="#ffe066", fontsize=9, zorder=21)
    dim(ax, (88.6, 63.16), (88.6, 63.3), "", color="#ffe066")
    ax.text(86.3, 63.9, "slot top 0.14", color="#ffe066", fontsize=9, zorder=21)
    ax.text(82.0, 50.2, "ribbon r 0.5\n8.54 long", color="#ffffff", fontsize=9, zorder=21)
    style(ax, "camera pocket detail, section y 22.75 (play, 90 deg cone, lens-hole margins)", "x", "z", (80.5, 99.0, 46.5, 67.5))
    # legend
    hs = [PathPatch(Path([(0, 0), (1, 0), (1, 1), (0, 0)]), facecolor=COL[k], edgecolor="none") for k in
          ("shell", "base", "board", "camera", "tail", "leds", "body", "bars")]
    fig.legend(hs, ["shell", "base", "board", "camera", "flex tail", "LEDs", "body", "servo bars"], loc="lower right",
               ncol=8, facecolor=BG, labelcolor=FG, fontsize=11, frameon=False)
    fig.savefig(OUT, facecolor=BG)
    print("wrote", OUT)


# ------------------------------------------------------------------ STL exports for Blender
def ribbon_strip(r=0.5):
    S, E = (82.75, 48.0), (84.20, 56.0)
    xs, zs = ribbon_xy(r)
    pts = [V(x, 19.75, z) for x, z in zip(xs, zs)]
    w = Part.makePolygon(pts)
    return w.extrude(V(0, 6.0, 0))


def stl_exports(H, A):
    def wr(shape, name, defl=0.03):
        p = os.path.join(STL, name + ".stl")
        n = LIB.stl_write(shape, p, defl)
        print("  stl %-22s %7d facets" % (name, n))
    wr(H["Hat_Base"], "hat_base")
    wr(H["Hat_Shell"], "hat_shell")
    wr(H["Ref_Board"], "ref_board", 0.02)
    wr(H["Ref_Camera"], "ref_camera", 0.01)
    wr(H["Ref_Tail"], "ref_tail")
    wr(H["Ref_LEDs"], "ref_leds", 0.01)
    rs = ribbon_strip()
    m = Mesh.Mesh()
    for f in rs.Faces:
        pts, tris = f.tessellate(0.01)
        for t in tris:
            m.addFacet(pts[t[0]], pts[t[1]], pts[t[2]])
    m.write(os.path.join(STL, "ref_ribbon.stl"))
    for nm in ("HalfA_placed", "HalfB"):
        wr(A[nm], "body_" + nm, 0.05)
    for nm in ("ServoBar_A", "ServoBar_B"):
        wr(A[nm], "bar_" + nm, 0.05)
    for s in "AB":
        for i in range(1, 5):
            wr(A["Servo%s%d" % (s, i)], "servo_%s%d" % (s, i), 0.08)
    for nm in ("Abdomen_Bowl", "Abdomen_Lid", "Abdomen_Hourglass"):
        wr(A[nm], "abdomen_" + nm, 0.08)
    for nm in LIB.LEG_NAMES:
        wr(A[nm], "leg_" + nm, 0.05)


def main():
    what = os.environ.get("HAT_RENDER", "sections,stl")
    log = LIB.Log("render")
    H = load_hat(log, verify=False)
    names = ["HalfA_placed", "HalfB", "ServoBar_A", "ServoBar_B", "Abdomen_Bowl", "Abdomen_Lid", "Abdomen_Hourglass"] + \
        ["Servo%s%d" % (s, i) for s in "AB" for i in range(1, 5)] + LIB.LEG_NAMES
    A = load_assembly(names, log)
    if "sections" in what:
        sections(H, A)
    if "stl" in what:
        stl_exports(H, A)


main()
