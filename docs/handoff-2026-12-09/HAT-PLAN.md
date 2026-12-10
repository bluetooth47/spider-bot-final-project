# Hat build plan (mock-up 46), 2026-12-09

Written by the lead (Fable) after reading everything in HAT-PROMPT step 0. Builders are Opus agents; the lead
reviews and re-runs every check. Status and results: `HAT-STATUS.md`. All sizes in mm, robot frame: x forward
(body front 92.25), y across (body 0..45.5), z up (body top 38).

## 1. What was measured before planning (probes in /tmp/hat/probe, read-only copies in /tmp/hat/copies)

**Seeed's model** (`xiao_esp32s3_sense.FCStd`, global placement; X along the board, Y up, Z across):

| Item | Measured | Mock-up 46 said |
|---|---|---|
| XIAO PCB | X -8.673..12.282, Y -0.250..1.000, Z -15.001..2.779 | Y -0.2 |
| Sense PCB | X -8.973..5.703, Y 3.93..5.18 | same |
| microSD socket | X 0.33..15.39, Y 6.60..8.25; card mouth Z -12.417..-1.437 | same |
| USB-C | X 5.909..13.809, Y 0.01..4.21, Z -10.589..-1.649 | same |
| Camera connector | X -8.843..-2.843, Y 5.17..7.621; 24 pins centred on **Z -6.080** | - |
| Flex tail (stiff, in the connector) | X -7.2..-2.2, Y 5.60..5.88, 12.5 wide | - |
| Free flex | **6 wide**, 0.1 thick, **9.26 long** along its centre line | 12 wide, ~8.7 |
| Camera body | 8.0 x 8.0, back face to **2.10** | 2.55 |
| Lens holder collar | round **Ø7.85**, front face **4.00** from the back | "7.85 sq to 3.8" |
| Barrel | Ø6.32 to 4.75; crown Ø6.0 to 5.50; tip Ø4.05 at 5.76 | Ø6.32 to 4.8, 5.76 |
| Aperture | Ø1.5 hole in the tip face | Ø1.5 |

Seeed drew the camera and flex centred on Z -6.75, which is 0.67 off its own connector pins (Z -6.08). The real
flex must sit on the pins, so the camera is taken as centred on Z -6.08. With the mock-up's board placement that is
y 22.77, 0.02 from the hat's centre line. No board shift is needed.

**Body** (`spoide_center_body`, `spoide_assembly` halves, both 54596.232 mm³):
- Servo cavities: x 52.5..64.75 and 77.5..89.75, z 7.5..30.5, y 25.5..45.5 (side B) and 0..20 (side A).
- So the block is solid across the full width for x 64.75..77.5, and the centre web y 20..25.5 is solid everywhere.
- A cylinder r 6 at (71, 22.75) from z 7.5 to 38 lies wholly in solid: the Ø6 hole keeps 3.0 or more of wall.
- The channel is a pointed arch on the centre line: 9.5 wide at z 0.5, 6 wide at z 4, a point at z 7.07.
- The top is a closed plate at z 38 under the whole base footprint (1452 of 1452 samples solid at z 37.9).
- Tab-screw pilots at x 71.125, z 27 (not modelled) end at y 7 and 38.5 at most: 7.75 or more from the hole.

## 2. Decisions the 2D mock-up left open (lead's choices; everything else is mock-up 46 as written)

