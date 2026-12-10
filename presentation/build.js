// Spider Bot showcase deck, v2: dark spider theme, glowing renders, simulator animation.
// Build: NODE_PATH=<folder with pptxgenjs, react, react-dom, react-icons, sharp> node build.js
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const { roadmapSpider } = require("./roadmap-spiders.js");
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
  s.addNotes("Open with the robot, not code. One line: an eight-legged robot that streams video and walks where wheels get stuck. Then the problem, then the live demo.");

  // ---------- 2. Problem
  pres.addSection({ title: "Problem" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Problem" });
  s.addText("Problem and solution", { placeholder: "title" });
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
  s.addNotes("Rescuers end up scouting dangerous ground themselves. Wheels and treads get stuck. Legs can step. Eight legs, a camera, and a web page served by the robot itself.\n\nThen go straight to the live demo. Join the Wi-Fi network SPIDER-BOT and open 192.168.4.1. Both sliders up walks forward, opposite ways spins it, let go and it freezes (700 ms deadman). Finish on 192.168.4.1/log, the diary it writes to its own flash.");

  // ---------- 4. Hardware
  pres.addSection({ title: "Architecture" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Architecture" });
  s.addText("What's under the hat", { placeholder: "title" });
  card(s, 5.05, 1.5, 7.68, 5.0, "Wiring card");
  s.addImage({ path: IMG + "wiring-dark.png", x: 5.2, y: 1.62, w: 7.38, h: 4.7, altText: "Wiring diagram: PiSugar battery, XIAO ESP32-S3, PCA9685 servo driver and eight servos", objectName: "Wiring diagram" });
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
  s.addText("The code process", { placeholder: "title" });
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

  // ---------- 7. Designing the legs
  pres.addSection({ title: "The legs" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "The legs" });
  s.addText("Designing the legs", { placeholder: "title" });
  const design = [
    ["design-servobar.png", "One motor per leg", "Each leg is a six-bar linkage. One 360° servo turns a crank, and the bars turn that spin into a step.", "Servo bar with eight six-bar legs", C.accent2],
    ["design-leg-sim.png", "Simulate it", "A browser simulator draws every bar and traces the foot's path through a full turn.", "Leg simulator showing four legs and their foot paths", C.accent4],
    ["design-legs-final.png", "Model, print, test", "The final bar lengths drove FreeCAD parts from one parameter sheet, then printed and fit-tested.", "Latest render of the robot with its pink camera hat", C.accent1],
  ];
  const dw = (W - 2 * M - 2 * 0.3) / 3, iw = dw - 0.24, ih = iw / 1.5;
  for (let i = 0; i < design.length; i++) {
    const x = M + i * (dw + 0.3), d = design[i];
    card(s, x, 1.55, dw, 4.95, "Design card " + i);
    if (d[0]) {
      s.addImage({ path: IMG + d[0], x: x + 0.12, y: 1.67, w: iw, h: ih, altText: d[3], objectName: "Design image " + i });
    } else {
      s.addShape(pres.shapes.RECTANGLE, { x: x + 0.12, y: 1.67, w: iw, h: ih, fill: { color: C.accent6 }, line: { type: "none" }, objectName: "Design stat box" });
      txt(s, "31,201", { x: x + 0.12, y: 1.85, w: iw, h: 0.85, fontSize: 40, bold: true, color: d[4], align: "center", fontFace: "+mj-lt" });
      txt(s, [{ text: "random designs tried,", options: { breakLine: true } }, { text: "only 11 worked" }], { x: x + 0.12, y: 2.7, w: iw, h: 0.6, fontSize: 13, color: C.background2, align: "center" });
    }
    txt(s, "0" + (i + 1), { x: x + 0.25, y: 4.2, w: 1, h: 0.4, fontSize: 18, bold: true, color: d[4], fontFace: "+mj-lt" });
    txt(s, d[1], { x: x + 0.25, y: 4.6, w: dw - 0.4, h: 0.4, fontSize: 17, bold: true });
    txt(s, d[2], { x: x + 0.25, y: 5.1, w: dw - 0.5, h: 1.3, fontSize: 14, color: C.background2 });
  }
  s.addNotes("How a leg was designed. One continuous servo per leg turns a crank; a six-bar linkage turns that rotation into a stepping foot. I built a browser simulator to see every bar and the foot path over a full turn. Finding bar lengths that actually work is the next slide. Those lengths went into FreeCAD through one parameter spreadsheet, then print, fit-test and repeat. The whole robot went through 46 design mock-ups.");

  // ---------- 9. How AI found the legs
  s = pres.addSlide({ masterName: "Web", sectionTitle: "The legs" });
  s.addText("How AI found the legs", { placeholder: "title" });
  const ai = [
    [fa.FaDice, HEX.venom, "Generate", "AI wrote a generator that built 31,201 random six-bar legs and turned each one through a full crank turn, in eight separate batches."],
    [fa.FaSearch, HEX.amber, "Find the rules", "It compared the legs that worked with the ones that jammed and kept only rules with zero exceptions in every batch: six hard rules, then seven more for good legs."],
    [fa.FaChartLine, HEX.violet, "Optimise", "A Python optimiser searched the bar lengths for the foot path I wanted, skipping anything that breaks a rule, and re-checked the winner at 720 positions."],
  ];
  for (let i = 0; i < ai.length; i++) {
    const y = 1.65 + i * 1.6;
    await eye(s, ai[i][0], M, y, ai[i][1], "AI " + i);
    txt(s, ai[i][2], { x: M + 0.95, y: y - 0.02, w: 5.2, h: 0.4, fontSize: 19, bold: true, fontFace: "+mj-lt" });
    txt(s, ai[i][3], { x: M + 0.95, y: y + 0.38, w: 5.2, h: 1.05, fontSize: 14, color: C.background2 });
  }
  card(s, 7.1, 1.65, 5.63, 4.65, "Example card", C.accent6);
  s.addImage({ data: COBWEB, x: 11.3, y: 1.65, w: 1.43, h: 1.43, transparency: 85, altText: "", objectName: "Card web" });
  txt(s, "A RULE WITH NO EXCEPTIONS", { x: 7.5, y: 1.95, w: 4.8, h: 0.4, fontSize: 13, bold: true, color: C.accent2, charSpacing: 2 });
  txt(s, "In each loop of bars, the longest must be shorter than the other three put together", { x: 7.5, y: 2.35, w: 4.8, h: 1.3, fontSize: 20, bold: true, fontFace: "+mj-lt" });
  txt(s, [
    { text: "5,210 random legs broke it. Not one of them could even be assembled.", options: { breakLine: true } },
    { text: "Only 11 of the 31,201 random legs passed every rule. Screening with the rules made good legs about 3.5 times as common, without losing any.", options: { bold: true, color: C.accent1 } },
  ], { x: 7.5, y: 3.85, w: 4.8, h: 2.3, fontSize: 15, color: C.background2, paraSpaceAfter: 12 });
  s.addNotes("This is the part of the AI work I'm proudest of. Instead of guessing leg shapes, I had the AI generate 31,201 random six-bar legs and simulate each through a full turn, in eight independent batches. Then it mined the results for rules: comparisons between bar lengths that no working leg ever broke. Example: in the loop of bars 6-7-9-8, the longest bar must be shorter than the other three together; 5,210 random legs broke that and none assembled. Three rounds of mining gave six hard rules (the leg simulator now enforces them live and won't let you break one) and seven more that separate good legs from merely working ones. Only 11 of 31,201 random legs passed everything, so random search was hopeless; the optimiser searches bar lengths against a target foot path, skips anything that breaks a rule, and re-checks the best result at 720 positions.");

  // ---------- 10. Hardest problem (animated)
  s = pres.addSlide({ masterName: "Web", sectionTitle: "The legs" });
  s.addText("Hardest problem: legs hitting legs", { placeholder: "title" });
  card(s, 5.35, 1.5, 7.38, 5.05, "Animation frame", C.accent6);
  s.addImage({ path: IMG + "sim-collision.gif", x: 5.5, y: 1.62, w: 7.08, h: 4.75, altText: "Animation: the leg simulator turns all four legs through a full crank turn with no collisions", objectName: "Simulator animation" });
  const hard = [
    ["The bite", "Eight legs on a small body swung into each other, so the code needed calibration, zeroing and a guard to keep neighbours apart.", C.accent3],
    ["The fix", "The rules and the optimiser gave leg shapes whose neighbours clear each other at every crank angle.", C.accent2],
    ["The payoff", "Collisions are now physically impossible, so all that calibration code was deleted.", C.accent1],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.6 + i * 1.65;
    txt(s, hard[i][0], { x: M, y, w: 4.4, h: 0.4, fontSize: 19, bold: true, color: hard[i][2], fontFace: "+mj-lt" });
    txt(s, hard[i][1], { x: M, y: y + 0.42, w: 4.4, h: 1.15, fontSize: 15, color: C.background2 });
  }
  s.addNotes("The animation is the simulator turning the final legs through a full turn: every status tile stays green and collisions read none. Instead of more software guards, the legs were redesigned so they can't touch, and the calibration and collision code was deleted.");

  // ---------- 8. Things that bit us
  pres.addSection({ title: "Retrospective" });
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("Things that bit us along the way", { placeholder: "title" });
  const bites = [
    [gi.GiSpiderEye, HEX.pink, "The camera wouldn't fit", "Six head designs later, the hat itself became the camera holder."],
    [fa.FaSyncAlt, HEX.venom, "360° servos don't know where they are", "Went speed-only: legs are set by hand with jog arrows, no zeroing."],
    [fa.FaSdCard, HEX.amber, "SD card too slow for video", "Custom MicroPython build: writes went from 0.3 to 2 MB/s."],
    [gi.GiSnowflake1, HEX.violet, "FreeCAD kept freezing", "Traced to the accessibility bus; heavy CAD now runs headless with a memory cap."],
  ];
  const bw = (W - 2 * M - 0.3) / 2, bh = 2.25;
  for (let i = 0; i < bites.length; i++) {
    const x = M + (i % 2) * (bw + 0.3), y = 1.6 + Math.floor(i / 2) * (bh + 0.3);
    card(s, x, y, bw, bh, "Bite card " + i);
    s.addImage({ data: await icon(bites[i][0], bites[i][1]), x: x + 0.3, y: y + 0.3, w: 0.45, h: 0.45, altText: "", objectName: "Bite icon " + i });
    txt(s, bites[i][2], { x: x + 0.95, y: y + 0.28, w: bw - 1.2, h: 0.75, fontSize: 16, bold: true, valign: "top" });
    txt(s, bites[i][3], { x: x + 0.3, y: y + 1.1, w: bw - 0.6, h: 1.0, fontSize: 14, color: C.background2 });
  }
  s.addNotes("Optional slide: the smaller problems and how each was solved. Skip it if time is short.");

  // ---------- 11. Went well
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("What went well: the camera hat", { placeholder: "title" });
  const pw = (W - 2 * M - 0.3) / 2, ph = pw * 9 / 16;
  [["face-glow.png", "The finished hat: pink, with the camera lens in its band and the robot's eyes glowing below the brim"],
   ["hat-exploded.png", "Exploded view: the hat lifted off its base, showing the camera held inside and the board below"]].forEach((pic, i) => {
    s.addImage({ path: IMG + pic[0], x: M + i * (pw + 0.3), y: 1.5, w: pw, h: ph, altText: pic[1], objectName: "Hat picture " + i });
  });
  const hat = [
    [gi.GiSpiderEye, HEX.pink, "Stock camera", "Holds Seeed's own camera with no extra parts"],
    [fa.FaEye, HEX.venom, "90° view", "The lens hole cones out, so the brim stays out of shot"],
    [fa.FaPuzzlePiece, HEX.amber, "Two printed parts", "The hat slides onto a base that prints flat"],
    [fa.FaLevelDownAlt, HEX.violet, "Clean cabling", "Cables drop through the floor into the body"],
  ];
  const hw = (W - 2 * M - 3 * 0.3) / 4, hy = 1.5 + ph + 0.25;
  for (let i = 0; i < hat.length; i++) {
    const x = M + i * (hw + 0.3);
    card(s, x, hy, hw, 6.55 - hy, "Hat card " + i);
    s.addImage({ data: await icon(hat[i][0], hat[i][1]), x: x + 0.22, y: hy + 0.22, w: 0.4, h: 0.4, altText: "", objectName: "Hat icon " + i });
    txt(s, hat[i][2], { x: x + 0.75, y: hy + 0.2, w: hw - 0.9, h: 0.4, fontSize: 15, bold: true, valign: "middle" });
    txt(s, hat[i][3], { x: x + 0.22, y: hy + 0.72, w: hw - 0.44, h: 6.55 - hy - 0.85, fontSize: 13, color: C.background2 });
  }
  s.addNotes("The head is the piece I'm proudest of. It holds the camera I already had with no extra parts: a fork in front and a plate behind clamp it. The lens hole cones out so the view clears 90 degrees without seeing the brim. It's two printed parts: the base prints flat and glues on, and the hat slides onto it. The camera and LED cables drop straight down through the floor into the body.");

  // ---------- 12. Roadmap
  s = pres.addSlide({ masterName: "Web", sectionTitle: "Retrospective" });
  s.addText("Three more months and a budget", { placeholder: "title" });
  s.addShape(pres.shapes.LINE, { x: M + 0.33, y: 1.93, w: W - 2 * M - 0.66, h: 0, line: { color: C.background2, width: 1, dashType: "dash" }, objectName: "Timeline silk" });
  const road = [
    [fa.FaSyncAlt, HEX.venom, C.accent2, "Month 1", "Know where each leg is", "A sensor on every crank, so the gait stays in step on its own instead of drifting."],
    [gi.GiSpiderEye, HEX.violet, C.accent4, "Month 2", "See what's ahead", "Use the camera and a distance sensor to stop at drops and steer around obstacles."],
    [gi.GiStoneBlock, HEX.amber, C.accent5, "Month 3", "Take it outside", "Stronger servos, a sealed shell and battery level on the page, then a test on real rubble."],
  ];
  const rw = (W - 2 * M - 2 * 0.4) / 3;
  for (let i = 0; i < 3; i++) {
    const x = M + i * (rw + 0.4);
    await eye(s, road[i][0], x, 1.6, road[i][1], "Road " + i);
    txt(s, road[i][3], { x, y: 2.45, w: rw, h: 0.35, fontSize: 14, bold: true, color: road[i][2] });
    txt(s, road[i][4], { x, y: 2.8, w: rw - 0.2, h: 0.5, fontSize: 22, bold: true, fontFace: "+mj-lt" });
    txt(s, road[i][5], { x, y: 3.35, w: rw - 0.3, h: 1.2, fontSize: 15, color: C.background2 });
    s.addImage({ data: await roadmapSpider(i, HEX), x: x - 0.15, y: 4.45, w: rw + 0.3, h: (rw + 0.3) / 2, altText: ["A basic stick spider with a glowing sensor on every joint", "A spider with a head, a glowing camera eye and a sensor beam", "An armoured spider with jointed legs, an antenna and a battery gauge, standing on rubble"][i], objectName: "Roadmap spider " + i });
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
