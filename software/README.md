# STILT software

| Board | Program | What it does |
|---|---|---|
| Flight controller (NxtPX4v2) | ArduCopter 4.7.3, unmodified, plus the settings in this folder | Keeps it upright, holds the height, lands by itself when something fails |
| Flight controller, memory card | `steady.lua` | Feels pushes with the motion sensors and leans against them, so you can hold it in place by hand |
| ESP32 | The sketch in `stilt_gamepad` | Passes the PS5 gamepad on. It never touches the motor or the servos |

All of this has been tried in a simulator only: the real ArduCopter program, this script and this sketch, flying a computer model of the rocket with estimated weights and wind forces. Nothing has flown yet. Have someone who knows drones look it over before the propellers go on.

## 1. The stage says how far along you are

It always starts at stage 1. To change it, hold two buttons on the gamepad for 2 seconds while the rocket is switched off. The light flashes in the stage's color.

| Hold | Stage | Light |
|---|---|---|
| Create + Square | **1. Feet tied down.** Manual only. A full squeeze of R2 gives 35% power, about 70% of the rocket's weight in the simulator, so it shouldn't lift. It can still slide, so tie the feet. | Blue |
| Create + Triangle | **2. Flying by hand, without the downward sensor.** It holds its height and resists being pushed. You hold it in place with the right stick. | Orange |
| Create + Circle | **3. With the downward sensor.** It holds its height and its place. | Green |

## 2. ESP32

It has to be an original ESP32 (ESP32-WROOM-32). The S2, S3, C3 and C6 can't pair with a PS5 gamepad. Upload the sketch before you build the ESP32 into the rocket: its USB socket is blocked after that.

