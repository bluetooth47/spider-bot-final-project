// Three robot spiders for the roadmap slide, seen from above and facing right.
// Each month adds what that month's work would add:
//   1  the robot as it is, plus a glowing position sensor on every crank;
//   2  a head with a camera eye, a vision cone and a distance sensor;
//   3  armour plates, guarded legs with claws, an antenna, a battery gauge
//      and headlights, walking over rubble.
// Drawn as SVG (y down) and rendered to PNG by sharp; the viewBox is fitted
// to the drawing at 2:1 so all three come out the same size on the slide.
const sharp = require("sharp");

const BODY = { cx: 300, cy: 150 };
const C = { night: "121016", card: "1F1A26", cardHi: "2A2334", muted: "A9A3B5", web: "F1EEF5" };

// Leg j (0 rear .. 3 front) on side s (-1 top, +1 bottom).
// Angles are measured from +x (forward), positive towards the bottom side.
const HIPS = [-52, -18, 18, 52];
const FEMUR_A = [148, 112, 72, 36];
const TIBIA_A = [168, 128, 58, 18];
function legPoints(j, s, halfW, len) {
  const rad = (d) => (d * Math.PI) / 180;
  const hip = [BODY.cx + HIPS[j], BODY.cy + s * halfW];
  const knee = [hip[0] + len[0] * Math.cos(rad(FEMUR_A[j])), hip[1] + s * len[0] * Math.sin(rad(FEMUR_A[j]))];
  const foot = [knee[0] + len[1] * Math.cos(rad(TIBIA_A[j])), knee[1] + s * len[1] * Math.sin(rad(TIBIA_A[j]))];
  return { hip, knee, foot };
}

const line = (a, b, col, w, extra = "") =>
  `<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="#${col}" stroke-width="${w}" stroke-linecap="round" ${extra}/>`;
// an outlined capsule: accent edge, dark fill
const limb = (a, b, col, w) => line(a, b, col, w + 4) + line(a, b, C.cardHi, w);
const hub = (p, col, r = 7) =>
  `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r}" fill="#${C.card}" stroke="#${col}" stroke-width="2.5"/>` +
  `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r * 0.35}" fill="#${col}"/>`;

function defs(col) {
  return `<defs>
    <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
    <radialGradient id="cone" cx="0" cy="0.5" r="1">
      <stop offset="0" stop-color="#${col}" stop-opacity="0.42"/><stop offset="1" stop-color="#${col}" stop-opacity="0"/>
    </radialGradient>
  </defs>`;
}

function legs(col, halfW, len, w, opts = {}) {
  let out = "", top = "", pts = [];
  for (const s of [-1, 1]) for (let j = 0; j < 4; j++) {
    const p = legPoints(j, s, halfW, len);
    pts.push(p.knee, p.foot);
    out += limb(p.hip, p.knee, col, w) + limb(p.knee, p.foot, col, w - 1.5);
    if (opts.guard) {
      // armour sleeve over the middle of the femur
      const m1 = [p.hip[0] + (p.knee[0] - p.hip[0]) * 0.25, p.hip[1] + (p.knee[1] - p.hip[1]) * 0.25];
      const m2 = [p.hip[0] + (p.knee[0] - p.hip[0]) * 0.75, p.hip[1] + (p.knee[1] - p.hip[1]) * 0.75];
      out += line(m1, m2, col, w + 9) + line(m1, m2, C.card, w + 4) + line(m1, m2, col, 2, 'opacity="0.7"');
    }
    out += hub(p.knee, col, opts.kneeR || 6.5);
    if (opts.claw) {
      const dx = p.foot[0] - p.knee[0], dy = p.foot[1] - p.knee[1], n = Math.hypot(dx, dy);
      const ux = dx / n, uy = dy / n, tip = [p.foot[0] + ux * 13, p.foot[1] + uy * 13];
      out += `<polygon points="${(p.foot[0] - uy * 6).toFixed(1)},${(p.foot[1] + ux * 6).toFixed(1)} ${tip[0].toFixed(1)},${tip[1].toFixed(1)} ${(p.foot[0] + uy * 6).toFixed(1)},${(p.foot[1] - ux * 6).toFixed(1)}" fill="#${col}"/>`;
      pts.push(tip);
    } else {
      out += `<circle cx="${p.foot[0].toFixed(1)}" cy="${p.foot[1].toFixed(1)}" r="${w / 2 + 1.5}" fill="#${col}"/>`;
    }
    if (opts.sensor) {
      top += `<circle cx="${p.hip[0]}" cy="${p.hip[1]}" r="8.5" fill="#${C.night}" stroke="#${opts.sensor}" stroke-width="3" filter="url(#glow)"/>`;
      top += `<circle cx="${p.hip[0]}" cy="${p.hip[1]}" r="3.2" fill="#${opts.sensor}"/>`;
    } else {
      out += hub(p.hip, col, 7.5);
    }
  }
  return { svg: out, top, pts };
}

