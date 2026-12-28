# Fingers

All fingers share one foot: a hook under the carrier nose, a shoulder on top, a tongue that centres it, and **one M3 x 16 screw** (2.5 mm key) into an insert in the carrier. Gripping pushes the finger into its seat, so the screw only retains it.

![Wide, slim 75/90/100, blank 60/80/110](img/fingers.png)

| Set | Files | Length above upper pivot | Tool length closed / arms vertical | Advised load | Simulated? |
|---|---|---|---|---|---|
| Wide + TPU pad | `cad/step/finger_wide.step`, `pad_tpu.step` | 63 mm | 154 / 162 mm | 1 kg | yes |
| Slim 90 (reference) | `cad/fingers/finger_slim_90mm.*` | 90 mm | 181 / 189 mm | 300 g | yes, see below |
| Slim 75 | `cad/fingers/finger_slim_75mm.*` | 75 mm | 166 / 174 mm | 300 g | **no** |
| Slim 100 | `cad/fingers/finger_slim_100mm.*` | 100 mm | 191 / 199 mm | 200 g | **no**, weaker than 90 |
| Blank 60 / 80 / 110 | `cad/fingers/finger_blank_*` | 60 / 80 / 110 mm | yours to define | test it | **no** |

Add 10.5 mm with the camera flange. Slim tips are 8 x 3.5 mm with a V groove that holds a screw or a pin upright.

## Slim fingers: limits

- Keep the torque cap (35 %) and stay under 300 g per part.
- Simulated 150 N knock on the tip: safety factor 1.83 for a target of 2. Avoid knocks above 100 N.
- When almost closed, the tips rise about 0.7 mm for each 1 mm a finger travels. Near a table, open just wider than the part, or move the robot down while gripping.

## Changing fingers

1. Put the part down, open the gripper, switch 12 V off.
2. Remove one screw per finger, pull the finger toward the centre.
3. Push the other one in place and tighten lightly (about 0.3 Nm). No thread locker.
4. Change the robot tool length, and tell the software: `hippogripper --fingers slim ...` or edit `gripper.json`.

## Design your own

Start from a blank finger: keep the foot, tongue and screw hole, replace the bar. Print it lying on its side so the layers follow the gripping effort. A soft tip can be glued on the gripping face, or printed in TPU for light parts. If the gripping face moves, set its offset in `software/python/hippogripper/geometry.py`.