1. In the Arduino IDE, open Settings and add these two lines to "Additional boards manager URLs":
   - `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
   - `https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json`
2. In the boards manager, install both "esp32" and "esp32_bluepad32".
3. Open `stilt_gamepad/stilt_gamepad.ino`. Pick the board "ESP32 Dev Module" from the **esp32_bluepad32** group, and upload.
4. Hold PS and Create on the gamepad until its light flashes fast. The Serial Monitor at 115200 should say `gamepad ok stage 1`.

## 3. Flight controller

USB only. No battery, and the lead to the motor driver unplugged.

1. Copy the `APM` folder from `memory-card` onto the memory card, and put the card in. Without a card it won't switch on its motors.
2. Get `arducopter_with_bl.hex` from firmware.ardupilot.org: Copter, stable, NxtPX4v2. Check that it's version 4.7.3 or a later 4.7: in 4.6, many of these settings have other names.
3. Hold the BOOT button while you plug in USB. Write the file with STM32CubeProgrammer (free, for Mac and Windows).
4. On a Mac, open QGroundControl, then Vehicle Setup, Parameters, Tools, Load from file, and pick `mac-qgroundcontrol/1-rocket.params`. On Windows, load `windows-mission-planner/1-rocket.param` in Mission Planner.
5. Restart the board, load the same file again, and restart once more. The messages should now include `steady: ready`.
6. Calibrate the accelerometers. The board stands on edge in the rocket, and its USB side is the rocket's back. Seen from there, level is with the USB socket at the top and the printed arrow pointing right.
7. Skip the radio calibration. The sketch already sends the right numbers.

## 4. Join them

| ESP32 | 4-pin plug marked "Sel_RC Uart5", on the USB side |
|---|---|
| GPIO 17 | RCin (that's Rx5) |
| GPIO 16 | Tx (that's Tx5) |
| GND | G |
| 5V (VIN) | 5V, only in the finished rocket |

The other side has a 6-pin plug that also has an RCin, and 12 V beside it. Don't use that one.

The servo signals come out of the 5-pin plug marked PWM, on the other side: CH5 for the upper servo, CH6 for the lower, and GND.

On the desk, leave out the 5 V wire and give each board its own USB cable.

## 5. Gamepad

| Button | Does |
|---|---|
| Cross | Stops both motors at once, even in the air |
| Circle | Lands. Keep steering until the feet touch |
| Options, held 1 second | Clears a stop, switches on, switches off |
| Square | Manual: R2 is the power |
| Triangle | Hold: the left stick moves it up and down (stages 2 and 3) |
| Create and one more, held 2 seconds | Changes the stage, while it's switched off |
| Right stick | Stage 2: pushes it that way. Stage 3: moves it that way |
| Left stick, sideways | Turns |

| Light | Means |
|---|---|
| Dim purple | No word from the flight controller |
| Dim white | Switched off |
| Blue | Manual |
| Orange | Holds its height. You hold the place |
| Green | Holds its height and place (stage 3) |
| Purple | Landing |
| Red | Stopped |
| Blinking red | Battery low |

## 6. How "steady" works, and what it can't do

Motion sensors feel a push, but they can't see the floor. The script adds up what they feel into an estimated sideways speed, and leans against it. Small errors add up too, so the estimate is only good for a few seconds, and the script keeps forgetting it. That is why it can't hold a spot by itself: with nobody steering, it slid 0.4 m in the first second and 1.7 m in three.

It also learns from you. If you have to keep pushing one way, against wind or a slightly wrong balance, it slowly takes that over.

Try it by hand first, with no propellers, at stage 2: switched off, hold Triangle alone and shove the rocket quickly to one side, keeping it upright. The motor's lower end should swing against the shove. If it swings with it, don't fly.

What it did in the simulator, with a simulated person steering (0.35 s reaction):

| Wind | Distance from its spot, on average | Farthest |
|---|---|---|
| None | 0.15 m | 0.5 m |
| 2 m/s (4 mph) | 0.2 m | 0.5 m |
| 3 m/s (7 mph), leaves rustle | 0.35 m | 0.9 m |
| 4 m/s (9 mph) | 0.7 m | 1.6 m |
| 5 m/s (11 mph) | About 1 m in two runs out of five | In the other three it was blown 4 to 7 m away and landed itself, once falling over |

Without the script, the same person averaged 1.3 m in the 3 m/s wind. Gusts came to about a quarter of the wind. The wind also fools the height reading: at 3 m/s it wandered between 0.3 and 0.9 m, so don't hover lower than about 0.6 m. It stops climbing at about 1 m, however long you hold the stick up.

## 7. The downward sensor, later (MicoAir MTF-01P)

1. Wire it to the plug marked "Sel_TEL1 Uart2": 5V, G, the sensor's TX to Rx and its RX to Tx.
2. If its protocol can be chosen, set it to Mav_APM.
3. Load `2-sensor`, restart, load it again, and restart.
4. With the propellers off, open Analyze Tools, MAVLink Inspector in QGroundControl:
   - Lift the rocket: the distance should grow.
   - Carry it forward over a patterned floor: `flow_comp_m_y` should go above 0.
   - Carry it to the right: `flow_comp_m_x` should go below 0.
   - If both go the wrong way, set `FLOW_ORIENT_YAW` to 18000. In the simulator, a sensor on backward tipped the rocket over.
5. Fly it at stage 3: hold Create and Circle for 2 seconds.

## 8. Numbers to set on the real rocket

- `SERVO5_MIN`, `SERVO5_MAX`, `SERVO6_MIN`, `SERVO6_MAX`: they start in a small range. Switched off, a full right stick tilts each servo as far as it ever will. Widen the range a little at a time until that is 13 degrees.
- `SERVO5_REVERSED`, `SERVO6_REVERSED`: only if the motor's lower end swings the wrong way. It should go the same way as the stick.
- `MOT_BAT_CURR_MAX`: 0 (off) for now. After a run, compare the used mAh with what the charger puts back. If they agree, set it to 35, which limits the motor's current.
- `RNGFND1_GNDCLR`: only with the sensor. Its height above the floor while the rocket stands, in meters.

## 9. When something fails (simulator)

| What | Result |
|---|---|
| Gamepad lost | Lands at once. Motors off after about 5 s, 0.3 m from its spot |
| ESP32 dead, or it restarts in the air | The same |
| Battery low | Lands |
| `steady` stops | The stick still steers it directly, but it wanders about three times as far |
| One of the two motion sensors dead | Flies on with the other |
| Cross in the air | Both motors stop at once |
| Half the motor dead | It drops. No software can prevent that |
