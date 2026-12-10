# Spider leg simulator layout specification

The main workflow is to edit a leg, check its motion and clearances, and inspect the worst contact when there is one. Keep a single continuously visible 3D scene for the body and four legs on one side. The active leg is the target for edits. Display visibility is controlled independently.

## Landscape layout at 1920 × 1080

| Region | Size and behavior |
| --- | --- |
| Left sidebar | **388 × 1080 px**, including its divider. The title, single Edit leg selector and tabs stay fixed. Only the selected panel scrolls. Use 16 px panel padding and compact labelled rows with exact values and units. |
| Sidebar tabs | Use two compact rows to fit full labels. Edit leg, Collisions and Project on the first row, Rules and angles and Measurements on the second. Keep the selected tab visibly marked and remember each panel's scroll position. |
| Main viewport | **1532 × 1080 px**. The 3D scene occupies the entire right column. The camera toolbar, status and transport are slim bands inside that column. Fit computes the usable drawing bounds between the bands and includes the visible body and legs. For inspection, Fit uses the involved legs around the contact. |
| Camera toolbar | A 44 px band along the inside top edge. Isometric, Side, Top and Front form a preset group. Fit sits beside the group as a separate action that preserves orientation and inspection mode. Overlays opens one menu. |
| Status | Three compact readouts at the right of the camera band. **Assembly collisions** opens Collisions and reports freshness or result. **Leg N rotation** shows full turn, jam angle, or cannot assemble. **Leg N rules** opens Rules and angles and reports the current six-rule result. |
| Playback | A 52 px band inside the viewport along the bottom. Play or Pause, direction, a full-width horn-angle scrubber with exact degree readout, and speed. Inspection replaces the live transport with both contact angles and Exit inspection. |

Keep real-size parts, the body and the selected leg visually legible against a subdued grid. Use text and a ring or outline for selection and collision states, and give subdued labels and control outlines measurable contrast in both themes. Preserve keyboard orbit, zoom and Fit. Let keyboard users reach all functionality through the sidebar, give fields programmatic names, and keep focus stable during edits and checks.

## Key states

- **Editing on Side.** Open Edit leg on the current leg and part. Place visible handles at editable joints. Selecting a handle highlights its linked fields and segments. Side drags change linkage shape and Top drags change joint depths. Locked or constrained handles indicate the reason and retain exact-value alternatives in the sidebar.
- **Inspecting a collision.** List leg pairs by worst result first, then order contacts within each pair by greatest overlap and smallest clearance. Show the two parts, signed clearance or overlap, and their horn angles. Selecting a row temporarily pauses playback, frames the contact and emphasizes the involved parts. Hold the pose while orbiting, changing presets or fitting. Exit inspection restores the original horn angle and play state, camera, overlay and per-leg visibility settings, and prior editing selection. When geometry changes, mark the contact as stale and restore the pre-inspection view before showing fresh results.
- **Checking and stale data.** Keep the previous list visible with a Stale or Checking label and disable its inspect actions until current results arrive. Distinguish overlapping, within margin, cleared and incomplete results. Name excluded legs or pairs when a solution is unavailable. Show the timing mode and sample step. Label estimates as such. Announce completed summaries and preserve row focus when the row still exists.
- **Rule reached while dragging.** Name the rule next to the affected setting in Edit leg and show the retained value. A protected drag keeps the last valid pose. A bounded numerical edit reports the applied value. With protection disabled, keep the proposed edit and show the violation beside the field and in the rules readout. Keep secondary feedback in the sidebar so the model stays visible.

## Current control inventory

