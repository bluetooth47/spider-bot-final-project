// Spider Bot showcase deck, v2: dark spider theme, glowing renders, simulator animation.
// Build: NODE_PATH=<folder with pptxgenjs, react, react-dom, react-icons, sharp> node build.js
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const gi = require("react-icons/gi");
const { applyTheme } = require("/home/null/.claude/skills/synced/1792270d-e98b-41df-bcbb-162dbd7b8dd2_0a0d28d8-57d7-41af-a54e-a881cb67e484/pptx/scripts/apply_theme.js");

const OUT = process.argv[2] || __dirname + "/Spider-Bot-Showcase.pptx";
const IMG = __dirname + "/images/";

// Palette: a night-time web. Near-black with a violet cast, the hat's pink, venom green, eye red.
const HEX = {
  night: "121016", web: "F1EEF5", card: "1F1A26", cardHi: "2A2334",
  pink: "FF4FA3", venom: "A6E22E", eye: "FF3B4E", violet: "9D7BFF", amber: "FFB23F", muted: "A9A3B5",
};
const THEME = {
  name: "Spider Bot Night",
  headFontFace: "Bookman Old Style",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.night, lt1: HEX.web, dk2: HEX.card, lt2: HEX.muted,
    accent1: HEX.pink, accent2: HEX.venom, accent3: HEX.eye, accent4: HEX.violet,
    accent5: HEX.amber, accent6: HEX.cardHi, hlink: HEX.venom, folHlink: HEX.violet,
  },
};

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Eight-Legged Scout Robot";
  pres.author = "Brydon Turner";
  const C = pres.SchemeColor;
  const W = 13.333, M = 0.6;
  const WEB = await icon(gi.GiSpiderWeb, HEX.web, 512);
  const COBWEB = await icon(gi.GiCobweb, HEX.web, 512);
  const HANG = await icon(gi.GiHangingSpider, HEX.pink, 512);
  const SPIDER = await icon(gi.GiSpiderAlt, HEX.venom, 256);

  // One frame for every content slide: a cobweb in the top-right corner, a tiny spider by the slide number.
  pres.defineSlideMaster({
    title: "Web",
    background: { color: C.text1 },
    objects: [
      { image: { data: COBWEB, x: W - 2.3, y: -0.35, w: 2.7, h: 2.7, transparency: 88 } },
      { image: { data: SPIDER, x: W - M - 0.95, y: 6.98, w: 0.24, h: 0.24 } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: W - 2 * M - 1.6, h: 0.9, fontSize: 34, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontSize: 11, color: C.background2, align: "right" },
  });
  pres.defineSlideMaster({
    title: "Cover",
    background: { color: C.text1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 2.35, w: 5.4, h: 1.9, fontSize: 46, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: M, y: 4.45, w: 5.2, h: 1.5, fontSize: 18, color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
    ],
  });

  const txt = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 16, color: C.background1, valign: "top" }, o));
  const card = (s, x, y, w, h, name, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.14, fill: { color: fill || C.text2 }, line: { type: "none" }, objectName: name });
  const glowShadow = (hex) => ({ type: "outer", color: hex, blur: 18, offset: 0, angle: 90, opacity: 0.55 });
  // motif: an icon in a dark round "eye" with a coloured glow
  async function eye(s, Comp, x, y, hex, name, d = 0.66) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: C.accent6 }, line: { color: hex, width: 1.5 }, shadow: glowShadow(hex), objectName: name + " eye" });
    s.addImage({ data: await icon(Comp, hex), x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, altText: "", objectName: name + " icon" });
  }
  const thread = (s, x, y1, y2, name) => s.addShape(pres.shapes.LINE, { x, y: y1, w: 0, h: y2 - y1, line: { color: C.background2, width: 0.75 }, objectName: name });

  // ---------- 1. Cover
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "Cover", sectionTitle: "Opening" });
  s.addImage({ path: IMG + "hero-portrait-glow-fade.png", x: 5.9, y: 0, w: 7.43, h: 7.5, sizing: { type: "cover", w: 7.43, h: 7.5 }, altText: "The spider robot in the dark, its two eyes glowing red under a pink hat", objectName: "Hero render" });
  s.addImage({ data: WEB, x: -0.9, y: -0.9, w: 3.4, h: 3.4, transparency: 85, altText: "", objectName: "Web corner" });
  thread(s, 4.9, 0, 1.25, "Thread");
  s.addImage({ data: HANG, x: 4.55, y: 1.05, w: 0.7, h: 0.7, altText: "", objectName: "Hanging spider" });
  s.addText("Eight-Legged Scout Robot", { placeholder: "title" });
  s.addText([
    { text: "It walks where wheels get stuck,", options: { breakLine: true } },
    { text: "and it watches you while it does.", options: { breakLine: true, color: C.accent1, italic: true } },
    { text: "Brydon Turner  ·  CMAP 2551 Capstone  ·  December 2026", options: { fontSize: 13 } },
  ], { placeholder: "body", paraSpaceAfter: 8 });
  s.addNotes("Open with the robot, not code. One line: an eight-legged robot that streams video and walks where wheels get stuck. Then straight to the demo.");

  // ---------- 2. Problem
  pres.addSection({ title: "Problem and demo" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Problem and demo" });
  s.addText("Wheels stop where rubble starts", { placeholder: "title" });
  s.addImage({ path: IMG + "hero-dark-crop-fade.png", x: 6.6, y: 1.65, w: 6.13, h: 4.09, altText: "The robot with its pink camera hat and glowing eyes", objectName: "Robot render" });
  const prob = [
    [gi.GiStoneBlock, C.accent5, HEX.amber, "The problem", "Rescue teams scout collapsed buildings themselves, because wheeled robots jam, flip or can't cross a gap."],
    [gi.GiSpiderAlt, C.accent1, HEX.pink, "The idea", "Do what spiders do: place each foot on its own and step over what stops a wheel."],
    [gi.GiSpiderEye, C.accent2, HEX.venom, "The solution", "Eight legs, a live camera, and a web page the robot serves on its own Wi-Fi. No internet needed."],
  ];
  for (let i = 0; i < prob.length; i++) {
    const y = 1.75 + i * 1.6;
    await eye(s, prob[i][0], M, y, prob[i][2], "Problem " + i);
    txt(s, prob[i][3], { x: M + 0.95, y, w: 4.9, h: 0.4, fontSize: 20, bold: true, color: prob[i][1], fontFace: "+mj-lt" });
    txt(s, prob[i][4], { x: M + 0.95, y: y + 0.45, w: 4.9, h: 0.95, fontSize: 15, color: C.background2 });
  }
  s.addNotes("Rescuers end up scouting dangerous ground themselves. Wheels and treads get stuck. Legs can step. Eight legs, a camera, and a web page served by the robot itself.");

  // ---------- 3. Demo
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Problem and demo" });
  s.addText("Live demo: let it loose", { placeholder: "title" });
  const steps = [
    [fa.FaWifi, HEX.venom, "Join its web", "The robot is its own Wi-Fi access point, SPIDER-BOT. No campus network."],
    [gi.GiSpiderEye, HEX.pink, "Open 192.168.4.1", "The robot serves the page itself: its live eye-view plus two sliders."],
    [gi.GiSpiderAlt, HEX.amber, "Make it crawl", "Both sliders up walks forward, opposite ways spins it. Let go and it freezes."],
    [fa.FaClipboardList, HEX.violet, "Read its diary", "/log shows every success and error it wrote to its own flash."],
  ];
  const cw = (W - 2 * M - 3 * 0.3) / 4;
  for (let i = 0; i < 4; i++) {
    const x = M + i * (cw + 0.3);
    thread(s, x + cw / 2, 1.45, 1.85, "Demo thread " + i);
    card(s, x, 1.85, cw, 4.35, "Demo card " + i);
    txt(s, String(i + 1), { x: x + 0.35, y: 2.1, w: 1, h: 0.9, fontSize: 48, bold: true, color: steps[i][1] === HEX.venom ? C.accent2 : steps[i][1] === HEX.pink ? C.accent1 : steps[i][1] === HEX.amber ? C.accent5 : C.accent4, fontFace: "+mj-lt" });
    s.addImage({ data: await icon(steps[i][0], steps[i][1]), x: x + cw - 0.9, y: 2.3, w: 0.55, h: 0.55, altText: "", objectName: "Demo icon " + i });
    txt(s, steps[i][2], { x: x + 0.35, y: 3.25, w: cw - 0.6, h: 0.5, fontSize: 19, bold: true, fontFace: "+mj-lt" });
    txt(s, steps[i][3], { x: x + 0.35, y: 3.85, w: cw - 0.6, h: 2.1, fontSize: 15, color: C.background2 });
  }
  s.addNotes("Run the demo now. The page loads (socket connects), the camera streams, the sliders move the legs, and releasing them stops the robot (700 ms deadman). Finish on /log.");

  // ---------- 4. Hardware
  pres.addSection({ title: "Architecture" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Architecture" });
  s.addText("What's under the hat", { placeholder: "title" });
  card(s, 5.05, 1.5, 7.68, 5.0, "Wiring paper", C.background1);
  s.addImage({ path: IMG + "wiring.png", x: 5.2, y: 1.62, w: 7.38, h: 4.7, altText: "Wiring diagram: PiSugar battery, XIAO ESP32-S3, PCA9685 servo driver and eight servos", objectName: "Wiring diagram" });
  const bom = [
    [gi.GiBrain, HEX.pink, "XIAO ESP32-S3 Sense", "Brain, eye and Wi-Fi"],
    [gi.GiNetworkBars, HEX.venom, "PCA9685 driver", "16 PWM channels over I2C"],
    [gi.GiSpiderAlt, HEX.amber, "8 × 360° servos", "One crank per leg"],
    [gi.GiBattery75, HEX.violet, "PiSugar S Plus", "5000 mAh, 5 V up to 3 A"],
    [fa.FaSdCard, HEX.eye, "microSD card", "Snapshots and recordings"],
  ];
  for (let i = 0; i < bom.length; i++) {
    const y = 1.6 + i * 0.98;
    s.addImage({ data: await icon(bom[i][0], bom[i][1]), x: M, y: y + 0.08, w: 0.45, h: 0.45, altText: "", objectName: "BOM icon " + i });
    txt(s, bom[i][2], { x: M + 0.7, y, w: 3.7, h: 0.4, fontSize: 17, bold: true });
    txt(s, bom[i][3], { x: M + 0.7, y: y + 0.4, w: 3.7, h: 0.4, fontSize: 14, color: C.background2 });
  }
  s.addNotes("Five parts. The XIAO talks to the PCA9685 over I2C on D4 and D5. The battery feeds the servos through the driver's V+ and the XIAO through 5V; one shared ground.");

  // ---------- 5. Happy path
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Architecture" });
  s.addText("One twitch, from phone to leg", { placeholder: "title" });
  const flow = [
    [fa.FaMobileAlt, HEX.venom, "Browser", "Slider moves. The page sends /drive?l=&r= every 150 ms"],
    [fa.FaServer, HEX.violet, "handle_client()", "The asyncio socket server parses it and calls walker.drive()"],
    [gi.GiPathDistance, HEX.amber, "Walker.steer()", "Ramps each side's speed and arms the 700 ms deadman"],
    [fa.FaCogs, HEX.pink, "Servos.tick()", "Turns speed into a pulse near each servo's Stop value"],
    [fa.FaMicrochip, HEX.eye, "PCA9685", "Sends that pulse to eight servos over I2C"],
  ];
  const fw = 2.05, gap = (W - 2 * M - 5 * fw) / 4;
  s.addShape(pres.shapes.LINE, { x: M + fw / 2, y: 2.03, w: W - 2 * M - fw, h: 0, line: { color: C.background2, width: 1, dashType: "dash" }, objectName: "Silk line" });
  for (let i = 0; i < flow.length; i++) {
    const x = M + i * (fw + gap);
    card(s, x, 2.0, fw, 3.2, "Flow card " + i);
    await eye(s, flow[i][0], x + (fw - 0.66) / 2, 1.7, flow[i][1], "Flow " + i);
    txt(s, flow[i][2], { x: x + 0.22, y: 2.7, w: fw - 0.44, h: 0.45, fontSize: 16, bold: true, align: "center" });
    txt(s, flow[i][3], { x: x + 0.22, y: 3.2, w: fw - 0.44, h: 1.8, fontSize: 14, color: C.background2, align: "center" });
  }
  card(s, M, 5.5, W - 2 * M, 1.0, "Log band", C.accent6);
  s.addImage({ data: await icon(fa.FaSave, HEX.pink), x: M + 0.3, y: 5.75, w: 0.5, h: 0.5, altText: "", objectName: "Log icon" });
  txt(s, [
    { text: "Every step leaves a trail.  ", options: { bold: true, color: C.accent1 } },
    { text: "eventlog.ok() and eventlog.err() append to /events.log on flash, so a run can be read back at /log." },
  ], { x: M + 1.05, y: 5.62, w: W - 2 * M - 1.4, h: 0.75, fontSize: 16, valign: "middle" });
  s.addNotes("Don't read code. Walk the loop: browser sends /drive with left and right speeds; handle_client parses it and calls walker.drive; the walker task ramps speed and stops everything if commands stop for 700 ms; Servos.tick turns speed into a pulse; the PCA9685 drives the servos. Every step logs to flash.");

  // ---------- 6. Reliability
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Architecture" });
  s.addText("Built not to fail silently", { placeholder: "title" });
  const stats = [["700 ms", "no command, and every leg freezes", C.accent1], ["0.25 s", "speed ramp, so eight servos never lunge at once", C.accent2], ["0", "passwords in the public repo", C.accent4]];
  for (let i = 0; i < 3; i++) {
    const x = M + i * 4.1;
    txt(s, stats[i][0], { x, y: 1.6, w: 3.8, h: 1.1, fontSize: 60, bold: true, color: stats[i][2], fontFace: "+mj-lt" });
    txt(s, stats[i][1], { x, y: 2.8, w: 3.5, h: 0.8, fontSize: 16, color: C.background2 });
  }
  const checks = [
    [fa.FaKey, HEX.pink, "Secrets", "The Wi-Fi password lives in an ignored file; the repo ships a placeholder"],
    [fa.FaShieldAlt, HEX.venom, "Blast shields", "The main loop and request handler catch, log and keep serving"],
    [fa.FaFileAlt, HEX.amber, "Flash log", "Successes and errors appended to /events.log"],
    [fa.FaPlug, HEX.violet, "Clean sockets", "Every connection closed in finally; sends time out"],
  ];
  for (let i = 0; i < 4; i++) {
    const x = M + (i % 2) * 6.15, y = 4.1 + Math.floor(i / 2) * 1.3;
    await eye(s, checks[i][0], x, y, checks[i][1], "Check " + i);
    txt(s, checks[i][2], { x: x + 0.95, y: y - 0.02, w: 4.9, h: 0.35, fontSize: 17, bold: true });
    txt(s, checks[i][3], { x: x + 0.95, y: y + 0.36, w: 4.9, h: 0.6, fontSize: 14, color: C.background2 });
  }
  s.addNotes("The Milestone 2 code-review checklist: no secrets in git, try/except blast shields, append-mode flash log, sockets closed even on error, timeouts on sends.");

  // ---------- 7. Design journey
  pres.addSection({ title: "Process" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Process" });
  s.addText("46 mock-ups: how it grew its legs", { placeholder: "title" });
  const journey = [
    ["mockup1.png", "A box of four servos", 1380 / 643, -3],
    ["servobar.png", "Servo bar and six-bar legs", 862 / 748, 2],
    ["legs-old.png", "Legs that never touch", 884 / 598, -2],
    ["face-glow.png", "A hat that holds the eye", 1920 / 1080, 3],
  ];
  const jw = (W - 2 * M - 3 * 0.35) / 4, jh = 2.75;
  for (let i = 0; i < 4; i++) {
    const x = M + i * (jw + 0.35), rot = journey[i][3];
    thread(s, x + jw / 2, 1.45, 1.98, "Journey thread " + i);
    // a pinned "photo": light frame, picture inside, both turned a little
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.95, w: jw, h: jh, fill: { color: C.background1 }, line: { type: "none" }, rotate: rot, shadow: { type: "outer", color: "000000", blur: 10, offset: 4, angle: 90, opacity: 0.5 }, objectName: "Photo frame " + i });
    let w = jw - 0.3, h = w / journey[i][2];
    if (h > jh - 0.75) { h = jh - 0.75; w = h * journey[i][2]; }
    s.addImage({ path: IMG + journey[i][0], x: x + (jw - w) / 2, y: 2.1 + (jh - 0.6 - h) / 2, w, h, rotate: rot, altText: journey[i][1], objectName: "Journey image " + i });
    txt(s, "0" + (i + 1), { x, y: 5.05, w: jw, h: 0.5, fontSize: 24, bold: true, color: C.accent1, fontFace: "+mj-lt" });
    txt(s, journey[i][1], { x, y: 5.6, w: jw - 0.2, h: 0.8, fontSize: 15, color: C.background2 });
  }
  s.addNotes("Every part was designed in FreeCAD, rendered and reviewed before printing. Plain servo box, then servo bar and six-bar legs, then leg shapes that clear each other, and last the hat that carries the stock camera.");

  // ---------- 8. Things that bit us
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Process" });
  s.addText("Things that bit us along the way", { placeholder: "title" });
  const bites = [
    [gi.GiSpiderEye, HEX.pink, "The camera wouldn't fit", "Six head designs later, the hat itself became the camera holder."],
    [fa.FaSyncAlt, HEX.venom, "360° servos don't know where they are", "Went speed-only: legs are set by hand with jog arrows, no zeroing."],
    [fa.FaSdCard, HEX.amber, "SD card too slow for video", "Custom MicroPython build: writes went from 0.3 to 2 MB/s."],
    [fa.FaKey, HEX.eye, "Wi-Fi password nearly went public", "Caught before the push; history rebuilt, password moved to an ignored file."],
    [gi.GiSnowflake1, HEX.violet, "FreeCAD kept freezing", "Traced to the accessibility bus; heavy CAD now runs headless with a memory cap."],
    [gi.GiSpiderWeb, HEX.web, "Most leg shapes jammed", "An optimiser screened designs against six geometry rules before any CAD."],
  ];
  const bw = (W - 2 * M - 2 * 0.3) / 3, bh = 2.25;
  for (let i = 0; i < 6; i++) {
    const x = M + (i % 3) * (bw + 0.3), y = 1.6 + Math.floor(i / 3) * (bh + 0.3);
    card(s, x, y, bw, bh, "Bite card " + i);
    s.addImage({ data: await icon(bites[i][0], bites[i][1]), x: x + 0.3, y: y + 0.3, w: 0.45, h: 0.45, altText: "", objectName: "Bite icon " + i });
    txt(s, bites[i][2], { x: x + 0.95, y: y + 0.28, w: bw - 1.2, h: 0.75, fontSize: 16, bold: true, valign: "top" });
    txt(s, bites[i][3], { x: x + 0.3, y: y + 1.1, w: bw - 0.6, h: 1.0, fontSize: 14, color: C.background2 });
  }
  s.addNotes("Optional slide: the smaller problems and how each was solved. Skip it if time is short.");

  // ---------- 9. AI
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Process" });
  s.addText("AI as a sounding board, never the judge", { placeholder: "title" });
  const ai = [
    [fa.FaComments, HEX.venom, "Plan", "Describe the goal by voice; one model writes a plan with numbers and reasons"],
    [fa.FaCode, HEX.amber, "Build", "A second model writes the code or CAD script from that plan"],
    [fa.FaSearch, HEX.violet, "Review", "A different model reviews it read-only, so its blind spots differ"],
    [fa.FaCheckCircle, HEX.pink, "Verify", "Mock tests, the leg simulator and renders prove it before commit"],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.65 + i * 1.2;
    await eye(s, ai[i][0], M, y, ai[i][1], "AI " + i);
    txt(s, ai[i][2], { x: M + 0.95, y: y - 0.02, w: 5, h: 0.4, fontSize: 19, bold: true, fontFace: "+mj-lt" });
    txt(s, ai[i][3], { x: M + 0.95, y: y + 0.38, w: 5.0, h: 0.7, fontSize: 15, color: C.background2 });
  }
  card(s, 7.1, 1.65, 5.63, 4.65, "Example card", C.accent6);
  s.addImage({ data: COBWEB, x: 11.3, y: 1.65, w: 1.43, h: 1.43, transparency: 85, altText: "", objectName: "Card web" });
  txt(s, "CAUGHT IN THE WEB", { x: 7.5, y: 1.95, w: 4.8, h: 0.4, fontSize: 13, bold: true, color: C.accent2, charSpacing: 2 });
  txt(s, "A servo test failed, and the AI blamed the maths", { x: 7.5, y: 2.35, w: 4.6, h: 1.0, fontSize: 21, bold: true, fontFace: "+mj-lt" });
  txt(s, [
    { text: "Checking the numbers showed the PCA9685 rounds pulses to about 5 µs, so the code was right and the test was too strict.", options: { breakLine: true } },
    { text: "Rule: nothing is committed until a test, a render or the hardware agrees.", options: { bold: true, color: C.accent1 } },
  ], { x: 7.5, y: 3.6, w: 4.8, h: 2.5, fontSize: 15, color: C.background2, paraSpaceAfter: 12 });
  s.addNotes("The workflow: voice prompts, a plan from one model, implementation by another, review by a third (Codex), verification with the simulator, mock tests and renders. The example: a failing pulse test that was the driver's 5 microsecond resolution, not a bug.");

  // ---------- 10. Hardest problem (animated)
  pres.addSection({ title: "Retrospective" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("Hardest problem: legs hitting legs", { placeholder: "title" });
  card(s, 5.35, 1.5, 7.38, 5.05, "Animation frame", C.accent6);
  s.addImage({ path: IMG + "sim-collision.gif", x: 5.5, y: 1.62, w: 7.08, h: 4.75, altText: "Animation: the leg simulator turns all four legs through a full crank turn with no collisions", objectName: "Simulator animation" });
  const hard = [
    ["The bite", "Eight legs on a small body swung into each other, so the code needed calibration, zeroing and a guard to keep neighbours apart.", C.accent3],
    ["The fix", "A 3D leg simulator and an optimiser tried linkage shapes until neighbours clear at every crank angle.", C.accent2],
    ["The payoff", "Collisions are now physically impossible, so all that calibration code was deleted.", C.accent1],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.6 + i * 1.65;
    txt(s, hard[i][0], { x: M, y, w: 4.4, h: 0.4, fontSize: 19, bold: true, color: hard[i][2], fontFace: "+mj-lt" });
    txt(s, hard[i][1], { x: M, y: y + 0.42, w: 4.4, h: 1.15, fontSize: 15, color: C.background2 });
  }
  s.addNotes("The animation is the simulator turning the final legs through a full turn: every status tile stays green and collisions read none. Instead of more software guards, the legs were redesigned so they can't touch, and the calibration and collision code was deleted.");

  // ---------- 11. Went well
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("What went well: the camera hat", { placeholder: "title" });
  s.addImage({ path: IMG + "face-glow-fade.png", x: M, y: 1.55, w: 7.2, h: 4.05, altText: "Close-up of the pink hat holding the camera, with the robot's eyes glowing below the brim", objectName: "Hat close-up" });
  txt(s, [
    { text: "It holds the stock camera with no extra parts.", options: { breakLine: true, bold: true, color: C.background1 } },
    { text: "A fork in front and a plate behind clamp the board.", options: { breakLine: true } },
    { text: "The lens hole cones out, so the view clears 90°.", options: { breakLine: true } },
    { text: "Flat base: it glues on and prints without supports.", options: { breakLine: true } },
    { text: "Cables drop straight down a channel through the body." },
  ], { x: 8.2, y: 1.65, w: 4.0, h: 4.2, fontSize: 16, color: C.background2, paraSpaceAfter: 14 });
  s.addNotes("The head is the piece I'm proudest of: it works with the camera I already had, prints flat, and gives a wide view without seeing the hat.");

  // ---------- 12. Roadmap
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("Three more months and a budget", { placeholder: "title" });
  s.addShape(pres.shapes.LINE, { x: M + 0.33, y: 2.38, w: W - 2 * M - 0.66, h: 0, line: { color: C.background2, width: 1, dashType: "dash" }, objectName: "Timeline silk" });
  const road = [
    [fa.FaSyncAlt, HEX.venom, C.accent2, "Month 1", "Know where each leg is", "A sensor on every crank, so the gait stays in step on its own instead of drifting."],
    [gi.GiSpiderEye, HEX.violet, C.accent4, "Month 2", "See what's ahead", "Use the camera and a distance sensor to stop at drops and steer around obstacles."],
    [gi.GiStoneBlock, HEX.amber, C.accent5, "Month 3", "Take it outside", "Stronger servos, a sealed shell and battery level on the page, then a test on real rubble."],
  ];
  const rw = (W - 2 * M - 2 * 0.4) / 3;
  for (let i = 0; i < 3; i++) {
    const x = M + i * (rw + 0.4);
    await eye(s, road[i][0], x, 2.05, road[i][1], "Road " + i);
    txt(s, road[i][3], { x, y: 3.0, w: rw, h: 0.35, fontSize: 14, bold: true, color: road[i][2] });
    txt(s, road[i][4], { x, y: 3.4, w: rw - 0.2, h: 0.5, fontSize: 22, bold: true, fontFace: "+mj-lt" });
    txt(s, road[i][5], { x, y: 4.0, w: rw - 0.3, h: 1.4, fontSize: 15, color: C.background2 });
  }
  s.addNotes("Next: position sensing, because continuous servos drift out of step. Then simple autonomy from the camera, then ruggedising for real terrain.");

  // ---------- 13. Close
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "Cover", sectionTitle: "Close" });
  s.addImage({ path: IMG + "face-portrait-glow-fade.png", x: 6.33, y: 0, w: 7.0, h: 7.5, sizing: { type: "cover", w: 7.0, h: 7.5 }, altText: "The robot's glowing eyes under its pink hat, close up", objectName: "Face render" });
  s.addImage({ data: WEB, x: -0.9, y: 4.9, w: 3.4, h: 3.4, transparency: 85, altText: "", objectName: "Web corner" });
  thread(s, 4.9, 0, 1.25, "Thread");
  s.addImage({ data: HANG, x: 4.55, y: 1.05, w: 0.7, h: 0.7, altText: "", objectName: "Hanging spider" });
  s.addText("Thanks for not stepping on it", { placeholder: "title" });
  s.addText([
    { text: "Questions?", options: { breakLine: true } },
    { text: "github.com/bluetooth47/spider-bot-final-project", options: { fontSize: 14, color: C.accent2 } },
  ], { placeholder: "body", paraSpaceAfter: 10 });
  s.addNotes("Point to the repo: firmware, CAD, printable parts, the leg simulator and full deploy steps.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
