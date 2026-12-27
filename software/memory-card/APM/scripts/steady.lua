-- STILT "steady": helps you hold the rocket in place while it has no downward sensor.
-- Runs on the flight controller, next to ArduCopter. Goes on its memory card as APM/scripts/steady.lua.
--
-- It feels every push with the motion sensors, adds the pushes up to an estimated sideways speed, and leans
-- against that speed. The estimate slowly goes wrong, because nothing on the rocket can see the floor. So it also
-- keeps forgetting (TAU), and it learns from your stick (LEARN): if you keep having to push one way, against
-- wind or a slightly wrong balance, it takes that over from you.
-- It can't hold a spot by itself. You still have to.
--
-- It only acts in height hold and while landing, in the air, and only while the gamepad link asks for it.
-- With the downward sensor (stage 3) it just stands by, and steadies the landing if the sensor quits.
-- If this program stops, your stick steers the rocket directly again within 0.3 seconds.

local KV     = 9.0    -- degrees of lean for each m/s of estimated speed
local TAU    = 2.5    -- seconds: how quickly it forgets the estimated speed
local SPEED  = 0.7    -- m/s asked for at full stick
local STICK  = 4.0    -- degrees of lean at once at full stick, so that it feels direct
local LEARN  = 0.08   -- m/s2 learned each second at full stick
local LEARN_MOST = 1.0
local MOST   = 12.0   -- degrees: the most it may lean
local QUIET  = 400    -- ms without news from the gamepad link before it lands by itself
local ALTHOLD, LAND, SENSOR_LOST = 2, 9, 6   -- flight modes, and ArduCopter's reason for landing without a position

local lean_max = param:get('ATC_ANGLE_MAX') or 15
local roll_ch, pitch_ch = rc:get_channel(1), rc:get_channel(2)
local vf, vr = 0.0, 0.0        -- estimated speed: forward, right
local bf, br = 0.0, 0.0        -- learned from the stick: forward, right
local last, beat, beat_at = micros(), 0, 0

local function limit(x, m) return math.max(-m, math.min(m, x)) end
local function stick(ch) return limit(((rc:get_pwm(ch) or 1500) - 1500) / 500, 1) end

local function update()
  local now = micros()
  local dt = (now - last):tofloat() * 1e-6
  last = now
  if dt <= 0 or dt > 0.1 then dt = 0.01 end

  -- Channel 12 keeps changing while the gamepad link lives. Channel 11 says what it wants.
  local b, t = rc:get_pwm(12) or 0, millis():tofloat()
  if b ~= beat then beat = b; beat_at = t end
  local alive, ask = t - beat_at < QUIET, rc:get_pwm(11) or 0
  local armed, mode = arming:is_armed(), vehicle:get_mode()
  local flying = armed and vehicle:get_likely_flying() and ask > 1700
  local trying = not armed and alive and ask > 1400 and ask < 1600   -- Triangle held down while it's off: the hand test

  if not (flying or trying) then
    vf, vr = 0, 0
    if not armed then bf, br = bf * 0.9995, br * 0.9995 end          -- forgets what it learned in about 20 s
    return update, 10
  end
  local act = trying or (ask > 1850 and (mode == ALTHOLD or mode == LAND))
              or (flying and mode == LAND and vehicle:get_control_mode_reason() == SENSOR_LOST)
  if flying and not alive and act and mode ~= LAND then
    vehicle:set_mode(LAND)
    gcs:send_text(4, 'steady: link lost, landing')
  end

  -- What the motion sensors feel, turned level: forward and right, in m/s2.
  -- Straight from a sensor, because ArduCopter's own figure has steady pushes filtered out.
  local a = ins:get_accel(ins:get_accel_health(0) and 0 or 1)
  local r, p = ahrs:get_roll_rad(), ahrs:get_pitch_rad()
  local sr, cr, sp, cp = math.sin(r), math.cos(r), math.sin(p), math.cos(p)
  local af = cp * a:x() + sp * sr * a:y() + sp * cr * a:z()
  local ar = cr * a:y() - sr * a:z()

  local sf, ss = 0, 0                                                -- the stick, forward and right
  if alive then sf, ss = -stick(10), stick(9) end
  if flying and act then
    bf = limit(bf + LEARN * sf * dt, LEARN_MOST)
    br = limit(br + LEARN * ss * dt, LEARN_MOST)
  end
  vf = vf + (af - bf - vf / TAU) * dt
  vr = vr + (ar - br - vr / TAU) * dt

  if not act then return update, 10 end
  local lean_f = limit(KV * (SPEED * sf - vf) + STICK * sf, MOST)
  local lean_r = limit(KV * (SPEED * ss - vr) + STICK * ss, MOST)
  roll_ch:set_override(math.floor(1500 + 400 * lean_r / lean_max + 0.5))
  pitch_ch:set_override(math.floor(1500 - 400 * lean_f / lean_max + 0.5))
  return update, 10
end

gcs:send_text(6, 'steady: ready')
return update, 1000