| Current control or readout | New location and behavior |
| --- | --- |
| Editing leg selector for legs 1–4 | Sidebar header. Keep one selector, labelled with the leg number and position, shared across all tabs. |
| Per-leg “starts at” phase | Edit leg → Timing. Use degrees relative to the assembly reference angle. |
| Change assembly with Switch | Edit leg → Timing and assembly. Show the active solution and total available at 0°, and retain the existing switch behavior. |
| Bar length sliders and exact fields for B 2–6, B 6–8, D 6–7, F 4–7, F 7–9, G 8–9 and G 9–foot | Edit leg → matching part. Keep both the slider and exact millimetre input. |
| B, F and G bend sliders and exact fields | Edit leg → matching part, beside its segment lengths. Label the joint and show degrees. |
| E horn length slider and exact input | Edit leg → E · Horn → Length. |
| Maximum horn length | Edit leg → E · Horn → Shared horn limit. Identify its scope and label it as an edit limit. Refer to the assembly clearance check for collision results. |
| Joint 2 forward and above shaft offsets | Edit leg → Joint 2 · Body pivot. Show both values and the existing locks. |
| Per-setting locks | Edit leg → next to the original length, bend, horn and pivot fields. Reflect locks in drag handles, number fields and paired edits. |
| Depth sliders and exact inputs for joints 1, 2, 4, 6, 7, 8, 9 and foot | Edit leg → Joint depths. Also surface each part's endpoint depths inside its inspector, using the same values. Top offers direct manipulation. |
| Jog start and end percentages for B 2–6, B 6–8, F 4–7, F 7–9 and G 9–foot | Edit leg → the corresponding segment → Jog, beside its shape and endpoint depths. |
| Per-leg horn post length | Edit leg → E · Horn → Post length. Collisions → Check settings links here and displays the current leg's value. |
| Six rule pass/fail indicators and explanations | Rules and angles → Linkage rules. Name the rules and show the affected joints or parts. |
| “Don't let me break a rule” | Rules and angles → Prevent new rule violations. Keep the original guard and explain its effect inline while editing. |
| Pair-setting selectors, same amount, keep equal, opposite amount, add and remove | Rules and angles → Paired settings. Make existing pairs visible from their Edit leg fields. |
| Current bar and joint angles and full-turn min/max | Rules and angles → Angle table, scoped to the active leg and labelled with the current horn angle. |
| Joint 6–8–9 angle limit and observed range | Rules and angles → Angle checks. Keep the existing 180° crossing check and reported range. |
| “Show bar angles on the drawing” | Overlays → Bar angle labels, connected to the shared 3D view. Retire the old toggle that drew onto the hidden 2D canvas. |
| Bar envelope size, fork width, horn thickness, hub radius, boss radius and post radius | Collisions → Check settings → Shared part sizes. Use millimetres and describe the actual check geometry. |
| Warning gap or margin | Collisions → Check settings → Minimum clearance. |
| Check any timing or only configured phase | Collisions → Check settings → Timing mode. Keep the sampling assumptions visible with the results. |
| Automatic collision checks, pair results, Show buttons and More disclosure | Collisions → Results. Keep automatic checking, pair grouping and access to every contact. Selecting a row inspects it in the same view. |
| Side projection length, outward step and true 3D bar length | Measurements → Bar lengths, scoped to the selected leg. Keep the full table. |
| Stride, lift, ground time in the 5 mm band and maximum foot depth below the shaft | Measurements → Foot travel, scoped to the selected leg. Keep all four readouts. |
| Copy active leg to a different leg or all others | Project → Duplicate to leg. Keep both destination choices and show the scope before applying. |
| Copy this leg to clipboard | Project → Export leg. Keep the clipboard action and show feedback. |
| Copy all four to clipboard | Project → Export assembly. Include the shared collision settings and per-leg state required for a round trip. |
| Optimizer presets | Project → Apply preset. Show which leg or assembly will be affected. |
| Load from box and JSON input | Project → Import settings. Keep paste and load, label the field, retain its contents on error, and report scope before applying. |
| Reset | Project → Reset selected leg shape and assembly. Label its current scope and offer undo for overwrites. |
| Browser autosave | Project → save status. Keep persistence and state its browser-local scope. |
| Light/dark switch | Project → Appearance. |
| Show legs 1–4 and “other three legs” | Overlays → Visible legs. Put individual toggles, Show all and Isolate active leg in one menu. |
| Real part sizes | Overlays → Real-size geometry. Keep the existing switch and clarify that it changes display only. |
| Foot paths and joint numbers | Overlays → Foot paths and Joint numbers. Keep both independent. |
| Old body and neighbouring servos checkbox, ghost poses checkbox, hidden servo selector | Retire these obsolete widgets. The body and servos remain part of the current 3D scene. Servo selection for editing uses the sidebar leg picker. |
| Home, Side, Top and Front | Viewport camera toolbar. Replace Home with explicit Isometric orientation and separate Fit. Side, Top and Front retain their projections. |
| Pan, orbit, zoom, double middle-click Fit, arrow keys, plus/minus and F | Viewport. Keep existing gestures and shortcuts and document them in contextual help. |
| Side joint drag and Top depth drag | Viewport handles, linked to exact controls under Edit leg. Contextual help says what the current view can edit. |
| Play/Pause, turning direction, horn-angle slider and degree readout, speed | Viewport bottom transport. Name the active leg whose horn angle is displayed. |
| Turn, rules and collision summaries | Viewport top status. Keep exactly three persistent readouts. Angle limits, assembly alternatives and detailed foot measurements live in their respective tabs. |

The three picture states to prepare from this spec are normal Side editing, temporary collision inspection, and a rule stopping a drag. Their geometry and numbers should come from the latest saved setup. If the live assembly is clear, use a separately labelled example contact to illustrate the inspection layout.