const shadow = (rx, ry) => `<ellipse cx="${BODY.cx + 6}" cy="${BODY.cy + 10}" rx="${rx}" ry="${ry}" fill="#000" opacity="0.55" filter="url(#shadow)"/>`;

// Month 1: today's robot, one plain chassis, a sensor ring on every crank.
function month1(col) {
  const L = legs(col, 34, [52, 56], 12, { sensor: col });
  const { cx, cy } = BODY;
  const svg = shadow(98, 44) + L.svg + `
    <path d="M${cx - 64},${cy - 36} L${cx + 62},${cy - 36} L${cx + 92},${cy - 12} L${cx + 92},${cy + 12} L${cx + 62},${cy + 36} L${cx - 64},${cy + 36} Q${cx - 88},${cy + 36} ${cx - 88},${cy + 12} L${cx - 88},${cy - 12} Q${cx - 88},${cy - 36} ${cx - 64},${cy - 36} Z" fill="#${C.card}" stroke="#${col}" stroke-width="3.5" stroke-linejoin="round"/>
    <rect x="${cx - 30}" y="${cy - 16}" width="60" height="32" rx="5" fill="#${C.cardHi}" stroke="#${col}" stroke-width="2" opacity="0.9"/>
    <line x1="${cx - 70}" y1="${cy}" x2="${cx - 30}" y2="${cy}" stroke="#${col}" stroke-width="2" opacity="0.5"/>
    <circle cx="${cx + 70}" cy="${cy - 10}" r="3.5" fill="#${col}"/><circle cx="${cx + 70}" cy="${cy + 10}" r="3.5" fill="#${col}"/>` + L.top;
  return { svg, pts: L.pts.concat([[cx - 98, cy], [cx + 98, cy]]) };
}

// Month 2: a head with a camera, a vision cone ahead and a distance sensor.
function month2(col, eye) {
  const L = legs(col, 36, [54, 58], 13);
  const { cx, cy } = BODY;
  const hx = cx + 96;
  const cone = `<path d="M${hx + 10},${cy} L${hx + 150},${cy - 70} A160,160 0 0 1 ${hx + 150},${cy + 70} Z" fill="url(#cone)"/>`;
  const traces = [[-70, -14, -40, -14, -32, -22], [-70, 14, -40, 14, -32, 22], [-60, 0, -24, 0]]
    .map((t) => `<polyline points="${t.map((v, i) => (i % 2 ? cy + v : cx + v)).join(" ")}" fill="none" stroke="#${col}" stroke-width="1.6" opacity="0.65"/>`).join("");
  const svg = cone + shadow(110, 46) + L.svg + `
    <ellipse cx="${cx - 18}" cy="${cy}" rx="86" ry="40" fill="#${C.card}" stroke="#${col}" stroke-width="3.5"/>
    ${traces}
    <circle cx="${cx - 32}" cy="${cy - 22}" r="2.6" fill="#${col}"/><circle cx="${cx - 32}" cy="${cy + 22}" r="2.6" fill="#${col}"/><circle cx="${cx - 24}" cy="${cy}" r="2.6" fill="#${col}"/>
    <rect x="${cx + 44}" y="${cy - 28}" width="62" height="56" rx="18" fill="#${C.cardHi}" stroke="#${col}" stroke-width="3.5"/>
    <circle cx="${hx}" cy="${cy}" r="13" fill="#${C.night}" stroke="#${col}" stroke-width="2.5"/>
    <circle cx="${hx}" cy="${cy}" r="7" fill="#${eye}" filter="url(#glow)"/>
    <circle cx="${hx}" cy="${cy}" r="2.5" fill="#fff"/>
    <rect x="${cx + 56}" y="${cy - 19}" width="16" height="38" rx="8" fill="#${C.night}" stroke="#${col}" stroke-width="2"/>
    <circle cx="${cx + 64}" cy="${cy - 9}" r="4.5" fill="#${C.cardHi}" stroke="#${col}" stroke-width="1.8"/>
    <circle cx="${cx + 64}" cy="${cy + 9}" r="4.5" fill="#${C.cardHi}" stroke="#${col}" stroke-width="1.8"/>`;
  return { svg, pts: L.pts.concat([[hx + 150, cy - 70], [hx + 160, cy + 70], [cx - 110, cy]]) };
}

