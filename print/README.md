# Printing

PETG, 0.4 mm nozzle, 0.2 mm layers, no supports. Print the 3MF files: they carry the walls and infill, and the strength depends on those. Turn on an outer brim of 5 mm for A, B, C, J and L.

![All eleven printed parts](parts.png)

| Part | Name | Needed | Spares | Walls | Infill | Time, about |
|---|---|---|---|---|---|---|
| A | Foot | 4 | 2 | 4 | 100% | 2 h for four |
| B | Nose, lower half | 1 | | 2 | 15% | 2 h 10 min |
| C | Nose tip, with a hole for the string | 1 | | 2 | 15% | 2 h 10 min |
| D | Balance collar | 1 | | 3 | 30% | 50 min |
| E | Leg hub | 1 | | 5 | 100% | 6 h 40 min |
| F | Motor fork | 1 | 1 | 4 | 100% | 1 h 15 min |
| G | Servo block | 1 | | 4 | 100% | 1 h 20 min |
| H | Electronics plate | 1 | | 4 | 100% | 1 h |
| I | Battery deck | 1 | 1 | 4 | 100% | 1 h 30 min |
| J | Body tube | 1 | 1 | 2 | 100% | 2 h 50 min |
| L | Smooth nose tip, for flying without the string | 1, later | | 2 | 15% | 2 h 5 min |

The times are a slicer's estimate for a Bambu Lab A1 mini. L goes on a second B.

## Order and fits

1. Start with A, F and G from `ready-to-print/`. They're quick, and they show whether E will fit.
   - **A:** push a leg tube into each one. It should slide in by hand without wobbling. If it's tight, turn a 6 mm drill bit in the hole by hand. If it still won't go in, or if it wobbles, don't print E or I: their holes are the same size.
   - **F:** a bearing should go into the round seat inside its arm.
   - **G:** a nut should go into each nut pocket, and both servos should slide in without force until their thin lugs lie flat.
2. Print the rest in any order. Glue C on B.
3. Print E from `print-last/` once a tube fits A, a bearing fits F and a nut fits G. It has the same holes, and it takes the longest.

Turn a 3 mm drill bit by hand through every M3 screw hole, also in D, I and J. Leave the eight tiny holes around G's servo openings alone: the servos' own screws cut into those.

`stl-view-only/` has STL copies for viewing.

These parts haven't been tested for real. Have someone qualified check the design before you rely on them.
