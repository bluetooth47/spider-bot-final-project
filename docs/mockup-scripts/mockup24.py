"""Mock-up 24: reference sheet of the three hard link-length rules found by rule mining."""
import math, sys
sys.path.insert(0, "/tmp/spoide-mockup")
from legsim import seeds, sweep
P = {"E":6.5,"p2x":0.0,"p2z":29.14,"B26":35.7,"F47":35.7,"B68":15.74,"bendB":-82.55,"D":39.76,"F79":9.29,"bendF":-52.42,"G":34.96,"Gfoot":57.94,"bendG":0.0}
fr = sweep(P, seeds(P, 24)[0], 72); p = fr[10]; p[1] = (0.0, 0.0)
o = []
def T(x, y, s, sz=18, col="#222", w="normal", a="start"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def panel(ox, oy, S, hl, hlcol, title, lines, extra=None, on_bars=None):
    o.append(f'<rect x="{ox-300}" y="{oy-330}" width="600" height="900" rx="10" fill="#f7f7f5" stroke="#ccc"/>')
    T(ox, oy-295, title, 24, hlcol, "bold", "middle")
    m = lambda q: (ox + 150 + q[0]*S, oy + 120 - q[1]*S)
    bars = [(1,4,"E"),(2,6,"B26"),(6,8,"B68"),(6,7,"D"),(4,7,"F47"),(7,9,"F79"),(8,9,"G")]
    if extra: extra(m)
    # shade loop
    pts = " ".join(f"{m(p[j])[0]:.1f},{m(p[j])[1]:.1f}" for j in hl)
    o.append(f'<polygon points="{pts}" fill="{hlcol}" opacity="0.18"/>')

    for a, b, nm in bars:
        on = (nm in on_bars) if on_bars else (a in hl and b in hl and abs(hl.index(a)-hl.index(b)) in (1, len(hl)-1))
        A, B = m(p[a]), m(p[b])
        o.append(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{hlcol if on else "#999"}" stroke-width="{9 if on else 5}" stroke-linecap="round"/>')
        mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2
        T(mx+10, my-8, nm, 17 if on else 13, hlcol if on else "#888", "bold")
    for j in (1,2,4,6,7,8,9):
        q = m(p[j]); o.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="13" fill="white" stroke="#222" stroke-width="2"/>'); T(q[0], q[1]+6, str(j), 15, "#222", "bold", "middle")
    for i, ln in enumerate(lines): T(ox-280, oy+330+i*30, ln, 18, "#222" if i else hlcol, "bold" if i == 0 else "normal")
def gap(m):
    a, b = m(p[2]), m(p[4]); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#c0392b" stroke-width="4" stroke-dasharray="8 6"/>')
    c = m((0,0)); r = 6.5*9
    o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="none" stroke="#d0141e" stroke-width="1.5" stroke-dasharray="4 4"/>')
    T((a[0]+b[0])/2-12, (a[1]+b[1])/2, "gap", 16, "#c0392b", "bold", "end")
def heights(m):
    a, c = m(p[2]), m((0,0)); x = c[0]-110
    o.append(f'<line x1="{x}" y1="{a[1]:.1f}" x2="{x}" y2="{c[1]:.1f}" stroke="#1e8449" stroke-width="4"/>')
    T(x-10, (a[1]+c[1])/2, "p2z", 18, "#1e8449", "bold", "end")
    o.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{c[0]+6.5*9:.1f}" y2="{c[1]:.1f}" stroke="#d0141e" stroke-width="4"/>')
    T(c[0]+20, c[1]+30, "E", 18, "#d0141e", "bold")
W, H = 1960, 3180
T(30, 46, "MOCK-UP 24 — THE HARD RULES (reference)", 28, "#222", "bold")
T(30, 78, "From 31,201 random legs in 8 separate batches: break any of these and the leg never works. Not one exception.", 18, "#444")
panel(340, 470, 9, [6,7,9,8], "#2471a3", "Rule 1 — knee loop 6-7-9-8",
      ["Longest of D, B68, F79, G", "  must be shorter than the other three added.", "Break it: the leg cannot be built at all.", "(5,210 broke it — 0 assembled)"])
panel(980, 470, 9, [2,6,7,4], "#c0392b", "Rule 2 — top loop 2-6-7-4",
      ["The gap 2-to-4 swings from p2z − E to p2z + E", "  as the horn turns. At every angle the longest", "  of D, B26, F47, gap must be shorter than the rest.", "Break it at one angle: jams (4,149 — 0 full turns)."], gap)
panel(1620, 470, 9, [], "#1e8449", "Rule 3 — joint 2 above the horn",
      ["Height p2z must be more than horn E (6.5).", "p2z < E: 1% turn, 0% clean (1,058 cases).", "p2z < 2E (13): only 7.5% turn — avoid.", "Your F47 + E < B26: no effect (34% vs 33%)."], heights)
def tall(m):
    a, c = m(p[2]), m((0,0)); x = c[0]-110
    o.append(f'<line x1="{x}" y1="{a[1]:.1f}" x2="{x}" y2="{c[1]+6.5*9:.1f}" stroke="#1e8449" stroke-width="4"/>')
    T(x-10, (a[1]+c[1])/2, "p2z + E", 18, "#1e8449", "bold", "end")
T(30, 1022+60, "ROUND 2 — 37,520 more legs, all passing rules 1–3. These held with zero exceptions too:", 22, "#222", "bold")
panel(340, 1460, 9, [], "#8e44ad", "Rule 4 — knee must peak",
      ["D + F47 must be longer than p2z + E,", "  and longer than B26.", "Break it: the knee never peaks", "(3,088 and 1,628 cases — 0 peaks)."], tall, {"D","F47","B26"})
panel(980, 1460, 9, [], "#d35400", "Rule 5 — no sharp point (G)",
      ["G must be shorter than D + p2z + E.", "Break it: the foot path always has a point", "(707 cases — 0 round).", "Also G < p2z + span 2-to-8 (758 — 0 round)."], tall, {"G","D"})
panel(1620, 1460, 9, [], "#16a085", "Rule 6 — no sharp point (D)",
      ["D must be shorter than B26 + p2z + E.", "Break it: the foot path always has a point", "(586 cases — 0 round).", "Near-rules: F47 > E, and p2z > 2E (13)."], tall, {"D","B26"})
T(30, 2085, "ROUND 3 — 60,702 more legs passing rules 1–6, checked again on 26,838 fresh ones. These don't stop a leg working:", 22, "#222", "bold")
T(30, 2113, "break one and the leg never meets EVERY requirement at once (it can be round OR peak, never both). No good leg broke any of them.", 18, "#444")
panel(340, 2490, 9, [], "#b9770e", "Rules 7–9 — G not long beside D",
      ["Keep these true:", "7  G ≤ D + E", "8  F47 + G ≤ D + p2z + E", "9  F47 + G ≤ D + span 2-to-8", "(16,940 / 21,520 / 17,266 broke them:", " 0 good legs; holdout 0 too)"], tall, {"G","D","F47"})
panel(980, 2490, 9, [], "#7d3c98", "Rules 10–12 — G not long beside B26",
      ["Keep these true:", "10  F47 + G ≤ B26 + p2z + E", "11  G ≤ B26 + p2z − 2E", "12  F79 + G ≤ B26 + D", "(26,325 / 14,761 / 17,116 broke them:", " 0 good legs; holdout 0 too)"], tall, {"G","B26","F47","F79"})
panel(1620, 2490, 9, [], "#2e86c1", "Rule 13 + two extras",
      ["13  B68 + F47 ≤ B26 + p2z + E", "    (14,689 broke it: 0 good legs)", "Never round: Gfoot > p2z + span 2-to-8", "Never peaks: G > 3 × p2z", "Theme of 7–13: keep G short next to", " D and B26 (a tighter rule 5)."], tall, {"B68","F47","B26"})
T(30, H-20, "Leg drawn: knee-peak preset at one horn angle. Shaded = the loop each rule is about; grey = bars that don't matter to it.", 15, "#666")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>' + "\n".join(o) + "</svg>")
