# Spider robot CAD — running notes

Running note sheet for the 3D-printed body and head. Update it as decisions are made;
read it first after a context compaction.

## Golden rule

**It is 3D printed.** Keep printing in mind in every model: real thickness on every
surface (no paper-thin brims), walls thick enough for FDM, a sensible print orientation.
Supports are fine (user, 2026-12-07); avoiding them is nice, not required.

## How we work

- Mock-ups before builds. 2D mock-ups first; no 3D modelling of the head until the user
  approves the 2D.
- Ask about looks and dimensions rather than guessing. Give letters to unknown dimensions.
- Show mock-ups full screen on the rightmost monitor (DP-5), always with a top-corner
  view: `bash ~/Projects/spider-bot/docs/show-mockup.sh /home/null/Projects/spider-bot/renders/<file>.png`
  (absolute paths only).
- Use helper agents for web research, finding reference pictures and basic tasks.
- Codex reviews the work (medium effort, sub-agents off, diff/content in the prompt,
  read-only sandbox; see memory note codex-review-flags).
- Keep this sheet current; compact when context gets high.

## Tools

- FreeCAD 1.1.4 with neka-nat freecad-mcp (RPC 127.0.0.1:9875, trusted mode).
- Blender 5.3 headless (`/usr/bin/blender`), for renders only so far.
- SVG mock-ups in Python, rendered with `rsvg-convert`; scripts in /tmp/spoide-mockup/.

## Centre body — DONE

- File `~/Projects/spider-bot/cad/spoide_center_body.FCStd`; print `~/Projects/spider-bot/print/spoide_center_joined_v3.stl` (latest:
  teardrop screw holes, arched cable channel, domed top). Valid solid, 61.5 × 45.5 × 43.
- 2026-12-07: test print of v2 fit the servos perfectly; screw holes were too big, so
  v3 has Ø1.75 screw holes (teardrop squares 0.875 to match). v2's were Ø2.5.
- Two halves bottom to bottom, four MG90S per side, 2.5 mm gaps, flanges flush.
  The cable channel is the print bottom.
- Print coordinates: X 0–61.5 (front is +X), Y 0–45.5, Z 0–43 (top of dome).
- MG90S reference: body 12.25 × 23 × 17.5, flange 2.5 thick and 33 across, flange holes Ø2.5 (screw holes in the part are Ø1.75),
  A 4.5, B 12, C 4.5, D 6, E 5, F 3.5, G 5.5, total height 32.5.
- Still to do: a cover plate for the cable channel; the abdomen with the servo driver board.

## Electronics in the head

