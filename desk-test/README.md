# Desk test wiring

How to connect the electronics for a first test on a desk: one piece at a time, with no propellers. Every plug is tested with a meter before it goes into the flight controller.

Worked out from photos of the real parts and the maker’s board files. **Nobody has tried it yet**, so have someone who knows drone wiring check it before the battery goes in.

## One piece at a time

![Overview. The battery goes through the smoke stopper. From there either the regulator or the motor driver is connected, one at a time. The flight controller joins the driver, the servos and the ESP32. The numbers are the steps.](pictures/0-overview.jpg)

The numbers are the steps.

**Rules**

1. Touch a metal tap before you pick up a board. That gets rid of static.
2. Work on dry wood or cardboard. Never on a laptop’s metal case or a shiny antistatic bag: both conduct.
3. Unplug everything before you move a wire. Switching on: USB first, battery last. Off: battery first.
4. The battery goes in only through the smoke stopper, and only during a test. Never leave it alone.
5. Cover every bare joint and loose wire end with tape or heat-shrink first.
6. The small white plugs fit one way only. Don’t force them, and pull on the plug, not on the wires.
7. If the smoke stopper keeps beeping, or anything smells or gets hot: battery out. Find out why before you try again.

**Your meter**

1. Black lead in COM, red lead in the hole marked V. Never in 10A: there it shorts whatever you touch.
2. **Beep test:** the setting with the sound waves. Only with everything unplugged.
3. **Volts:** V with a straight line, range 20.

**Before step 1**

- [ ] The meter beeps when its two tips touch each other
- [ ] Nothing is plugged into its 10A hole
- [ ] Someone who knows drone wiring can check it with me

## 1. Flight controller, alone

![The flight controller with only a USB-C cable in it. The boot button is beside the memory card. All white sockets are empty.](pictures/1-flight-controller.jpg)

1. Copy the APM folder onto the memory card with a card reader. Put the card back.
2. Hold BOOT and plug in USB. Write **arducopter_with_bl.hex** with STM32CubeProgrammer. Leave “Option bytes” alone: a wrong one can lock the chip for good.
3. Unplug, then plug in without BOOT. In QGroundControl load **1-rocket**, restart, load it again, restart. Then calibrate the accelerometers.