| # | Choice | Why |
|---|---|---|
| D1 | **Camera pocket 4.20, not 4.00**: back plate x 82.55..84.05 | The collar measures 4.00, not 3.8. The user's rule is "camera plus 0.2 play". 4.0 would give zero play. |
| D2 | Board placement as mock-up 46: x = 80.55 - X, y = 28.85 + Z, **z = 42.35 + Y** | PCB underside is Y -0.25, so 42.35 puts it on the ribs at z 42.10 (the mock-up used 42.3). |
| D3 | Brim underside z = 52 + 6u⁴, u = (y - 22.75)/26, constant along x; top = underside + 1.8 (vertical) | Exactly the mock-up's front view. Real thickness is 1.8 at the centre and 1.32 at the side tips. |
| D4 | Everything inside the crown band footprint (walls, fork, back plate) ends flat at z 52 | A flat seat on the base rim, and the fork and plate stand on the bed when printed. |
| D5 | Crown = the side-view polygon swept across y, cut with the front-view polygon swept along x | Both silhouettes match the mock-up. Gives a centre crease and pinched sides, all flat facets. |
| D6 | Crown inner = each polygon offset 1.8 inward along the normal | A true 1.8 wall. The mock-up's own inner polygon thins the top to 1.27. |
| D7 | Fork and back plate run up to the crown's ceiling and across to both side walls | Stiff, and nothing floats. |
| D8 | **Lip** = two upstands on the inner 1.0 of the base's front and rear wall tops, 1.5 tall, y 11.65..33.85. Matching rabbets in the bottom of the crown's front and rear walls. Three 0.2-proud crush ribs on each lip's outer face | The crown and base walls only coincide at the front and rear. Lip ends on the crown's side walls locate y. Ribs make the press fit. |
| D9 | The Ø6 floor hole also cuts the rear rib where they cross | In the mock-up the rib covered half the hole. |
| D10 | Eye holes stay round Ø5.0 (no teardrop) | A 5 mm hole prints clean; a teardrop would show above the LED. |
| D11 | Body hole cut from z 38 down through the arch shoulders (cylinder z 0..38) | Stopping at 7.07 opens only a point. Below z 4 the channel is already wider than the hole. |
| D12 | In the assembly the Dome is hidden, not deleted | Reversible. It stays in `spoide_center_body` untouched. |
| D13 | Concho rim gets a 0.4 chamfer | Removes a sharp printed overhang edge; Ø13 and 1.2 proud are unchanged. |

## 3. Numbers (single source: `docs/cad-scripts/hat_params.py`)

**Base** (`Hat_Base`, one print, glue face down):
- Box x 62.80..92.25, y 0.25..45.25, z 38..52. Cavity x 64.60..89.85, y 2.05..43.45, z 39.6..52, open at the top.
- Ribs: x 69.05..71.05 and 87.05..89.05, y 13.35..32.15, z 39.6..42.1.
- Rear window: through x 62.8..64.6, y 16.25..29.25, z 41..51.
- Eye holes: Ø5.0 through the front wall, axes along x at y 10.25 and 35.25, z 44.5.
- Cable hole: Ø6 vertical at (71, 22.75) through the floor and the rear rib.
- Rear lip: x 63.60..64.60, y 11.65..33.85, z 52..53.5. Front lip: x 89.85..90.85, same y and z.
  - Top outer edge chamfered 0.6 (lead-in).
  - Crush ribs 0.8 wide, 0.2 proud, z 52..52.9, at y 14.0, 22.75, 31.5: on the rear lip's rear face and the front
    lip's front face.

**Shell** (`Hat_Shell`, one pink print):
- Brim: ellipse centre (77.525, 22.75), 54 x 52 (x 50.525..104.525, y -3.25..48.75), D3 surface.
- Crown outer, side view (x, z): (62.8, 52) (62.8, 53.8) (64.8, 69.7) (71.6625, 70.5) (78.525, 68.0) (85.3875, 70.5)
  (92.25, 69.7) (92.25, 52).
- Crown outer, front view (y, z): (9.75, 52) (9.75, 53.8) (11.75, 69.7) (17.25, 70.5) (22.75, 68.0) (28.25, 70.5)
  (33.75, 69.7) (35.75, 53.8) (35.75, 52).
- Inner cavity: D6 offsets, carried down through z 52. Inner faces at the band: x 64.60 and 90.45, y 11.55 and 33.95.
- Fork: x 88.25..90.45 across the cavity. U-slot 6.6 wide (y 19.45..26.05), open at z 52, round top r 3.3 centred
  (y 22.75, z 60), 1.2 x 45° lead-in at the bottom.
