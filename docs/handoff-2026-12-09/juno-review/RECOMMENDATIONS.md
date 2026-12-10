# Spider robot CAD: recommended fixes (Juno, 2026-12-09)

Follow-up to `FINDINGS.md`. Read-only: nothing in `~/Projects/spider-bot` was changed.
One recommendation per question, with numbers, cost and risk. Question 8 comes first because it
changes how far the other leg checks can be trusted.

## 8. B against F overlaps: not real. The frames file does not match the CAD.

**What I found**
- `/tmp/legcfg/frames-wide.json` is a different linkage from the one in the CAD:
  - Joint 4 to 7 is 32.000 (end legs) and 28.000 (middle legs) in the frames. The CAD and
    `legs-2026-12-08-wide.json` say F47 = 22 and 16. The frames have F47 equal to B26.
    Cause: `sim/legcore.py` forces F47 = B26 (lines 82 and 96), an old rule the user later dropped.
  - The middle-leg entries are on the wrong assembly branch: the foot runs at z +51 to +61,
    above the shaft, for the whole turn.
  - No frame in the file reproduces the saved assembly. Best match is 16 to 73 mm off.
- I solved the motion from the CAD itself (hole axes of legs 1 and 2 in the assembly, Newton
  continuation round a full turn, 120 steps). Pose 0 puts D, G, B and F back on the assembly copies
  to within 0.001 mm, so this motion is the CAD's.
- Real solids on that motion, every 2nd pose: **B and F never touch. Closest 6.86 mm on the end legs
  (pose 30) and 5.05 mm on the middle legs (pose 90).** 5.05 is the same figure the notes give.

**Recommendation**
- Use `/tmp/juno-review/frames-from-cad.json` in place of the regenerated file. It loads in
  `assembly_check.py` as it is: index 0 is EndLegs, index 1 is MidLegs, coordinates are the
  assembly's x and z. Copy it into `docs/leg-config/` so it stops living in `/tmp`.
- Add a guard at the top of `assembly_check.py`: stop if any frame's 2-6, 6-8, 4-7, 7-9, 6-7 or 8-9
  distance differs from the CAD's hole spacing by more than 0.01.
- **Redo every conclusion drawn from the old frames before writing the crescents in.** That includes
  "the old F bridge was in D's path", the D against F overlaps, and the 20 degree margin on the new
  crescents. On the real motion D sweeps, in each part's own frame as stored in the legs file
  (0 = +X, toward joint 8 for B and joint 9 for F; positive toward +Z):

  | Fork | End legs | Middle legs |
  |---|---|---|
  | B at joint 6 | +46.8 to +94.0 | +23.1 to +80.1 |
  | F at joint 7 | -120.2 to -86.5 | -152.6 to -104.3 |

  These agree with the ranges in the notes (+23..+94 and -153..-86), where the original bridges
  (B at -90, F at +65) were clear. A crescent has to stay out of those ranges plus D's own
  half-width. Mirror parts flip the sign.

**Cost**: one file swap and a rerun of the same-leg sweep (about 3 s a pose for one pair).
**Risk**: none. The risk is in not doing it: the crescent positions were chosen against the wrong motion.

## 1. Leg pivots 1.25 mm behind the shafts: fix the bar and shift the legs

- `servo_bar.py` line 6: `SX = [8.625 + 25 * k for k in range(4)]` (was 7.375).
- Rebuild ServoBar_B and its mirror in the centre-body file and the assembly.
- In the assembly, move all 40 leg objects (`Leg*_B_*`, `Leg*_A_*`, horns included) +1.25 in x.
  The legs file needs no change: parts are stored in their own frames.
- Check: pivots then sit 8.625 from each end of the 92.25 body. Today it is 7.375 at the back and
  9.875 at the front, which is the giveaway. Rail ends (0.5 and 91.75) and tabs (21.125, 46.125,
  71.125) are already right and stay.

**Changes**: the CAD matches the simulator (`SERVO_END = 8.625`). Joint 2 is truly above joint 1.
**Cost**: one constant, one bar rebuild, one translate, saved from the GUI.
**Could break**: F against the servo tower and case shifts by 1.25, so rerun that static check.
The abdomen clearances in the notes came from the simulator, so they already assume 8.625 and get
no worse. Do not move the servos or cavities instead: the body is the part that is right.

## 2. F over the shaft end, and the joint-4 screw head: step F out 4.25 and trap the nut in the horn

