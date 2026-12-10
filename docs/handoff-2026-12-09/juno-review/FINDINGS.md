# Spider robot CAD review (Juno, 2026-12-09)

Read-only pass. Nothing in `~/Projects/spider-bot` was touched; I worked on copies in
`/tmp/juno-review/snap/` taken at about 01:00 (legs file as saved 00:46, so before any
B thickening). Coordinates are the assembly's (x along the body, front +x; side B is +y; z up)
unless it says "legs-file layout".

Already known and not re-reported: B_EndLegs InvalidCurveOnSurface, G nail mesh
self-intersections, the thin spot on part B.

## Findings, worst first

### 1. D_MidLegs has no pivot holes (blocks the four middle legs)
- `D_MidLegs` and `D_MidLegs_Mirror` in spoide_legs.FCStd, and their copies `Leg2_*_D`, `Leg3_*_D`
  in the assembly, are solid bars: no Ø4.1 sleeve holes at joints 6 and 7.
- Evidence: 30 faces against 32 on D_EndLegs, no r 2.05 cylinder faces, volume 936.6 mm³ against
  858.5 for the 1 mm longer end-leg D (the difference is two missing 4.1 × 4 holes), and every
  thickness sample is the full 4.0.
- B and F do have their holes at those joints and they line up, so only D needs the two cuts.
- No D print file exists yet, so nothing wrong has been exported.

### 2. Every leg pivot is 1.25 mm behind the real servo shaft
- Servo shafts (reference servos, cavities, flange screw holes) are at x = 8.625, 33.625, 58.625, 83.625.
- Horn hubs (joint 1) and the rail's joint-2 holes are at x = 7.375, 32.375, 57.375, 82.375.
  The legs hang off those, so the whole leg set is drawn 1.25 mm toward the tail.
- Source: `docs/cad-scripts/servo_bar.py` line 6, `SX = [7.375 + 25 * k ...]`. The simulator uses 8.625
  (`SERVO_END`). 7.375 is exactly the centre of the loose bounding box of the shaft face in the
  mirrored servo solids (x 3.625..11.125), which is probably where it came from; the shaft's end
  disc is at 6.125..11.125, centre 8.625.
- If printed as is: the horn goes on the real shaft, the rail hole stays 1.25 back, so joint 2 is
  not directly above joint 1. The ground link tilts 2.9° and every foot path tilts with it, the
  same way on all eight legs, so legs 3 and 4 stop being true mirrors of 2 and 1. Clearances in
  the notes (abdomen, F to F) were taken with the legs 1.25 off.
- Fix is small: SX to 8.625 + 25k in the servo bar, horns and legs re-posed +1.25 in x.

### 3. F runs over the servo shaft end with 0.25 mm, and the joint-4 screw head has 0.5 mm
- The shaft tip is at y 58.0, which is 0.5 beyond the horn's outer face (57.5). F's inner face is at 58.25.
- In the saved pose leg 1's F has 48 mm³ of material directly over the shaft end (a 2.5 radius
  column on the shaft axis), 0.23 above the tip. Legs 3 and 4 graze it (0.39), leg 2 is 1.15 away.
- Any horn retaining screw head (about 1.3 to 1.6 tall) sits right there. Unless the horn is fixed
  some other way, F hits it once per turn on the end legs at least.
- Same area, other side: the horn's inner face is at y 55.0 and the servo tower top is at 54.5.
  The joint-4 screw goes in from behind with a 1.4 mm button head at 6.5 from the shaft, over the
  Ø12 tower. 0.5 mm of room for a 1.4 head. (The notes list this as "to check"; it does not clear.)
- Horns are placeholders with no holes at all (each overlaps the shaft by 49.5 mm³), so this is the
  moment to settle it: thicker or dished horn, countersunk centre screw, F's pad stepped out.

### 4. Joints 6 and 7 are 12.6 mm thick, the screws are M2.5 × 12
- Fork cheek 4 + 0.3 + D 4 + 0.3 + cheek 4 = 12.6 outside to outside. The final B and F parts have
  plain 4.1 through holes, no nut pocket and no head recess (no such faces in the solids).
- A 12 mm screw does not come out the far side, so no nut. Needs 16 mm screws at joints 6 and 7
  (8 legs × 2), or recesses. Joints 2, 4, 8 and 9 are fine with 12 mm (stacks 4.3 to 9.25).

### 5. Servo bar: the joint-2 pivot boss is thin underneath
- Under each Ø3.5 × 4 pocket the rail has 1.05 mm of plastic (z 35.70 to 36.75), and 0.5 to 0.9
  where the 1.2 mm fillet on the rail's bottom outer edge cuts in. Above the pocket there is 2.25.
- This boss carries the whole leg's top pivot. A heat-set insert would melt through that wall.
- The pocket is sized for a heat-set insert, but the note of 2026-12-07 says no heat-set inserts
  (hex nuts in pockets). With no insert the 12 mm screw has only about 3.7 mm in the Ø2.2 pilot.
- The Ø4 sleeve also lands on a Ø3.5 pocket mouth: a 0.25 mm ledge.
- The rail cannot grow downward there (the servo flange is 0.2 below it), so the fix is the pocket:
  drop it and keep the plain Ø2.2 pilot (2.75 of wall under it), or use a nut trapped from behind.

