# Spider bot CAD review (Fable, 2026-12-09)

Saved by the main session from the reviewer's final message, because the harness doesn't let subagents write files.
The text is the reviewer's, unedited apart from this header. Probes are in `probes/` and raw outputs in `evidence/`.
The per-pose sweep tables stayed in `/tmp/fable-review/out/`. CAD reviewed as saved 08:36 (legs aebf80f0…,
centre body 3a34cea2…, assembly cb8611e9…).

Method: copies opened headless in `/tmp/fable-review/`. Every shape was exported to BREP and a 0.03 mm mesh. Sweeps
over all 120 poses used point clouds against exact triangle distances, and every closest case was then confirmed in
FreeCAD with `common().Volume` and `distToShape`. Nothing was rendered or looked at.

Severity: **broken** = wrong as it stands, confirmed. **doubtful** = likely trouble, or needs a decision or a test
print. **minor** = harmless or housekeeping.

## Ranked findings

### 1. BROKEN: leg 1's horn hits the abdomen bowl, on both sides
- **Objects:** `Leg1_B_E` and `Leg1_A_E` (horn E on the rear servos) against `Abdomen_Bowl`.
- **Evidence** (`p20-exact.py`, `evidence/exact-static.jsonl`): the horn overlaps the bowl at EndLegs poses 55 to 65,
  when the crank is within 15° of pointing straight back.
  - Common volume: 0.0004 mm³ at pose 55, 0.0042 at 56, 0.0180 at 58, 0.0252 at 60, then back down to 0.0004 at 65.
  - Overlap box at pose 60: x -2.375..-2.101, y 55.000..55.104, z 11.95..15.05.
  - Just outside that range it clears by 0.018 (poses 54, 66) and 0.126 (poses 52, 68).
- **Why:** the horn's inner face is at y 55.0 and its tip reaches x -2.375 (8.625 - 6.5 - 4.5). The bowl's side wall
  is at y 55.25, and its front corner is an r 3 fillet from (-0.3, 52.25) to (-3.3, 55.25), z 1.35 to 33.3. At
  x -2.375 the fillet is already at y 55.104.
- **With the bowl's rail play it is worse** (`p22-bowl-corner.py`, the horn plate's swept disc against the bowl):
  - nominal: 0.040 mm³;
  - bowl +0.35 in y: 1.08 mm³, 0.45 deep;
  - bowl +0.45 in y: 1.64 mm³;
  - bowl +0.30 in x and +0.35 in y: 2.10 mm³, 0.53 deep.
- **Missed before:** the notes' horn check covers the servo case, bar, body half, dome and neighbouring horn, never the
  abdomen. Side A shows the same in the sweep (`p07-static.py`, 10 poses each side).
- **Suggested fix** (touches the abdomen, so it needs a decision): relieve both front corners of the bowl. A 4.5 mm
  chamfer instead of the r 3 fillet, from (-0.3, 50.75) to (-4.8, 55.25) and mirrored at y -9.75, leaves 2.2 mm
  beyond the horn's reach and still 3.5 of the 6 mm front wall. The horn cannot solve it: its inner face is fixed by
  the servo and its tip radius by the nut pocket.
- **Heads-up:** leg 4's horn reaches x 94.625 in the same way, so anything later mounted on the front face must stay
  inside y -9.5..55.0 there.

### 2. BROKEN: `print/leg_D_MidLegs.stl` is the old bar without pin holes
- **Evidence** (`p08b-print-align.py`, rechecked by hand): 935.96 mm³ against 830.51 for `D_MidLegs_Shape` (+12.7 %),
  surface deviation 1.8 mm, 8156 triangles against 8668. An inside test at both pin centres gives solid.
  `leg_D_EndLegs.stl` has its holes and matches the CAD exactly.
- **Cause:** the export driver `/tmp/spider-takeover/px1.py` took `leg_D_*` from
  `docs/handoff-2026-12-09/breps/src/D_<tag>_Shape.brep`. That folder's `D_MidLegs_Shape` is the pre-hole body
  (936.62 mm³ in its `meta.json`).
- **Suggested fix:** export again from `D_MidLegs_Shape` in the saved legs file, then check 830.5 mm³ and both holes.
  Four of these go on every robot.

