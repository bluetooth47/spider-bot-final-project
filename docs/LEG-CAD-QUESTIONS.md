# Leg linkages into FreeCAD: what's left

Letters match mock-up 27 (the front-leg diagram). Write your answer under each question.

## Still open

Nothing blocks modelling. One thing to check once the body and horn are in CAD:

- **The screw head behind the horn.** An M2.5 button head is about 1.4 mm tall and 4.7 across. It
  turns with the horn, between the horn and the servo case, so the horn's underside has to stand at
  least about 1.7 mm clear of the case over that circle. If the stock horn sits lower, the head
  needs a recess or a different screw.

## Decided (2026-12-07)

- **Joint 4 sits 7 mm out** (was 6). The screw goes in from behind the horn, head toward the body,
  through the horn and F, with the nut on F's outer face in a pocket. Between horn and F there's room
  for an M2.5 washer: horn 2.5 + washer 0.5 + gap 0.25 + half of F 3.75 = 7. Stack: 2.5 + 0.75 + 7.5
  = 10.75, so an M2.5 × 12 would stick out 1.25 past F; the nut pocket there is 3.25 deep so the
  screw end sits flush.
- **The spring in F:** start with a medium-tension spring and print a couple of test copies (the F
  parts are much alike). Still to be designed: one printed PLA serpentine, about 5 mm of travel.
- **Joint 2 sits 6 mm out** (was 0), on a block on the body. B's end lies flat on the block's face,
  2.25 mm proud of the body side. The block is round, about 12 across, with the 2.8 hole and a nut
  pocket on the inside. Its exact shape is styled in CAD to flow into the body.
- With both changes the four legs still keep the six rules, and nothing collides at any timing (closest
  2.4 mm, legs 1–2). **Set these two depths in the simulator too:** joint 2 to 6 and joint 4 to 7,
  on every leg.
- **The file:** a new `~/Projects/spider-bot/cad/spoide_legs.FCStd`. A spreadsheet in it holds every number (lengths, bends,
  depths, bar size, fork and nut sizes), one PartDesign body per part, and the centre body linked in
  for reference. Everything stays editable in FreeCAD.
- **Order:** D first (the only flat part), then G, B and F. The spring stays a placeholder until it's
  designed.
- B, F and G are modelled as they are, bent or slanted in 3D; how to print them is your call.
- r = half the bar width = 3.75. M2.5 × 12 button heads with the head sunk 0.5 mm. Plain hex nuts in
  pockets 5.0 across the flats and 2.0 deep. Bars 7.5 × 7.5; turning holes 2.8.
- Tongue 5, cheeks 3.5, play 0.2 each side: a fork end is 12.4 across. D is the fork at 6 and 7, G at
  8 and 9; B and F are tongues.
- Servo spacing 25 mm; body 92.25 × 45.5 × 38 plus dome, updated in `spoide_center_body.FCStd`.
- The four legs as of 2026-12-07: legs 1–2 mirror 4–3. Numbers per leg are in mock-up 26.
