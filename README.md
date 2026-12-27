# STILT

**Servo-Tilted Inline Lift Thruster**

A small hobby hover drone shaped like a slim rocket. A contra-rotating motor on a two-axis tilting mount lifts and steers it. It has no engine, fuel or payload.

**Status: unflown prototype.** Nothing here has been built or tested for real. The strength figures are estimates. Have someone qualified check the design before you power it with propellers on.

- 74 cm tall, 76 mm wide, about 960 g ready to fly (estimate)
- CRM2413 1300KV motor with 9-inch propellers, 3S 2200 mAh battery
- NxtPX4v2 flight controller with a 33 A motor driver, two FrSky M5213H servos, ESP32 link
- Carbon tubes: 4 legs at 384 mm, 4 body rods at 157 mm (6 mm outside, 4 mm inside)

## Folders

- `project/`: the design source in Partdown text files. `main.asm.txt` is the whole rocket, and `build_it.tab.txt` holds the parts list, wiring and test steps.
- `print/ready-to-print/`: 3MF files that can be printed now, in PETG.
- `print/wait-for-measurements/`: 3MF files that may change once the bought parts are measured.
- `print/stl-view-only/`: STL copies for viewing. Print from the 3MF files, because they carry the walls and infill.
- `early-concept/`: the first ideas, kept for history. Superseded.

## Printed parts

![All ten printed parts](print/parts.png)

| Part | Name | Status |
|---|---|---|
| A | Foot (print 4) | Print one, test the tube fit, then print three more |
| B | Nose, lower half | Ready |
| C | Nose tip | Ready |
| D | Balance collar | Ready |
| E | Leg hub | Wait: servos |
| F | Motor fork | Wait: motor screw holes, servo disc |
| G | Servo block | Wait: servos |
| H | Electronics plate | Wait: flight controller, ESP32, fuse holder |
| I | Battery deck | Wait: battery |
| J | Body tube | Wait: battery |

## History

Commits `v1` to `v6` are the saved versions of the 3D design, dated when the design page recorded them. `v6` was drawn a day before its date. Cached stress results and preview meshes are left out, because the design tool can rebuild them.

## Still to do

- Measure the bought parts and update parts E to J
- Write the ESP32 program that links the gamepad to the flight controller
- Set up the flight controller, then run the tied-down tests