### 3. DOUBTFUL: `F_MidLegs` (and mirror) has a lip under the crank pad, 0.37 mm over the servo screw head
- **Evidence** (`p23-fmid-lip.py`, `p05-sameleg.py`, `p20-exact.py`): the new inner arm bulges below the pad's inner
  face (stored-frame depth 7.5).
  - 1.53 mm³ of material, down to depth 6.37.
  - It sits 4.3 to 5.3 mm from the joint-4 axis on the knee side, around part-frame x -8.1, z 8.1 (joint 4 is at
    x -11.314, z 11.314; z sign flipped on the mirror).
  - Section: 5.8 mm² at depth 7.4, 2.9 at 7.0, 0.8 at 6.6.
- **Clearance:** a Ø4 x 1.5 servo screw head on the horn cap (depth 4.5 to 6.0) passes 0.368 under it (exact, MidLegs
  poses 49 to 53). A head 1.8 high leaves 0.07. A head 1.9 high, or Ø5 x 2.0, overlaps.
- `F_EndLegs` has no lip: 1.500 all round. The notes and the parts list say "1.5 under F", which is true for the end
  legs only.
- **Suggested fix:** cut `F_MidLegs_Shape` and its mirror flat at depth 7.5 around joint 4, then re-export both print
  files and the assembly copies. Measure a real servo screw head first.

### 4. DOUBTFUL: joints 8 and 9, G's outer face is crowned, so the stack is not 8.3
- **Evidence** (`p15-g-stack.py`, rays along the pin axis on rings r 2.1 to 3.5): on both G parts the lap face is flat,
  but the outer face under the washer is 4.00 to 4.60 mm thick round the hole, at joint 8 as well as joint 9.
- `PARTS-LIST.md` gives joint 8 as "B 4.0 + gap 0.3 + G 4.0 = 8.3" with an 8.5 sleeve. The real stack is 8.3 to 8.9.
  The washer lands on the 4.6 crown before the sleeve does, closes the 0.3 gap and clamps the joint. It also sits on a
  seat that is 0.6 out of flat. Joint 9 is already marked "measure on a print".
- **Suggested fix:** spot-face G's outer face at joints 8 and 9 (flat seat r 3.5 at 4.0 thickness), which makes the
  list's 8.3 / 8.5 true for both. Or keep the crown and use a 9.1 sleeve with a longer screw.

### 5. DOUBTFUL: horn E, details that will show on the first print
- **Nut pocket** is exactly 5.0 across flats and 2.0 deep (`p16-sections.py`, `p09a-servo-faces.py`): zero clearance
  for an M2.5 nut, and printed pockets come out small. Suggest 5.2 across flats, 2.2 deep.
- **Thin wall:** a corner of the hex points at the spline socket, leaving 1.113 mm between them (6.5 - 2.5 - 5.0/√3).
  Turning the hex 30° gives 1.5.
- **Joint-4 stack** is 12.2, not 12.0 (washer 0.5 + sleeve 4.5 + boss 7.2). An M2.5 x 12 ends 0.2 inside the horn with
  1.8 of the nut engaged, which works. Nothing longer fits: the servo tower top is 0.5 behind the horn's inner face,
  and a tip 0.5 proud touches it (`p07-static.py`, dummy J4tip).
- **Hub:** wall 1.68 round the Ø5.0 socket, which is a plain bore the same size as the shaft model. The notes already
  say to test one horn on a servo first; nothing here replaces that.

### 6. DOUBTFUL: B and F as exported need supports inside the fork
- **Evidence** (`p18-printability.py`, `p08b-print-align.py`): all eight stand pins-vertical on 27.1 to 28.4 mm² of
  bed, 22.6 high (end) and 42.6 high (middle).
  - Flat ceilings with nothing under them: 53.5 to 53.7 mm² (9.3 x 9.3, in the fork gap), 46 to 49 mm² and 29 to 33 mm².
  - 190 to 340 mm² of 45 to 80° overhang.
  - Mid-air starts: 1 on B_End, 2 on F_End, 4 on F_Mid.
- The supports have to come out of a 4.6 mm slot that now has the crescent across one side.
- **Suggested:** print one middle B and one middle F with a brim and supports before printing all 16. Expect to ream
  the Ø4.1 holes for the Ø4.0 sleeves (0.05 radial clearance in the CAD).