On the real motion F's pad covers the horn-screw position in every pose, and F's centre line passes
0.05 mm from the shaft axis. In-plane dodging is impossible with a 6.5 crank, so it has to be depth.

Make the horn (E) a real stepped part:
- Arm: unchanged, y 55.0 to 57.5.
- Hub: r 4.18, y 55.0 to 59.5. Spline socket 3.0 deep, 1.5 cap over the shaft tip, Ø2.3 hole.
  The servo's own screw (head about Ø4 x 1.5) then tops out at y 61.0.
- Joint-4 end: the arm's end grows from r 2.5 to r 4.5 so it can hold a nut, with a Ø6 boss on top
  raised to y 62.2 (7.2 total). Ø2.8 hole. Hex pocket 5.0 across flats, 2.0 deep, in the inner
  face, for a trapped M2.5 nut. Horn tips then reach 11.0 from the shaft, 3 mm clear of each other
  at 25 mm spacing.
- F's crank pad moves out 4.25: inner face y 58.25 to 62.5 (depth 3.25..7.25 becomes 7.5..11.5).
- Joint-4 screw: the standard M2.5 x 12 button head, now from the outside. Washer 0.5 + F 4.0 +
  gap 0.3 + boss 7.2 = 12.0, so the tip ends flush with the horn's inner face, full nut engagement,
  nothing under the horn.

**Changes**: 1.5 mm over the horn screw head instead of minus 1. No screw head in the 0.5 mm gap over
the servo tower at all. F can be fitted with the horn already on the servo.
**Cost**: a horn design (8 prints). All four F parts rebuilt with a flatter arm from 4 to 7; on the
end legs the pad (7.5..11.5) is nearly level with the fork cheek (8.7..12.7). Simulator joint-4
depth 7 becomes 11.25.
**Could break**: the neighbour F against F clearance (1.5 mm in the saved pose, and the pair that
clashed before) must be swept again. The crank pin load sits 4.25 further out on the servo shaft.
A printed spline socket this small may strip at stall torque: print one hub and test it on a servo
before the rest. The shaft and screw-head heights are from the reference model; measure a real servo.

## 3. Joints 6 and 7: M2.5 x 16 at those two joints, no CAD change

- Stack: washer 0.5 + sleeve 12.8 (12.6 + 0.2 so it does not pinch) + washer 0.5 + nut 2.0 = 15.8.
- 16 screws, 16 nuts, 32 washers, 16 sleeves of 12.8. Heads toward the body, nuts outside.
- Swept with dummy fasteners (r 2.9, 1.9 proud inside, 2.7 outside) on the real motion, same leg:
  closest is 3.29 mm (middle leg, joint-7 nut to B, pose 90). Everything else is 6.5 or more.

**Why not recesses or nut pockets**: they need cuts in the B and F fork solids, which are the
fragile ones (one of them rejects booleans), and a recessed head leaves only 0.25 mm of lip to
retain the Ø4 sleeve.
**Cost**: one more screw length to buy. It overrides "always M2.5 x 12" for these 16 screws.
**Could break**: nothing in the same leg. Neighbouring legs were not swept with the dummies; add
them to the leg-against-leg check. A nyloc nut would need 18 mm.

## 4. Servo bar under the pivot: delete the insert pocket

- In `servo_bar.py` remove the `makeCylinder(1.75, 4.0, ...)` cut. Keep the Ø2.2 pilot right through.
- Change the rail's bottom outer edge from the 1.2 fillet to a 0.5 chamfer.
- Wall under the pivot goes from 1.05 (0.5 at the fillet) to 1.7 (1.2 at the face). 2.9 above.
- The M2.5 x 12 threads straight into the plastic: 12 minus washer 0.5, B 4.0, gap 0.3 leaves
  7.2 mm of thread. The sleeve gets a flat seat instead of a pocket mouth.

**Changes**: also settles the clash with "no heat-set inserts".
**Cost**: nothing extra; it is the same rebuild as fix 1.
**Could break**: threads cut in PLA last maybe five to ten removals. A trapped nut does not fit
(5.0 across flats would leave 0.3 mm under it), and the rail should not grow downward: it would
cover the upper servo flange screws.

## 5. Abdomen rim and slot feather edges: three numbers in `abdomen3.py`