// Month 3: armour, guarded legs with claws, antenna, battery, headlights, rubble.
function month3(col, eye, venom) {
  const L = legs(col, 40, [56, 60], 14, { guard: true, claw: true, kneeR: 8.5 });
  const { cx, cy } = BODY;
  const hx = cx + 104;
  const front = legPoints(3, 1, 40, [56, 60]).foot, rear = legPoints(0, -1, 40, [56, 60]).foot;
  const rocks = [[front[0] - 6, front[1] + 4, 32], [rear[0] + 6, rear[1] - 4, 26], [cx + 2, cy + 104, 20]]
    .map(([x, y, r], i) => {
      const k = [1, 0.7, 1.15, 0.8, 1.05, 0.75];
      const p = k.map((m, n) => { const a = (n / 6) * 2 * Math.PI + i; return `${(x + Math.cos(a) * r * m).toFixed(1)},${(y + Math.sin(a) * r * m * 0.85).toFixed(1)}`; });
      return `<polygon points="${p.join(" ")}" fill="#${C.cardHi}" stroke="#${C.muted}" stroke-width="2" opacity="0.9"/>`;
    }).join("");
  const beams = [-1, 1].map((s) => `<path d="M${hx + 8},${cy + s * 18} L${hx + 120},${cy + s * 18 - 26} L${hx + 120},${cy + s * 18 + 26} Z" fill="url(#cone)" opacity="0.8"/>`).join("");
  // three armour plates over the abdomen, each a rounded chevron
  const plates = [[-92, -42], [-50, -4]].map(([a, b]) =>
    `<path d="M${cx + a},${cy - 30} Q${cx + a + 8},${cy - 40} ${cx + b - 10},${cy - 40} Q${cx + b + 10},${cy} ${cx + b - 10},${cy + 40} Q${cx + a + 8},${cy + 40} ${cx + a},${cy + 30} Q${cx + a - 8},${cy} ${cx + a},${cy - 30} Z" fill="#${C.cardHi}" stroke="#${col}" stroke-width="2.5"/>` +
    `<path d="M${cx + b - 10},${cy - 40} Q${cx + b + 10},${cy} ${cx + b - 10},${cy + 40}" fill="none" stroke="#${col}" stroke-width="3.5"/>`).join("");
  const svg = rocks + beams + shadow(116, 50) + L.svg + `
    <path d="M${cx - 104},${cy} Q${cx - 100},${cy - 46} ${cx - 40},${cy - 48} L${cx + 40},${cy - 44} Q${cx + 60},${cy - 42} ${cx + 62},${cy - 26} L${cx + 62},${cy + 26} Q${cx + 60},${cy + 42} ${cx + 40},${cy + 44} L${cx - 40},${cy + 48} Q${cx - 100},${cy + 46} ${cx - 104},${cy} Z" fill="#${C.card}" stroke="#${col}" stroke-width="4"/>
    ${plates}
    <rect x="${cx + 2}" y="${cy - 9}" width="38" height="18" rx="3" fill="none" stroke="#${col}" stroke-width="2"/>
    <rect x="${cx + 5}" y="${cy - 6}" width="9" height="12" fill="#${venom}"/><rect x="${cx + 16}" y="${cy - 6}" width="9" height="12" fill="#${venom}"/><rect x="${cx + 27}" y="${cy - 6}" width="9" height="12" fill="#${venom}"/>
    <rect x="${cx + 40}" y="${cy - 4}" width="3" height="8" fill="#${col}"/>
    <path d="M${cx + 62},${cy - 30} L${cx + 104},${cy - 22} Q${cx + 116},${cy} ${cx + 104},${cy + 22} L${cx + 62},${cy + 30} Z" fill="#${C.cardHi}" stroke="#${col}" stroke-width="4"/>
    <path d="M${cx + 84},${cy - 14} L${cx + 108},${cy - 10} L${cx + 108},${cy + 10} L${cx + 84},${cy + 14} Z" fill="#${C.night}" stroke="#${col}" stroke-width="1.5"/>
    <circle cx="${hx - 4}" cy="${cy}" r="6.5" fill="#${eye}" filter="url(#glow)"/>
    <circle cx="${hx - 4}" cy="${cy}" r="2.3" fill="#fff"/>
    <circle cx="${hx + 6}" cy="${cy - 18}" r="3.5" fill="#FFF3D6" filter="url(#glow)"/><circle cx="${hx + 6}" cy="${cy + 18}" r="3.5" fill="#FFF3D6" filter="url(#glow)"/>
    <line x1="${cx - 88}" y1="${cy - 10}" x2="${cx - 130}" y2="${cy - 24}" stroke="#${col}" stroke-width="3" stroke-linecap="round"/>
    <circle cx="${cx - 88}" cy="${cy - 10}" r="5" fill="#${C.cardHi}" stroke="#${col}" stroke-width="2"/><circle cx="${cx - 130}" cy="${cy - 24}" r="6" fill="#${col}" filter="url(#glow)"/>`;
  return { svg, pts: L.pts.concat([[hx + 120, cy - 44], [hx + 120, cy + 44], [cx - 116, cy], [cx - 138, cy - 30], [cx + 170, cy - 106]]) };
}