### 6. Abdomen bowl: two thin places at the bottom
- Rim round the lid recess: the wall outside the lid plate is 1.2 mm and the rounded bottom edge
  takes it to 0.6 at z 0.3 (measured at x -40: y -9.15..-8.55). It runs the whole perimeter, and
  it is what the robot sits on.
- Between each dovetail slot and the lid recess (x -5.5..-4.3, across the slot's width, both slots):
  nothing at z 0.3 (the slot's bottom funnel breaks through into the recess), 0.5 mm at z 0.8,
  1.1 at z 1.4, 1.2 at z 1.9. A ragged feather edge 10 mm wide, twice. Above z 2 the wall is 2.0.
- About 690 mm² of the bowl's surface is on walls under 1.2, all of it in these two places.

### 7. The hourglass is not inlaid
- `Abdomen_Hourglass` is a 1.2 mm plate lying on the bowl's sloped top: the bowl is solid right
  under it, there is no pocket, and its top is 1.2 proud. Nothing locates it.
- The notes say inlaid. The roof under it is 5 to 10 mm thick, so a 1.2 pocket fits easily;
  give it 0.15 to 0.2 clearance a side. If it is meant to be glued on top, ignore this.

### 8. F fork bridges are 1.06 to 1.13 mm
- F_EndLegs: legs-file layout x -14.8..-12.3, y 12.8..17.2, z 55.4..58.8.
  F_MidLegs: x -8.8..-5.4, y 27.7..32.3, z 189..194. That is the web tying the two cheeks at joint 7.
- Just under the 1.2 line, and it is the part that keeps the fork from spreading.

### 9. Lid lip is 1.0 mm
- The press-fit lip (3 high, all round) is 1.0 thick, by design per the notes. With a 0.4 nozzle
  that is two walls with a gap. 1.2 or 1.6 would print solid. Lid side clearance is 0.15, as intended.

### 10. Print folder
- No print files for: D (both), G (both, plus mirrors), ServoBar_A/B, Dome, horns.
- Stale: `spoide_center_body.stl`, `spoide_center_joined.stl`, `_v2`, `_v3` are the old 61.5 mm
  body at 14.75 servo spacing. Easy to print by mistake.
- Orientation as exported: the bowl sits bay-down on 89 mm² of rim under a 3960 mm² ceiling.
  Front face down is the good one (1105 mm² on the bed, bay roof becomes a 26 mm bridge, slots lie
  on the bed). Body halves are exported upright; seam face down gives 2853 mm² on the bed, but
  one flank of the dovetail rail is then a 70° overhang. Leg files are not laid flat (known).

### 11. Dome
- Separate solid, 5 mm tall, touching the body top. Its rim tapers to zero all the way round
  (31 % of its surface is under 1.2), nothing fastens it, and it has no print file.
  Probably waiting on the body redesign; listed so it is not forgotten.

### 12. Small things
- Body halves: feather edges (0.06 to 0.75) where each cable exit meets the pointed arch, 4 per half.
  Cosmetic.
- FreeCAD's volume for the lofted parts is wrong: F_MidLegs 2010.6 against 1980 real (slices and mesh
  agree), G_MidLegs 1487 against 1424, G_EndLegs 1492 against 1455, B_EndLegs 2069 against 2078.
  Printing is unaffected, but do not use Shape.Volume to prove a repair changed nothing, or for mass.
- spoide_legs.FCStd carries 120 orphan BaseFeature objects from earlier rebuilds (136 in all, 16 used).
  That is most of its 43 MB.
- `CableChannel` in the centre body is suppressed and parked at x 81.6 with length 92.25. Harmless, stale.

## Checked and clean
- Static collisions, all 144 near pairs in the assembly: no overlaps except the eight horn
  placeholders on their shafts. Closest leg to leg 1.53 (F of legs 1 and 2).
- Every lap gap is 0.300. Sleeve holes are coaxial at every joint on all eight legs.
- Side A is an exact mirror of side B (0.00000 on every vertex). Handedness is right: side B legs
  1 and 2 use the originals, 3 and 4 the mirrors, side A the reverse.
- All 32 leg copies in the assembly match the legs file (volume, area, inertia, face count).
  Body halves, servo bars, dome, bowl, lid and hourglass match the centre-body file.
- All 13 current print files are watertight, one piece, manifold, consistently oriented, with no
  self-intersections, and are the same meshes as the CAD.
- Abdomen: 0.30 to the body's rear face, rail play 0.35 minimum and 0.5 elsewhere, lid 0.15.
- Servo bar tab screws have solid body behind them (22 mm at x 21.125, z 27).

## Limits of this pass
- One pose only (the saved one). I did not redo the full-turn sweeps.
- Thin walls were found by ray sampling, about 9000 points a part, counting only walls with two
  roughly opposed faces. Small features can slip between samples.
- Nothing was rendered or looked at; this is all measurement.

Scripts and raw output: `/tmp/juno-review/s1.py` .. `s8.py`, `s1.txt` .. `s8.txt`.
