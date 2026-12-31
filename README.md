# STILT

**Servo-Tilted Inline Lift Thruster**

A small hobby hover drone shaped like a slim rocket. A contra-rotating motor on a two-axis tilting mount lifts and steers it. It has no engine, fuel or payload.

![The rocket from the front and from a corner](rocket.png)

**Status: unflown prototype.** The electronics have arrived, and the parts are being printed. The strength figures are estimates, and the software has only flown in a simulator. Have someone qualified check the design and the wiring before you power it.

- 79 cm tall, feet 53 cm apart, body 76 mm wide, about 980 g ready to fly (estimate)
- CRM2413A 1300KV contra-rotating motor with 9-inch propellers, 3S 2200 mAh battery
- NxtPX4v2 flight controller with a 33 A motor driver, two FrSky M5213H servos, ESP32 link to a PS5 gamepad
- Carbon tubes, 6 mm outside and 4 mm inside: four legs at 400 mm, four body rods at 157 mm

## Folders

- [`desk-test/`](desk-test/README.md): how to connect and check the electronics on a desk, one piece at a time, with pictures.
- [`software/`](software/README.md): settings for the flight controller, a script that leans against pushes and feels the floor, and the ESP32's gamepad sketch.
- [`print/`](print/README.md): 3MF files for all eleven parts, with the order and the fits to check.
- `project/`: the design source in Partdown text files. `main.asm.txt` is the whole rocket, and `build_it.tab.txt` holds the parts list, wiring, assembly and test steps.
- `early-concept/`: the first ideas, kept for history. Superseded.

## How it flies

ArduCopter keeps it upright. It works out its height from the air pressure. Nothing on board can see the floor, so the pilot holds it in place, and a script helps by leaning against pushes. In the simulator, in 3 m/s (7 mph) of wind, that kept it 0.2 to 0.4 m from its spot on average, and never more than 0.8 m.

To land, it sinks slowly until it feels the floor. Then the script switches the motors off.

## Known weak spots

Estimates from the stress tests in `project/`, for a typical print. The margin is the strength divided by the load.

| What | Margin | Target |
|---|---|---|
| Hollow leg, 1 m drop (38 N at the foot) | 1.0 | 1.5: **fails** |
| Hollow leg, half-meter drop (29 N) | 1.3 | 1.3, a rough figure |
| Battery deck, crash (180 N from the battery) | 1.1 | 1.0 |
| Leg hub, first knock of a 1 m drop that lands leaning 5° | 1.5 | 1.3 |
| Leg hub, 1 m drop on one foot | 1.6 | 1.5 |
| Motor fork, 1 m drop (138 N from the motor) | 1.6 | 1.3 |
| Foot, 1 m drop (423 N) | 2.1 | 1.5 |

- A poor print is much weaker. It would break the deck, fork or hub at 0.4 to 0.9 times these loads.
- The legs fail the 1 m drop, so the feet should stay below half a meter. It's meant to fly on an overhead string until it's proven.
- Wind of 5 m/s (11 mph) brought it down in every simulator run.
- The height reading can be off by half a meter or more.
- There's one motor, one motor driver and one flight controller. If any of them dies in the air, it drops.

## History

Commits `v1` to `v31` are the saved versions of the 3D design, dated when the design page recorded them. `v6` was drawn a day before its date. Cached stress results and preview meshes are left out, because the design tool can rebuild them.

## Still to do

- Test the electronics on the desk, with no propellers
- Print the parts and check the fits: a tube in A, a bearing in F, a nut in G
- First run with the feet tied down, then low hovers on an overhead string