- Back plate: x 82.55..84.05 across the cavity. Notch y 16.25..29.25 from z 52 to 57.5.
- Concho: Ø13 cylinder x 92.25..93.45 at (22.75, 60), rim chamfer 0.4.
- Lens hole: cone Ø4.0 at x 90.45 to Ø9.5 at x 93.45, through the outer wall and the concho.
- Rabbets, each across y 11.55..33.95: 1.1 deep from z 52 to 53.0, a 45° slope to 53.6, flat to the cavity.
  - Rear: x 63.50..64.60. Front: a groove x 89.75..90.95 (the fork keeps a 1.5 foot behind it).

**Reference parts** (for checks and pictures, not printed):
- Board: Seeed's solids under D2.
- Camera upright: lens axis +x, flex edge down, back face x 84.25, lens centre (y 22.75, z 60), tip x 90.01.
  Map from Seeed's global: x = 84.25 + (Y - 7.95), y = 29.50 + Z, z = 56.0 + (X - 4.75).
- LEDs: Ø5.0 x 8.6 with a round tip at x 95.25 (3 proud), flange Ø5.8 x 1.0 at the back.

**Body cable hole:** cylinder r 3, axis z at (71, 22.75), z 0..38, cut from both halves.

## 4. Files

| File | What | Made by |
|---|---|---|
| `docs/cad-scripts/hat_params.py` | every number above, plain Python | agent A |
| `docs/cad-scripts/hat_build.py` | builds both solids headless, writes `cad/spoide_hat.FCStd`, BREPs, STLs | agent A |
| `cad/spoide_hat.FCStd` | `Hat_Base`, `Hat_Shell`, reference group (board, camera, LEDs) | agent A |
| `print/hat_base.stl`, `print/hat_shell.stl` | base glue face on the bed; shell upright on its seat | agent A |
| `docs/cad-scripts/hat_body_hole.py` | stages the groove: cut halves as BREPs + manifest in `/tmp/hat/stage`, check C8 | agent B |
| `docs/cad-scripts/hat_apply_stage.py` | GUI-side apply: backups, groove feature, hat into the assembly, save | agent B |
| `docs/cad-scripts/hat_check.py` (+ `hat_sweep.py`, `hat_print_check.py`) | checks C3..C12 on the built solids | agent C |
| `docs/cad-scripts/hat_render.py` | section sheets and shaded views of the real solids | agent C |
| `docs/handoff-2026-12-09/hat-checks/` | raw check output | agents, then the lead |

How each solid is built in FreeCAD (Part workbench booleans, headless):
- Base: box minus cavity box, plus rib boxes, plus lip boxes with chamfer and rib prisms, minus window box, eye
  cylinders and the cable cylinder. All faces planar or cylindrical.
- Brim: closed profile in the y-z plane (BSpline through 161 points of the D3 curve, the same curve 1.8 higher,
  closed past the tips), extruded along x, then common with the elliptic cylinder.
- Crown: two polygon prisms, common. Inner cavity the same from the offset polygons.
- Shell = (brim + crown outer) - cavity + fork + plate + concho - slot - notch - lens cone - rabbets.
- Body hole: `PartDesign::SubtractiveCylinder` "CableHole" at the tip of `CenterBody` (local (71, 0, 0), axis local
  +y, R 3, H 38), so the linked and mirrored halves follow. In the assembly the two static halves get the staged cut
  shapes.

## 5. Checks (each measured on the built solids; C-numbers are used in HAT-STATUS)