// Fit a 2:1 viewBox around every point the drawing reaches.
function fitBox(pts, pad = 16) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  x0 -= pad; y0 -= pad; x1 += pad; y1 += pad;
  let w = x1 - x0, h = y1 - y0;
  if (w / h < 2) { const nw = h * 2; x0 -= (nw - w) / 2; w = nw; } else { const nh = w / 2; y0 -= (nh - h) / 2; h = nh; }
  return [x0, y0, w, h];
}

// One scale for all three (the largest drawing's box), each centred on itself.
const ALL = [month1("000").pts, month2("000", "000").pts, month3("000", "000", "000").pts];
const SIZE = Math.max(...ALL.map((p) => fitBox(p)[2]));
const BOXES = ALL.map((p) => { const [x, y, w, h] = fitBox(p); return [x + w / 2 - SIZE / 2, y + h / 2 - SIZE / 4, SIZE, SIZE / 2]; });

function spiderSvg(stage, HEX) {
  const col = [HEX.venom, HEX.violet, HEX.amber][stage];
  const d = [month1(col), month2(col, HEX.pink), month3(col, HEX.pink, HEX.venom)][stage];
  const [x, y, w, h] = BOXES[stage];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="${x.toFixed(1)} ${y.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}">${defs(col)}${d.svg}</svg>`;
}

async function roadmapSpider(stage, HEX) {
  const buf = await sharp(Buffer.from(spiderSvg(stage, HEX))).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

module.exports = { roadmapSpider, spiderSvg };
