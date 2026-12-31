# STILT software

| Board | Program | What it does |
|---|---|---|
| Flight controller (NxtPX4v2) | ArduCopter 4.7.3, unmodified, plus the settings in this folder | Keeps it upright, holds the height, lands by itself when something fails |
| Flight controller, memory card | `steady.lua` | Feels pushes with the motion sensors and leans against them, so you can hold it in place by hand. It also feels the floor, and switches the motors off |
| ESP32 | The sketch in `stilt_gamepad` | Passes the PS5 gamepad on. It never touches the motor or the servos |

Nothing on this rocket looks at the floor. It works out its height from the air pressure, and you hold its place with the stick. Everything here is set up for that. If you ever add a downward sensor, the folder `sensor-add-on` has what it needs. Until then, leave that folder alone.

All of this has been tried in a simulator only: the real ArduCopter program, this script and this sketch, flying a computer model of the rocket with estimated weights and wind forces. Nothing has flown yet. Have someone who knows drones look it over before the propellers go on.

## 1. Two stages

It always starts at stage 1. To change it, hold two buttons on the gamepad for 2 seconds while the rocket is switched off. The light flashes in the stage's color.

| Hold | Stage | Light |
|---|---|---|
| Create + Square | **1. Feet tied down.** Manual only. A full squeeze of R2 gives 35% power, about 70% of the rocket's weight in the simulator, so it shouldn't lift. It can still slide, so tie the feet. | Blue |
| Create + Triangle | **2. Flying by hand.** It holds its height and resists being pushed. You hold it in place with the right stick. | Orange |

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

1. A 4 GB memory card comes in the flight controller's box. Copy the `APM` folder from `memory-card` onto it with a card reader, and put it in. Without a card it won't switch on its motors.
2. Get `arducopter_with_bl.hex` from firmware.ardupilot.org: Copter, stable, NxtPX4v2. Check that it's version 4.7.3 or a later 4.7: in 4.6, many of these settings have other names.
3. Hold the BOOT button while you plug in USB. Write the file with STM32CubeProgrammer (free, for Mac and Windows).
4. On a Mac, open QGroundControl, then Vehicle Setup, Parameters, Tools, Load from file, and pick `mac-qgroundcontrol/1-rocket.params`. On Windows, load `windows-mission-planner/1-rocket.param` in Mission Planner.
5. Restart the board, load the same file again, and restart once more. The messages should now include `steady: ready`.
6. Calibrate the accelerometers. The board stands on edge in the rocket, and its USB side is the rocket's back. Seen from there, level is with the USB socket at the top and the printed arrow pointing right.
7. Skip the radio calibration. The sketch already sends the right numbers.
8. Check the height reading. Look at the relative altitude on the main screen of QGroundControl or Mission Planner, and lift the board by 1 m. It should go up by about 1 m, and come back when you put the board down.

## 4. Join them