### 7. MINOR: crescent ends are feather edges
- **Evidence** (`p11-thin.py`): thinnest wall 0.013 (B_End), 0.028 (B_Mid), 0.014 (F_End), 0.011 (F_Mid), with 11.6 to
  14.3 mm² of surface under 0.45 mm, at the two ends of each crescent. A slicer will drop them. Strength is unaffected
  (gap section 19.7 to 21.0 mm² confirmed).
- These tips are also what comes nearest D's bar: 0.71 on B_Mid at pose 90.
- **Suggested fix:** trim each crescent end where it is under 0.8 thick.

### 8. MINOR: 120 orphan `PartDesign::FeatureBase` objects in `spoide_legs.FCStd`
- **Evidence** (`p01-inventory.py`, the file's Document.xml and GuiDocument.xml): 298 objects (STATUS says 297):
  16 bodies, 16 `*_Shape`, `E_Horn`, and 136 FeatureBase of which 16 belong to a body.
- The other 120 are flagged Touched and Invalid ("BaseFeature link is not set"), have Visibility true, hold old part
  versions (38 distinct volumes) and take about 30.6 MB of the 48.9 MB file.
- **Suggested fix:** back up, delete them, recompute, and confirm the 16 bodies and 16 shapes are unchanged.
- Also stale: `CableChannel` in the centre body is suppressed.

### 9. MINOR: `PARTS-LIST.md` gaps
- **No printed parts listed.** Per robot:
  - B_End, B_End mirror, B_Mid, B_Mid mirror: 2 each, and the same for F and G;
  - D_End x 4, D_Mid x 4;
  - horn x 8;
  - servo bar x 2 (A and B are the same shape);
  - body half A and B;
  - dome (no file).
- **Joint 4:** 12.0 should be 12.2, and the tip is 0.2 inside, not flush.
- **Joint 8:** "G 4.0" is 4.0 to 4.6.
- **Joint 1:** "1.5 under F" is 0.37 on the middle legs.
- **Servo bar tabs:** no screw length. The holes are Ø2.8 with a Ø5.2 x 1.5 counterbore at x 21.125 / 46.125 / 71.125,
  z 27, with at least 12 mm of solid body behind them.
- **No totals** for nuts (40), washers (80) or sleeves.

### 10. MINOR: numbers in the notes that do not match the CAD
| Claim | Where | Measured |
|---|---|---|
| wall under the pilot "1.25 at the face" | CAD-NOTES, leg fixes | 1.200 (the 1.70 behind the 0.5 chamfer is right) |
| D's bar clears the crescent by 1.13 / 3.09 / 3.14 / 3.82 (mid B, mid F, end B, end F) | CAD-NOTES, crescents | 0.71 / 2.60 / 2.65 / 3.31 at poses 90, 90, 30, 90. I count D beyond r 4.6 from the knee axis, so the definition may differ; nothing collides either way |
| horn to horn 3.04 | CAD-NOTES, STATUS | 3.000 exact (legs 1-2 and 2-3) |
| joint 4 stack 12.0, tip flush | CAD-NOTES, PARTS-LIST | 12.2, tip 0.2 inside |
| head 1.5 under F | PARTS-LIST | 1.500 end legs, 0.368 middle legs |
| both F have 0 self-intersections at 0.03 | CAD-NOTES | F_End re-meshed at 0.03 gives 1 pair, at part frame (4.79, 9.01, ±3.62); its print file has 0 |
| 297 objects in the legs file | STATUS | 298 |
| legs 3, 4 mirrored about x 44.875 | the brief | x 46.125 in the saved CAD (after the +1.25 shift) |
| abdomen "real gap is 0.24" | CAD-NOTES, abdomen v3 | 0.300 |

### 11. MINOR: geometry hygiene on the lofted parts
- **BOP check:** `shape.check(True)` fails on all four B (InvalidCurveOnSurface; B_Mid also C0) and on F_End (C0). On
  F_MidLegs and its mirror it did not finish in 20 minutes. D, G, the horn, bars, halves and dome pass. All are still
  valid single solids with closed, manifold meshes (`p03-validity.py`, `p03b-fmid.py`).
- **G print files self-intersect** (`p17-stl-mesh.py`): `leg_G_EndLegs.stl` 18 pairs, its mirror 16,
  `leg_G_MidLegs.stl` 7, its mirror 3. Every other print file has 0. The notes know about the nail tip.
- **`Shape.Volume` is wrong on G:** +2.8 % (end) and +4.5 % (middle) against the mesh. Other parts are within 0.3 %.
- **Sliver faces and zero-length edges** on B, F and G (`evidence/valid-*.jsonl`).

### 12. MINOR: scripts in `docs/cad-scripts/` that still load the wrong frames
- `style3d.py` (line 5), `legs_final.py` (line 6) and `fork_depth_check.py` (line 4) load
  `/tmp/legcfg/frames-wide.json`, the file the notes say never to use. Several older scripts load
  `/tmp/legcfg/frames-final.json`. Re-running any of them would build from the wrong motion.

### 13. MINOR: dome and body halves
- **`Dome`** is a solid lens, z 38 to 43, flat underneath, touching the halves and both bars with no overlap. Its rim
  tapers to nothing all round (943 mm² under 0.45 thick), nothing fastens or locates it, and it has no print file.
- **Body halves:** the teardrop cable channel's roof meets each 4 x 2 servo cable slot in a 45° knife edge at
  (y 25.5, z 4.32), 4 per half (`p21-sections2.py`). Cosmetic.

## ABDOMEN (review only, excluded from fixes)
- **A1. Front corners against leg 1's horn:** finding 1. This is the only abdomen item that stops the robot working.
- **A2. Lid retention** (doubtful): the "press-fit" lip is 1.0 thick and 3 high, with 0.150 clearance to the bay all
  round (`p19-abdomen.py`). The lid is underneath and carries the battery, and nothing else holds it.
- **A3. Slot funnel breaks into the lid recess:** the wall between each dovetail slot and the recess (x -5.5..-4.3) is
  0 at z 0.3, 0.3 at z 0.6 and 1.2 from z 1.5 up, over y 1.5..15.5 and its mirror (`p21-sections2.py`).
- **A4. Rim round the lid recess** is 1.2 wide: 662 mm² of the bowl's surface is on walls under 1.2 (`p11-thin.py`).
- **A5. `Abdomen_Hourglass`** is a 1.2 plate lying on the roof: touching, no pocket, nothing locates it. The notes say
  inlaid.
- **A6. `abdomen3_bowl.stl`** stands on 94.1 mm² of rim under a 3452 mm² flat ceiling (69.9 x 76.5) at z 28
  (`p18-printability.py`). It needs full support or another orientation.
- **A7. Measured and as the notes say:** rail play 0.354 minimum, 0.500 median; bowl to body 0.300; lid plate 0.15; lid
  lip 0.998 thick; walls 2.0, front wall 6.0. Also: bowl to bars 1.417, to the dome 2.168, to the rear servos 2.8;
  bay 71 x 61 x 26; bowl symmetric to 0.027.
- **A8. Slivers:** two sliver faces (0.0285 mm² each) and 4 zero-length edges on the bowl at z 0, x -5.5..-5.2.
- Print files for the bowl, lid and hourglass match the CAD exactly.

## Checked OK
- **Validity:** every part (16 leg parts, horn, both bars, both halves, dome, bowl, lid, hourglass) is a valid single
  solid with a closed, manifold mesh.
- **Copies:**
  - PartDesign bodies equal their `_Shape`, and mirrors are exact reflections.
  - All 40 assembly leg objects match the legs-file parts.
  - Side A is the exact mirror of side B about y 22.75; legs 3 and 4 mirror legs 2 and 1 about x 46.125.
  - Handedness is right, and centre-body objects equal the assembly's.
- **Frames file:** link lengths are constant over 120 poses and equal the parts' hole spacings (0.0004). Pose 0 lands
  on the assembly's legs 1 and 2. D's swing ranges in the notes are right.
- **Same leg, all 120 poses, every pair, with horn and fastener dummies:** no overlaps.
  - Laps 0.294 to 0.300; exact booleans at 9 poses x 4 pairs x 2 legs are all 0.
  - Horn to F 0.300 at every pose.
  - B to F 6.865 (end, pose 30) and 5.051 (middle, pose 90).
  - Nearest dummies on the middle leg: joint-7 outer to B 3.24, joint-8 inner to F 3.58.
- **Leg against leg, all 120 x 120 timings:**
  - Legs 1-2: F to F 1.3451 (exact, poses 0 and 0); 1.1 % of timings are under 2.0 and none under 1.0. Joint-4 washer
    to the neighbour's F 2.547; horn to horn 3.000.
  - Legs 2-3: F to F 3.0008; horn to horn 3.000.
  - Legs 1-3 and 1-4 are never within 6 mm.
- **Legs against body, servos, bars and dome, all four legs over the turn:** no overlaps.
  - B 0.300 over the rail.
  - Horn 0.500 over its servo case, 5.067 from the bar, 9.5 from the body half, 16.5 from the dome.
  - Leg 1's B 3.085 from the bowl.
- **Saved assembly:** 144 near pairs, no overlaps. Servos sit in the body pockets with zero modelled clearance
  (`p24-servo-pocket.py`); the notes record that a test print fitted, so I left it.
- **Crescents:** web r 4.8 to 7.5, centred -100.0 / -98.0 / +65.0. D's knuckle keeps 0.294 at every pose. Gap sections
  20.97 / 20.48 / 19.74 / 19.74 mm².
- **Horn:** hubs are on the shaft axes (x 8.625 + 25k, z 13.5), dimensions are as the notes say, and F's pad is at
  7.5..11.5.
- **Servo bars:** pilots Ø2.2 at x 8.625 / 33.625 / 58.625 / 83.625, z 38.5, through the bar, with 1.70 of wall under
  them. The bars sit 0.200 over every servo and touch the halves and dome with no overlap.
- **Pin holes:** all Ø4.1 and coaxial. Fork stack 12.6, so M2.5 x 16 is right (15.8). Joint 2 leaves 7.2 of thread.
- **Print files:** all 22 are closed and sit on z 0. All but `leg_D_MidLegs.stl` equal the current CAD with the right
  hand. D, G, horn and bars lie on sensible faces.

## Could not check, and why
- **Anything needing hardware:** the horn's spline fit, the real servo screw head, real nut and sleeve sizes, and how
  the forks print. These need test prints.
- **BOP check on `F_MidLegs` and its mirror:** it does not finish.
- **How the files look in the GUI:** the orphans' visibility is read from the saved GUI document, not seen. The GUI was
  off limits.
- **Slicing:** no slicer was run, so what one does with the G self-intersections and feather edges is a guess.
- **Between the 3° pose steps, and with joint play or flex:** the closest cases are flat around their minimum
  (neighbouring poses differ by about 0.02), so a hidden collision is unlikely but not ruled out.
- **Leg against leg** used 0.4 mm point clouds for all 14400 timings, with exact checks only on the closest cases.
- **The motion itself:** I checked the frames file is consistent with the CAD parts, not that the gait is the intended
  one. Ground contact was not in scope.

## Probe scripts (in `probes/`; they were run from `/tmp/fable-review/` with underscores in the names)
`fc2` is the headless wrapper (the takeover `fc` plus a time limit). `rlib2.py` and the older `rlib.py` are the numpy
helpers.

| Script | What it measured |
|---|---|
| p01-inventory, p02-export | object inventory and orphans; BREP and mesh export |
| p03-validity, p03b-fmid, p17-stl-mesh | validity, BOP check, mesh self-intersections (CAD and print files) |
| p04-copies, p04b-exact | bodies, mirrors and assembly copies against the legs file |
| p05a-holes, p15-g-stack | pin holes and joint stacks |
| p05-sameleg, p05b-aggregate | same-leg sweep |
| p06-legleg, p06b-refine | leg against leg, all timings |
| p07-static, p07b-aggregate | legs against body, servos, bars, dome and abdomen |
| p08b-print-align, p18-printability | print files against the CAD; bed contact, ceilings, overhangs (p08-print-files is the weaker first version) |
| p09a-servo-faces, p16-sections, p21-sections2, p24-servo-pocket | servo model, bar and horn sections, thin-spot sections, servo pockets |
| p11-thin | wall thickness by opposed rays |
| p12-crescent | crescents against D's swing |
| p14-asm-pairs | near pairs in the saved assembly |
| p19-abdomen, p22-bowl-corner | abdomen fit; bowl corner against the horn |
| p20-exact | exact booleans for the closest cases |
| p23-fmid-lip | the lip under F_MidLegs' pad |
