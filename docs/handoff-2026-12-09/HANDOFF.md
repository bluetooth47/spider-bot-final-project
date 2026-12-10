# Spider CAD hand-off, 2026-12-09 (from the voice session)

The user has gone to sleep. You're working alone in a terminal. You may use subagents.
Keep `STATUS.md` (next to this file) current. It is what you resume from after a usage pause.

## The job
Fix everything in Juno's review except anything about the abdomen (bowl, lid, lip, hourglass, rim, slots: leave all of it).
- Findings: `juno-review/FINDINGS.md`.
- Recommended fixes with numbers: `juno-review/RECOMMENDATIONS.md`. Follow its order, skipping items 5 and 6 (abdomen). For item 7, don't touch the abdomen print files.
- Also finish the knee bridges (below). That's step one, because the files currently hold a wrong one.

## User decisions already made (don't re-ask)
- Knees: **option 2**. Keep today's patched parts (repaired B/F) and add a slim, smooth crescent bridge. Don't rebuild B/F from `legs_final.py`: it no longer reproduces the saved arms (off by 0.3 to 1.6 mm; a later arm tweak isn't in the script).
- The user likes the crescent look (smooth swell, tangent to the knuckle at both ends, r 4.5 to about 7.5, 1.5 fillets on the outer faces). They said the flush-cut leftovers of the old bridge aren't smooth. Option 2 accepts some seams, but keep them as clean as you can.
- Juno's recommendations 1 to 4 and 7 are wanted (pivot shift and servo bar SX, horn redesign plus F pad step-out, M2.5x16 at joints 6 and 7 (a parts-list note, no CAD change), delete the servo bar insert pocket and chamfer the edge, tidy the print folder and export the missing parts on their bed faces).
- Abdomen: ignore.

## CRITICAL, first thing
1. **The frames file used for every sweep today was wrong.** `/tmp/legcfg/frames-wide.json` (copy: `frames-wide-REGENERATED-WRONG.json`) has the wrong F47 and the middle legs on the wrong branch. Use Juno's `docs/leg-config/frames-from-cad.json`, solved from the CAD; pose 0 matches the assembly to 0.001 mm. Add the distance guard Juno suggests to `docs/cad-scripts/assembly_check.py`.
2. **The B parts saved right now have a wrong knee bridge.** `spoide_legs.FCStd` and the 8 `Leg*_B` copies in `spoide_assembly.FCStd` carry my first "block" web (`cad-scripts/knee_bridge.py`: end legs centred +95° with a 100° span, middle legs -75° with 110°, measured from B→8). On the real motion D sweeps B end +46.8..+94 and B mid +23.1..+80.1, so **the end-leg block web sits in D's path**. Replace it. The F parts in the files are the original (artifact-fixed) F with the thin (about 1.1 mm) original bridge, which is clear of D on the real motion.
3. Real D sweep ranges, in each part's stored frame (0 = toward joint 8 for B and joint 9 for F, positive toward +Z; mirrors flip the sign; check that this convention matches the brep frame before you use it):
   - B at joint 6: end legs +46.8..+94.0, middle legs +23.1..+80.1
   - F at joint 7: end legs -120.2..-86.5, middle legs -152.6..-104.3
   - The crescent must stay out of these, plus D's arm half-width (D is 7 wide, plus 0.5 clearance, so about asin(4/r)). The original bridge centres (B -90°, F +65°) were clear. They were only thin because fork_bridge drew a straight chord, which the r4.8 clearance cut removed.
   - My crescent placements in `breps/cres/final_*` (B end +95/120, B mid -41/120, F end -120/100, F mid -165.5/120) were chosen against the WRONG motion. Recompute them, and don't write them in as they are.

## State of the files (all saved from the FreeCAD GUI)
- `cad/spoide_legs.FCStd`:
  - artifact repair on B/F End/Mid and mirrors (stray open wires on planar faces rebuilt with FaceMakerBullseye);
  - D_MidLegs (and mirror) now have their 2 missing Ø4.1 holes (Juno #1, done; coaxial with B/F);
  - B has the wrong block web (above).
- `cad/spoide_assembly.FCStd`: the same changes on all Leg* copies (16 B/F with the artifact fix, 8 B with the block web, 4 Leg2/3 D with holes).
- Backups in `cad/old-versions/`:
  - `spoide_legs.before-artifactfix.FCStd` and `spoide_assembly.before-legfix.FCStd`: originals;
  - `*.before-kneebridge.FCStd`: after the artifact fix, before the block web (B there still has the 0.4 mm² slivers);
  - nothing between the block web and the D holes.
- `print/leg_B_*.stl`: block-web version, wrong. `print/leg_F_*.stl`: artifact-fixed originals. Re-export after the knees are done.
- `docs/CAD-NOTES.md` has sections "Leg artifact fix" and "B knee bridge rebuilt". The second one describes the wrong block web: correct it in place (the project rule is to correct, not append a second truth).

## Breps and scripts (copied out of /tmp)
- `breps/src/*.brep` (+ `meta.json`): all 16 leg parts as originally saved, in their stored frame with Placement reset.
- `breps/out/*.brep`: artifact-repaired B/F and mirrors. `*.prebridge.brep` = repaired B before any web, which is the right base for a new crescent. The non-prebridge B_*_Shape files are the block-web versions.
- `breps/cres/final_*.brep`: crescent attempts (wrong angles, see above), with the old bridge stripped from the gap layer and its rim leftovers cut flush.
- `legfix-scripts/`:
  - `refaces3.py`: the face repair;
  - `mkmirror.py`: mirror = exact reflection of the repaired original, fitted by vertices;
  - `cres/build.py` and `cres/fend3.py`: crescent builder. F_EndLegs only fuses cleanly at some placements, so scan centres and spans;
  - `cres/nubs2.py`: flush-cut of the old remnants;
  - `cres/chunk.py`: sweep in pose chunks.
- Writing back to the files: see the transcript. The shapes go in with `transformShape(M, True)` so the geometry is baked. A mirrored shape carries a hidden Location, so bake it before setting Placement. Assembly copies are fitted against `old-versions/spoide_assembly.before-legfix.FCStd` (exact vertex fit, then `L = inv(placement) @ W`) and verified vertex by vertex (median 0).

## Rules that bit today
- FreeCAD runs the GUI on the centre monitor (DP-6, workspace 24). Save .FCStd **only from the GUI** (MCP execute_code). Headless saves drop colours.
- Heavy work goes headless: `systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=10G -p CPUWeight=20 freecadcmd -c "..."`. Use one process per mesh deflection.
- **Sweeps leak memory across poses**: one pose is about 300 MB and seconds, but a 30-pose loop in one process was OOM-killed even at 14 GB. Run 3 to 5 poses per process (see `cres/chunk.py`) and aggregate the results.
- FreeCAD's Shape.Volume is unreliable on these lofted parts. Verify by vertex matching and mesh checks, not by volume.
- Bounding boxes of B-spline parts are loose. Don't use them to prove a placement.
- Back up before every write (`cad/old-versions/<file>.before-<what>.FCStd`). Update CAD-NOTES after each step.
- Juno (another agent) may take analysis only while `claude-usage` shows the 5-hour session under 50%.
- Never touch the Claude desktop window on the right monitor (workspace 11): it's the paused Agent Voice build manager. Don't start or resume it.
- Mock-ups and pictures go full screen on the rightmost monitor (DP-5), on a spare workspace 12 to 14, never 11.

## Usage pauses
A governor watches this session. When the 5-hour or 7-day usage reaches 85%, it types a PAUSE message into this terminal. When usage resets, it types a RESUME message. On PAUSE: finish or safely stop the current step (never leave a FreeCAD write half done), write STATUS.md, then stop and wait. Don't start your own background `claude-usage wait`. On RESUME: read STATUS.md and carry on. You can also check `claude-usage` yourself before each big step.

## When you finish
Update CAD-NOTES and STATUS.md with what was done, what was verified and what wasn't. Leave the FreeCAD GUI showing the full assembly. Send the user one phone notification with the `notify-phone` / ntfy skill saying it's done.