| # | Check | Pass when |
|---|---|---|
| C1 | Every solid valid, one closed solid, mesh closed with no self-intersections at 0.03 | all true |
| C2 | Spec dimensions read back from the solids (section 3 list) | each within 0.01 |
| C3 | Camera from Seeed's solid, placed upright: collar on the fork, 0.2 to the back plate, 0.14 a side in the slot, no overlap; ribbon path from the stiff tail's end to the camera's flex edge | overlap 0; play 0.20 ± 0.01; path ≤ 8.7 at bend radius 0.5 |
| C4 | 90° cone from the Ø1.5 aperture through the lens hole | overlap with the shell 0 up to the concho face; report margins |
| C5 | Shell lowered 16 → 0 in 0.25 steps over camera, board and base | overlap 0 at every step |
| C6 | Base to each servo bar; shell to the bars; base on the body top | 0.25 each side; shell ≥ 9; overlap 0 |
| C7 | All 8 legs (B, D, F, G, horn) at all 120 poses against shell and base, KD-tree on 0.3 samples; placement guard against the saved assembly | guard ≤ 0.02; closest ≥ 3.0 |
| C8 | Cable hole: cylinder wholly in solid above the arch, wall to the cavities, open line of sight into the channel, coaxial with the base's floor hole | missing volume 0; wall ≥ 3.0; open |
| C9 | Printability: wall thickness by opposed rays; base overhangs and layer islands with the glue face down; shell support map upright | base: no support needed (only bridges ≤ 15 and hole tops ≤ Ø6); walls ≥ 1.0; shell: supports only under the curl and the rear ceiling |
| C10 | Board in the base: on the ribs, clear of walls, USB-C and SD mouth inside the window, LEDs clear, nothing above z 52, shell clear of the board | overlap 0; margins reported |
| C11 | Lip fit: clearances 0.1, seat contact at z 52, overlap only the designed crush-rib interference | as stated |
| C12 | STLs: closed, no self-intersections, same volume and box as the CAD, standing on z 0 | all true |

Reported but not pass/fail: where the 90° and 66° view cones meet the brim (the brim's front edge is 23.1° below the
lens axis), the open wedge between the base rim and the curled brim, and Seeed's own flex length.

## 6. Order of work

1. Agent A builds params, base, shell, references, the hat file and STLs; reports C1, C2.
2. Agent B, in parallel, stages the body groove and writes the apply script; reports C8. It reads copies only.
3. Lead reviews A and B: re-runs their checks, looks at sections.
4. Agent C writes and runs C3..C7, C9..C12 and the renders.
5. Lead reviews C, re-runs, sends failures back to an Opus agent with the exact failure. Repeat until all pass.
6. Codex final review (stdin prompt, images, medium effort, read-only, no sub-agents). Fix real findings, re-run
   Codex on the fix.
7. Apply the staged body groove and put the hat in the assembly, only if `spider-cad` is idle and FreeCAD has the
   three files open cleanly. Otherwise leave staged and notify. Then re-export the two body-half STLs from the saved
   CAD (old ones backed up to `cad/old-versions/`).
8. CAD-NOTES "Hat build (mock-up 46)" section, final picture on DP-5, clean-up, one phone notification.

## 7. Risks

| Risk | Handling |
|---|---|
| Ribbon is short: the path is 8.54 at bend radius 0.5 and passes 8.7 near radius 0.68 | C3 reports the curve. If the real ribbon is 8.7 the camera may sit a few tenths low; the slot only caps it from above. Seeed's model has 9.26. |
| The slot cannot lift a low camera (the mock-up said it would) | Reported. The lens hole has 0.56 of margin on the 90° cone. |
| Brim in view. Measured on the build (C4): a circular 66° cone already overlaps the brim (72.5 mm3); the view is clear to 20.6° below the axis, the brim front edge is 23.1° below it. Whether the real rectangular image shows the brim was NOT verified (needs the sensor's aspect and orientation). Corrected 2026-12-09 after the Codex review. | Reported for the user, not changed. |
| Open wedge between the base rim and the curled brim (up to 3.4 high at the sides) | Kept as drawn; it also vents the board. Reported. |
| Booleans on the BSpline brim fail or give a bad mesh | Brim is fused once, late; fall back to a faceted profile (0.02 chord) if validity fails. |
| Press fit too tight or loose off the printer | Crush ribs are the only tuned feature; noted for the first print. |
| Board is not clipped down (the design has ribs only) | Reported: tape or a drop of glue. Not redesigned. |
| The other session is editing the assembly or body | Step 7 is gated; nothing before it touches those files. |
| Headless save of a GUI file loses colours | Only the new hat file is saved headless. The three shared files are saved from the GUI only. |
| Memory leaks across poses | C7 moves point clouds with numpy, not shapes; FreeCAD only tessellates once. |
