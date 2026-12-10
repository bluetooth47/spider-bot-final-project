// Spider Bot: how the code works. A technical companion to the showcase deck.
// Build: python snippets.py  (needs pygments), then
//        NODE_PATH=<folder with pptxgenjs, react, react-dom, react-icons, sharp> node build-code.js
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const gi = require("react-icons/gi");
const { applyTheme } = require("/home/null/.claude/skills/synced/1792270d-e98b-41df-bcbb-162dbd7b8dd2_0a0d28d8-57d7-41af-a54e-a881cb67e484/pptx/scripts/apply_theme.js");

const OUT = process.argv[2] || __dirname + "/../Spider-Bot-Code-Deep-Dive.pptx";
const SNIP = JSON.parse(fs.readFileSync(__dirname + "/snippets.json", "utf8"));

const HEX = {
  night: "121016", web: "F1EEF5", card: "1F1A26", cardHi: "2A2334", editor: "0D0B10",
  pink: "FF4FA3", venom: "A6E22E", cyan: "5CC8E0", violet: "9D7BFF", amber: "FFB23F", muted: "A9A3B5",
};
const THEME = {
  name: "Spider Bot Code",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.night, lt1: HEX.web, dk2: HEX.card, lt2: HEX.muted,
    accent1: HEX.pink, accent2: HEX.venom, accent3: HEX.cyan, accent4: HEX.violet,
    accent5: HEX.amber, accent6: HEX.cardHi, hlink: HEX.cyan, folHlink: HEX.violet,
  },
};
// Syntax colours (fixed, like an editor theme) and one colour per source file.
const SYN = { keyword: "FF6AC1", string: "A6E22E", number: "BD93F9", func: "FFB86C", cls: "8BE9FD",
              comment: "7E7891", punct: "C9C3D6", text: "EDEAF2" };