The files and every software step are in [`software/`](../software/README.md). The .hex is on [firmware.ardupilot.org](https://firmware.ardupilot.org/), under Copter, stable, NxtPX4v2.

**Then**

- [ ] QGroundControl says “steady: ready”
- [ ] The board is warm at most

## 2. ESP32, alone

![The ESP32 with only a micro-USB cable in it](pictures/2-esp32.jpg)

1. Unplug the flight controller and put it aside.
2. Upload **stilt_gamepad** with the Arduino IDE.
3. Hold PS and Create on the gamepad until its light flashes fast.

**Then**

- [ ] The log says “gamepad ok stage 1”

## 3. ESP32 to flight controller

![The plug beside the corner of the flight controller, joined to the ESP32: G to GND, RCin to TX2, Tx to RX2. The 5V wire is taped off.](pictures/3-join.jpg)

| From | To |
|---|---|
| G | GND |
| RCin | TX2 |
| Tx | RX2 |
| 5V | nothing, tape its end |

1. Take a 4-wire lead from the stack’s box and cut off one plug.
2. With no power, push the other plug into the socket marked Sel_RC. Read the name beside each wire and mark the wire. Pull it out again. Go by these names: your colors will differ.
3. Solder the three wires to the ESP32’s pins and cover the joints.

**Beep test, plug still out**

- [ ] The plug’s G contact and GND: beep
- [ ] GND and VIN, GND and 3V3: no beep
- [ ] TX2 and RX2: no beep

**ESP32 on USB, plug still out**

- [ ] Black probe on GND: none of the plug’s four contacts reads more than 3.4 V

> **Stop here.** Have someone who knows drone wiring check both ends of the lead before you go on.

- [ ] Checked, go on

**USB out, plug in, then USB into both boards**

- [ ] The gamepad’s light goes from dim purple to dim white

## 4. Regulator, alone

![Battery into the smoke stopper marked IN, regulator into OUT. The regulator output plug reads 5 volts between its middle and right clips.](pictures/4-regulator.jpg)

| From | To |
|---|---|
| Thick red | + on the XT60 |
| Thick black | − on the XT60 |

Use the XT60 half that fits the battery: from the smoke stopper’s bag, the smooth box with two pins inside, not the one that says XT60H-F. Go by the + and − molded into it. Leave the jumper on 5V.

**Beep test**

- [ ] Red to black: no beep, or one short chirp
- [ ] Red wire and the pin marked +: beep

**Regulator into OUT, then battery into IN**

- [ ] The smoke stopper stays quiet
- [ ] Red probe on the middle clip, black on the right one: 4.8 to 5.3 V, no minus sign

Battery out.

## 5. One servo, no flight controller

![Regulator plug and servo plug side by side, clips up and wires toward you. A red jumper joins the two middles, a black one joins the two right-hand contacts. The left contact, with the white edge, is measured.](pictures/5-servo.jpg)

The servo cables are all black. One side has a white edge.

| From | To |
|---|---|
| Middle | middle |
| Right | right |
| Left, white edge | nothing yet |

1. Hold both plugs the same way: metal clips up, wires toward you. The white edge should be on the left. If it’s on the right, stop.
2. Join them with two male-to-male jumper wires.

**Battery in. Black probe on the servo’s right clip**

- [ ] Middle clip: 4.8 to 5.3 V
- [ ] Left clip: 0.3 V or less

> **Any other reading:** battery out. This servo doesn’t go near the flight controller until you know why.

**Battery out. Same again with the other servo**

- [ ] Middle 4.8 to 5.3 V, left 0.3 V or less

## 6. Servo on the flight controller

![The five-wire plug in the flight controller socket marked PWM. GND joins the black jumper. CH7 goes to the servo contact with the white edge. CH8 is for the second servo. CH5 and CH6 are taped off.](pictures/6-servo-signal.jpg)

| From | To |
|---|---|
| CH7 | white edge, upper servo |
| CH8 | white edge, lower servo |
| GND | the black jumper |
| CH5 and CH6 | nothing, tape each end |

1. Take the five-wire plug from your set of small plugs. With no power, push it into the socket marked PWM, on the side without the USB socket. Read the names, mark the wires, pull it out.
2. Solder half a jumper wire to CH7 and half to CH8, and GND onto the black jumper. Cover every joint.

**Battery in, five-wire plug still out**

- [ ] Black probe on the servo’s right clip: none of the little plug’s five contacts reads more than 0.3 V

> **Stop here.** Have someone who knows drone wiring check the whole setup before you go on.

- [ ] Checked, go on

1. Battery out. Plug the five wires in, and the ESP32’s plug.
2. Both USB cables into a phone charger or power bank. Switch the gamepad on. Battery last.

The six-pin socket next to PWM carries 12 V once the battery feeds the board. It always stays empty.

**Then**

- [ ] The upper servo turns a few degrees as the right stick goes left and right
- [ ] Battery out, second servo on CH8: it follows the stick forward and back

Don’t turn the shafts by hand after this. They’re centered now.

## 7. Motor driver, alone

![The motor driver. Thick black wire to the minus pad, thick red to the plus pad, the capacitor across both with its stripe at minus. Three motor cables on pads 4, three on pads 3.](pictures/7-motor-driver.jpg)

| From | To |
|---|---|
| Thick black | − pad |
| Thick red | + pad |
| Capacitor, stripe | − pad |
| Capacitor, other leg | + pad |
| Three motor cables | pads 4 |
| Three motor cables | pads 3 |

The other ends of red and black go to the XT60 from the stack’s bag: red to +. The capacitor is in there too: cut its legs short and cover them. Cut the motor cables 15 cm (6 in) from the socket end. Practice on scrap wire first, and tape over the joints.

**Beep test**

- [ ] + pad to − pad: no beep, or one short chirp
- [ ] No motor pad beeps with the one beside it, with + or with −
- [ ] + pad and the XT60 pin marked +: beep

> **Stop here.** Have someone who knows drone wiring check the soldered pads before you go on.

- [ ] Checked, go on

**Into OUT, then battery into IN, for 10 seconds**

- [ ] The smoke stopper stays quiet, or chirps once as the capacitor fills
- [ ] Nothing gets warm

Battery out.

## 8. Motor driver to flight controller

![Motor driver above, flight controller below, joined by the short 8-pin lead. Its black wire is at minus and at G, its red wire at plus and at V.](pictures/8-lead.jpg)

| From | To |
|---|---|
| Black | − and G |
| Red | + and V |
| Six blue | the rest |

USB and battery out, servo and ESP32 plugs out too. Lay both boards face up with their 8-pin sockets facing each other. The lead then runs straight across.

**Look**

- [ ] Black is at − and at G, red right beside it

**Beep test**

- [ ] − pad and a gold ring on the flight controller: beep
- [ ] + pad and the same ring: no beep, or one short chirp

> **Stop here.** Have someone who knows drone wiring check both boards and the lead before you go on.

- [ ] Checked, go on

**USB still out. Battery in for 5 seconds**

- [ ] The smoke stopper stays quiet
- [ ] Two small blue lights come on, and nothing gets hot

Battery out.

## 9. Motor, without propellers

![The motor without propellers. The three wires from between the red posts go to the cables from pads 4, the other three to pads 3. The flight controller stands on edge with its USB socket at the top.](pictures/9-motor.jpg)

| From | To |
|---|---|
| From between the posts | cables from pads 4 |
| The other three | cables from pads 3 |

1. Take off the propellers, the cup and the cone.
2. Tape the motor’s red base to something heavy, with both shafts clear. Wear safety glasses.

**Beep test, before you join them**

- [ ] The three wires of one group beep with each other
- [ ] The two groups don’t beep with each other, or with the motor’s metal

1. Join the motor. Plug the ESP32 back in, with its own USB power. No USB in the flight controller: the battery feeds it now.
2. Tape both boards to the side of a cardboard box, not touching each other, with the flight controller’s USB socket at the top. Battery last.
3. Wait 30 seconds. Hold Options for 1 second, then squeeze R2 a little, for 10 seconds at most. It switches itself off after about 10 seconds without a squeeze.

**Then**

- [ ] Both shafts turn
- [ ] Cross stops both at once

If the smoke stopper beeps while you squeeze, that’s its limit of about 1 A. Let go.

That’s every part tested. Take it apart again and keep it dry. The regulator goes to 7.4 V only in the finished rocket.
