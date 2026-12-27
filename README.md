# STILT

**Servo-Tilted Inline Lift Thruster**

A small hobby hover drone shaped like a slim rocket. A contra-rotating motor on a two-axis tilting mount lifts and steers it. It has no engine, fuel or payload.

**Status: unflown prototype.** The strength figures are estimates, and the software has only flown in a simulator. Have someone qualified check the design before you power it with propellers on.

- 81 cm tall with its foam boots and nose cap, 76 mm wide, about 960 g ready to fly (estimate)
- CRM2413 1300KV motor with 9-inch propellers, 3S 2200 mAh battery
- NxtPX4v2 flight controller with a 33 A motor driver, two FrSky M5213H servos, ESP32 link to a PS5 gamepad
- Carbon tubes: 4 legs at 384 mm, 4 body rods at 157 mm (6 mm outside, 4 mm inside)

## Folders

- `project/`: the design source in Partdown text files. `main.asm.txt` is the whole rocket, and `build_it.tab.txt` holds the parts list, wiring, assembly and test steps.
- `software/`: settings for the flight controller, a script that leans against the wind, and the ESP32's gamepad sketch. Start with its [README](software/README.md).
- `print/ready-to-print/`: 3MF files that can be printed now, in PETG.
- `print/wait-for-measurements/`: 3MF files that may change once the bought parts are measured.
- `print/only-with-sensor/`: the clip for the downward sensor.
- `print/stl-view-only/`: STL copies for viewing. Print from the 3MF files, because they carry the walls and infill.
- `early-concept/`: the first ideas, kept for history. Superseded.

## Printed parts

![All eleven printed parts](print/parts.png)

PETG, 0.2 mm layers, no supports. Turn on a brim for B, C and J.

| Part | Name | Needed | Spares | Walls | Infill | Status |
|---|---|---|---|---|---|---|
| A | Foot | 4 | 2 | 4 | 50% | Print one, test the tube fit, then print the rest |
| B | Nose, lower half | 1 | 1 | 2 | 15% | Ready |
| C | Nose tip | 1 | 1 | 2 | 15% | Ready |
| D | Balance collar | 1 | | 3 | 30% | Ready |
| E | Leg hub | 1 | | 5 | 65% | Wait: servos. Changed in v7 |
| F | Motor fork | 1 | 1 | 4 | 40% | Wait: motor screw holes, servo disc. Changed in v7 |
| G | Servo block | 1 | | 4 | 60% | Wait: servos |
| H | Electronics plate | 1 | | 4 | 100% | Wait: flight controller, ESP32, fuse holder |
| I | Battery deck | 1 | 1 | 4 | 100% | Wait: battery. Changed in v7 |
| J | Body tube | 1 | 1 | 2 | 100% | Wait: battery |
| K | Sensor clip | 1 | | 4 | 50% | Only with the downward sensor |

The spares are the parts most likely to break in a crash. A leg comes out with one screw, and the nose and body tube with two each.

## How it flies

ArduCopter keeps it upright. Without the downward sensor it can't hold its place by itself, because nothing on board can see the floor. The pilot holds it in place, and a script helps by leaning against pushes. In the simulator, in 3 m/s (7 mph) of wind, that kept it about 0.4 m from its spot on average, and never more than 0.9 m.

## Known weak spots

- Falling flat on its side: the blades clear the floor by less than 7 mm, and the leg hub's estimated margin is 1.8 against a target of 2. It's meant to fly on an overhead cord until it's proven.
- Wind of 5 m/s (11 mph) blew it away in three simulator runs out of five.
- There's one motor, one motor driver and one flight controller. If any of them dies in the air, it drops.

## History

Commits `v1` to `v8` are the saved versions of the 3D design, dated when the design page recorded them. `v6` was drawn a day before its date. Cached stress results and preview meshes are left out, because the design tool can rebuild them.

## Still to do

- Measure the bought parts and update parts E to J
- Load the software and test it on the desk, with no propellers
- First run with the feet tied down, then low hovers on an overhead cord
- Add the downward sensor
