// STILT gamepad link: turns gamepad input into radio channels for ArduCopter (CRSF, 100 frames a second).
// Plain C++ with no Arduino calls, so that the same file can be tested on a computer.
#pragma once
#include <stdint.h>
#include <string.h>

// The stage says how far along you are. It always starts at 1. You change it on the gamepad, while the rocket is
// switched off, so there is nothing to upload: hold Create and one more button for 2 seconds.
//   Create + Square   = 1, feet tied down: manual only, and too little power to take off
//   Create + Triangle = 2, flying by hand: it holds the height by air pressure and resists being pushed, you hold the place
// The gamepad's light then flashes: blue for 1, orange for 2.

// ---- Settings you may change ----------------------------------------------------------------
// Most power a fully squeezed R2 can ask for in manual mode. Hover is about 0.50.
static const float POWER_LIMIT = 0.35f;
// How far the sticks can lean or turn it, as a part of what ArduCopter allows (15 degrees).
static const float STICK_LIMIT = 0.4f;
// Nothing on this rocket looks at the floor. Only if you add a downward sensor one day, set this to true and upload again.
// It unlocks stage 3, Create + Circle, green: holding height and place. The folder "sensor-add-on" says what else that needs.
static const bool FLOOR_SENSOR = false;
// ---------------------------------------------------------------------------------------------

struct Pad {                    // one reading of the gamepad
  int lx, ly, rx, ry;           // sticks, -512..511, up and left are negative
  int r2;                       // right trigger, 0..1023
  bool cross, circle, square, triangle, options, create;
  bool fresh;                   // a new report has arrived since the last call
};

class StiltLink {
 public:
  enum Style { MANUAL, HOLD };
  int stage = 1;
  Style style = MANUAL;
  bool wantArmed = false, stopped = false, landing = false;
  bool fcArmed = false;         // what the flight controller itself reports
  char fcMode[8] = "";
  float volts = 0;
  uint16_t us[16];              // channels in microseconds

  StiltLink() { for (int i = 0; i < 16; i++) us[i] = 1500; us[2] = 1000; }

  // Call every 10 ms. Returns true if a frame should be sent.
  // When the gamepad goes quiet it returns false, so the flight controller sees a lost radio and lands.
  bool update(const Pad &p, uint32_t now) {
    if (p.fresh) { lastData = now; seen = true; }
    if (!seen) return false;
    if (!heard && fcMode[0]) {
      // The flight controller's first report. If it's already flying, this board has restarted in the air: go on landing.
      heard = true;
      if (fcArmed) { wantArmed = everArmed = landing = true; armedAt = now; stage = 2; style = HOLD; }
    }
    const uint32_t quiet = now - lastData;
    us[11] = 1200 + now / 40 % 6 * 100;                      // keeps changing, so the script can tell that the link lives
    if (quiet > 300) {
      // The gamepad has gone quiet. Tell the flight controller to land right away.
      // After 5 s send nothing at all: then its own lost-radio landing takes over, if it's still up.
      if (quiet > 800) landing = true;                       // don't take off again by itself when it comes back
      optionsSince = 0;
      if (quiet > 5000) return false;
      sticks(0, 0, 0);
      us[2] = style == MANUAL ? 1000 : 1500; us[4] = wantArmed ? 1900 : us[4];
      askedAt = now;
      return true;
    }
    const float stickY = stick(p.ly), power = p.r2 < 20 ? 0.f : p.r2 / 1023.f;

    if (p.cross) { stopped = heard = true; wantArmed = false; }   // STOP: works in the air too
    if (p.circle && wantArmed) landing = true;

    // Create and one more button, held for 2 s while it's switched off: the stage.
    const int ask = !p.create || wantArmed || fcArmed || p.square + p.triangle + p.circle != 1 ? 0 : p.square ? 1 : p.triangle ? 2 : FLOOR_SENSOR ? 3 : 0;
    if (ask != asked) { asked = ask; askedAt = now; askUsed = false; }
    if (ask && !askUsed && now - askedAt >= 2000) { askUsed = true; stage = ask; style = ask == 1 ? MANUAL : HOLD; landing = false; stageAt = now ? now : 1; }

    if (!wantArmed && p.square && !p.create) { style = MANUAL; landing = false; }
    if (!wantArmed && p.triangle && !p.create && stage > 1) { style = HOLD; landing = false; }
    if (wantArmed && landing && p.triangle && style == HOLD && fcArmed) landing = false;   // carry on hovering

    // OPTIONS, held for 1 s: clear a stop, then arm, then disarm.
    if (p.options && !p.cross) {
      if (!optionsSince) optionsSince = now ? now : 1;
      else if (!optionsUsed && now - optionsSince >= 1000) {
        optionsUsed = true;
        if (stopped) stopped = false;
        else if (wantArmed) wantArmed = false;
        else if (power == 0.f && stickY == 0.f) { wantArmed = heard = true; landing = false; armedAt = now; everArmed = false; }
      }
    } else { optionsSince = 0; optionsUsed = false; }

    // The flight controller switches itself off after a landing or if it refuses to arm. Follow it.
    if (wantArmed && fcArmed) everArmed = true;
    if (wantArmed && fcMode[0] && !fcArmed && (everArmed || now - armedAt > 3000)) wantArmed = false;

    sticks(stick(p.rx), stick(p.ry), stick(p.lx));
    if (style == MANUAL) us[2] = 1000 + (int)(power * POWER_LIMIT * 1000);
    else us[2] = 1500 - (int)(stickY * 500);                 // middle holds the height
    if (!wantArmed) us[2] = style == MANUAL ? 1000 : 1500;
    // Flight mode: 1100 Stabilize, 1425 AltHold, 1555 Loiter, 1900 Land.
    // Loiter needs a few seconds after arming before the sensor's data is in use.
    if (landing) us[4] = 1900;
    else if (style == MANUAL) us[4] = 1100;
    else us[4] = (stage == 3 && wantArmed && now - armedAt > 3000) ? 1555 : 1425;
    if (us[10] > 1100 && !wantArmed && !fcArmed) us[10] = p.triangle && !p.create ? 1500 : 1100;    // switched off: only Triangle held down tries it
    us[5] = wantArmed ? 1900 : heard ? 1100 : 1500;          // arm switch. The middle does nothing, until we know what it's doing
    us[6] = stopped ? 1900 : 1100;                           // motor emergency stop
    return true;
  }

