"""Mock-up 34: 3D versions of mock-up 33, with more depth. Renders from FreeCAD (cad-scripts/style3d.py,
~/Projects/spider-bot/cad/spoide_style_study.FCStd): D is now the tongue, B and F fork round it, G flat but deeper, round arms, sculpted nails."""
import base64, sys
P = "/home/null/Projects/spider-bot/renders/"
W, H = 1920, 1080; o = []
def T(x, y, s, sz=15, col="#1f2328", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def img(path, x, y, w, h):
    b = base64.b64encode(open(path, "rb").read()).decode()
    o.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{b}"/>')
def panel(x, y, w, h, title, sub=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e0da"/>'); T(x + 18, y + 30, title, 19, "#1f2328", "bold")
    if sub: T(x + 18, y + 52, sub, 13, "#5d6670")
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(36, 48, "Mock-up 34: the nails in 3D, and more depth in the legs", 27, "#1f2328", "bold")
T(36, 76, "Rendered from FreeCAD. D is now the inside piece, and B and F fork round it, so every arm leaves its joint already angling the way it needs to go.", 15, "#5d6670")
names = {"stiletto": "A. Stiletto", "almond": "B. Almond", "talon": "C. Talon"}
for i, st in enumerate(names):
    x = 36 + i * 620
    panel(x, 96, 604, 560, names[st])
    img(P + f"trim-style-{st}-low.png", x + 8, 140, 588, 320)
    img(P + f"trim-style-{st}-leglow.png", x + 8, 462, 290, 188)
    img(P + f"trim-style-{st}-leg.png", x + 306, 462, 290, 188)
px, py, pw, ph = 36, 672, 1848, 384
panel(px, py, pw, ph, "What changed, and what it buys")
rows = [
 ("D inside, B and F as forks", "B's two cheeks sit either side of D at joint 6, and F's at joint 7. The inner cheek carries the arm to the body, the outer cheek the arm to 8 or 9.", "#1f2328"),
 ("", "So 2→6 and 4→7 angle in, and 6→8 and 7→9 angle out, all straight from the joint. A bridge joins the cheeks on the side D never swings past: under joint 6, and in F's elbow.", "#1f2328"),
 ("Depth in the middle", "Joints 8 and 9 move out from 30 to 45 on the middle legs (15 to 25 on the end legs), so 6→8 and 7→9 now climb 15 mm. G stays flat and its foot still angles out, to 60 and 35.", "#1d7a45"),
 ("Checked", "Every part against every other in one leg, over a full turn: clear at the 0.3 lap gaps. Leg against leg with these depths: clear at any timing, closest 3.1 mm.", "#1d7a45"),
 ("Round, not flat", "Arms are oval in section and thin toward the middle. The nails have a flat inside face where they meet B and F, a domed outside, and taper to the point.", "#1f2328"),
 ("Not yet", "The bridges and the round shapes aren't collision-checked as solids; the body is still the blocky box with the rail. Pick a nail and I'll build it properly and redo the shoulder.", "#8a5a00"),
]
for i, (h_, t_, c_) in enumerate(rows):
    y = py + 74 + i * 48; T(px + 18, y, h_, 15, "#1f2328", "bold"); T(px + 290, y, t_, 15, c_)
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
