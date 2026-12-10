# Spider bot: parts list (2026-12-09, revised after the Fable review)

Eight legs, four per side. Legs 1 and 4 are "end legs", 2 and 3 "middle legs". Each side has one of each part
and its mirror image, so every leg part below is printed twice per robot.

## Printed parts (per robot)

| File in print/ | Qty | Notes |
|---|---|---|
| leg_B_EndLegs.stl, leg_B_EndLegs_Mirror.stl | 2 each | pins vertical, outer pad down: brim, and supports inside the fork |
| leg_B_MidLegs.stl, leg_B_MidLegs_Mirror.stl | 2 each | as above; print one middle B as a test first |
| leg_F_EndLegs.stl, leg_F_EndLegs_Mirror.stl | 2 each | as B |
| leg_F_MidLegs.stl, leg_F_MidLegs_Mirror.stl | 2 each | as B; print one middle F as a test first |
| leg_G_EndLegs.stl, leg_G_EndLegs_Mirror.stl | 2 each | lap face down |
| leg_G_MidLegs.stl, leg_G_MidLegs_Mirror.stl | 2 each | lap face down |
| leg_D_EndLegs.stl | 4 | flat; the same part on both sides |
| leg_D_MidLegs.stl | 4 | flat; the same part on both sides |
| horn_E.stl | 8 | inner face down; the same part on both sides. Print ONE and test it on a servo first (see below) |
| servo_bar_A.stl, servo_bar_B.stl | 1 each | wall face down; the same shape, exported for each side |
| body_one_piece.stl | 1 | one piece since 2026-12-09 (was two halves); body bottom on the bed; needs supports in the side servo pockets; has the 6 servo-bar pilots |
| abdomen3_bowl.stl, abdomen3_lid.stl, abdomen3_hourglass.stl | 1 each | the bowl needs full support under its roof as exported (review A6) |
| hat_base.stl | 1 | glue face down, no supports. Glued flat on the body front (replaces the dome) |
| hat_shell.stl | 1 | upright on its seat; supports under the brim curl and under the crown ceiling behind the back plate, or resin. Press fit on the base lips |

The Ø4.1 pin holes have 0.05 radial clearance on the Ø4.0 sleeves in the CAD; expect to ream them.

## Fasteners

Every leg joint uses an M2.5 screw with a 4.0 mm OD sleeve through the 4.1 mm holes. The parts turn on the sleeve,
and the screw clamps the sleeve, not the parts. Sleeve length is the stack plus 0.2, so it doesn't pinch. Stack
heights come from the CAD: plates 4.0 thick, 0.3 running gaps. Lengths marked "check" haven't been test-fitted.

| Joint | Parts | Screw | Per robot | Stack and notes |
|---|---|---|---|---|
| 6 (B-D knee) and 7 (F-D knee) | B or F fork round D | **M2.5 x 16** button head | 16 screws, 16 nuts, 32 washers, 16 sleeves 12.8 | washer 0.5 + sleeve 12.8 (fork 12.6 + 0.2) + washer 0.5 + nut 2.0 = 15.8. Heads toward the body, nuts outside. A nyloc nut would need M2.5 x 18. |
| 4 (crank) | F on the horn's boss | M2.5 x 12 button head, from outside | 8 screws, 8 washers, 8 nuts, 8 sleeves 4.5 | washer 0.5 + sleeve 4.5 (F 4.0 + gap 0.3 + 0.2) + boss 7.2 = 12.2, so the tip ends 0.2 inside the horn's inner face. The nut sits in the horn's 5.2 AF x 2.2 pocket before the horn goes on; pushed to the bottom, it engages its full 2.0. Nothing longer than 12 fits: the servo tower is 0.5 behind the horn's inner face. |
| 8 (B-G) | B's outer cheek on G | M2.5 x 12 | 8 screws, 8 nuts, 16 washers, 8 sleeves 8.5 | B 4.0 + gap 0.3 + G 4.0 = 8.3 (G has a flat r 3.5 seat, 4.0 thick, round the hole); washer + sleeve 8.5 + washer + nut = 11.5 |
| 9 (F-G) | F's outer cheek on G | M2.5 x 12 | 8 screws, 8 nuts, 16 washers, 8 sleeves 8.5 | F 4.0 + gap 0.3 + G 4.0 = 8.3, as joint 8 (G is spot-faced at 9 too) |
| 2 (B on the servo bar) | B on the rail | M2.5 x 12, threaded into the rail's 2.2 pilot | 8 screws, 8 washers, 8 sleeves 4.5 | washer 0.5 + sleeve 4.5 (B 4.0 + gap 0.3 + 0.2) leaves 7.2 of thread in the plastic (no insert, no nut) |
| Servo bar tabs | rail to body | M2.5 x 10 (check) | 6 (3 per rail) | tabs 4.5 thick, Ø2.8 clearance hole, Ø5.2 x 1.5 counterbore: the head clamps 3.0, leaving 7.0 of thread in the body (at least 12 of solid behind, at x 21.125 / 46.125 / 71.125, z 27). The 2.2 x 8 pilots are modelled in the body (since 2026-12-09). |
| 1 (servo shaft) | horn E on the servo | the servo's own screw | 8 | through the horn's 2.3 mm cap hole. A 4 x 1.5 head tops out 1.5 under F on all legs (the middle-leg F arm was rebuilt without its lip, 2026-12-09). Measure the real head: over 3.0 high touches F. |

## Totals per robot
- M2.5 x 16: 16. M2.5 x 12: 32 (joints 2, 4, 8, 9). M2.5 x 10: 6 (tabs, check).
- M2.5 nuts: 40. M2.5 washers: 80.
- Sleeves, 4.0 OD: 16 x 12.8, 16 x 4.5, 16 x 8.5.

## Test first
The horn's spline socket is a plain 5.0 mm bore in the CAD, the same size as the reference servo's shaft. Print one
horn and test it on a servo before printing all eight. Then test one middle B and one middle F, which need supports
inside the fork.