const MOD = { "main.py": HEX.cyan, "walk.py": HEX.amber, "servos.py": HEX.pink, "eventlog.py": HEX.violet, "browser": HEX.venom };
const CODE_FONT = "Courier New";        // metric twin of Liberation Mono, so it renders the same in LibreOffice

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Spider Bot: how the code works";
  pres.author = "Brydon Turner";
  const C = pres.SchemeColor;
  const W = 13.333, M = 0.6;
  const SPIDER = await icon(gi.GiSpiderAlt, HEX.venom, 256);
  const COBWEB = await icon(gi.GiCobweb, HEX.web, 512);

  pres.defineSlideMaster({
    title: "Code",
    background: { color: C.text1 },
    objects: [
      { image: { data: COBWEB, x: W - 1.55, y: -0.25, w: 1.8, h: 1.8, transparency: 93 } },
      { image: { data: SPIDER, x: M, y: 7.0, w: 0.2, h: 0.2 } },
      { text: { text: "Spider Bot  ·  how the code works", options: { x: M + 0.3, y: 6.97, w: 5, h: 0.26, fontSize: 10, color: C.background2, margin: 0 } } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.4, w: 9.6, h: 0.8, fontSize: 30, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: C.background2, align: "right" },
  });
  pres.defineSlideMaster({
    title: "Title",
    background: { color: C.text1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 2.0, w: 8.5, h: 1.5, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: M, y: 3.7, w: 8.0, h: 1.0, fontSize: 20, color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
    ],
  });

  const txt = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 15, color: C.background1, valign: "top" }, o));
  const card = (s, x, y, w, h, name, fill, line) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill || C.text2 }, line: line ? { color: line, width: 1 } : { type: "none" }, objectName: name });

  // a chip naming the source file, in that file's colour
  function chip(s, label, x, y, hex, name) {
    const w = 0.24 + label.length * 0.095;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.32, rectRadius: 0.16, fill: { color: HEX.cardHi }, line: { color: hex, width: 1 }, objectName: name || ("Chip " + label) });
    s.addText(label, { isTextBox: true, x, y, w, h: 0.32, margin: 0, fontSize: 11, fontFace: CODE_FONT, color: hex, align: "center", valign: "middle", objectName: (name || "Chip") + " text" });
    return w;
  }
  function fileChips(s, files) {
    let x = W - M;
    for (const f of files.slice().reverse()) { const w = 0.24 + f.length * 0.095; x -= w; chip(s, f, x, 0.64, MOD[f]); x -= 0.15; }
  }

  // an editor panel holding a real, coloured snippet
  function codePanel(s, id, x, y, w, h, opts = {}) {
    const sn = SNIP[id];
    const hex = MOD[opts.module || sn.file] || HEX.cyan;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: HEX.editor }, line: { color: HEX.cardHi, width: 1 }, objectName: "Editor " + id });
    // tab bar: three window dots and the file name
    ["FF5F57", "FEBC2E", "28C840"].forEach((c, i) => s.addShape(pres.shapes.OVAL, { x: x + 0.2 + i * 0.2, y: y + 0.17, w: 0.11, h: 0.11, fill: { color: c }, line: { type: "none" }, objectName: "Dot " + id + i }));
    s.addText(opts.title || sn.file, { isTextBox: true, x: x + 0.9, y: y + 0.07, w: w - 1.1, h: 0.3, margin: 0, fontSize: 11, fontFace: CODE_FONT, color: hex, valign: "middle", objectName: "Tab " + id });
    s.addShape(pres.shapes.LINE, { x, y: y + 0.44, w, h: 0, line: { color: HEX.cardHi, width: 1 }, objectName: "Tab rule " + id });
    const rows = sn.rows, nlen = String(Math.max(...rows.map(r => r.n || 0))).length;
    const cols = sn.maxlen + nlen + 2;
    const innerW = w - 0.4, innerH = h - 0.66;
    let fsz = Math.min(12, innerW * 72 / (cols * 0.6), innerH * 72 / (rows.length * 1.22));
    fsz = Math.max(8.5, Math.floor(fsz * 2) / 2);
    const runs = [];
    rows.forEach((r, i) => {
      const last = i === rows.length - 1;
      const num = r.n ? String(r.n).padStart(nlen) + "  " : " ".repeat(nlen + 2);
      runs.push({ text: num, options: { color: "5A5466" } });
      if (!r.runs.length) runs.push({ text: " ", options: { color: SYN.text } });
      r.runs.forEach((run, k) => {
        const o = { color: SYN[run[1]] || SYN.text };
        if (run[1] === "comment") o.italic = true;
        if (k === r.runs.length - 1 && !last) o.breakLine = true;
        runs.push({ text: run[0], options: o });
      });
      if (!r.runs.length && !last) runs[runs.length - 1].options.breakLine = true;
    });
    s.addText(runs, { isTextBox: true, x: x + 0.2, y: y + 0.56, w: innerW, h: innerH, margin: 0, fontFace: CODE_FONT, fontSize: fsz, valign: "top", lineSpacingMultiple: 1.0, objectName: "Code " + id });
    return fsz;
  }

  // numbered note rows beside a snippet
  function notes(s, items, x, y, w, gapY, hex) {
    items.forEach((it, i) => {
      const yy = y + i * gapY;
      s.addShape(pres.shapes.OVAL, { x, y: yy, w: 0.36, h: 0.36, fill: { color: HEX.cardHi }, line: { color: hex, width: 1 }, objectName: "Note dot " + i });
      txt(s, String(i + 1), { x, y: yy, w: 0.36, h: 0.36, fontSize: 12, bold: true, color: hex, align: "center", valign: "middle" });
      txt(s, it[0], { x: x + 0.55, y: yy - 0.03, w: w - 0.55, h: 0.35, fontSize: 15, bold: true });
      txt(s, it[1], { x: x + 0.55, y: yy + 0.33, w: w - 0.55, h: gapY - 0.4, fontSize: 13, color: C.background2 });
    });
  }

  // the four-step drive path, shown on its four slides with the current step lit
  function drivePath(s, step) {
    const labels = [["Browser", "browser"], ["Walker.drive", "walk.py"], ["Walker.run", "walk.py"], ["Servos.tick", "servos.py"], ["PCA9685", "servos.py"]];
    let x = M;
    labels.forEach((l, i) => {
      const on = i === step || (step === 3 && i === 4);
      const w = 1.55;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.32, w, h: 0.34, rectRadius: 0.17, fill: { color: on ? MOD[l[1]] : HEX.cardHi }, line: { type: "none" }, objectName: "Path " + i });
      txt(s, l[0], { x, y: 1.32, w, h: 0.34, fontSize: 11, bold: on, color: on ? C.text1 : C.background2, align: "center", valign: "middle", fontFace: CODE_FONT });
      if (i < labels.length - 1) txt(s, "›", { x: x + w, y: 1.28, w: 0.25, h: 0.4, fontSize: 16, color: C.background2, align: "center", valign: "middle" });
      x += w + 0.25;
    });
  }

  // ---------- 1. Title
  pres.addSection({ title: "Overview" });
  let s = pres.addSlide({ masterName: "Title", sectionTitle: "Overview" });
  s.addImage({ data: COBWEB, x: W - 4.3, y: -0.6, w: 4.9, h: 4.9, transparency: 90, altText: "", objectName: "Web" });
  s.addText("How the Spider Bot's code works", { placeholder: "title" });
  s.addText("MicroPython on an ESP32-S3: one event loop, three jobs, four files", { placeholder: "body" });
  let cx = M;
  for (const [f, n] of [["main.py", 1607], ["walk.py", 85], ["servos.py", 249], ["eventlog.py", 63]]) {
    card(s, cx, 5.0, 2.75, 1.15, "File card " + f, HEX.card, MOD[f]);
    txt(s, f, { x: cx + 0.25, y: 5.15, w: 2.3, h: 0.4, fontSize: 18, bold: true, color: MOD[f], fontFace: CODE_FONT });
    txt(s, n.toLocaleString("en-US") + " lines", { x: cx + 0.25, y: 5.6, w: 2.3, h: 0.35, fontSize: 13, color: C.background2 });
    cx += 2.75 + 0.3;
  }
  txt(s, "Brydon Turner  ·  CMAP 2551 Capstone  ·  December 2026", { x: M, y: 6.6, w: 8, h: 0.3, fontSize: 12, color: C.background2 });
  s.addNotes("A technical companion to the showcase deck. Every code snippet is copied from the repository with its real line numbers.");

  // ---------- 2. Map
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Overview" });
  s.addText("Four files, each with one job", { placeholder: "title" });
  const mods = [
    ["browser", "The page (in main.py)", "Draws the live view and two sliders. Sends /drive?l=&r= every 150 ms while a slider is held.", 0.6, 1.6],
    ["main.py", "Camera, Wi-Fi and web server", "Boots everything, runs the asyncio loop, answers every HTTP route, streams MJPEG, records AVI to SD.", 4.75, 1.6],
    ["walk.py", "Walker: the gait", "Turns two slider speeds into a speed per leg, ramps it, and stops the robot if commands stop.", 8.9, 1.6],
    ["servos.py", "Servos and PCA9685", "Turns a speed into a pulse width for each servo and writes it to the driver over I2C.", 8.9, 4.2],
    ["eventlog.py", "Flash log", "Appends every success and error to /events.log, rotating at 32 KB. Every other file calls it.", 4.75, 4.2],
  ];
  for (const [f, head, body, x, y] of mods) {
    card(s, x, y, 3.85, 2.2, "Module " + f, HEX.card, MOD[f]);
    chip(s, f, x + 0.25, y + 0.25, MOD[f]);
    txt(s, head, { x: x + 0.25, y: y + 0.72, w: 3.4, h: 0.4, fontSize: 17, bold: true });
    txt(s, body, { x: x + 0.25, y: y + 1.12, w: 3.4, h: 1.0, fontSize: 13, color: C.background2 });
  }
  // arrows: browser -> main -> walk -> servos ; main/walk/servos -> eventlog
  const arrow = (x, y, w, h, name, flipH) => s.addShape(pres.shapes.LINE, { x, y, w, h, flipH: !!flipH, line: { color: C.background2, width: 1.5, endArrowType: "triangle" }, objectName: name });
  arrow(4.45, 2.7, 0.3, 0, "HTTP arrow");
  arrow(8.6, 2.7, 0.3, 0, "Drive arrow");
  arrow(10.82, 3.8, 0, 0.4, "Speed arrow");
  arrow(8.6, 5.3, 0.3, 0, "Log arrow", true);
  txt(s, "speed{}", { x: 10.95, y: 3.83, w: 0.8, h: 0.3, fontSize: 10, color: C.background2, fontFace: CODE_FONT });
  card(s, M, 4.2, 3.85, 2.2, "Board card", HEX.cardHi);
  txt(s, "On the board", { x: M + 0.25, y: 4.42, w: 3.4, h: 0.35, fontSize: 15, bold: true, color: C.accent2 });
  txt(s, [
    { text: "XIAO ESP32-S3 Sense, 240 MHz", options: { breakLine: true } },
    { text: "Custom MicroPython build with the camera module", options: { breakLine: true } },
    { text: "PCA9685 on I2C: SDA D4, SCL D5, address 0x40" },
  ], { x: M + 0.25, y: 4.85, w: 3.4, h: 1.4, fontSize: 13, color: C.background2, paraSpaceAfter: 6 });
  s.addNotes("main.py imports the other three. The browser page is a string inside main.py. Arrows show the drive path; every module writes to eventlog.");

  // ---------- 3. Boot
  pres.addSection({ title: "Start-up" });
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Start-up" });
  s.addText("Boot: from power-on to serving", { placeholder: "title" });
  fileChips(s, ["main.py"]);
  codePanel(s, "boot", M, 1.45, 8.2, 5.2);
  notes(s, [
    ["Safe mode window", "Hold BOOT in the first 2 s and the app never starts, so the REPL stays free for mpremote."],
    ["Camera first", "If the camera fails, the error is logged and re-raised: there is no robot without its eye."],
    ["SD and servos optional", "Each is logged as found or missing; the robot still boots without them."],
    ["Blast shield", "Anything that escapes asyncio.run() is logged, then the board resets five seconds later."],
  ], 9.15, 1.6, 3.58, 1.3, HEX.cyan);
  s.addNotes("Bottom of main.py. The order matters: camera, SD, servos, then the event loop. setup_robot() never raises; without the PCA9685 the robot is camera-only.");

  // ---------- 4. Event loop
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Start-up" });
  s.addText("One event loop, three jobs at once", { placeholder: "title" });
  fileChips(s, ["main.py", "walk.py"]);
  codePanel(s, "main", M, 1.45, 6.6, 3.6);
  const lanes = [
    ["camera_task()", "main.py", "Grabs a frame, offers it to the viewer and the recorder, frees the buffer, yields."],
    ["walker.run()", "walk.py", "Every 20 ms: deadman check, speed ramp, then one servo update."],
    ["handle_client()", "main.py", "One short task per HTTP request: parse, route, answer, close."],
  ];
  lanes.forEach((l, i) => {
    const y = 1.45 + i * 1.25;
    card(s, 7.55, y, 5.18, 1.05, "Lane " + i, HEX.card);
    txt(s, l[0], { x: 7.8, y: y + 0.15, w: 4.7, h: 0.35, fontSize: 15, bold: true, color: MOD[l[1]], fontFace: CODE_FONT });
    txt(s, l[2], { x: 7.8, y: y + 0.52, w: 4.8, h: 0.5, fontSize: 13, color: C.background2 });
  });
  card(s, M, 5.3, W - 2 * M, 1.35, "Cooperative note", HEX.cardHi);
  s.addImage({ data: await icon(fa.FaSyncAlt, HEX.cyan), x: M + 0.3, y: 5.72, w: 0.5, h: 0.5, altText: "", objectName: "Loop icon" });
  txt(s, [
    { text: "Cooperative, not threaded.  ", options: { bold: true, color: C.accent3 } },
    { text: "Each job runs until it reaches an await, then hands over. A job that never awaits would freeze the other two, so the camera loop ends every frame with " },
    { text: "await asyncio.sleep_ms(0)", options: { fontFace: CODE_FONT, color: C.accent5 } },
    { text: "." },
  ], { x: M + 1.05, y: 5.45, w: W - 2 * M - 1.4, h: 1.05, fontSize: 15, valign: "middle" });
  s.addNotes("asyncio on MicroPython is single-threaded. The camera, the gait and the web server share one core by yielding at every await.");

  // ---------- 5. Routing
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Start-up" });
  s.addText("Every request goes through one function", { placeholder: "title" });
  fileChips(s, ["main.py"]);
  codePanel(s, "routes", M, 1.45, 6.9, 5.2, { title: "main.py  ·  handle_client()" });
  const routes = [
    ["Camera", HEX.cyan, "/stream  /capture  /photo  /record  /set"],
    ["Robot", HEX.pink, "/drive  /jog  /servos  /servocfg  /servoall"],
    ["Files", HEX.amber, "/files  /dl  /settime"],
    ["System", HEX.violet, "/  /status  /log"],
  ];
  routes.forEach((r, i) => {
    const y = 1.45 + i * 0.9;
    card(s, 7.85, y, 4.88, 0.75, "Route group " + i, HEX.card);
    s.addShape(pres.shapes.OVAL, { x: 8.05, y: y + 0.28, w: 0.18, h: 0.18, fill: { color: r[1] }, line: { type: "none" }, objectName: "Route dot " + i });
    txt(s, r[0], { x: 8.4, y: y + 0.08, w: 1.2, h: 0.3, fontSize: 14, bold: true, color: r[1] });
    txt(s, r[2], { x: 8.4, y: y + 0.38, w: 4.2, h: 0.3, fontSize: 12, color: C.background1, fontFace: CODE_FONT });
  });
  txt(s, [
    { text: "Errors never escape: ", options: { bold: true, color: C.accent1 } },
    { text: "a dropped client (OSError) is ignored, anything else is logged, and finally always closes the socket and runs the garbage collector." },
  ], { x: 7.85, y: 5.2, w: 4.88, h: 1.4, fontSize: 14, color: C.background2 });
  s.addNotes("A plain if/elif router on the path. Every route answers with Connection: close, so each request is one short asyncio task.");

  // ---------- 6. Browser
  pres.addSection({ title: "Drive path" });
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Drive path" });
  s.addText("Step 1: the page sends speeds", { placeholder: "title" });
  drivePath(s, 0);
  codePanel(s, "browser", M, 1.95, 8.2, 3.4, { module: "browser", title: "main.py  ·  page JavaScript" });
  notes(s, [
    ["Every 150 ms while moving", "speeds() reads both sliders (or W/S and the arrow keys) as -100 to 100."],
    ["One request at a time", "The driving flag skips a tick if the last request hasn't answered yet."],
    ["Then exactly one stop", "When both read 0 it sends 0,0 once, then goes quiet."],
  ], 9.15, 2.05, 3.58, 1.25, HEX.venom);
  card(s, M, 5.6, 8.2, 1.05, "Why repeat", HEX.cardHi);
  txt(s, [
    { text: "Why keep sending?  ", options: { bold: true, color: C.accent2 } },
    { text: "The repeats are a heartbeat. If they stop (phone asleep, Wi-Fi drop) the robot stops itself 700 ms later." },
  ], { x: M + 0.3, y: 5.7, w: 7.6, h: 0.85, fontSize: 14, valign: "middle" });
  s.addNotes("The page never tells the robot how long to walk. It keeps saying the current speeds; silence means stop.");

  // ---------- 7. Walker.drive + steer
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Drive path" });
  s.addText("Step 2: clamp, then ramp", { placeholder: "title" });
  drivePath(s, 1);
  codePanel(s, "drive", M, 1.95, 7.2, 4.7, { title: "walk.py  ·  Walker.drive() and steer()" });
  txt(s, "Speed ramp: 0 to full in 0.25 s", { x: 8.1, y: 1.95, w: 4.6, h: 0.35, fontSize: 15, bold: true });
  const t = [], v = [];
  for (let i = 0; i <= 16; i++) { t.push((i * 0.02).toFixed(2)); v.push(Math.min(100, 400 * i * 0.02)); }
  s.addChart(pres.charts.LINE, [{ name: "speed", labels: t, values: v }], {
    x: 8.0, y: 2.3, w: 4.75, h: 2.6, chartColors: [HEX.amber], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 5,
    catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 9, valAxisLabelFontSize: 9,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", valAxisMaxVal: 100, valAxisMinVal: 0, valAxisMajorUnit: 25,
    valGridLine: { color: HEX.cardHi, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
    catAxisLineColor: HEX.cardHi, valAxisLineShow: false, catAxisLabelFrequency: 4,
    showValAxisTitle: true, valAxisTitle: "slider units", valAxisTitleColor: HEX.muted, valAxisTitleFontSize: 9, valAxisTitleFontFace: "+mn-lt",
    showCatAxisTitle: true, catAxisTitle: "seconds", catAxisTitleColor: HEX.muted, catAxisTitleFontSize: 9, catAxisTitleFontFace: "+mn-lt",
    plotArea: { fill: { color: HEX.night } }, objectName: "Ramp chart",
  });
  txt(s, [
    { text: "RAMP_PER_S = 400", options: { fontFace: CODE_FONT, color: C.accent5, breakLine: true } },
    { text: "Each 20 ms tick moves the speed at most 8 units toward the target, so eight servos never draw full current in the same instant and brown out the board." },
  ], { x: 8.1, y: 5.1, w: 4.6, h: 1.5, fontSize: 13, color: C.background2, paraSpaceAfter: 6 });
  s.addNotes("drive() only stores the clamped speeds and the time. steer() runs every tick, moves each side toward its target, and gives every servo on that side the same speed.");

  // ---------- 8. run loop
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Drive path" });
  s.addText("Step 3: the 20 ms loop and the deadman", { placeholder: "title" });
  drivePath(s, 2);
  codePanel(s, "run", M, 1.95, 8.2, 4.7, { title: "walk.py  ·  Walker.run()" });
  notes(s, [
    ["Deadman", "No command for 700 ms while moving: both sides go to 0 and the event is logged."],
    ["Log changes, not ticks", "It writes walking or stopped only when the state flips, not 50 times a second."],
    ["Driver failure", "An I2C error stops everything; it retries every tick but logs only once every five seconds."],
  ], 9.15, 2.05, 3.58, 1.5, HEX.amber);
  s.addNotes("elapsed is capped at 0.1 s so a long pause can't make the ramp jump. The servo update is inside its own try so a loose wire stops the robot instead of crashing the loop.");

  // ---------- 9. send + tick
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Drive path" });
  s.addText("Step 4: speed becomes a pulse", { placeholder: "title" });
  drivePath(s, 3);
  codePanel(s, "tick", M, 1.95, 8.2, 4.7, { title: "servos.py  ·  send() and tick()" });
  txt(s, "Worked example: slider at 60", { x: 9.15, y: 1.95, w: 3.58, h: 0.35, fontSize: 15, bold: true });
  const ex = [
    ["offset", "150 × 60 / 100", "90 µs", HEX.amber],
    ["left leg", "1650 + 90", "1740 µs", HEX.pink],
    ["right leg (inverted)", "1650 − 90", "1560 µs", HEX.cyan],
    ["slider at 0", "no pulse at all", "off", HEX.violet],
  ];
  ex.forEach((e, i) => {
    const y = 2.45 + i * 0.95;
    card(s, 9.15, y, 3.58, 0.8, "Example " + i, HEX.card);
    txt(s, e[0], { x: 9.35, y: y + 0.08, w: 2.4, h: 0.3, fontSize: 12, color: C.background2 });
    txt(s, e[1], { x: 9.35, y: y + 0.4, w: 2.4, h: 0.3, fontSize: 13, fontFace: CODE_FONT });
    txt(s, e[2], { x: 11.0, y: y + 0.15, w: 1.55, h: 0.5, fontSize: 22, bold: true, color: e[3] === HEX.amber ? C.accent5 : e[3] === HEX.pink ? C.accent1 : e[3] === HEX.cyan ? C.accent3 : C.accent4, align: "right", valign: "middle" });
  });
  txt(s, "Stopping sends no pulse: a stop pulse that is slightly off makes a continuous servo creep.", { x: 9.15, y: 6.25, w: 3.58, h: 0.55, fontSize: 12, color: C.background2, italic: true });
  s.addNotes("cruise_us is 150 and stop is 1650 by default. send() only writes when the value changes, and forgets the old value before writing so a failed stop is retried next tick.");

  // ---------- 10. PCA9685
  pres.addSection({ title: "Hardware" });
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Hardware" });
  s.addText("Talking to the PCA9685 over I2C", { placeholder: "title" });
  fileChips(s, ["servos.py"]);
  codePanel(s, "pca", M, 1.45, 8.2, 5.2, { title: "servos.py  ·  class PCA9685" });
  const stats = [
    ["121", "prescale: 25 MHz / (4096 × 50 Hz) − 1", HEX.pink],
    ["4.88 µs", "one tick: 20 ms / 4096 steps", HEX.amber],
    ["356", "ticks for a 1740 µs pulse", HEX.cyan],
    ["4 bytes", "per channel, from register 0x06 + 4 × ch", HEX.violet],
  ];
  stats.forEach((st, i) => {
    const y = 1.5 + i * 1.3;
    txt(s, st[0], { x: 9.15, y, w: 3.58, h: 0.65, fontSize: 34, bold: true, color: st[2] === HEX.pink ? C.accent1 : st[2] === HEX.amber ? C.accent5 : st[2] === HEX.cyan ? C.accent3 : C.accent4 });
    txt(s, st[1], { x: 9.15, y: y + 0.65, w: 3.58, h: 0.5, fontSize: 13, color: C.background2 });
  });
  s.addNotes("The chip divides a 25 MHz clock into 4096 steps per 20 ms frame. pulse_us converts microseconds to steps and writes on=0, off=ticks. The 4.88 µs step is why the mock test needed a tolerance.");

  // ---------- 11. Camera loop
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Hardware" });
  s.addText("The camera loop: one frame, two consumers", { placeholder: "title" });
  fileChips(s, ["main.py"]);
  codePanel(s, "camera", M, 1.45, 8.2, 5.2, { title: "main.py  ·  camera_task()" });
  notes(s, [
    ["Zero-copy", "The JPEG goes out straight from the driver's buffer. Copying one 1080p frame took about 12 ms."],
    ["Viewer, then recorder", "The SD write gives Wi-Fi time to drain, so the viewer gets a second chance after it."],
    ["Always give it back", "free_buffer() is in finally: the driver has only two buffers."],
    ["Errors stay local", "A dead viewer is dropped; a failed SD write stops the recording, not the loop."],
  ], 9.15, 1.6, 3.58, 1.3, HEX.cyan);
  s.addNotes("The ESP32-S3 has no video encoder, so the stream is MJPEG: one JPEG after another in a multipart response.");

  // ---------- 12. view_offer
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Hardware" });
  s.addText("Never wait for a slow phone", { placeholder: "title" });
  fileChips(s, ["main.py"]);
  codePanel(s, "offer", M, 1.45, 8.2, 5.2, { title: "main.py  ·  view_offer()" });
  const cases = [
    ["Still sending the last frame", "Push more of the backlog. This frame is skipped for the viewer.", HEX.amber],
    ["Send buffer full", "Nothing was taken, so skip the frame entirely.", HEX.pink],
    ["Partly taken", "Copy only the unsent bytes aside, so the camera buffer can be freed.", HEX.violet],
    ["All taken", "Count it as a delivered frame.", HEX.venom],
  ];
  cases.forEach((c, i) => {
    const y = 1.5 + i * 1.28;
    card(s, 9.15, y, 3.58, 1.1, "Case " + i, HEX.card);
    s.addShape(pres.shapes.OVAL, { x: 9.35, y: y + 0.2, w: 0.16, h: 0.16, fill: { color: c[2] }, line: { type: "none" }, objectName: "Case dot " + i });
    txt(s, c[0], { x: 9.65, y: y + 0.1, w: 2.95, h: 0.35, fontSize: 14, bold: true });
    txt(s, c[1], { x: 9.65, y: y + 0.45, w: 2.95, h: 0.6, fontSize: 12, color: C.background2 });
  });
  s.addNotes("The stream socket is non-blocking. A slow phone gets fewer frames; it never slows the camera, the recording or the gait. A viewer that takes nothing for 3 s is dropped.");

  // ---------- 13. Event log
  pres.addSection({ title: "Reliability" });
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Reliability" });
  s.addText("The flash log never stops the robot", { placeholder: "title" });
  fileChips(s, ["eventlog.py"]);
  codePanel(s, "log", M, 1.45, 8.2, 4.4, { title: "eventlog.py  ·  write()" });
  card(s, M, 6.0, 8.2, 0.68, "Log sample", HEX.editor, HEX.cardHi);
  txt(s, [
    { text: "12 OK ", options: { color: SYN.string } }, { text: "servo driver found, robot ready   ", options: { color: SYN.text } },
    { text: "48 ERR ", options: { color: SYN.keyword } }, { text: "drive commands stopped arriving", options: { color: SYN.text } },
  ], { x: M + 0.25, y: 6.0, w: 7.8, h: 0.68, fontSize: 11, fontFace: CODE_FONT, valign: "middle" });
  notes(s, [
    ["Append mode", "One line per event: seconds since boot, OK or ERR, message."],
    ["Bounded", "At 32 KB the file becomes events.old and a new one starts: flash never fills."],
    ["Never raises", "A full or broken flash only loses the line; the size is re-read next time."],
    ["Readable live", "/log returns both files, oldest first."],
  ], 9.15, 1.6, 3.58, 1.3, HEX.violet);
  s.addNotes("The size is cached so each write doesn't stat the file. Writes are wrapped so a logging failure can never take the robot down.");

  // ---------- 14. Config
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Reliability" });
  s.addText("Settings that survive a bad file or a power cut", { placeholder: "title" });
  fileChips(s, ["servos.py"]);
  codePanel(s, "config", M, 1.45, 8.2, 5.2, { title: "servos.py  ·  load_config() and _write_json()" });
  notes(s, [
    ["Defaults first", "Start from known-good values, then copy over only keys that are recognised."],
    ["Checked against limits", "stop must be 1300 to 1700 µs, cruise 20 to 500: a typo can't make a servo race."],
    ["A broken file isn't trusted", "Bad JSON falls back to defaults and is flagged in the log."],
    ["Atomic save", "Write to .tmp, then rename: a power cut leaves the old file or the new one, never half."],
  ], 9.15, 1.6, 3.58, 1.3, HEX.pink);
  s.addNotes("The Wi-Fi password follows the same idea: it is imported from wifi_secret.py, which git ignores, and start_ap() refuses to run without one of at least 8 characters.");

  // ---------- 15. Failure table
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Reliability" });
  s.addText("What happens when something breaks", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: HEX.cardHi } } });
  const cell = (t, o) => ({ text: t, options: Object.assign({ color: C.background2 }, o || {}) });
  const fileCell = (f) => cell(f, { fontFace: CODE_FONT, color: MOD[f] === HEX.cyan ? C.accent3 : MOD[f] === HEX.amber ? C.accent5 : MOD[f] === HEX.pink ? C.accent1 : C.accent4 });
  const rowsT = [
    [hdr("Failure"), hdr("What the code does"), hdr("Logged"), hdr("Where")],
    [cell("PCA9685 missing at boot", { color: C.background1 }), cell("Robot runs camera-only; robot routes answer 503"), cell("ERR"), fileCell("main.py")],
    [cell("I2C error while walking", { color: C.background1 }), cell("Every leg stops; retried each tick"), cell("ERR, once per 5 s"), fileCell("walk.py")],
    [cell("Phone stops sending", { color: C.background1 }), cell("Deadman zeroes both sides after 700 ms"), cell("ERR"), fileCell("walk.py")],
    [cell("Viewer stalls", { color: C.background1 }), cell("Dropped after 3 s; camera keeps running"), cell("no"), fileCell("main.py")],
    [cell("servos.json corrupt", { color: C.background1 }), cell("Defaults used, file not trusted"), cell("ERR"), fileCell("servos.py")],
    [cell("Flash log full", { color: C.background1 }), cell("Rotates to events.old at 32 KB"), cell("n/a"), fileCell("eventlog.py")],
    [cell("Request handler crashes", { color: C.background1 }), cell("Logged, socket closed, server keeps going"), cell("ERR"), fileCell("main.py")],
    [cell("Anything escapes the loop", { color: C.background1 }), cell("Logged, then the board resets after 5 s"), cell("ERR"), fileCell("main.py")],
  ];
  s.addTable(rowsT, { x: M, y: 1.45, w: W - 2 * M, colW: [3.3, 5.2, 1.8, 1.833], fontSize: 13, fontFace: "+mn-lt", rowH: 0.52, valign: "middle",
    fill: { color: HEX.card }, border: { type: "solid", pt: 1, color: HEX.night }, margin: [0, 0.12, 0, 0.12], objectName: "Failure table" });
  s.addNotes("Every failure path either stops the robot safely or carries on with less, and almost all of them leave a line in the flash log.");

  // ---------- 16. Summary
  pres.addSection({ title: "Summary" });
  s = pres.addSlide({ masterName: "Code", sectionTitle: "Summary" });
  s.addText("The numbers that hold it together", { placeholder: "title" });
  const big = [
    ["20 ms", "gait tick: deadman, ramp, servo update", HEX.amber, C.accent5],
    ["150 ms", "page heartbeat while a slider is held", HEX.venom, C.accent2],
    ["700 ms", "silence before the robot stops itself", HEX.pink, C.accent1],
    ["0.25 s", "ramp from still to full speed", HEX.amber, C.accent5],
    ["4.88 µs", "smallest pulse step the PCA9685 can make", HEX.pink, C.accent1],
    ["32 KB", "per log file before it rotates", HEX.violet, C.accent4],
    ["2", "camera buffers, freed after every frame", HEX.cyan, C.accent3],
    ["3 s", "a stalled viewer is dropped", HEX.cyan, C.accent3],
  ];
  const bw2 = (W - 2 * M - 3 * 0.3) / 4;
  big.forEach((b, i) => {
    const x = M + (i % 4) * (bw2 + 0.3), y = 1.5 + Math.floor(i / 4) * 2.55;
    card(s, x, y, bw2, 2.25, "Number " + i, HEX.card);
    txt(s, b[0], { x: x + 0.3, y: y + 0.3, w: bw2 - 0.5, h: 0.9, fontSize: 40, bold: true, color: b[3] });
    txt(s, b[1], { x: x + 0.3, y: y + 1.3, w: bw2 - 0.55, h: 0.8, fontSize: 14, color: C.background2 });
  });
  s.addNotes("Every constant here is in the code: TICK_S, the page's setInterval, DEADMAN_MS, RAMP_PER_S, the PCA9685 maths, MAX_BYTES, fb_count and SEND_TIMEOUT_S.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