  // Writes the 26-byte CRSF channel frame.
  int frame(uint8_t *f) const {
    f[0] = 0xC8; f[1] = 24; f[2] = 0x16;
    uint32_t bits = 0; int have = 0, n = 3;
    for (int i = 0; i < 16; i++) {
      int v = ((int)us[i] - 1500) * 8 / 5 + 992;
      v = v < 172 ? 172 : v > 1811 ? 1811 : v;
      bits |= (uint32_t)v << have; have += 11;
      while (have >= 8) { f[n++] = bits & 0xFF; bits >>= 8; have -= 8; }
    }
    f[25] = crc(f + 2, 23);
    return 26;
  }

  // Feed every byte that comes back from the flight controller: it reports its real mode and the battery.
  void telemetry(uint8_t b) {
    if (tn == 0 && b != 0xC8 && b != 0xEA) return;
    if (tn == 1 && (b < 3 || b > 62)) { tn = 0; return; }
    t[tn++] = b;
    if (tn < 2 || tn < t[1] + 2) return;
    const int len = t[1]; tn = 0;
    if (crc(t + 2, len - 1) != t[len + 1]) return;
    if (t[2] == 0x21) {                                      // flight mode, with a * while disarmed
      int k = 0; bool star = false;
      for (int i = 3; i < len + 1 && t[i]; i++) { if (t[i] == '*') star = true; else if (k < 7) fcMode[k++] = t[i]; }
      fcMode[k] = 0; fcArmed = !star;
    } else if (t[2] == 0x08) volts = (t[3] << 8 | t[4]) / 10.f;
  }

  // Color for the gamepad's light: what the rocket is really doing.
  void color(uint32_t now, uint8_t &r, uint8_t &g, uint8_t &b) const {
    r = g = b = 0;
    if (stageAt && !fcArmed && now - stageAt < 3000) {                       // the stage has just been changed: flash its color
      if ((now / 250) % 2) { r = stage == 2 ? 255 : 0; g = stage == 2 ? 90 : stage == 3 ? 255 : 0; b = stage == 1 ? 255 : 0; }
      return;
    }
    if (stopped) { r = 255; return; }                                        // red: stopped
    if (volts > 5 && volts < 11.1f && (now / 250) % 2) { r = 255; return; }  // blinking red: low battery
    if (!fcMode[0]) { r = 60; b = 60; return; }                              // dim purple: no word from the flight controller
    if (!fcArmed) { r = g = b = 60; return; }                                // dim white: off
    if (!strcmp(fcMode, "LOIT")) g = 255;                                    // green: holds height and place
    else if (!strcmp(fcMode, "ALTH")) { r = 255; g = 90; }                   // orange: holds height only, it will drift
    else if (!strcmp(fcMode, "LAND")) { r = 160; b = 255; }                  // purple: landing
    else b = 255;                                                            // blue: manual
  }

 private:
  uint32_t lastData = 0, armedAt = 0, optionsSince = 0, askedAt = 0, stageAt = 0;
  int asked = 0;
  bool seen = false, heard = false, optionsUsed = false, askUsed = false, everArmed = false;
  uint8_t t[66]; int tn = 0;

  // Sticks for ArduCopter itself (1, 2, 4), and copies for the "steady" script on the flight controller (9 to 12).
  void sticks(float roll, float pitch, float turn) {
    if (!wantArmed && !fcArmed) {                            // switched off: the servos follow the stick, over their full range
      us[0] = 1500 + (int)(roll * 400);
      us[1] = 1500 + (int)(pitch * 400);
    } else {
      us[0] = 1500 + (int)(soft(roll) * 500 * STICK_LIMIT);
      us[1] = 1500 + (int)(soft(pitch) * 500 * STICK_LIMIT); // stick forward leans it forward
    }
    us[3] = 1500 + (int)(turn * 500 * STICK_LIMIT);
    us[8] = 1500 + (int)(roll * 500);
    us[9] = 1500 + (int)(pitch * 500);
    us[10] = style != HOLD ? 1100 : stage == 2 ? 1900 : 1800; // "steady": off, on, or ready in case the sensor quits
  }
  static float stick(int v) {                                // small dead zone, then -1..1
    const int dead = 45;
    if (v > -dead && v < dead) return 0;
    float x = (v > 0 ? v - dead : v + dead) / (float)(511 - dead);
    return x > 1 ? 1 : x < -1 ? -1 : x;
  }
  static float soft(float x) { return 0.45f * x + 0.55f * x * x * x; }   // fine control near the middle
  static uint8_t crc(const uint8_t *d, int n) {
    uint8_t c = 0;
    while (n--) { c ^= *d++; for (int i = 0; i < 8; i++) c = c & 0x80 ? (c << 1) ^ 0xD5 : c << 1; }
    return c;
  }
};