- Seeed XIAO ESP32-S3 Sense. Seeed's official STEP is in `~/Projects/xiao-cam/cad/xiao_esp32s3_sense.FCStd`
  (modify Seeed's own file). Boards 21 × 17.8; the stack is about 14 tall.
- Camera bent upright on its ribbon: 1.5 mm flat from the connector edge, then straight up;
  camera treated as an 8.5 mm block, lens facing forward. User confirmed.
- CORRECTION (user, 2026-12-07): the microSD slot is RIGHT ABOVE the USB-C, same end. My reading
  of Seeed's model (opposite ends) was wrong: nested App::Part placements, don't trust those bboxes.
- Only power and I2C go to the ESP32. Servo cables go back to the abdomen, where the
  servo driver board will be.
- Sticker antenna: size and placement still unknown.

## Head requirements (user)

- Jumping spider look: round, organic, reads as a spider to anyone ("not Tinkercad").
- A short neck, roughly in proportion.
- Pedipalps sculpted on, not posable.
- Two 5 mm red LEDs as the eyes.
- ESP32 inside the head; the camera inside the hat, sticking out the front of the hat.
- Hat off gives access to the SD card.
- The hat is a pink cowboy hat: one piece of rolled felt, molded into shape.
- **The user is writing a new prompt on how to model the head. Wait for it.**

## Proportions (user, 2026-12-07) — IMPORTANT

- **The head must be significantly larger.** Every head so far (≈38 wide) was far too
  small. The robot is big: the centre body alone is 61.5 × 45.5 × 43, and the abdomen
  (not designed yet) will be large too. Size the head against those, not against the board.
- **The head sits right up against the centre body.** In real spiders the cephalothorax
  and the leg-bearing part are one piece with almost no gap; our heads on a "neck" or
  waist looked detached. The waist (pedicel) belongs between the body and the ABDOMEN,
  not between the head and the body.

## Next up (in order)

1. DONE 2026-12-07: reference boards in ~/Projects/spider-bot/renders/board/ (board1_faces,
   board2_side_top, board3_anatomy); sources in references/{faces,profiles,anatomy} with MANIFEST.md
   (anatomy has no manifest: copied from the agent's download folder after it was cut off).
2. Then: renders of ways to make the centre body less blocky (user asked; after the board).
3. Head: wait for the user's new modelling prompt.

## One-piece cephalothorax (mock-up 19, 2026-12-07)

- Head and centre body are ONE part (user agreed: spiders have no neck). The servo block
  stays untouched inside; the new shape is shell added around it.
- Servo facts that limit the shape: servos lie on their sides, shafts point straight out
  ±Y at Z≈13.5, servo X starts 2.5/17.25/32/46.75 (12.25 wide). Beyond each wall: case 4.5,
  tower Ø12 4.5, shaft 3.5 (12.5 total). The pockets fill X 2.5–59, so the block cannot be
  cut into; less blocky = added shell (head in front, carapace + rim on top, taper behind).
- A carapace rim may overhang the walls ~4 mm over the servo cases: horns/legs are ≥9 mm out.
- Mock-up 19: option A smooth shield (107 × 49 × 54), option B big head with a step behind
  the eyes (110 × 54 × 58). Waiting on: A or B, rim size, abdomen size and joint.
- VERDICT on mock-up 19: "a loaf of bread" (a loaf spider). Rounded box + domed top = bread.
  Also the face sat too far forward of the body, so the head looked stuck on.
- User's new idea (2026-12-07): don't bend the camera 90°; leave it flat on the board, stand the
  board stack upright against the FRONT of the servo block, so the head is a thin unit slapped on
  the front. Smaller head volume, protrudes less, legs can overlap it.
- DECIDED 2026-12-07: **the whole brain goes in the hat.** XIAO stack upright, camera left flat
  on it (no 90° bend), lens out the hat front. Hat off: camera still in the hat, SD card right
  behind the camera, USB-C right there for flashing. The lower half of the stack will poke down
  into the head; fine, deal with it. Keep the pink hat: it lets the head stick out much less.
- Head: spider-like, NOT necessarily big or wide (that was over-read from "larger").
  No loaf. User likes the Brazilian jewel tarantula (Pterinopelma sazimai) as a form reference.
- Proportions (user, 2026-12-07): the cephalothorax (the 'sternum' part) is SMALL on a real spider;
  the LEGS and the ABDOMEN are the big parts. Maximise those in mock-ups.
- Abdomen holds the battery, roughly 65 × 65 × 16–17 mm (rough; exact when we design the abdomen),
  plus the servo driver board: 25.5 × 62.2, mostly ≤3 thick, but one big capacitor makes it 15 thick
  there (no tolerances included). Capacitor may be desoldered and moved out on wires if needed.
  Make the abdomen large.
- Abdomen gets a bright pink hourglass ON TOP, matching the hat. Printed as a separate pink part
  inlaid into the abdomen (no multi-colour print). Hat is also its own pink print.
- Legs: a four-bar linkage with another two bars attached (see the Linkage sketch in
  ~/Projects/spider-bot/cad/spoide.FCStd). Legs are a big visual component.
- Mock-up 20 (2026-12-07): tarantula style. Low oval cap (75 × 65, rim Z 38.5, top 47, 9.75 max
  overhang) on the unchanged block, fangs + palps over the block front, brain upright in the hat
  (USB-C/SD end down), hat felt 1.8 thick, abdomen egg 88 × 74 × 58 on a Ø15 waist, pink hourglass
  on top. Tarantula refs in references/tarantula/ (best: tara_10, tara_05, form_03, jewel_01).
- VERDICT on mock-up 20: passed the loaf test (not bread). Problems: the cap reads as a dinner plate
  slapped on top, and it CAN'T be there: the top link of each leg's 4-bar(+2) linkage connects to the
  TOP of the body. Still looks Tinkercad-ish; the face needs work. Direction is right.
- NEXT: the legs. User's description (2026-12-07):
  - ONE servo per leg (8 legs, 8 servos). The servo horn is a CRANK: its pin is offset from the
    shaft, so it goes round in a circle (continuous servos, see spider-bot-state).
  - Link 1 = the body (ground). Link 2 = the horn/crank (bottom, on the servo). Link 3 = the
    top link, pivoting on the BODY TOP (so nothing like a dinner plate may cover the top edge).
    Link 4 = the coupler joining the crank pin to the top link. Then two more bars (later).
  - Lengths unknown: we need a linkage SIMULATOR to tune every length and watch the motion.
  - User wants mock-ups/drawings of this first, to confirm understanding.
  - Correction after mock-up 21: the horn counts as a bar, and ANOTHER bar runs from the horn's end
    to the blue bar. Mock-up 22 letters everything (my reading, to be corrected by letter):
    A body, B top link (joint 2 on body top), C bottom link (joint 3, pivot GUESSED), D blue bar
    (joins B and C ends, joints 6/7), E horn (joint 1 = shaft), F horn end -> D (joints 4/5).
  - Corrected (user): C does not exist. F joins D at joint 7 (not 5). B is carried on past 6 to a
    new joint 8; F is carried on past 7 to a new joint 9; G = the actual leg, joined at 8 and 9,
    reaching the ground. Six bars (A body, B 2-6-8, D 6-7, E 1-4, F 4-7-9, G 8-9-foot), seven joints,
    1 DOF. Mock-up 23. Solver: docs/mockup-scripts/legsolve.py (Newton, full-turn check).
    Placeholder lengths in leg_params.json from a random search (first guess locked at 52°).
    Bars B and F BEND at joints 6 and 7 (user); bend angles must be simulator controls.
    E (horn) has a fixed MAXIMUM length so neighbouring servos' horns never collide.
    E MEASURED from the user's first Linkage sketch (Sketch002 in ~/Projects/spider-bot/cad/spoide.FCStd): shaft centre to
    the arm-end pivot = 6.68 mm (6.6798), identical on all four servos, arm at 45°; pivot boss r 2.5,
    hole Ø3; horn disc r 4.18. DECIDED: E = 6.5 (clearance), and joint 2 sits DIRECTLY ABOVE joint 1
    (p2x = 0, p2z 29 placeholder). Simulator updated; still turns fully (stride 46.7, lift 23.5).
  - SIMULATOR: ~/Projects/spider-bot/sim/leg-sim.html (single page, open in a browser). Sliders for E
    (clamped to an editable max, default 7.0), joint 2 position, B26/B68, D, F47/F79, G, G→foot,
    bends at 6, 7 and 9; live foot path, stride, lift, % on the ground, full-turn/jam check,
    assembly-branch switch, body + servo outline, copy/load settings JSON, localStorage, and a
    turning-direction button (clockwise/anticlockwise, remembered). Answer given: ~3.3e18 settings at
    1 mm/1° steps, ~27% turn fully; with all rules maybe ~1 in a million.
  - Leg design rules so far (user, 2026-12-07): B26 = F47; bends free (B/F bends need not match), but
    joint 6 must be a PEAK (knee pointing up, spider-like); no bars may cross at any point in the turn
    except E with F (dashed body line A excluded: F crosses it in almost every design); the foot loop
    must not cross itself and must have no sharp point (min radius 3 mm used); flat ground contact wanted.
    Search scripts: /tmp/flat*.py + /tmp/spoide-mockup/legsim.py (Python twin of the simulator).
    Presets in ~/Projects/spider-bot/sim/presets-*.json. With all rules, best found: stride 36, lift 25,
    flat only ~11 mm. Roundness rule is the main limiter; offered to relax to 1.5 mm.
  - PLAN (saved, not started, user 2026-12-07): build a proper optimiser instead of random search:
    target foot-path shape -> per-slider sensitivity map -> real optimiser. A separate agent is writing
    the build plan to ~/Projects/spider-bot/sim/OPTIMIZER-PLAN.md (DONE: scipy differential evolution +
    local polish, target.json, ~5-10 min runs; needs a small venv or stdlib-only — user to decide).
    Rule-check helpers copied from /tmp into sim/ (flat2-5.py). Addendum: find never-works rules
    (geometry bounds on the 2-6-7-4 loop + rules mined from logged failures).
    Codex reviewed the plan (sim/OPTIMIZER-PLAN-codex-review.md): score ONE continuous stance; fix
    "distance >= 0" crossing check and closure check (joint 8 only); geometry rules correct (use
    |p2z-E|), add loops 2-8-9-4 and 6-7-9-8; add torque/transmission-angle, traction, neighbour and
    tolerance checks, print+load-test one leg; benchmark DE against simple perturbation of presets first.
    USER DECISION: a SPRING goes between joints 7 and 9 (F79 compliant), so whenever the foot is low it
    is pressed to the ground and counts as stance; codex point 1 (one continuous stance) is set aside.
    The flatness tolerance = the spring travel = 5 mm (user). Watch-out: a foot loop
    that dips low twice per turn would tap the ground twice (still supports, may scuff).
    RULE (user): the angle 6-8-9 (at joint 8) must never go over 180° — the knee at 8 must not flip
    through straight. Measured on one consistent side; the simulator status line now checks it.
  - BUILDING the optimiser (started 2026-12-07, by a helper agent): venv at sim/.venv (numpy, scipy),
    legcore.py + optimise.py, target.json (FLAT_TOL 5 mm = spring travel, user 2026-12-07), output
    presets.js + a presets dropdown in leg-sim.html, failure log CSV for never-works rules. Then Codex review. User is still trying ideas by hand.
  - Optimal foot path (my proposal, for the user to confirm): a "D" lying on its flat side
    (a long oval/banana is acceptable to the user):
      * stance (foot on the ground) = straight, level bottom for >= 55-60% of the turn, so 8 legs can
        run as two alternating groups of 4 with overlap: always >= 4 feet down;
      * constant foot speed along the stance (all servos turn at about the same speed; uneven stance
        speed makes legs fight and scuff);
      * swing = quick rounded arch back over the top, lift ~15-20 mm, no sharp points;
      * gentle touch-down and lift-off (tight but rounded corners, little vertical speed at contact);
      * front-to-back symmetric, so reversing the servos walks backwards just as well;
      * stride ~40-50 mm (check neighbouring feet on one side don't collide); feet >= ~35 mm below the
        shaft for body ground clearance (body bottom is 13.5 below the shaft).
    Voice transcription mangles numbers: "0.7" meant joint 7. Confirm joint numbers when unsure.
- Scripts: docs/mockup-scripts/ (renderlib.py + mockup19.py; renderlib is a tiny SVG painter).

## Head attempts — scrapped (do not reuse as a design)

1. FreeCAD concepts (mock-ups 12, 15, 16): "hat is not a hat, head is not a head".
2. Blender superellipse loft (`/tmp/spoide-blender/build_head.py`, `~/Projects/spider-bot/cad/spoide_head.blend`):
   "a strange tube, not a spider".
3. **Mock-up 18 (2026-12-07) — GARBAGE.** A painter's-algorithm SVG render of a lofted
   carapace and a cowboy hat. Verdict: "looks bad". The hat was the better part, but it
   read as two-dimensional, especially the brim, which had no printable thickness.
   File `~/Projects/spider-bot/renders/scrapped/mockup18_GARBAGE.png` is kept only as a record of what not to do.

Lessons:

- Long, rounded lofts read as tubes or sausages.
- A hat brim drawn as a zero-thickness sheet looks flat and cannot print. Give it a real
  felt thickness, a rolled edge and visible volume.
- Head height is tied to the camera: the lens must sit above the hat brim.

## Open questions for the user

- SD access: Seeed's slot is at the end of the board, so the card slides out sideways.
  Flip the board, or use a slot in the shell?
- How does the head join the body (peg and screw, glue, or one piece)?
- Antenna sticker size and placement.
- Head size relative to the body (45.5 wide); smooth or textured surface.
- USB-C access.

## Reference images

- ~/Projects/spider-bot/renders/references/ (copied from /tmp/spider-ref.fFgA): jumping spider photos r2_01–16 (tiles refA.png,
  refB.png) and anatomy references.

### Rule mining (2026-12-07) — 31,201 random designs, 8 independent batches
Scripts /tmp/gen.py, /tmp/mine.py; data /tmp/rules_*.csv. Tested every a<b and a+b<c over the lengths, bend spans and p2z±E.
HARD rules (0% across all batches = never works, safe to prune in the optimiser):
- Loop 6-7-9-8: longest of D, B68, F79, G must be shorter than the other three added (5,210 broke it: none assembled).
- Loop 2-6-7-4, with gap |2-4| ranging p2z−E … p2z+E: if the longest of D, B26, F47, gap is longer than the rest at ANY crank angle, it jams (4,149 cases: 0 full turns). If it holds at no angle it never assembles (1,113: 0).
- Joint 2 closer to the shaft than the horn (p2z < E): 1% turn, 0% clean. p2z < 2E: only 7.5% turn.
Strong tendencies (not absolute): D longer than G + p2z + E → 2% turn. Shorter D than p2z, and Gfoot < p2z, help (≈44% turn vs 33% base).
User's F47 + E < B26 → circle: NOT real (34.3% vs 32.7% turn, 8.2% vs 8.5% clean).
Only 11 of 31,201 random designs met every rule at once: random search is hopeless, the optimiser is needed.

### Rule mining round 2 (2026-12-07) — 37,520 designs that all pass the three hard rules
Scripts /tmp/gen2.py, /tmp/mine2.py; data /tmp/rules2_*.csv. Passing the 3 rules: 70% assemble (was 52%), 47% turn (was 33%), 22 of 37,520 meet everything (was 11 of 31,201).
NEW never-rules (0 exceptions in every one of 8 batches, among legs that turn):
- Knee peak: D + F47 must be longer than p2z + E (3,088 broke it, 0 peaks) and longer than B26 (1,628, 0 peaks).
- No sharp point: G must be shorter than D + p2z + E (707, 0 round), and shorter than p2z + the 2-to-8 span (758, 0).
  D must be shorter than B26 + p2z + E (586, 0 round).
Near-never: F47 shorter than the horn E → 5.6% collision-free (base 25%). p2z under 2E → 28% turn (base 68%).
D longer than G + p2z + E → only 12% assemble.

### Simulator: angles + pairing (2026-12-07)
leg-sim.html now has an "Angles" table: every bar's angle from forward (now, plus its range over a turn) and every joint's inside angle (1-4-7, 2-6-7, 2-6-8, 7-6-8, 4-7-6, 4-7-9, 6-7-9, 6-8-9, 7-9-8, 8-9-foot). A "bar angles on the drawing" checkbox. "Pair two settings": same amount / keep equal / opposite amount, chains allowed, saved in localStorage spiderLegPairs. Backup before the change: /tmp/leg-sim.before-angles.html.

### Optimiser result (2026-12-07)
Built by an agent: legcore.py, optimise.py, verify.py, mine.py, results.json, presets.js (dropdown in sim), evals.csv, README-optimiser.md. Best design passes every hard rule (verified at 720 frames) but duty only 0.34 vs 0.60 target; stride 42, lift 19, reach 123 mm (huge: nothing caps size). Main duty limiter = the 3 mm roundness rule (without it duty 0.85). Next decision for the user: add a reach/size maximum in target.json, and whether to relax roundness. Codex review pending.
Simulator now enforces the six rules: live checklist ("The six rules" box) + status-line count; with "Don't let me break a rule" on (default), a change that would break a rule stops at the edge (bisection) and says which rule. Rules use r = |joint1→joint2| so p2x≠0 still works. Presets/loaded settings may show red; changes then may not make it worse. Backup: /tmp/leg-sim.before-rules.html.
Simulator restyle (design-feng-shui, 2026-12-07): sidebar tabs Shape (bars first) / Rules (badge = broken count) / Angles / View & save; status as tiles; light/dark toggle (localStorage spiderLegTheme, defaults to system); hovering/focusing a slider lights its bar; green 5 mm ground band with the in-band part of the foot path drawn green; "on the ground" now uses 5 mm (spring), was 2 mm. Codex design second opinion taken (/tmp/fs-review.md). Backup: /tmp/leg-sim.before-style.html.
Simulator: drag any joint (2, 4, 6, 7, 8, 9, foot) on the canvas; all other joints stay exactly put (tested: 0.0000 mm drift), the bars/bends touching it are recomputed. Joint 4 turns the horn (snaps to 1°, length capped at Emax). Rule lock applies; pairs are ignored during a drag. Slider changes now keep the current assembly (continuation) instead of jumping branch. Backup: /tmp/leg-sim.before-drag.html.
Simulator locks: 🔒 button per setting (localStorage spiderLegLocks). Locked = input disabled, pairs never move it, and a joint drag is constrained so it keeps its value (one lock: joint slides along the allowed path nearest the pointer; two locks on one joint: it can't move, and says so; horn end: finds the horn length on that angle). Tested: lock drift 0. Backup /tmp/leg-sim.before-locks.html.
Optimiser after Codex fixes: new best score 30.11 (duty 0.335, stride 41.9, lift 18.2, reach 124, wider rule margins) — slightly worse than the old 28.69 design, which still passes every rule (old settings saved in sim/results.json history? no — in this note): {"p2z":44.101496,"B26":15.514568,"F47":15.514568,"B68":48.811409,"bendB":-109.993382,"D":39.037461,"F79":55.825772,"bendF":-178.035374,"G":46.019782,"Gfoot":78.877439}, beta0 0.619182 phi0 1.775702 dir −1.
USER 2026-12-07: a third of the turn on the ground is what they want (not 60%). target.json duty now 0.30–0.40. Wanted shape: a "banana" foot path — exact curve direction to be confirmed.

### Rule mining round 3 (agent, 2026-12-07) — sim/rules3/RESULTS.md
60,702 legs passing rules 1–6 + holdout 26,838. Seven "never a good leg" rules (0 good legs broke them, mining and holdout):
F47+G ≤ B26+p2z+E; F47+G ≤ D+p2z+E; F47+G ≤ D+s28; F79+G ≤ B26+D; G ≤ D+E; G ≤ B26+p2z−2E; B68+F47 ≤ B26+p2z+E.
Theme: G must not be long next to D and B26 (tightens rule 5): legs there can be round OR peak, never both.
Also: Gfoot > p2z+s28 → never round; G > 3·p2z → never peaks. Adding all new rules makes good legs ~3.5× as common, losing none.
Not yet in the simulator (they are "never good", not "never works").
USER 2026-12-07: joint 1 → joint 2 is FIXED at 25 mm (p2x 0, p2z 25). Set in legcore.py BOUNDS and as the sim default; sim migrates once to p2z 25 with p2x/p2z locked. With E (6.5) and p2z both fixed, the leg can't be freely scaled: stride/lift targets set its size.
USER 2026-12-07 new optimiser objective: no lift cap (min 15 soft, ≥10 hard); duty NOT an objective; objective = distance travelled inside the 5 mm band (stride 45–55 assumed, user to confirm); swing/return shape irrelevant → radius + loop-crossing rules only inside the band; nice-to-have: touchdown near the top of the band (smirk, front higher). Sent to the optimiser agent with p2z fixed at 25; it reruns (~10 min).
USER correction: return stroke may be any shape BUT must not cross anything and must have no sharp points → self-crossing + 3 mm radius stay over the whole loop. Band distance: HARD min 30 mm; >40 scores high, >50 extra high, no cap.
Full optimiser run started 2026-12-07 ~21:15 by Theo (quick-run results copied to sim/logs/results-quick-2056.json; log sim/logs/full-run-*.log).
USER 2026-12-07 3D stacking: four legs sit side by side, so the leg can't be fully flat. Plan: offset bars B (joint 2→6) and F (joint 4→7) sideways so their first sections stick out; in top view the 2→6 section steps out about 50–60 mm (user's figure, confirmed when asked "5 or 50–60"). All pins stay parallel, so the in-plane motion is unchanged if the optimised lengths are the in-plane ones. F's offset amount not yet given.
Full optimiser run done 2026-12-07 (400 s, 608k evals, 100/130 pass the 720-frame check): best three all ~60 mm travel in the 5 mm band, lift 32–37, touchdown at the top of the band, duty ~0.20, reach ~140 mm. In results.json / presets.js.
Simulator "Sideways" tab (2026-12-07): sideways step-out per part (E, B26, B68, D, F47, F79, G, Gfoot; localStorage spiderLegOffsets, thickness spiderLegThick), a view from above under the side view (x shared with the side view, outward down), optional neighbouring legs, and a pin-length table. Motion unchanged. Copy/load carry "offsets" and "thick". Backup /tmp/leg-sim.before-topview.html.
Sideways tab redone after mock-up 26 (user: "looks quite good"; wanted pan/tilt/zoom in the 3D view): one depth per JOINT (1,2,4,6,7,8,9,foot; localStorage spiderLegDepth; defaults 2,2,6,52,56,52,56,60), bars straight between joints so diagonal from above. Under the side view: "From above" (own fitted scale; drag a joint up/down to set its depth; double-click fits) and "3D" (orthographic; drag turns/tilts, right/shift-drag pans, scroll zooms, arrows and +/- from the keyboard, Reset view; camera in spiderLeg3d). Bar table: side length, step out, true 3D length. Copy/load carry "depth". Backup /tmp/leg-sim.before-3d.html. Per-part offsets/thickness/pin table removed.
3D view controls now Fusion-style (user asked): middle-drag pans, Shift+middle-drag orbits (turntable, about a target kept at the view centre), scroll zooms toward the pointer, double middle-click fits; left-drag also orbits (touchpad); buttons Home/Side/Top/Front; keys arrows, +/-, F. Middle-drag also pans the side view and the view from above. Tested with Playwright mouse events (pan follows the pointer exactly, zoom keeps the point under the pointer, orbit, fit, top-view joint drag). Backup /tmp/leg-sim.before-fusion.html.
Orbit up/down inverted at the user's request (drag up now tilts to look more from above).
3D view 'mirrored' fix: parts were painted nearest-first (far bars covered near ones, reads inside out); now farthest-first, joints on top of bars, body plate behind when seen from outside and in front from inside. Checked: Side preset puts front to the right and the outer joints nearer the viewer.
Orbit both directions flipped back after the mirror fix (user: controls felt inverted). Pan untouched (follows the pointer).
3D view: green 5 mm ground band box (foot path span ±8 mm, foot depth ±10 mm) with the in-band path drawn green; fit now measures everything as drawn.
USER 2026-12-07 per-leg design: the spider is left/right symmetrical, but legs differ by position, each with its own linkage and foot path. Front legs: a more aggressive, steep incline. Middle legs: propulsion (driving the bot forward). Back legs: not said yet. Means one optimiser target per leg position (body geometry such as joint 2 at 25 mm and the horn cap stays shared).
Simulator: four legs (2026-12-07, user wants per-leg linkages and to see collisions). Picker under the title (1 back, 2, 3, 4 front) picks the leg every control edits; each leg has its own bars, bends, joint depths, assembly and "starts at" timing offset (degrees, relative). "Copy this leg" to one or all others. Other legs drawn faint in the side view and from above, and in the 3D view at their own pose and timing (checkbox "the other three legs", on). Top and 3D views now body-fixed (leg k at servo k). Save tab: "Copy all four" / Load accepts {legs:[...]}. localStorage spiderLegLegs, spiderLegActive; camera key now spiderLeg3d2. Browser-tested: edits stay on their leg, copy, reload. Backup /tmp/leg-sim.before-4legs.html. No automatic collision check (user declined for now).
Per-leg show switches under the picker (LEGS[k].hidden, saved). Hiding the leg being edited removes it (and its ground box) from the view from above and 3D; the side view always draws it.
3D: every shown leg now gets its own green ground box (at that leg's lowest foot point, its foot depth, its servo) and its own foot path; other legs' boxes slightly fainter. For lining the legs up.
Side view: each other shown leg gets its own dashed green box over its own foot path at its own lowest point, labelled 'leg N' (the leg being edited keeps the full-width band).
USER 2026-12-07: the servo's hole is M2.5, not M3. Legs: always M2.5 button head screws. M2.5 is the default for most of the build unless the user says otherwise. Questions for the leg CAD: docs/LEG-CAD-QUESTIONS.md.
USER 2026-12-07: nuts are plain hex nuts pressed into a hex pocket (no heat-set inserts). Assumed standard M2.5 nut 5.0 across flats × 2.0 thick; user can give real dimensions.
USER 2026-12-07: the 7-9 spring is a 3D-printed compliant mechanism, one single PLA part (F79), ~5 mm travel. Watch-out to design for: PLA flexures creep under steady load and fatigue with cycles, so keep strain low (long thin flexure arms).
USER 2026-12-07: the 7-9 compliant spring is a serpentine: squiggles back and forth in a complex S shape, for the best bounce.
USER 2026-12-07: bars at least 5 mm across, aim for 7.5 mm wherever possible (width; thickness along the pins still open). Serpentine spring: mock-ups of it to come.
Mock-up 27 (2026-12-07): front leg (leg 4) diagram with lettered measurements a–k (lengths/bends from the sim), m n p r q y s x t1–t3 v (part sizes; ? = user to give). Script docs/mockup-scripts/mockup27.py, pose from /tmp/legcfg/front-pose.json (lowest-foot frame, horn 236°).
USER 2026-12-07: nut pocket confirmed, q = 5.0 across flats, y = 2.0 deep.
USER 2026-12-07: n (bar thickness along the pins) = 7.5, p (turning-joint hole) = 2.8, r = 2.3 (said as 'r'; with p 2.8 that matches the wall from the hole's edge to the outside: 1.4 + 2.3 = 3.7 ≈ half of 7.5 — confirm whether r means wall or end radius).
USER 2026-12-07: no stacking order. At a joint one bar end is thinned (a tongue) and the other thickened/split (a fork, i.e. a clevis), tongue inside the fork: 'like a single-directional ball and socket, small one goes into the big one'. So parts meeting at a joint share a centre plane; overall thickness n = 7.5. Open: tongue thickness / fork cheek thickness / side gap, and which bar is the fork at each joint.
USER 2026-12-07: fork joint: tongue 5 mm thick, fork cheeks 3.5 mm each. So the fork end is 12 mm across plus play (wider than the 7.5 bar). Play between tongue and cheeks still open.
USER 2026-12-07: play 0.2 mm each side of the tongue. Fork end = 3.5 + 0.2 + 5 + 0.2 + 3.5 = 12.4 mm. s (gap) = 0.2. Screw length x follows from this (the nut sits in a 2 mm pocket in one cheek; a 12 mm M2.5 roughly fits through 12.4 with the head proud), to confirm. Still open: which bar is the fork at each joint.
Mock-up 27 updated: suggested forks/tongues — joint 2 body fork/B tongue; joint 4 F on the horn face; 6,7 D fork both ends; 8,9 G fork both ends; B and F tongue-only parts. Joint cut: 3.5/0.2/5/0.2/3.5 = 12.4, M2.5 button head, nut in a 2 mm pocket in one cheek, screw ~12 (to confirm). Print check pending: centred tongues and fork slots both overhang when printed flat.
USER 2026-12-07: B and F: just model them (angled 3D parts); supports can't be avoided cleanly, and printing them (resin or FDM) is the user's job afterwards. The no-supports rule is relaxed for these leg bars. Plan: flat fork/tongue ends square to the screw at each joint, bar straight between joints in 3D.
USER 2026-12-07: joint 2 = a block on the body (one per leg), flowing into the body design, with a screw hole (and nut pocket) that B screws down onto. Joint 2 may move ~6 mm out from the body if needed. Replaces the 'body is the fork' suggestion at joint 2. Means a change to the body model (spoide_center_body.FCStd).
r settled 2026-12-07: end radius = half the bar width = 3.75 (2.35 wall around the 2.8 hole); not a separate number.
USER 2026-12-07: screws are M2.5 × 12 button head. Through a 12.4 fork the tip stops 0.4 short of the outer face (1.6 of the 2.0 nut engaged); plan: 0.5 mm counterbore for the head so it engages fully.
Horn sketch (the only sketch in ~/Projects/spider-bot/cad/spoide.FCStd, "Sketch", 122 geoms): servo bodies 12.25 × 23 at 14.75 pitch (centres x 6.125, 20.875, 35.625, 50.375), hub r 4.18, pivot boss r 2.5 at 6.68 mm on 45°, pivot hole r 1.5, shaft hole r 1.0; neighbouring horns drawn mirrored, bosses 0.30 mm apart.
Horn clearance computed 2026-12-07 (hull of hub r4.18 + boss r2.5, same plane, same speed): E 6.5 -> neighbours 0° or 45° apart 1.57 mm clear, 90° 0.56, 135–225° OVERLAP (−2.7 mm at 180°; first check reported 0.02 because it could not see overlaps — corrected with a signed polygon distance). E 6.68: 1.39 / 1.39 / 0.31 / −2.8. So 90° is NOT the safest offset (0° is), and any drift toward 180° makes them hit. Phase-proof in one plane needs 2(E + 2.5) < 14.75, i.e. E < 4.9. Suggested fix: alternate horn depths (legs 1, 3 flush; legs 2, 4 outset by a horn thickness + gap) so horns can't touch whatever the timing. USER: F attaches to the horn with a screw, outset "just enough".
Mock-up 28 (2026-12-07): horns. Panel 1 reach circles + worst moment; panel 2 alternate layers fails (leg 1's F sits in horn 2's layer — user's catch); panel 3 raised hub on servos 2 and 4 (hub r ≤ 4.5, legs 2/4 ~7.9 mm farther out with h 2.5 assumed) clears near the pins; F's bar further out still to check.
USER 2026-12-07: servos can't be kept in step ('not a wizard'), so the in-step option is out. Proposed next: raised hubs on servos 2 and 4 (mock-up 28 panel 3); needs the horn thickness; legs 2 and 4 then sit ~8 mm farther out (update their simulator depths and recheck leg-to-leg clearance).
Simulator collision check (2026-12-07, Sideways tab + status tile): every part of every leg against every part of the other legs, in 3D. Bars = capsules of radius bar/2 (7.5), fork knuckles at 6, 7, 8, 9 = rods along the screw as wide as a fork end (12.4), horn = hub r 4.18 + boss r 2.5 outline at its depth slab (thickness 2.5 assumed), optional per-leg post (horn outset, radius 4) also checked. Timing: "any" (all angle pairs every 6°, servos drift; default) or "as set" (timing offsets, every 2°). Lists the worst contact per leg pair with a Show button that holds both legs at that moment and lights the parts red. Sanity: two horns facing in one plane -2.57 mm; with a 10 mm post +7.5. ~0.5 s per run. localStorage spiderLegColl; LEGS[k].post. Backup /tmp/leg-sim.before-collide.html.
First result on the user's legs (any timing): legs 1-2 hit 6.1 mm (F47 vs F47), legs 2-3 hit 7.5 mm (Gfoot vs Gfoot: both feet 50 mm out), legs 3-4 hit 6.1 mm (F47 vs F47).

## 2026-12-07: real sizes in the 3D view, clickable collisions

- Horn thickness 2.5 mm accepted (said aloud).
- Simulator 3D view now draws parts at real size (switch "real part sizes in 3D" on the Sideways tab): bars as 7.5 mm round-ended rods (the collision shape), the horn as a 2.5 mm plate (hub r 4.18, boss r 2.5) on its post, fork knuckles at joints 6–9 as 12.4 mm cylinders along the screw, posts as cylinders.
- Collision list now names every part pair that comes within the margin, grouped by leg pair, at its worst moment. Clicking one holds both legs at those angles, zooms the 3D view onto the contact (red ring), lights the two parts red and fades the other legs. Home zooms back out; Play or the horn angle lets go.
- First run on the current legs (any timing): legs 1–2 and 3–4 have six hits each (F 4→7 against F 4→7, 6.1 mm; horn against horn 2.6 mm; fork at joint 7 against fork at joint 7, 1.9 mm; and smaller ones); legs 2–3 five hits (G 9→foot against G 9→foot, 7.5 mm; F against F 5.8 mm). Legs 1–3, 2–4 and 1–4 are clear (9.0, 9.0 and 23.8 mm).
- Simulator: the 3D view is now the only view, filling the main area. Its Side and Top buttons replace the flat views: on Side, drag a joint to change the lengths; on Top, drag a joint up or down to set how far out it sits (the button lights while snapped). Codex review fixes: horn-to-horn distance checks the whole outline, the zoom lands between the two surfaces, re-running the check lets go of a shown collision.
- Collision search (2026-12-07): layer offsets per leg (0/6/12 and 0/8) and jogs in B and F do not clear the collisions; jogs made F-on-F slightly worse. Servo spacing does: at 25 mm only the middle feet touch (G 9→foot, 2.0 mm, fixable by setting their depths apart); at 30 mm everything clears. Current spacing is 14.75. Each F slants 9–19 mm outward along its length, more than any layer gap, so layers can't separate neighbours.
- Mock-up 29: today's 14.75 servo spacing beside 25 and 30 mm at one scale (body 61.5 → 92.25 mm, +50%, and 107.25 mm, +74%); script mockup-scripts/mockup29.py.
- Minimum servo spacing (any timing, sampled every 6°, current legs): 27 mm as they are (0.05 clear; body 98.25). With leg 3's joints 8, 9 and foot moved 9 mm further out so the middle feet sit apart: 23 mm just clears (0.24 mm; body 86.25, +40%), 24 mm gives about 1 mm (body 89.25, +45%). The limit at 23 is F 4→7 against F 4→7 of the end pairs.
- Decision (said aloud 2026-12-07): servo spacing 25 mm, for a little extra play. Body becomes 92.25 mm long (+50%). The middle feet still touch by 2.0 mm at 25 unless their depths are set apart (moving leg 3's joints 8, 9 and foot 9 mm out gives 1.8 mm clear).
- Done 2026-12-07: simulator set to 25 mm servo spacing (SERVO_PITCH, BODY_L 92.25); collision check on the current legs: only the middle feet touch (legs 2–3). spoide_center_body.FCStd updated: servo cavities, flange pockets, screw holes, teardrops, cable exits and reference servos moved to 25 mm pitch (shafts at x 8.625, 33.625, 58.625, 83.625); block, cable channel and channel arch 92.25 long; the dome (a fixed Bezier shape) stretched 1.5× lengthwise. Backup: ~/Projects/spider-bot/cad/old-versions/spoide_center_body.before-25mm.FCStd.
- 2026-12-07 late: user's new legs read from the simulator: legs 1–2 mirror 4–3; ends out 6/15/20/25/30, middles 6/30/40/50/60. No collisions at 25 mm spacing (closest 2.6). Mock-ups redone: 26 (whole robot, four legs), 27 (front leg, new depths, joint-2 block, 12 mm screw), 29 (new legs, body 45.5 across); 28 marked superseded. 19 and 20 (head and body shells) still drawn on the old 61.5 body.
- 2026-12-07: decided joint 4 at 6.5 out (F clears the 2.5 horn by 0.25) and joint 2 at 6 out on a body block (B's face 2.25 proud); collisions still clear (2.5 mm). Legs go in new ~/Projects/spider-bot/cad/spoide_legs.FCStd (spreadsheet params, one body per part, centre body linked). Order D, G, B, F. Open: joint 4 screw hold in the horn; spring. LEG-CAD-QUESTIONS.md trimmed to those.
- 2026-12-07: joint 4: screw from behind the horn (head toward the body), nut on F's outer face, room for an M2.5 washer: joint 4 now 7 out; nut pocket 3.25 deep there so a 12 mm screw sits flush. Collisions still clear (2.4 mm). Spring: start medium tension, test-print a couple. To check in CAD: horn underside clears the 1.4 mm button head.
- 2026-12-07 final leg settings for CAD (read back from the simulator): joint 2 at 6 and joint 4 at 7 on all legs, nothing else changed; collision-free (closest 2.4 mm). Saved as docs/leg-config/legs-2026-12-07.json.
- 2026-12-08: ~/Projects/spider-bot/cad/spoide_legs.FCStd started: Params spreadsheet (bar, hole, tongue, cheek, play, nut, head, slot, D lengths; Fork and Slot derived) and two PartDesign bodies D_EndLegs (25) and D_MidLegs (24): fork ends at 6 and 7 (cheek blocks 7 long, slot 5.4 to 4.25 past the hole), 2.8 holes, head recess 5.0×0.5 on the -Y cheek, hex nut pocket on the +Y cheek. Found: the simulator never checks a leg against itself. B's arm comes within 23–34° of D at joint 6 and F's within 20–25° of G at joint 9, so a solid fork throat would block them (an arm must stay > 60° off the bar's axis). Proposed: D and G as twin plates (cheeks run full length, open between), plus a same-leg collision check in the simulator. Waiting on the user.
- 2026-12-08: chamfers added to both D parts: 1.0 where the fork cheeks step down to the bar, 0.5 in the slot bottom corners (spreadsheet Chamfer, SlotChamfer; made as 45°-turned boxes on each inside corner so they follow the parameters). Twin-plate question still open.
- 2026-12-08: chamfers doubled (2.0 step, 1.0 slot). Mock-up 30: twin-plate D and G with arm sweeps in each part's frame. Bridge room: D end legs 12.2–21.0 from joint 6 (8.8), D middle 15–19 (4.0), G end 4.0–12.8 from joint 8 (8.8), G middle 4.0–5.8 (1.8). Arms must be 5 thick wherever they pass between cheeks. B-vs-F inside one gap not yet checked.
- 2026-12-08: inside (slot) chamfers back to 0.5. Outside chamfer now = (Fork − Bar)/2 = 2.45 (an expression), so the taper runs flush from the cheek's face to the bar side (user guessed 2.5).

## 2026-12-08 — D rebuilt as twin plates
- D_EndLegs and D_MidLegs in ~/Projects/spider-bot/cad/spoide_legs.FCStd are now twin plates: two 3.5 cheeks, full length, 12.4 across, open 5.4 gap.
- One bridge each, only where no arm sweeps (mock-up 30), 0.5 clear of the sweep: end legs 12.75–20.5 from joint 6, middle legs 15.5–18.5. Params: D_end_b0/b1, D_mid_b0/b1, BridgeClear. Recheck these if the legs change.
- 0.5 chamfers at the four bridge-to-cheek corners. The old outer step chamfers are gone: cheeks now run full length, so there is no step.
- Both valid single solids. Backup of the solid version: ~/Projects/spider-bot/cad/old-versions/spoide_legs.before-twinplate.FCStd.
- Consequence for B and F: they must be 5 thick wherever they pass between cheeks. Thin stretches: B 6→8 13–19 mm, F spring section 18–22 mm. Proposal pending: make B and F 5 thick throughout.
- 2026-12-08, before building G: a 3D sweep (/tmp/cheeksweep.py, frames-final.json) shows every arm cuts into the cheeks if B and F slant straight from their pins. B 2→6 drops 24 mm in depth over 28 (legs 2/3), so it is 3 mm off the joint's layer within the knuckle. Mock-up 30 checked only the gap's layer, so it missed this. Rule: an arm must stay flat at its joint's depth wherever it can overlap the fork part in the side view (the same stretches as the 5 mm-thick ones), and jog only after that.
- That works for D (flat, 6 and 7 at one depth). It cannot work for G as set: joints 8 and 9 differ by 5 (legs 1/4) or 10 (legs 2/3), and the flat stretches B needs at 8 (~7.4) plus F at 9 (~18–22) are longer than G (27–30). Options put to the user: (1) put 8 and 9 at the same depth so G is flat like D and only its foot slants (needs a collision recheck); (2) keep the depths and widen G's gap to cover both layers (fork 17.4 across on legs 1/4, 22.4 on 2/3). Recommended: option 1. Waiting on the user.
- 2026-12-08 USER chose option 1 (flat G). Chosen depths: joints 6, 7, 8 and 9 all at one depth per leg (legs 1/4 at 15, legs 2/3 at 30); feet unchanged (30, 60). The whole 6-7-9-8 loop is then flat, so B 6→8 and F 7→9 need no jog at all. Only B 2→6, F 4→7 and G's foot change depth. Collisions (any timing, sim): clear, closest 2.42, unchanged; 8=9 at 20/40, 22.5/45 and 25/50 were also clear. Same leg, side view: D against G 9.4 between centre lines on legs 2/3 (1.9 clear), B 6→8 against F 7→9 9.2 (1.7 clear). Saved as leg-config/legs-2026-12-08.json; the simulator's own saved legs still have the old 8/9 depths until loaded.
- G built: G_EndLegs and G_MidLegs. Flat twin plate 8→9 (12.4 across, gap 5.4, slot 4.25 past 9), a solid block to 8 past 9 (FootFlat), then a 7.5 bar slanting outward (+Y) to the foot depth (52.5° on legs 1/4, 65° on legs 2/3), round tip as a placeholder foot. Bridge on the end legs only (4.5–12.3 from 8). The middle legs have no room (1.8 mm span), so their cheeks are joined only by the solid section past 9 and the clamped screw at 8. Head recess on −Y, nut on +Y, as D. Both valid single solids.
- Arms in a fork's band must be flat at their joint's depth: B 2→6 for ~9–10 from 6, F 4→7 for ~7 from 7, and G's foot for FootFlat past 9. They jog after that.
- 2026-12-08 B and F built (B_EndLegs, B_MidLegs, F_EndLegs, F_MidLegs), all valid single solids. B 6→8 and F 7→9 are 5 thick, flat at the loop depth. B 6→2 and F 7→4: 5 thick and flat for the arm-in-band length + 1 (B 10.9/10.1, F 8.5/7.9), then a 7.5-thick jog to the body-end depth and a 4.75 flat pad. Jog angles: B 38° (ends) / 61° (middles); F 65° / 82°, which is nearly a Z on the middle legs. B at 2 lies on the block from 2.25 out, head sunk 0.5 in its outer face. F at 4 starts 3.25 out (horn 2.5 + washer 0.5 + 0.25), with the 3.25-deep nut pocket on its outer face. F 7→9 is a straight placeholder until the spring is designed.
- 3D check of B and F against each other, the D and G cheeks and G's foot over a full turn (cad-scripts/bf_check.py): everything clears by the 0.2 play; B never overlaps F in the side view. Not checked against the other legs: the simulator still draws B and F as straight slants, and the jogs carry more depth near 6 and 7.
- B and F are built from numbers by docs/cad-scripts/bf_build.py (run inside FreeCAD; geometry from leg-config/legs-2026-12-08.json and frames-final.json), not bound to the spreadsheet. Rerun it after a change. Legs 3 and 4 need mirror copies of B and F (bends −45); not made yet.
- 2026-12-08 USER questioned tongue-and-cheek for parts that pass each other. Mock-up 31 (mockup31.py): lap joints in three layers, each part a flat 7.5 × 4 bar meeting the next face to face on a sleeve (0.3 running gap; M2.5 × 12, washer, nut clamping the sleeve). B inside, D and G middle, F outside. The user's original depths (8/9 at 20/25, 40/50) fail as laps: slanted bars cross layers, best layering overlaps 2.1 (end) / 3.9 (middle) (cad-scripts/lap_check.py). The flat loop clears: D vs G 1.9, and B vs F never meet. F's arm to joint 4 still needs a step, a steep Z on the middle legs. Waiting on the user's choice. Also: the CAD assembly check of the rebuilt forks (D-mid half bridge, G-mid half bridge, G taper, Z-profile B/F) did not finish; the FreeCAD connection dropped.
- 2026-12-08 USER: a fully flat side looks terrible; wants depth, at least B 2→6 and F 4→7 diagonal; G may stay flat. Mock-up 32 (mockup32.py): lap joints in TWO layers, B and F inside, D and G outside (each joint is one inside part against one outside part). Side-view clearance within a layer: B/F 1.7 (B68 vs F79, middle legs), D/G 1.9; the rest are 5 or more apart. B 2→6 and F 4→7 are straight diagonals after 4 mm pads: B 25° / 51°, F 43° / 71° (end / middle). Loop and G flat at 15 / 30, G's foot out to 30 / 60. Layers sit at c ∓ 2.15. Leg-against-leg not rechecked yet.
- 2026-12-08 USER approved mock-up 32 (two-layer laps). Leg against leg with the real layers (capsule pairs 7.5 × 4 injected into the sim's check, /tmp/pw3d/twolayer.cjs): clear at any timing, closest 2.80 (legs 1–2), 2.86 (3–4); as set 2.85.
- CAD rebuilt as laps (cad-scripts/lap_build.py, run in FreeCAD; backup of the fork version ~/Projects/spider-bot/cad/old-versions/spoide_legs.before-laps.FCStd). Eight bodies: D, G, B, F × EndLegs / MidLegs. Bars 7.5 × 4, sleeve holes 4.1 at every joint, layers at c ∓ 2.15 (B and F inside, D and G outside). B 6→2 is 24° / 50° and F 7→4 is 40° / 71° (end / middle), straight after 4 mm pads, with round elbows (radius = half the thickness). G's foot is flat 5 past 9, then 42° / 59° out to 30 / 60. All valid single solids.
- Real-solid overlap check over a full turn (every 2nd of 121 poses, cad-scripts/assembly_check.py): no overlaps. Every lap at exactly 0.3; B–F 5.1 / 1.7; D–G 7.6 / 1.9.
- Spreadsheet Params still holds the old fork numbers (Fork, Slot, chamfers, bridges); unused by the lap parts. Open: joint 4 stack with a sleeve (horn 2.5, washer, F 4, washer, nut); joint 2 block now meets a 4-thick B (centre 4.25); sleeve source (4 mm brass tube) and the 0.3 running gap at each lap.
- 2026-12-08 Assembly: ~/Projects/spider-bot/cad/spoide_assembly.FCStd (copies of the body, servos, dome and all eight lap legs at t = 0 with phases, side A mirrored; horns and joint-2 blocks are placeholders). Every joint is connected: each lap measures 0.3 in the assembly, F clears the horn by 0.75. Picture: ~/Projects/spider-bot/renders/assembly-laps-iso.png. FOUND: in the body CAD the servo cases stand 9 mm proud of the side wall (case top y 54.5, shaft tip 58, wall 45.5). So with the horn on the shaft, depth 0 (the horn's inner face) is about 9.5 mm out from the wall, not at it as the simulator assumed. The joint-2 block becomes a ~11.75 mm standoff from the wall (placeholder drawn that way). Either recess the servos 9 mm or accept the standoffs; raise with the user.
- 2026-12-08 USER: keep the standoffs (recessing the servos would only push the body out), but make them cleaner and keep them off the servos. Idea: one bar across the tops of all the servos. Built as ServoBar_B and ServoBar_A (mirror) in spoide_center_body.FCStd (cad-scripts/servo_bar.py; backup ~/Projects/spider-bot/cad/old-versions/spoide_center_body.before-servobar.FCStd), also in the assembly. Rail x 0.5–91.75, y 45.5 (wall) to 56.95 (B lies on it 0.3 off), z 35.7 (0.2 over the servo tops) to 42.5. Rounded outer edges and ends. Joint 2 needs a 2.2 pilot through the rail plus a 3.5 × 4 heat-set insert pocket on the outer face. Three tabs between the servos (9 wide, down to z 20) each take an M2.5 into solid body at z 27 (counterbored head).
- Why not the user's exact idea (the leg screw going through the bar into the body): joint 2 sits at z 38.5, 0.5 above the body's top edge (z 38) and under the dome's edge, so there's no wall behind it. The rail holds the pivot screw itself; the tabs hold the rail. Pilot holes in the body at the tab screws are NOT modelled (HalfB is a link to another file).
- Checks: no overlap with servos, body halves or dome. Over a full turn, every leg's B is at its 0.3 lap gap to the rail, F at least 8.25, D and G 16 or more; horns stay below z 22.5 and outside y 55.
- 2026-12-08 USER changed the legs (wider stance). Read from Chrome's localStorage (leveldb on disk): end legs B26 32, B68 30, F47 22, F79 38, G 26, Gfoot 25, bendG ±20; the middle legs are unchanged. Chrome had leg 4 on branch 2 (foot above the shaft); branch 0 mirrors leg 1 correctly. Saved as leg-config/legs-2026-12-08-wide.json (flat loop depths), frames in /tmp/legcfg/frames-wide.json. All four keep the rules (leg 1/4: stride 37.5, lift 52.4, 25% on the ground). Two-layer laps leg against leg: clear, closest 3.16 (any timing). Same leg: all clear.
- USER wants the outer legs styled, like a press-on nail with the point straight down at the foot. Mock-up 33 (mockup33.py): G as A stiletto, B almond, C talon. Joints 8 and 9 and the foot point are kept; the tip tangent is vertical at mid-stance. Clear of D by 13.8 (end) / 1.4 (middle), set by the heel at 8. Suggested a TPU cap for grip and chipping. Waiting on a pick, then remake all legs with the new dimensions and the body shoulder (I recommended raising the top so the rail blends into the body; the user moved on to the legs without deciding).
- 2026-12-08 USER: the legs look too 2D/flat-packed. Wants round, pointy 3D shapes with flair; more depth, especially between 6–8 and 7–9 on the middle legs. Suggested D as the inside of a cheek connection. Asked for 3D versions of mock-up 33.
- Explored: D as the tongue, B and F as forks round it (inner cheek carries the arm to the body, outer cheek the arm to 8/9), and G laps outside B and F at 8/9. A slanted G (8≠9) hits F near 9 (−1.6 / −3.7). A flat but deeper G works: ends 6/7 at 15, 8=9 at 25, foot 35; middles 30 / 45 / 60. Same leg: all clear at the 0.3 gaps (cad-scripts/fork_depth_check.py). Leg against leg: clear at any timing, 3.08 (/tmp/pw3d/forkdepth.cjs, args [25,35,45,60]). Fork bridges where D never sweeps: B at 6 centred −90° from B→8 (D sweeps +23..+94), F at 7 centred +65° from F→9 (D −153..−86).
- Mock-up 34 (mockup34.py): FreeCAD renders (cad-scripts/style3d.py, ~/Projects/spider-bot/cad/spoide_style_study.FCStd) of all three nails on the full spider, with oval arms lofted in upright sections and nails with a flat inner lap face and domed outside. Legs 3/4 are mirrors of 2/1. Not yet checked as solids: the bridges and round shapes. The body is still the box and rail.
- 2026-12-08 USER on mock-up 34: "absolute nightmare fuel, and I am here for it". Loves the spiky, pointy, squiggly 3D look. Keep that direction (menacing, organic) for the body shoulder and the final legs. No nail picked yet.
- 2026-12-08 USER picked the ALMOND nail (strongest for walking on). Asked about thickness: walking load is small (~2–3 N a foot), but a jammed servo can push ~30 N through joint 4, which put ~14 MPa in the thin bends of B and F; the sleeve holes had only 1.7 mm of wall. User approved: arms 7 × 5 mid, joint ends 9 across. User also wants SPIKES DOWN THE BACK (for the body redesign).
- FINAL LEGS built (cad-scripts/legs_final.py on style3d.py; backup ~/Projects/spider-bot/cad/old-versions/spoide_legs.before-final.FCStd). 16 bodies in ~/Projects/spider-bot/cad/spoide_legs.FCStd: D, B, F, G × EndLegs/MidLegs, plus *_Mirror for legs 3 and 4. All valid single solids. D is the tongue (plain rounded bar, 4 thick, knuckles r 4.5). B and F are forks: inner cheek with the arm to the body, outer cheek with the arm to 8/9, and a bridge where D never sweeps. Arms are oval, upright-section lofts, 8 wide at the ends and 7 × 5 mid, 4 thick at the pads, and clamped so they never pass their end joints' lap faces. G is the almond nail: flat lap face trimmed exactly, domed outside, tip straight down at mid-stance. Depths: ends 15 / 25 / foot 35, middles 30 / 45 / foot 60. Sleeve holes 4.1 everywhere.
- Each part is stored in its own frame as a PLACEMENT on the *_Shape feature (transformShape sets a location, not baked geometry). Use <name>_Shape.Shape and compose pl(...).multiply(shape.Placement), as assembly_check.py does.
- Checks: real solids over a full turn (every 2nd of 121 poses): no overlaps, every lap exactly 0.3, B–F ≥ 5.05, D–G ≥ 13.2. Assembly: B to the rail 0.3, F to the horn 0.75 on all four legs. Leg against leg (capsules 9 × 5, /tmp/pw3d/forkdepth-thick.cjs): clear at any timing, closest 2.08 (legs 1–2). The capsules don't model the nail's width or the fork bridges. Render: ~/Projects/spider-bot/renders/final-legs-low-trim.png.
- Next: the body — raise the top / blend the rail into a shoulder, spikes down the back, same menacing organic style.

## Abdomen (2026-12-08)
- Script: cad-scripts/abdomen.py. Body "Abdomen" added to spoide_center_body (backup .before-abdomen) and spoide_assembly.
- Open-top pocket 72 x 62 x 25 (x -8..-80, centred y 22.75, floor z 4.75) so a 70 x 60 x 25 battery fits past the 3 mm corner fillets (checked: zero intrusion). Walls 2, floor 2, lid ledge 2 down x 1.2 wide.
- Pocket starts 8 mm behind the body: leg 1 sweeps to y 57.2 at x 0..-5. A neck (y 2..43.5, z 0..28.75) joins the rear face.
- Cable channel (y 30.5..34.5, z 2.75..7.75) carried through the neck and opens into the pocket floor.
- Tail spike off the back, sweeping up. Leg 1 both sides over a full turn: closest 5.18 (F). Lid not modelled yet.

## Abdomen v2 and the F-to-F leg fix (2026-12-08, overnight)
User asked: round butt (a spider's is), no holes in the pocket floor, wire channel as big as the body's and centred, thicker walls, a lid.
- abdomen.py rewritten. Egg centred x -74, z 13.5: plan is two half-ellipses (front 63, back 66) by half-width 48; side profile a
  superellipse n=3 of half-height 27. Built as one solid of revolution, cut in half and scaled (lofts through shrinking sections
  wobbled into a crater on top and a skirt underneath). Hollow with 4 mm walls; the inner egg's seam is offset, because shared seams
  made the hollowing cut return a negative volume.
- Flat bay floor at z 1. A 70 x 60 x 25 battery and the full 72 x 62 x 25 bay fit with nothing in the way. The floor is closed
  (checked column by column).
- The lid is the dome above z 29, 3 above the battery, with a lip that hangs 3 mm down: 0.3 inside the wall, 1.8 thick.
- Waist (pedicel) from the body's rear face, filleted r 6 into the egg; tail filleted r 3. The waist's belly sits 3 below the body.
- Wire path: the body's own 10 mm pointed arch, centred on y 22.75. It stays open underneath along the waist (as under the body),
  then becomes a closed tunnel with a flat bottom level with the bay floor, entering through the bay's front wall. v2's first
  build trenched the floor and broke through at the bay's front; that is gone.
- Saved as Part::Features Abdomen_Bowl / Abdomen_Lid in spoide_center_body and spoide_assembly. The body file uses the
  assembly's frame (HalfB, ServoBar are in it), so nothing is transformed. Backups: *.before-abdomen2.FCStd.
- Saving a GUI file from freecadcmd drops every colour and visibility (GuiDocument.xml). They were restored in the GUI; don't
  save the assembly headless again.
Leg checks over the cycle (real solids, every 2nd of 121 poses, all four legs incl. the _Mirror bodies):
- Within each leg: no overlaps anywhere. D's laps hold at exactly 0.3; D-G is at least 13.2.
- Neighbouring legs: the end leg's F crank knuckle (joint 4) touched the middle leg's F arm, 1.17 mm3, at the 0/180 phases and
  at any timing (the only clash: legs 1-2 and 3-4, F-F). The middle leg's F climbs steeply out of its crank pad, and with its
  smoothstep profile the slab's underside hung at depth ~6 about 8 mm out, right where the neighbour's knuckle (depth 3.25-7.25)
  reaches when the cranks are 12 apart (their minimum).
- Fix: bar(..., ease="late"): depth = d0 + (d1-d0) x^2.5, flat from joint 7, then a steep drop into the crank pad. Used for the
  middle legs' F inner arm only. Legs rebuilt (backup spoide_legs.before-ffix.FCStd); assembly leg shapes re-posed from the legs
  file at frames 0/60/30/90 (D landed exactly where it was).
Later the same night:
- Lid fixes. The tail's tip rose above the lid split, and so did the waist's top, so both were being cut off with the lid.
  The tail rise is now 11 (zmax 26.85) and the waist top is z 26, so the lid is only the egg's dome (x -137..-14).
- The first lip floated inside the hollow as a separate solid; a collar now ties it into the lid wall.
- Codex review (codex exec, medium effort, read-only, images + abdomen.py; review in /tmp/abd/codex/review.txt).
  Acted on:
  (1) The lid lip followed the egg outward going down, so it was wider than the opening at the split and would jam.
      It is now a straight ring off the opening's outline AT the split (plan_at()), 0.3 clearance, 1.8 thick, with an
      0.8 lead-in. Checked: the lid lowered from 4 mm above to seated touches the bowl at no step; minimum gap 0.5.
  (8) The tail's sections were tilted the wrong way (-ang); they are now +ang, square to the rising path.
  Open, for the user to decide:
  (2) Tipping backwards, see below.
  (3) The waist only touches the body (0.5 mm overlap); there is no fastening yet. The body's rear wall is ~2.5 thick,
      too thin for inserts, so this goes with the body redesign: a keyed flange plus screws either side of the groove.
  (4) Battery strap anchors, the lead exit and standoffs for the servo-driver board are not modelled.
  (5) Print orientation: the bowl wants a small flat underneath and support under the tail; the tail tip is 0.8 across.
  (6) The tunnel mouth is about 7 high at the peak (flat floor); try the real connector through a printed sample.
- Balance estimate. Battery mass unknown (assumed ~250 g); abdomen shell ~140 g printed, at x about -74. The front
  (body, servos, legs) is ~200 g at about x 46. That puts the centre of mass near x -33. Rear feet only touch down at
  x -40..-31, and each one is on the ground ~25% of the time, so it will sit back on its butt or tip when a rear leg
  lifts. Options: move the battery forward, lighten the shell, use a smaller pack, or accept the egg as a skid.

## Abdomen v3 mock-ups (2026-12-08, late)

User asked: abdomen flush against the body (no waist), just big enough for the 70 x 60 x 25 battery
(the driver board fits in that too), no screws or mounts inside (stuff it in, close the lid), lid on
the BOTTOM, blockier is fine, think about printing (front face can be flat), dovetail joint.
- Rear-leg sweep (leg 1, full turn, sim/legcore + legs-2026-12-08-wide.json, branch 0 = the assembly's):
  leg material never comes inside y = -11.9 at x 0, -17 by x -20, -19.6 beyond (mirror on side B).
  A 65-wide abdomen (y -9.75..55.25) clears by >= 3.5 mm from x -6 back; 2.2 at the front corner.
- Common numbers: gap 0.3 to the body's rear face, walls 2, front wall 6, lid 2, bay 71 x 61 x 26;
  outer 79 x 65 x 30 (x -79.3..-0.3). Corner fillets <= 6.5 or the bay corners poke through.
- Looks: A brick (flat top 30), B crowned (low dome to 38.5), C sloped (40 at the front to 30 at the tail).
- Joints: D1 one centre rail (splits across the body-half seam), D2 twin rails one per body half,
  D3 twin tapered (wedges as it drops). Abdomen drops on from above; slots open at the bottom.
- Sheets: renders/abdomen3-looks.png, renders/abdomen3-joints.png. Scratch file /tmp/abd2 (not saved
  to the assembly). Balance estimate: CoM moves from ~x -33 to ~x -7.
- Waiting on: look A/B/C, joint D1/D2/D3, and lid retention (snap tabs or friction lip).
- DECIDED (user): look C (sloped) + D2 twin straight rails (tapered can't be put on) + the lid underneath.
  Inside edges bevelled (user: up to 5; the battery is round and the 70 x 60 x 25 figure is oversized).
BUILT 2026-12-08 (docs/cad-scripts/abdomen3.py, numbers at its top):
- Interior bevel 3.5, not 5: a 5 mm chamfer cuts into an r5-cornered battery. With 3.5 a 69 x 59 x 25
  battery with all edges r5 fits with nothing touching; 70 x 60 touches the lid lip (19 mm3).
- Lid: 2 mm plate in a 0.8 mm recess (the bay walls are its stop) + a press-fit lip 1.0 thick, 3 high,
  0.15 inside the bay walls. No screws. Wire notch 14 x 8 in the front wall under the cable arch.
- Rails 7 -> 10 wide, 3.5 deep, z 2..34; slots 0.2 play, open at the bottom, closed at z 34.3.
  In spoide_center_body the rail is a parametric sketch + Pad ("Rail") on CenterBody, so the mirror
  (HalfA) gets the other one. In the assembly the halves' shapes were fused with the same rails.
- Checks: everything valid, one solid each; no overlap bowl/halves/rails/lid; walls >= 2.0 (sampled);
  rear legs clear (full-turn sweep, see above). Note the body's rear face is at x -0.06, so the real gap is 0.24. (Corrected 2026-12-09, Fable review: measured bowl to body 0.300.)
- Saved from the GUI: spoide_assembly, spoide_center_body (backups *.before-abdomen3.FCStd).
  STLs: print/abdomen3_bowl.stl, abdomen3_lid.stl, body_halfA_rail.stl, body_halfB_rail.stl.
- Not done yet: the pink hourglass inlay on the sloped top. (No pry notch: user, not needed.)
DOVETAIL REWORK (user, 2026-12-08): "3D printers do a terrible job at dovetails" -> loose, glue is fine,
very aggressive bevels on the sharp corners, above all the rail's top and the slot's top.
- Play 0.5 on every face (min 0.35 at the bevels); the seated abdomen moves ~0.45 any way without binding.
- Rail: top end chamfer 2.5, bottom end 1.0, head corners 1.0. Slot: same shape grown 0.5, its closed top
  chamfered 3.0, a 45-degree 1.5 mm funnel at the bottom mouth, lips on the front face chamfered 1.0.
- OCC fails if the head corners are chamfered before the ends; the script and the PartDesign features
  (RailTopBevel, RailBottomBevel, RailCornerBevel after the Rail pad) use that order. The two rails match
  the script's to 0.000 mm3. Seated, the slot top sits 0.5 above the rail top, so it drops 0.5 lower.
- Saved both files from the GUI and re-exported the four STLs.

## Leg artifact audit (2026-12-09, read-only, nothing changed; /tmp/legchk/check.py + detail.py)
All 16 parts are valid single solids, but:
- D (both): clean.
- B end legs: OCC BOP check fails (InvalidCurveOnSurface on an edge and a face). Four 0.026 mm2 sliver faces
  on the joint-6 knuckle (part frame x +-3.2, depth 12.7 / 17.3, z -2.2) plus zero-length edges there.
- B middle legs: the same four knuckle slivers, two near-zero toroid slivers at the far pad (x 20.5), 22 tiny edges.
- F end legs: tessellates into 3 disconnected pieces: the sleeve-hole walls at joints 7 and 9 (4 mm
  cylinders, 128 facets each) are not joined to the rest of the mesh. 10 tiny edges at the knuckles.
- F middle legs: 10 tiny edges at the joint-7 knuckle (mesh is one piece).
- G (both, the almond nail): mesh self-intersections near the nail tip (end legs, 7 pairs) and where the
  flat lap meets the curved nail at joint 9; near-zero sliver faces at joints 8 and 9 on the lap faces.
Likely cause: oval lofts fused into knuckle cylinders and the nail loft, leaving sub-0.05 mm leftovers.
Visible as small shards at the B/F knuckle corners in the GUI. No leg STLs exported yet.

### Leg artifact fix (2026-12-09)
- Cause of the see-through look: planar knuckle faces on the B and F parts carried a stray open wire, so they meshed to zero triangles and left holes in the STL.
- Fix: each bad face was rebuilt from its closed wires only (FaceMakerBullseye, normal matched) and swapped in with replaceShape. The mirror parts were rebuilt by exactly reflecting their repaired originals (vertex fit error 0); repairing them directly broke them.
- Written into spoide_legs.FCStd (B/F End/Mid, plus mirrors) and the 16 Leg*_B/F copies in spoide_assembly.FCStd. Every old vertex lands within 0.01 mm except the few on the rebuilt faces; volumes change by about 0.1 mm³.
- All 8 now mesh as one closed solid with no self-intersections at 0.03 mm. Print files: print/leg_<part>.stl, in the legs file's layout (not yet rotated flat for printing).
- Still open: B_EndLegs fails the BOP check (InvalidCurveOnSurface). The mesh is fine, but a future boolean on that part could fail; ShapeFix didn't clear it.
- The G nails were left as they are: closed and valid, with a few mesh self-intersections a few hundredths of a mm deep at the tip and two sliver faces near the lap. Mesh repair made them worse. Slicers handle these.
- D parts were already clean.
- Backups: cad/old-versions/spoide_legs.before-artifactfix.FCStd, spoide_assembly.before-legfix.FCStd.

### Knee bridges: crescents on B and F (2026-12-09; corrects the block web written earlier that day)
- USER: part B's knee was small and weak. Measured: B's two cheeks at joint 6 were joined only by two slivers of about 0.4 mm² each (0.81 mm² across the gap). F's were 8.6 mm².
- Cause: style3d.py fork_bridge drew the web as a four-point polygon (outer edge a straight chord), which D's r 4.8 clearance cut mostly away; and its -90° centre came from an older layout.
- The first rebuild that day (an annular block web, centred +95°/-75° from B→8) was placed from /tmp/legcfg/frames-wide.json, a regenerated file that does NOT match the CAD (F 4-7 off by 10 mm). On the real motion D sweeps through that block. It was written to the files but is replaced; don't reuse frames-wide (kept as docs/handoff-2026-12-09/frames-wide-REGENERATED-WRONG.json).
- Now (USER chose option 2: keep the repaired parts, add a slim smooth crescent): cad-scripts/knee_bridge.py. Outer edge r(t) = 4.4 + 3.1·sin²(πt), leaving the r 4.5 knuckle tangentially and swelling to 7.5; inner edge an arc at r 3.0; across both cheeks and the gap; 1.5 fillets on the outer face edges; D's r 4.8 clearance and the pin hole cut through. A 1.0-deep r 4.5 ring fills the knuckle's fillet on each gap-facing cheek face (without it the crescent's ends poke out of that fillet as slivers).
- Placement from the CAD-solved motion (docs/leg-config/frames-from-cad.json). In each part's stored frame (0 = toward 8 for B, 9 for F), D sweeps B +46.8..+94.0 (end) / +23.1..+80.1 (middle), F -120.2..-86.5 / -152.6..-104.3. Crescents: B_End centre -100 span 170, B_Mid -98/166, F both +65/160. These were scanned so the fused part meshes clean; B at -90/160 self-intersected at the old nub. A 0.07-0.09 mm³ lip of the old nub stays at one face edge on B.
- Gap section 19.7-21.0 mm² (was 0.81 B / 8.6 F). All valid single solids, closed meshes, no self-intersections at 0.03. The BOP check still flags InvalidCurveOnSurface / C0 on some (meshes fine), as before.
- Same leg, every 2nd of 120 poses: the crescent never comes closer to D than the designed 0.3 knuckle gap; D's bar clears it by 0.71 (mid B, at the crescent's thin end, pose 90), 2.60 (mid F), 2.65 (end B), 3.31 (end F), counting all of D beyond r 4.6 from the knee axis (Fable review; the first figures here, 1.13 / 3.09 / 3.14 / 3.82, left out more of D). G and the other fork 9.9+.
- Leg against leg, any timing (point clouds, all 120x120 pose pairs): crescents 7.59+ from the neighbouring leg.
- assembly_check.py now loads frames-from-cad.json and refuses any frames file whose pin spacings don't match the CAD parts (0.01 mm); it also falls back to a mesh distance where distToShape returns a false 0 on these lofted parts.
- Built while the FreeCAD GUI was hung, staged as docs/handoff-2026-12-09/breps/stage/1-crescents, and written into the files later on 2026-12-09 (see "Leg fixes from Juno's review" below).

## Leg fixes from Juno's review (2026-12-09, terminal session)
Review: docs/handoff-2026-12-09/juno-review/RECOMMENDATIONS.md. The abdomen items (5, 6) were left alone.
- 1+4, servo bar and pivot shift: cad-scripts/servo_bar.py. The joint-2 pivots were at x 7.375 + 25k, 1.25 off the servo shafts at 8.625 + 25k. The bars now use SX = 8.625 + 25k, and all 40 Leg* objects in the assembly move +1.25 in x. The insert pocket under the pivot is gone (plain 2.2 pilot; the M2.5 x 12 threads into the plastic, 7.2 of thread). The bottom outer edge is a 0.5 chamfer instead of the 1.2 fillet, so the wall under each pilot is 1.70 (1.20 at the face). Checked: no overlap with servos (0.2), body halves or dome; every B joint-2 hole sits 0.3 over the rail.
  docs/leg-config/frames-from-cad.json now carries the same +1.25 (copied from frames-from-cad.after-shift.json once the shift was in the CAD; the unshifted file is cad/old-versions/frames-from-cad.before-legfix2.json). Guard passes on the saved CAD (0.0004), and pose 0 lands on the assembly's legs 1 and 2.
- 2, horn and F crank pad: cad-scripts/horn.py and cad-scripts/f_pad.py.
  Horn E (8 prints, the same part both sides; side A is the same horn turned over):
  - plate y 0..2.5 (assembly 55..57.5): the hull of the hub r 4.18 and the joint-4 end r 4.5, 6.5 out;
  - hub to 4.5, with a spline socket modelled as a plain r 2.5 x 3.0 bore and a 1.5 cap with a 2.3 hole for the servo's screw;
  - boss r 3.0 to 7.2 at joint 4: 2.8 hole, and a hex pocket in the inner face for a trapped M2.5 nut. Revised after the
    Fable review: 5.2 AF x 2.2, turned 30 degrees (it was 5.0 x 2.0, corner toward the socket), plus a 45-degree relief
    on the inner face beyond 9.5 from the shaft so the tip clears the abdomen bowl. See "Fable review fixes" below.
  No edge fillets: the hub and boss overlap by 0.68, and fillets there broke the surface.
  Checked over a full turn: 0.50 over its own servo case, 5.07 from the servo bar, 9.5 from the body half, 16.5 from the dome, and 3.0 from the neighbouring horn at any two angles.
  Print one hub and test it on a real servo first: the spline isn't modelled, and the shaft and screw heights come from the reference model.
  F (all 4): the joint-4 pad moves from depth 3.25..7.25 to 7.5..11.5, 0.3 over the boss. Only the inner arm is replaced:
  - it's cut away beyond 6 mm from the knee;
  - a new arm (legs_final's bar() recipe) is lofted from the kept stub's own cut outline (inset 0.15, overlapping 0.5) to the new pad;
  - the knee crescent goes on last.
  Over the pad the arm is 0.05 thinner each side than the knuckle, so their faces aren't tangent. Middle legs: the arm still stays high out of the knee, because the neighbouring end leg's joint-4 knuckle (now at 7.5..11.5 too) passes under it, but it now lands on the pad smoothly with smoothstep(x^3). legs_final's x^2.5 hit the pad at slope 5 and the loft overshot. smoothstep(x^1.8) dropped the underside too early (end F to middle F 0.34), and smoothstep(x^2.5) still self-intersected. The seam at 6 mm is a 0.15 ledge.
  Both are valid single solids with closed meshes; the gap section is unchanged (19.74). Self-intersections at 0.03: 0 in both print files, but re-meshing F_End's CAD part gives 1 pair at part frame (4.79, 9.01, ±3.62) (Fable review).
  Joint 4 is now an M2.5 x 12 from outside: washer 0.5 + sleeve 4.5 (F 4.0 + gap 0.3 + 0.2) + boss 7.2 = 12.2, so the tip ends 0.2 inside the horn's inner face (corrected; it said 12.0, flush).
  Same leg, every 2nd of 120 poses, with the horn (plus the servo screw head), the joint-4 screw head and Juno's 6/7 fastener dummies: no overlaps. Horn to F 0.30 and F to D/G 0.30 (designed); B to F 5.05 (mid) / 6.87 (end); horn to B 9.5; joint-4 head to B 12.6; joint-7 dummy to B 3.29 (mid).
  Leg against leg, any timing (point clouds, every 2nd pose pair, with horns and dummies at 4, 6/7, 8/9): end F to middle F 1.40 (exact 1.345 at the saved pose; it was 1.57 before the step-out); joint-4 head to the neighbouring F 2.51; horn to horn 3.000 (exact); middle legs 2-3 3.01; every fastener dummy 7.6+ away.
- 3, joints 6 and 7: M2.5 x 16 (no CAD change). See print/PARTS-LIST.md.
- 7, print folder: stale spoide_center_body.stl and spoide_center_joined*.stl moved to cad/old-versions/. Every leg, rail and horn part is exported lying on its bed face (cad-scripts/print_export.py):
  - D flat;
  - G lap face down;
  - B and F pins vertical, outer pad down (27 mm² on the bed: use a brim);
  - servo bars wall face down;
  - horn inner face down.
  The G nails still have a few hundredths-deep mesh self-intersections at the tip (known; slicers cope). Abdomen and body-half files untouched.
  Old leg STLs: cad/old-versions/print-2026-12-09-before-legfix2/.
- Staging (FreeCAD GUI hung at 02:20, so everything was built headless): docs/handoff-2026-12-09/breps/stage/
  - 1-crescents: B/F in the legs file and the 16 assembly copies;
  - 2-fpad-horn: F again (with the new pad), a new E_Horn object in the legs file, and the 8 Leg*_E horns;
  - 3-servobar-shift: both servo bars in center_body and the assembly, plus +1.25 x on all 40 Leg* placements. It must be last, because its placements are absolute.
  Applied from the GUI with legfix-scripts/apply_stage.py (STAGES = [1, 2, 3], one backup per file) after the user restarted FreeCAD: 89 entries on 53 objects, vertex deviation 0, all three files saved. In the saved pose, F sits 0.30 over the boss on all 8 legs, B 0.30 over the rail, and the horns are 5.9+ from the bar (dry run on copies).
  Backups: cad/old-versions/spoide_{assembly,center_body,legs}.before-legfix2.FCStd.
  The recompute also updated the D_MidLegs bodies (and mirror) from 936.6 to 831.0 mm³: the saved body was stale, missing the two Ø4.1 holes the voice session had added to D_MidLegs_Shape. The placed Leg2/3 D copies already had them. Nothing else outside the staged objects changed except the PartDesign bodies that wrap them.

## Fable review fixes (2026-12-09)
Full independent review by a Fable subagent, headless on copies: docs/review-2026-12-09-fable/REPORT.md (ranked list,
probes/, evidence/). Abdomen items reported only, not changed.
- Item 2, BROKEN: print/leg_D_MidLegs.stl was the pre-hole bar (935.96 mm³ vs 830.51). Its export took
  breps/src/D_MidLegs_Shape.brep, which is older than the saved part. Re-exported from the saved legs file: 830.51,
  holes open. New driver cad-scripts/export_from_cad.py exports straight from (copies of) the saved .FCStd files, so the
  print files can't drift from the CAD again; it reproduced every other current STL exactly.
- Item 1, BROKEN: leg 1's horn tip (reach x -2.375, inner face y 55.0) cut the abdomen bowl's r 3 front corner
  (centre x -3.3, y 52.25; side wall y 55.25) when the crank points back: 0.025 mm³ nominal, about 0.5 deep with the
  bowl's rail play. The abdomen is excluded, so the HORN changed (cad-scripts/horn.py): a 45-degree relief cone about
  the shaft axis trims the inner face beyond rho 9.5 from the shaft (1.5 deep at the tip). Exact sweeps, full turn,
  leg 1 both sides: 0.666 clear of the bowl nominal; bowl shifted +0.45 y 0.341, +0.3 x 0.475, +0.3 x +0.32 y 0.228,
  +0.3 x +0.45 y 0.131. The reviewer's alternative, chamfering the bowl's front corners, is cleaner if the abdomen may
  change. Leg 4's horn reaches x 94.625 the same way at the front.
- Item 5: nut pocket 5.2 AF x 2.2 (was 5.0 x 2.0), turned 30 degrees so flats face the socket and the tip: socket
  wall 1.11 -> 1.40. Next to the relief the pocket corners keep 0.28 at the bed face, 0.39 at 0.2 up, 1.5 from 1.5 up
  (start 9.4 would clear the bowl better, 0.20 at worst play, but leaves 0.18 at the face). The new horn adds material
  only inside the old pocket, so its outside only shrank: every other horn clearance stands. Valid, 0 mesh
  self-intersections. Joint-4 stack 12.2: the M2.5 x 12 tip ends 0.2 inside; the nut, at the pocket bottom, engages 2.0.
- Item 3: F_MidLegs (and mirror) had a 1.53 mm³ lip below the joint-4 pad face (down to depth 6.37), 0.37 over a
  4 x 1.5 servo screw head. A flat cut at 7.3 was staged (5-fmid-lip) but NOT applied: the whole inner arm was rebuilt
  instead (see "Middle-leg F arm" below), which removes the lip. Head clearance now 1.500 on the middle legs too.
- Item 4: G's outer face was crowned 4.0-4.6 round the holes at joints 8 and 9, so the washer clamped the joint before
  the sleeve. Spot-faced: flat r 3.5 seat at exactly 4.0 (measured 3.999-4.000) on all four G at both joints, about 9 mm³
  removed per part. Mesh self-intersections on the G parts went down: end 18 -> 13, end mirror 16 -> 12, middle 7 -> 6,
  middle mirror 3 -> 3 (the known nail-tip ones).
- Item 12: style3d.py, legs_final.py, fork_depth_check.py (frames-wide) and bf_geom.py, bridge_spans.py,
  cheeksweep.py, gapmap.py, lap_check.py, lap_build.py (frames-final) now get a placeholder in place of the wrong
  frames: the scripts still load (the repair scripts exec legs_final.py for its functions), but any use of the
  frames stops with a message pointing to frames-from-cad.json. f_pad.py's strip of style3d's frames line updated.
- Item 9: print/PARTS-LIST.md rewritten: printed parts and quantities, joint 4 = 12.2, joints 8/9 = 8.3 with the
  spot-face, head clearance 1.5 / 1.3, tab screws M2.5 x 10 (check; body pilots not modelled), totals (40 nuts,
  80 washers, sleeves 16 x 12.8, 16 x 4.5, 16 x 8.5).
- Item 10: wrong numbers corrected in place above (pilot wall 1.20 at the face, crescent-to-D clearances, horn to horn
  3.000, joint 4 12.2, F_End's 1 mesh pair, the abdomen's 0.300 gap).
- APPLIED from the GUI (stage_review.py: each assembly copy fitted to its current legs-file part, checked to
  reproduce it, then given the new shape; apply_stage.py, WHAT="review-fixes-1", backups cad/old-versions/spoide_{assembly,legs}.before-review-fixes-1.FCStd): breps/stage/4-horn (E_Horn + 8 Leg*_E)
  and 6-g-spotface (4 G + 8 Leg*_G), 21 entries, vertex deviation 0; before and after, only those objects and the
  bodies wrapping them changed. 5-fmid-lip superseded (item 3). Print files horn_E.stl and the four leg_G_*.stl
  re-exported from the saved CAD with export_from_cad.py (old ones in cad/old-versions/print-2026-12-09-before-review-fixes/).
- Item 8 DONE: the 120 orphan PartDesign::FeatureBase objects (no body, BaseFeature unset) deleted from spoide_legs
  (backup cad/old-versions/spoide_legs.before-orphan-cleanup.FCStd); bodies and shapes unchanged, no invalid
  objects, 178 objects, file 49 -> 17 MB.
- Not changed (need a test print or a decision): item 6 (B/F need supports inside the fork; test one middle B and F),
  7 (crescent ends taper to under 0.45: a slicer drops them, strength unaffected), 11 (BOP-check hygiene on lofted
  parts), 13 (dome: rim tapers to nothing, nothing fastens it, no print file; body-half knife edges, cosmetic),
  abdomen A1-A8.

### Middle-leg F arm, joint 7 -> 4, rebuilt (2026-12-09, after the user saw it "a little mangled")
- Cause: f_pad.py's inner arm drops about 16 mm in depth (inner cheek 25.7 -> pad 9.5) within about 3 mm along the
  arm. Its sections are upright rings stretched by sqrt(1 + slope^2) and clamped, so the arm turned into a thin blade
  with a fin past the pad, plus the lip of item 3. The end legs (drop 10.7 -> 9.5) are fine and unchanged.
- The space is tight. Obstacle map in the F's frame (/tmp/fmid, method in cad-scripts/f_mid_arm.py's header): the
  neighbouring end leg's F, over all 120 x 120 relative timings, sits below depth 11.5 out to s 8.0-9.2 along the arm
  (further on the +n side). The joint-4 washer and head (r 3.0 / 2.25 over 11.5..14.7) need the arm at s <= 12.7
  above the pad. So the drop has to go through a 1 mm-tall pinch between them.
- New arm (cad-scripts/f_mid_arm.py, candidate E2; every section perpendicular to the path):
  - the kept knee stub (f_pad's cut at s 6, seam inset 0.15) -> a level elliptic rod, 7 wide x 4.2, centred at depth
    25.5 (top 27.6);
  - an r 3 bend (pipe-shell sweep) -> an upright rod, knee face s 8.5, j4 face s 12.7;
  - a heel: from depth 14.2 down to 11.8 the knee face eases to s 10.45 (loft of level ellipses every 1.0 mm;
    uneven spacing made the loft overshoot to 90 mm);
  - a teardrop pad 7.5..11.5 in place of the r 4.5 knuckle: knuckle circle + r 1.45 circles at (s 12.0, n +2.2) and
    (s 11.55, n -2.2), exact tangents, edges filleted r 1 (fillets fail on ellipse arcs; circles only). The +n corner
    sits further toward joint 4 because the neighbour reaches further on that side;
  - the joint-4 hole, the knee crescent and gap rings as before. Volume 2041.9 -> 2098.4.
- Checks: valid single solid; mesh closed, 0 self-intersections; nothing below depth 7.5; the script re-run reproduces
  the part exactly.
  - Same leg, all 120 poses (review's p05): D-F 0.294, F-E 0.300, G-F 0.300 (unchanged design gaps); servo screw head
    K1-F 1.500 (was 0.372); B-F 5.05; K8in-F 3.58.
  - Leg against leg, all 120 x 120 timings (review's p06): pair 12 F-F 1.743 (was 1.361), end leg's joint-4 head to
    middle F 2.269 (was 2.531), E-F 3.45; pairs 23 and 13 unchanged (F-F 3.001).
  - Exact at the synchronous poses (grid +-8): end F to middle F 1.755 (was 1.345).
  - Own joint-4 washer 0.30 (was 0.36), head 1.06 (was 1.54); a hex key down the screw axis has r 3.3 of room.
- Applied from the GUI (stage 7-fmid-arm, WHAT="fmid-arm"): F_MidLegs_Shape + mirror, Leg2_A/B_F, Leg3_A/B_F;
  6 entries, vertex deviation 0; only those and the two F_Mid bodies changed. Backups
  cad/old-versions/spoide_{assembly,legs}.before-fmid-arm.FCStd. print/leg_F_MidLegs*.stl re-exported (old ones in
  cad/old-versions/print-2026-12-09-before-fmid-arm/); 37.35 tall (was 38.48: the lip is gone).

### FreeCAD freezes: the cause (2026-12-09)
- Qt's AT-SPI accessibility bridge deadlocks the GUI while it loads spoide_legs (the desktop has accessibility on for
  the screen-automation tools). Proven: a clean profile hung the same way; with the bridge pointed nowhere all three
  files load in 8 s. QT_ACCESSIBILITY=0 and NO_AT_BRIDGE do not help. Launch FreeCAD with
  `systemd-run --user --collect --quiet --setenv=AT_SPI_BUS_ADDRESS=unix:path=/nonexistent-a11y /usr/bin/FreeCAD <files>`.
  The earlier theories in STATUS (bridge calls during a load, other agents) were not the cause.
- Launcher fixed (user's request): ~/.local/share/applications/org.freecad.FreeCAD.desktop overrides the system entry
  with `Exec=env AT_SPI_BUS_ADDRESS=unix:path=/nonexistent-a11y FreeCAD - --single-instance %F`, so the app launcher and
  double-clicked .FCStd files start FreeCAD safely. A bare `FreeCAD` typed in a terminal is not covered (use
  `gtk-launch org.freecad.FreeCAD <files>`).
- All 14 leg STLs + horn_E re-exported from the saved CAD (export_from_cad.py, in four batches: all 15 in one run
  crashed headless). Old set in cad/old-versions/print-2026-12-09-before-leg-export/. Only F_Mid (+mirror) changed
  in geometry; B, D_End and F_End differed in bytes only (same facets, volumes, vertices).

## Hat with the brain inside (mock-ups 41-43, 2026-12-09)

- Dome dropped; body unchanged except a Ø6 cable hole at x 71 on the centre line (y 22.75), z 38 down to the
  channel arch (7.07). Solid there (servo pockets start at x 64 and 78); the halves split at y 22.75, so it is a
  half-round groove in each half.
- User picked variant C, then: whole XIAO in the hat, camera ABOVE the brim, flat glue base. Mock-up 43
  (script docs/cad-scripts/head_mockup43.py) uses Seeed's STEP outlines and the CameraUpright bend: stack 24.7 x
  17.8 x 23.3 with the camera up. Two prints: base 29.45 x 45 x 14 (glued, carries board, eyes, a 'badge' tower
  with the lens hole) and a removable pink shell (brim 54 x 52 at z 52, crown to z 70.5). Eyes moved to 25 apart.
- Mock-up 44 (head_mockup44.py): user wants the camera held from BEHIND inside the crown. Real camera off Seeed's
  model: 8 x 8 body, lens barrel Ø6.32, 5.76 deep, flex 12 wide, stock flex ~8.7 free. Crown front wall gets a Ø6.6
  lens hole in a Ø13 concho; rails 8.2 apart, 5.5 deep, top ledge; a slide-up keeper plate presses it forward.
  Base badge tower dropped. Needs a 40 mm flex camera so the shell can lift off (pinout to be checked).
- Mock-up 45 (head_mockup45.py): user has only the stock camera and it can't be slid into a pocket. Camera stays
  plugged in, upright on its ribbon (back x 83.4, lens z 60), taped to a yoke on two 2 x 2.4 posts rising from the
  base floor beside the board. Lens tip 1.3 behind the crown wall, coned hole Ø6 -> Ø9.5 in a Ø13 concho, so the
  shell drops straight over it. Crown widened 26 -> 30 to clear the posts.
- Mock-up 46 (head_mockup46.py): user found the base posts/yoke hard to print; holder moved INTO the hat. Front wall
  gets a 2.2 inner "fork" layer with a 6.6 U-slot open at the bottom (round top = lens z 60); a 1.5 back plate across
  the crown 4.0 behind it, notch 13 wide to z 57.5 for the ribbon. Lowering the hat captures the stock camera; no
  tape. Lens hole coned Ø4 -> Ø9.5, clears 90 deg (user wanted a wider view). Crown back to 26, base plain.

## Hat build (mock-up 46) (2026-12-09, tmux spider-hat)

Mock-up 46 built as real solids. Job file docs/handoff-2026-12-09/HAT-PROMPT.md, plan HAT-PLAN.md, log HAT-STATUS.md,
raw check output docs/handoff-2026-12-09/hat-checks/.

- Files: cad/spoide_hat.FCStd (Hat_Base, Hat_Shell, group References: board, camera, flex tail, LEDs);
  print/hat_base.stl (glue face down, no supports), print/hat_shell.stl (upright on its seat; supports under the
  brim curl and under the crown ceiling behind the back plate, or resin);
  print/body_halfA_rail.stl, body_halfB_rail.stl re-exported WITH the cable hole (old pair in
  cad/old-versions/print-2026-12-09-before-hat/).
- Scripts (docs/cad-scripts/): hat_params.py (every number), hat_build.py (builds both solids headless;
  HAT_OVERWRITE=1 to rebuild), hat_check.py (C3-C6, C10-C12), hat_sweep.py (C7 legs), hat_print_check.py (C9),
  hat_render.py + hat_render_blender.py (renders/hat-build-*.png), hat_body_hole.py (stages the body hole, C8),
  hat_apply_stage.py (guarded apply inside the FreeCAD GUI), hat_export_body_halves.py.
- Base: 29.45 x 45.0 x 14, x 62.8..92.25, y 0.25..45.25, z 38..52; walls 1.8, front 2.4, floor 1.6; two 2.5 ribs,
  PCB underside z 42.1, USB-C/SD to the rear; rear window 13 x 10 (y 16.25..29.25, z 41..51); eye holes Ø5.0 at
  y 10.25 / 35.25, z 44.5; floor cable hole Ø6 at x 71, y 22.75 (it cuts the rear rib). Volume 5437.36 mm3.
- The "1.5 lip": two upstands on the inner 1.0 of the front and rear wall tops (rear x 63.60..64.60, front
  89.85..90.85, y 11.65..33.85, z 52..53.5, 0.6 chamfer), each with three crush ribs 0.8 wide, 0.2 proud; matching
  rabbets in the shell with 0.10 clearance. The shell can shift 0.10 each way before anything but a rib touches.
- Shell: brim oval 54 x 52, 1.8 thick, z 52..53.8, sides curl up 6 (underside z = 52 + 6 u^4); crown 29.45 x 26 at
  the band, top z 70.5, pinch 2.5, wall 1.8, front wall vertical; concho Ø13, 1.2 proud; lens hole Ø4 -> Ø9.5.
  Volume 7471.08 mm3.
- Camera holder in the shell: fork layer 2.2 with a 6.6 U-slot open at the bottom, round top on the lens centre
  (y 22.75, z 60); back plate 1.5 thick at x 82.55..84.05 with a 13-wide notch to z 57.5.
  CHANGED from the mock-up: the pocket is 4.20, not 4.0. Seeed's camera collar measures 4.00 deep (not 3.8), so
  4.20 keeps the 0.2 play.
- Measured on the built solids: camera play 0.200; slot clearance 0.140 each side and at the top; collar bears on
  8.88 of 15.2 mm2; ribbon path 8.54 at a 0.5 bend radius (stock ribbon 8.7; Seeed draws it 9.26); 90 deg cone
  clears the lens hole by 0.81 at the fork face and 0.56 at the concho face; shell slides down 16 mm with no contact
  until the crush ribs at 0.75 above the seat; base to each servo bar 0.25; closest leg part over all 120 poses
  12.0 from the base and 15.8 from the shell; board to front wall 0.33, rear wall 0.59; biggest USB-C plug has
  0.21 to 3.3 margin in the window.
- Body: Ø6 hole at x 71, y 22.75, z 38 down into the arched channel (it opens at z 4.07..7.07), a half-round groove
  in each half; 455.25 mm3 removed per half; wall to the servo cavities 3.25 rear, 3.50 front (solid to r 6.4 around
  the axis above z 7.5). Body top is one flat face at z 38.
- Dome dropped: hidden in the assembly, not deleted (it overlaps the base by 1604 mm3).
- Known, not fixed (design as asked): the brim is in the camera's wider view (clear only to 20.6 deg half-angle
  below; front edge 23.1 deg below the lens axis); an open wedge up to 3.4 high under the curled brim sides; the four
  base corners stick out up to 0.58 past the brim oval; LED Ø5.0 in a Ø5.0 hole (ream or glue); the board only rests
  on the ribs (not clipped); sharp printed edges at the lens-hole rim, brim rim and where the cable hole cuts the rear
  rib; base rim above the USB window is 1.0; the slot cannot lift a camera that sits low, so set the camera upright
  before lowering the hat; crush ribs (0.2) to be tuned after the first print.
- APPLIED 2026-12-09 18:40 (user said "save and clean up"): the open spoide_assembly was saved from the GUI (its
  "unsaved" flag was left over from an earlier doc.save(), which does not clear the GUI flag), the stage was rebuilt
  against it (hat_body_hole.py, same C8 numbers) and hat_apply_stage.py ran in the GUI: 13 of 13 checks ok. Now
  cad/spoide_center_body.FCStd has CableHole (tip of CenterBody, halves 54140.985 each) and cad/spoide_assembly.FCStd
  has the cut halves plus Hat_Base and Hat_Shell, Dome hidden (not deleted). Re-opened headless: no touched or invalid
  objects; print/body_half*_rail.stl match the CAD halves (they were NOT re-exported). Backups in cad/old-versions/:
  spoide_center_body.before-hat.FCStd, spoide_assembly.before-hat.FCStd (as saved 18:39) and
  spoide_assembly.before-hat-as-saved-1429.FCStd (the file as the other session left it). One script change on the
  way: the Hat_Shell bounding-box check now uses optimalBoundingBox (the plain BoundBox read 0.015 short in the GUI).
  /tmp/hat is deleted; the text below describes the state BEFORE the apply and how the apply works.
- STATE at the end of the hat session (2026-12-09 17:25), superseded by the line above: the hat file and all four STLs are final. The body hole and
  the hat-in-assembly step are STAGED, NOT APPLIED: cad/spoide_center_body.FCStd and cad/spoide_assembly.FCStd are
  unchanged (FreeCAD had unsaved changes in spoide_assembly and spoide_legs, so the rule "only when open cleanly"
  stopped it). So print/body_half*_rail.stl (with the hole, exported from a copy with the stage applied) are ahead
  of those two CAD files until the apply runs.
- To apply: save or revert the open spoide_assembly in FreeCAD first. If the assembly or center body file changed on
  disk since staging (sha 7644698d / 3a34cea2), restage: freecadcmd docs/cad-scripts/hat_body_hole.py (also needed
  after a reboot: the stage is /tmp/hat/stage). Then in the FreeCAD Python console, with both documents open:
    g = dict(WHAT="hat")
    try: exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/hat_apply_stage.py").read(), g)
    except SystemExit as e: print("STOPPED:", e)
  It backs up both files to cad/old-versions/<doc>.before-hat.FCStd, adds CableHole to CenterBody, swaps the two
  assembly halves, adds Hat_Base / Hat_Shell (taken from cad/spoide_hat.FCStd), hides the Dome, verifies, saves.
  It refuses on anything unexpected and rolls back on a failed check. Do not re-export the body STLs afterwards
  (already done; the export script refuses because the backup folder exists).
- Review: every check C1..C12 passes (HAT-STATUS.md has the numbers). Codex final review: geometry had no blocker;
  its findings on the apply/export scripts were fixed over four rounds and its last pass says PASS
  (hat-checks/codex-review-1..5.txt). Its one design point left open: nothing but the ribbon holds the camera UP in
  the slot (the fork is open at the bottom), and the lens-hole margin is 0.56, so a camera that sags more than about
  half a millimetre starts to clip the 90 deg cone. Fix if the first print shows it: a small ledge under the camera.

## Body: one piece, servo-bar pilots (2026-12-09 evening)
- USER: the body should not be two halves, and it needs holes to screw the servo bars down.
- spoide_center_body: new Body_OnePiece = Part::Cut(BodyJoined [MultiFuse of HalfB + HalfA_placed, refined],
  TabPilots [six Part::Cylinder TabPilotA1..B3]). Pilots 2.2 x 8 deep, at x 21.125 / 46.125 / 71.125, z 27, from each
  side wall (y 45.5 inward, y 0 outward), coaxial with the bar tabs' 2.8 holes. M2.5 x 10 leaves 7 of thread.
  Valid single solid, 108099.5 mm3; no overlap with either servo bar. Halves hidden, not deleted.
- spoide_assembly: Body_OnePiece added as a Part::Feature copy (assembly halves matched the body file's exactly,
  symmetric difference 0.000); HalfB / HalfA_placed hidden. No overlap with any visible part.
- Print: print/body_one_piece.stl (closed mesh, no self-intersections), body bottom on the bed. Unlike the halves it
  needs supports in the side servo pockets. Old half STLs in cad/old-versions/print-2026-12-09-before-onepiece/.
- Backups: cad/old-versions/spoide_center_body.before-onepiece.FCStd, spoide_assembly.before-onepiece.FCStd.
