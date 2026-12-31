# Adding a downward sensor

The rocket doesn't need this folder. It's parked here for the day you want it to hold its place by itself.

With a MicoAir MTF-01P under one leg, it can see how high it is and which way the floor slides past. In the simulator it then held its height and place by itself. None of this has been tried on a real rocket. Keep the propellers off until step 7 is done.

| File | What it is |
|---|---|
| `part-K.3mf`, `part-K.stl` | A small clip that holds the sensor under a leg |
| `2-sensor-for-qgroundcontrol.params` | Settings, for a Mac |
| `2-sensor-for-mission-planner.param` | The same settings, for Windows |

1. **Measure the sensor.** The clip is made for one of 20.8 × 33.2 mm, with its corner screws 12 and 24.3 mm apart. Those sizes come from the seller's page. If yours is different, the clip has to change first.
2. **Print part K** in PETG: 0.2 mm layers, 4 walls, 100% infill, no supports.
3. **Fix it to the back left leg**, as you stand behind the rocket. Wrap a layer of tape round the leg 187 mm above the foot, so that the clip can't creep, and tie it on with two zip ties. The lenses look straight down, and the sensor's arrow points to the front. Snip the ties' ends.
4. **Wire it** to the plug marked "Sel_TEL1 Uart2": 5V, G, the sensor's TX to Rx and its RX to Tx. Tape the wires along the top of the leg, and down right beside the clip, so that it can't swing into the propellers if it comes loose.
5. **Unlock stage 3.** In `stilt_gamepad/stilt_link.h`, change `FLOOR_SENSOR = false` to `true`, and upload the sketch again. The ESP32 has to come off its plate for that, with its plug pulled out of the flight controller.
6. **Load the settings.** If the sensor's protocol can be chosen, set it to Mav_APM first. Load `2-sensor`, restart the board, load it again, and restart. Set `RNGFND1_GNDCLR` to the height of the lenses above the floor in meters, about 0.14.
7. **Check it by hand.** In QGroundControl, open Analyze Tools, then MAVLink Inspector. If it stays blank on USB, use the battery, and don't arm it.
   - Lift the rocket: the distance should grow.
   - Carry it forward over a patterned floor: `flow_comp_m_y` should go above 0.
   - Carry it to its right: `flow_comp_m_x` should go below 0.
   - If both go the wrong way, set `FLOW_ORIENT_YAW` to 18000. If they've swapped places, try 9000, then -9000. In the simulator, a sensor on backward tipped the rocket over.
8. **Weigh the feet again**, and start over on the string. Hold Create and Circle for 2 seconds: the light flashes green, and that's stage 3. A few seconds after you switch it on, the light turns green. From then on it's meant to hold its place, and the right stick moves it.
