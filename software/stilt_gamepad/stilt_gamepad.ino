// STILT gamepad link. PS5 DualSense -> ESP32 (Bluetooth) -> NxtPX4v2 "RC" plug (CRSF).
//
// Board: an original ESP32 (ESP32-WROOM-32). The S2, S3, C3 and C6 can't talk to a PS5 gamepad.
// Arduino IDE: install the "esp32_bluepad32" board package, then pick "ESP32 Dev Module" from that package.
//
// Wires (4), to the plug marked "Sel_RC Uart5":
//   ESP32 GPIO17 -> RCin     ESP32 GPIO16 <- Tx     ESP32 5V (VIN) - 5V     GND - G
// Upload this before the ESP32 goes into the rocket: its USB socket is hard to reach afterward.
// If you do it later, unplug the ESP32 from the flight controller first.
//
// Pairing: hold PS + Create until the gamepad's light flashes fast.
//
// Create + Square, Triangle or Circle, held 2 s = stage 1, 2 or 3 (while it's off; see stilt_link.h)
// Square = MANUAL style, Triangle = HOLD style (while it's off; HOLD needs stage 2 or 3)
// Options, held 1 s = arm / disarm        Cross = STOP, at once, even in the air
// Circle = land                           R2 = power in MANUAL, left stick up/down = height in HOLD
// Right stick = lean, left stick left/right = turn
#include <Bluepad32.h>
#include "stilt_link.h"

static const int TX_PIN = 17, RX_PIN = 16;
static ControllerPtr pad = nullptr;
static StiltLink link_;

void onConnected(ControllerPtr c) {
  if (pad || !c->isGamepad()) { c->disconnect(); return; }
  pad = c;
  BP32.enableNewBluetoothConnections(false);   // stop searching, so the link stays quick
}
void onDisconnected(ControllerPtr c) {
  if (c == pad) { pad = nullptr; BP32.enableNewBluetoothConnections(true); }
}

void setup() {
  Serial.begin(115200);
  Serial2.begin(420000, SERIAL_8N1, RX_PIN, TX_PIN);
  BP32.setup(&onConnected, &onDisconnected);
  BP32.enableVirtualDevice(false);
}

void loop() {
  static uint32_t nextFrame = 0, nextLight = 0, nextPrint = 0;
  static Pad p = {};
  BP32.update();
  if (pad && pad->isConnected() && pad->hasData()) {
    p.lx = pad->axisX();  p.ly = pad->axisY();
    p.rx = pad->axisRX(); p.ry = pad->axisRY();
    p.r2 = pad->throttle();
    p.cross = pad->a();   p.circle = pad->b();
    p.square = pad->x();  p.triangle = pad->y();
    p.options = pad->miscStart(); p.create = pad->miscSelect();
    p.fresh = true;
  }
  const uint32_t now = millis();
  if ((int32_t)(now - nextFrame) >= 0) {
    nextFrame = now + 10;
    if (link_.update(p, now)) {
      uint8_t f[26];
      Serial2.write(f, link_.frame(f));
    }
    p.fresh = false;
  }
  while (Serial2.available()) link_.telemetry(Serial2.read());

  if (pad && (int32_t)(now - nextLight) >= 0) {
    nextLight = now + 250;
    static uint32_t last = 1;
    uint8_t r, g, b;
    link_.color(now, r, g, b);
    const uint32_t c = (uint32_t)r << 16 | g << 8 | b;
    if (c != last) { last = c; pad->setColorLED(r, g, b); }
  }
  if ((int32_t)(now - nextPrint) >= 0) {        // for the Serial Monitor
    nextPrint = now + 500;
    Serial.printf("%s stage %d mode=%s %s %.1fV  roll %u pitch %u power %u turn %u  mode %u arm %u stop %u\n",
                  pad ? "gamepad ok" : "no gamepad", link_.stage, link_.fcMode, link_.fcArmed ? "ARMED" : "off", link_.volts,
                  link_.us[0], link_.us[1], link_.us[2], link_.us[3], link_.us[4], link_.us[5], link_.us[6]);
  }
  delay(1);
}
