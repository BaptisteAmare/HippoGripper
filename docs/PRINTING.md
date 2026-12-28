# Print guide

Settings below come from the CAD model. Printer used for plate layout: Elegoo Centauri Carbon 2, 0.4 mm nozzle, 0.2 mm layers, enclosed.

## Before the long prints

1. Print `cad/3mf/insert_test_coupon.3mf` (about 18 g). Fit one insert per hole with the soldering iron, let cool, screw in and pull. Keep the largest hole where the insert neither turns nor pulls out. Nominal: M3 = 4.0 mm (depth 7), M5 = 6.4 mm (depth 9.6). If yours differ, the CAD parts need that change before printing.
2. Print one front arm and the centring ring. M3 screws must pass, the 22 mm journal of the arm must measure 21.9 to 22.1 mm, and the ring must slide by hand into the robot flange.

## Material

**PETG** for all rigid parts (about 690 g), **TPU 95A** for the pads (about 40 g). The camera option adds about 260 g of PETG; a pair of slim fingers about 125 g. ASA holds better than PETG near warm servos; PA6-CF (dried) is stiffer and wears less on slim tips.

## Parts

| File | Qty | Colour | Walls | Infill | g each |
|---|---|---|---|---|---|
| base_flange | 1 | black | 6 | 60 % | 68 |
| centring_ring | 1 | grey | 5 | 100 % | 5 |
| shell_front | 1 | black | 5 | 40 % | 63 |
| shell_rear | 1 | black | 5 | 40 % | 58 |
| servo_cradle | 1 | black | 6 | 60 % | 90 |
| board_tray | 1 | black | 5 | 60 % | 8 |
| cover_front, cover_rear | 1 + 1 | grey | 4 | 100 % | 33 |
| arm_front_left / right | 1 + 1 | grey | 6 | 100 % | 22 |
| arm_rear_left / right | 1 + 1 | grey | 6 | 100 % | 20 |
| link | 2 | grey | 6 | 100 % | 28 |
| finger_carrier | 2 | black | 6 | 100 % | 39 |
| finger_wide | 2 | black | 6 | 50 % | 37 |
| pad_tpu (TPU 95A) | 2 | dark grey | 3 | 100 % | 20 |
| gear_arm_left / right | 1 + 1 | grey | 6 | 100 % | 3 |
| gear_idler_left / right | 1 + 1 | grey | 6 | 100 % | 5 |
| gear_pin | 2 | black | 6 | 100 % | 1 |
| sleeve_short | 4 | grey | 6 | 100 % | 3 |
| sleeve_long | 2 | grey | 6 | 100 % | 5 |
| camera_flange_adapter (option) | 1 | black | 6 | 100 % | 182 |
| camera_cradle (option) | 1 | grey | 6 | 100 % | 81 |

## Plates

| File | Content |
|---|---|
| `cad/3mf/gripper_without_camera-plate-1..3-petg.3mf` | all rigid parts, wide fingers |
| `cad/3mf/gripper_without_camera-plate-4-tpu.3mf` | the two pads |
| `cad/3mf/gripper_with_camera-plate-*` | same, plus the two camera parts |
| `cad/3mf/option_camera_flange_adapter.3mf`, `option_camera_cradle.3mf` | camera parts alone (adding the camera later) |
| `cad/fingers/*.3mf` | one finger each: **print two** |

The 3MF plates carry walls, infill and supports, which override the slicer's own values. Bambu Studio and OrcaSlicer show them as a height range under the part. Check them in your slicer: some slicers drop them.

**Two colours:** the plates group by material, not by colour. To get black and grey, print the parts per colour from the individual files in `cad/stl/` (already on their print face) and copy the walls and infill above.

**Supports:** only the camera flange adapter needs them. Lay every other part on the face it comes on.

## After printing

Open the clearance holes by hand (no power drill, it melts the plastic): 3.5 mm for M3 in the arms, 5.5 mm for through M5, 6.5 mm for the M6 holes of the base. Leave insert holes and the four small board holes alone. Sleeves must turn freely in the carriers and links.