| ESP32 | 4-pin plug marked "Sel_RC Uart5", on the USB side |
|---|---|
| GPIO 17 | RCin (that's Rx5) |
| GPIO 16 | Tx (that's Tx5) |
| GND | G |
| 5V (VIN) | 5V, only in the finished rocket |

The other side has a 6-pin plug that also has an RCin, and 12 V beside it. Don't use that one.

On the desk, leave out the 5 V wire and give each board its own USB cable.

The numbers printed on the boards don't match ArduCopter's. Go by this table:

| What | Where it's connected |
|---|---|
| Upper servo, left and right (`SERVO5`) | Flight controller, 5-pin plug marked PWM on the other side, pin marked **CH7** |
| Lower servo, forward and back (`SERVO6`) | The same plug, pin marked **CH8** |
| Motor's upper half, which turns the thin shaft (motor 1) | Motor driver, the three pads marked **4** |
| Motor's lower half (motor 2) | Motor driver, the three pads marked **3** |

The 5-pin plug (JST SH, 1.0 mm) isn't in the box. The 8-pin lead between the two boards is, but it's only 3 cm long, so both 8-pin plugs have to be on the same side.

## 5. Gamepad

| Button | Does |
|---|---|
| Cross | Stops both motors at once, even in the air |
| Circle | Lands. Keep steering until the feet touch, then press Cross |
| Options, held 1 second | Clears a stop, switches on, switches off |
| Square | Manual: R2 is the power |
| Triangle | Hold: the left stick moves it up and down (stage 2) |
| Create and one more, held 2 seconds | Changes the stage, while it's switched off |
| Right stick | Pushes it that way |
| Left stick, sideways | Turns |

| Light | Means |
|---|---|
| Dim purple | No word from the flight controller |
| Dim white | Switched off |
| Blue | Manual |
| Orange | Holds its height. You hold the place |
| Purple | Landing |
| Red | Stopped |
| Blinking red | Battery low |

## 6. How it knows its height

From the air pressure alone, with the pressure sensor on the flight controller: a tiny metal chip with a pinhole. With the USB socket at the top, it's between the big square chip and the memory card's slot, just above the boot button. That's good enough to hover by, but the reading can be off by half a meter or more.

- **Cover the chip with soft foam** that you can blow through, about 7 × 7 × 5 mm. It keeps wind and sunlight off, and both make the reading jump. Hold it down with a thin strip of tape, and leave the sides open. Keep the boot button free: if that is held down when the power comes on, the board doesn't start.
- **Wait two minutes** after you plug in the battery. The reading drifts while the board warms up.
- **Indoors, keep doors and windows shut** while it flies. One that opens or slams changes the air pressure in the room.
- **Watch the height yourself.** However long you hold the stick up, it stops climbing: at 0.6 to 0.85 m in the simulator. But that limit goes by the same reading, so when the reading is wrong, the limit is too. Keep the feet below half a meter: the hollow legs aren't made for a fall from much higher.
- **If it climbs or sinks by itself**, use the left stick, or land with Circle. In the simulator, a reading that was suddenly 0.5 m too low made it climb to about 0.8 m within 3 seconds, and one that was 1 m too low, to 1.1 or 1.2 m. Don't press Cross up there unless you have to: the hollow legs could break in a fall from that height.

The foam isn't in the simulator. There, wind disturbs the reading as if nothing covered the chip.

## 7. How it lands without seeing the floor

It doesn't know how far down the floor is, and it doesn't need to. While it lands, or while you hold the left stick all the way down, it's told to sink at 0.4 m/s and no faster. In the simulator the feet touched at 0.4 to 0.6 m/s, like a drop from 1 to 2 cm. When its height reading was suddenly wrong by 3 m, it came down at 0.9 to 1 m/s, like a drop from 4 to 5 cm.

It feels the floor instead. In the air, the lift it feels goes with the power of its motors. Once the floor carries a good part of the weight, that no longer fits, and the script switches the motors off. In the simulator that took 0.1 to 0.3 seconds from the touch. With the left stick held down instead of Circle, it took 0.8 seconds. Press Cross as the feet touch all the same.

**If the feet touch while you're still flying**, because the height reading is wrong, press Cross at once and don't steer. With its feet down the rocket can't lean, so steering pushes it the wrong way. In the simulator it used to slide across the floor for 30 m and more. Now the script notices, stops steering and lands: the motors stopped about a second after the touch, and it slid 0.1 to 0.6 m, or up to 1.9 m when it had sunk very slowly.

Two other things can feel like the floor: a safety string that pulls tight, and a stick that's thrown from side to side for many seconds. Then it lands too. The gamepad's light turns purple whenever it lands.

All of this only works under power. If you press Cross in the air, or the fuse, the battery or the motor fails, it simply falls. That's what the springy legs are for.

While it stands on those legs with the motors on, its feet tied down or not, the rocket can start to shake 12 to 16 times a second. In the simulator the tilt servos made that worse and worse. The lines that start with `INS_HNTCH` are there to stop it. If the real one shakes on the ground anyway, press Cross and don't fly it until you've found out why.

## 8. How "steady" works, and what it can't do

Motion sensors feel a push, but they can't see the floor. The script adds up what they feel into an estimated sideways speed, and leans against it. Small errors add up too, so the estimate is only good for a few seconds, and the script keeps forgetting it. That is why it can't hold a spot by itself: with nobody steering, it slid 0.6 m in the first second and 2 m in three.

It also learns from you. If you have to keep pushing one way, against wind or a slightly wrong balance, it slowly takes that over.

Try it by hand first, with no propellers, at stage 2: switched off, hold Triangle alone and shove the rocket quickly to one side, keeping it upright. The motor's lower end should swing against the shove. If it swings with it, don't fly.

What it did in the simulator, with a simulated person steering (0.35 s reaction):

| Wind | Distance from its spot, on average | Farthest |
|---|---|---|
| None | 0.15 m | 0.4 m |
| 2 m/s (4 mph) | 0.2 m | 0.4 m |
| 3 m/s (7 mph), leaves rustle | 0.2 to 0.4 m | 0.8 m |
| 4 m/s (9 mph) | 0.6 to 0.7 m. In two flights out of four the feet touched the floor, and it landed itself | 1.5 m |
| 5 m/s (11 mph) | A gust brought it down in every flight, after 2 to 16 seconds | 4.8 m |

Without the script, the same person averaged 1.4 m in the 3 m/s wind. Gusts came to about a quarter of the wind. The wind also fools the height reading: held at 0.45 m in 3 m/s, the rocket wandered between 0.1 and 0.75 m.

## 9. Numbers to set on the real rocket

- `SERVO5_MIN`, `SERVO5_MAX`, `SERVO6_MIN`, `SERVO6_MAX`: they start in a small range. Switched off, a full right stick tilts each servo as far as it ever will. Widen the range a little at a time until that is 13 degrees.
- `SERVO5_REVERSED`, `SERVO6_REVERSED`: only if the motor's lower end swings the wrong way. It should go the same way as the stick.
- `MOT_BAT_CURR_MAX`: 0 (off) for now. After a run, compare the used mAh with what the charger puts back. If they agree, set it to 35, which limits the motor's current.
- `FENCE_MARGIN`: it's set for hollow legs. Only with solid 6 mm carbon rods as legs, set it to 0.4: then it stops climbing at about 0.9 m.
- `SURE` in `steady.lua`: only if it keeps landing by itself in calm air. Raise it from 2 to 4 with a text editor. Then it takes longer to notice the floor.

## 10. When something fails (simulator)

| What | Result |
|---|---|
| Gamepad lost | Lands at once. The motors stopped 2 s later |
| ESP32 dead, or it restarts in the air | The same |
| Battery low | Lands |
| The height reading is wrong, and the feet touch the floor | It notices and lands: motors off about 1 s after the touch |
| `steady` stops | The stick still steers it directly, but it wanders about three times as far. Nothing feels for the floor any more: after a landing, the motors run on for 3 to 4 s |
| One of the two motion sensors dead | Flies on with the other |
| Cross in the air | Both motors stop at once, and it falls. From 0.8 m in a 3 m/s wind, it landed on its legs and stayed upright. The hollow legs have little strength to spare from there |
| Half the motor dead | It drops. No software can prevent that |