- `LEDGE` 0.8 to 0.5 on the sides and rear, and **0 on the front** (the lid's front edge stops at the
  bay wall line, x -6.45, instead of -5.65).
- `RB` (bottom outer edge) 1.5 fillet to 0.5.
- `S_MOUTH` (slot funnel) 1.5 to 0.8.
- Result: rim round the lid 1.5 thick, about 1.45 at the bottom edge (was 1.2 and 0.6). Wall between
  each slot and the lid recess 2.0, and 1.2 at the funnel (was 1.2 tapering to a hole).

**Cost**: bowl and lid reprint; lid plate 0.3 smaller a side. Outside size unchanged, so leg
clearance is unchanged.
**Could break**: the lid's seat is only 0.35 wide on three sides and absent on the front. That is
enough as a stop, because the battery pushes the lid out, not in. A 0.8 funnel still guides the
rail (its top has a 2.5 chamfer and 0.5 play).

## 6. Lid lip: leave it at 1.0, and add a detent instead

- Thickening it is the wrong trade. The lip can only grow inward, and a 70 x 60 battery already
  touches it. Slice the lid with variable line width (Arachne) or 0.5 mm lines and 1.0 prints as
  two solid lines.
- What is worth changing: the lid is the floor under the battery, held by a 0.15 mm fit alone.
  Raise `LIP_H` 3 to 5 and put a bead 0.3 high, 1 wide, 20 long at the top of the lip on each long
  side, with a matching 0.3 groove in the bay wall (wall 2.0 becomes 1.7 there).

**Cost**: two small features. Lip strain at snap-in is about 1.5 percent, inside what PLA takes.
**Could break**: nothing in the fit of the battery (the lip only gets taller, outside the battery).
If a groove in the wall is unwelcome, skip the bead and keep everything as it is.

## 7. Print folder

**Stale, move to `cad/old-versions/`**: `spoide_center_body.stl`, `spoide_center_joined.stl`, `_v2`, `_v3`
(old 61.5 mm body).
**Re-export when the crescents land**: all eight `leg_B_*` and `leg_F_*` (the four F files are from
00:46, before any bridge change).
**Missing**: D end, D middle (after the new holes), G end, G middle and their mirrors, both servo bars,
the horn once designed. Hold the dome until the body redesign.
**Export each file already turned onto its bed face**, with a short parts list beside them.

| Part | Count | Bed face | Why |
|---|---|---|---|
| Body half A, half B | 1 each | Upright, as exported (robot's underside down) | Same way up as the test print that fitted the servos; the teardrop holes are made for it; the dovetail rail prints vertical. Servo pockets are 12 mm bridges. |
| Abdomen bowl | 1 | Front face down | 1105 mm² on the bed; bay roof becomes a 26 mm bridge; slots and wire notch are short bridges; no supports. As exported it would stand on 89 mm² of rim. |
| Lid | 1 | Plate down, as exported | Flat, no overhang. |
| Hourglass (pink) | 1 | Flat, as exported | Flat, 1.2 thick: three layers at 0.4, or six at 0.2. |
| Servo bar A, B | 1 each | Wall face down | 901 mm² on the bed, 2 percent overhang, pivot holes vertical and round. |
| D end, D middle | 4 each | Flat | 159 to 180 mm² on the bed. D is symmetric, so no mirror file is needed. |
| G end, G middle, and mirrors | 2 of each of 4 files | Flat lap face down | 305 mm² on the bed; dome and point face up. |
| B and F, all 8 files | 2 of each | Pins vertical, **outer face down** (joint 8 or 9 pad on the bed) | Supports either way. Outer face down needs 3.0 to 4.5 cm³ of support height-volume against 4.7 to 7.9 the other way, and keeps the fork low. Only 25 to 31 mm² touches the bed, so use a brim. |

**Could break**: the B and F choice is a judgement from overhang numbers, not a test print. Print one
middle-leg F first; it is the tallest (42 mm on a 27 mm² pad).

## Order I would do them in
1. Swap the frames file and recheck the crescents (8), before anything is written.
2. Servo bar: SX, pocket and chamfer in one rebuild (1 and 4), then shift the legs.
3. Horn and F pad (2), then the neighbour sweep with fastener dummies (2 and 3).
4. Abdomen numbers (5, 6).
5. Clean and refill the print folder (7).

Scripts and raw output for this pass: `/tmp/juno-review/s9.py`, `s10.py`, `s10.txt`,
`frames-from-cad.json`.
