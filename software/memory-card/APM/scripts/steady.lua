-- STILT "steady": helps you hold the rocket in place. Nothing on it looks at the floor.
-- Runs on the flight controller, next to ArduCopter. Goes on its memory card as APM/scripts/steady.lua.
--
-- It feels every push with the motion sensors, adds the pushes up to an estimated sideways speed, and leans
-- against that speed. The estimate slowly goes wrong, because nothing on the rocket can see the floor. So it also
-- keeps forgetting (TAU), and it learns from your stick (LEARN): if you keep having to push one way, against
-- wind or a slightly wrong balance, it takes that over from you.
-- It can't hold a spot by itself. You still have to.
--
-- It also feels for the floor. The height reading is only air pressure, so when that is wrong, the rocket can sink until its
-- feet touch while the motors still carry most of its weight. Then it can't lean, so steering pushes it the wrong way, and
-- it slides across the floor faster and faster. Two signs give that away: it doesn't lean as it's told, and it feels more
-- lift than its motors make, because the floor carries the rest. Then the script stops steering and lands. A taut safety
-- string feels the same, and so may a stick that is thrown from side to side for long.
-- While landing, it switches the motors off as soon as the floor carries a good part of the weight.
--
-- It only acts in height hold and while landing, in the air, and only while the gamepad link asks for it.
-- If a downward sensor is ever added (stage 3), it just stands by, and steadies the landing if that sensor quits.
-- If this program stops, your stick steers the rocket directly again within 0.3 seconds.

local KV     = 9.0    -- degrees of lean for each m/s of estimated speed
local TAU    = 2.5    -- seconds: how quickly it forgets the estimated speed
local SPEED  = 0.7    -- m/s asked for at full stick
local STICK  = 4.0    -- degrees of lean at once at full stick, so that it feels direct
local LEARN  = 0.08   -- m/s2 learned each second at full stick
local LEARN_MOST = 1.0
local MOST   = 12.0   -- degrees: the most it may lean
local QUIET  = 400    -- ms without news from the gamepad link before it lands by itself
local FOLLOW = 0.6    -- it should reach at least this part of the lean it was told, 0.3 s later
local EXTRA  = 0.02   -- lift beyond what the motors make, as a part of the weight: less than this is normal in the air
local WEIGHT = 20     -- how much extra lift counts, in degrees of missing lean for one whole weight
local SURE   = 2.0    -- degrees x seconds: with this much evidence, the feet are on the floor
local REST   = 1.0    -- seconds without steering after that
local STANDS = 0.35   -- while landing: with this part of the weight on the floor for 0.1 s, it's down
local ALTHOLD, LAND, SENSOR_LOST = 2, 9, 6   -- flight modes, and ArduCopter's reason for landing without a position

local lean_max = param:get('ATC_ANGLE_MAX') or 15
local roll_ch, pitch_ch = rc:get_channel(1), rc:get_channel(2)
local vf, vr = 0.0, 0.0        -- estimated speed: forward, right
local bf, br = 0.0, 0.0        -- learned from the stick: forward, right
local last, beat, beat_at = micros(), 0, 0
local mf, mr = 0.0, 0.0        -- the lean it should have by now: forward, right
local gain, gain_air = nil, nil  -- lift felt for each bit of power: now, and in the air
local aloft, sure, stands, rest = 0, 0, 0, 0   -- seconds in the air, evidence of the floor, seconds on it, seconds of rest left
local rf, rr = 0.0, 0.0        -- the lean it keeps while it rests

local function limit(x, m) return math.max(-m, math.min(m, x)) end
local function stick(ch) return limit(((rc:get_pwm(ch) or 1500) - 1500) / 500, 1) end

-- Feels for the floor. Takes the lean it was told and the lean it has (degrees), and the lift it feels (1 = its weight).
-- Gives the part of the weight that something other than the motors carries.
local function feel(dt, told_f, told_r, has_f, has_r, lift)
  mf = mf + (told_f - mf) * math.min(1, dt / 0.3)
  mr = mr + (told_r - mr) * math.min(1, dt / 0.3)
  local want = math.sqrt(mf * mf + mr * mr)
  local does = want > 0.01 and (mf * has_f + mr * has_r) / want or 0
  local share = 0
  if motors then
    local g = lift / math.max(motors:get_throttle(), 0.1)
    gain = gain and gain + (g - gain) * math.min(1, dt / 0.1) or g
    gain_air = gain_air or gain
    share = gain / gain_air - 1
    gain_air = gain_air + (gain - gain_air) * math.min(1, dt / (share < 0 and 0.5 or 8))
  end
  local missing = FOLLOW * want - does + WEIGHT * math.max(-0.05, math.min(0.1, share - EXTRA))
  aloft = aloft + dt
  sure = aloft > 1.5 and math.max(0, math.min(SURE + 1, sure + missing * dt)) or 0   -- it sways a little as it takes off
  return share
end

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
    mf, mr, gain, gain_air, aloft, sure, stands, rest = 0, 0, nil, nil, 0, 0, 0, 0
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
  if flying then
    local lift = (sp * a:x() - sr * cp * a:y() - cr * cp * a:z()) / 9.81
    local share = feel(dt, lean_f, lean_r, -math.deg(p), math.deg(r), lift)
    if sure > SURE and rest <= 0 then
      sure, rest, rf, rr = 0, REST, limit(-math.deg(p), MOST), limit(math.deg(r), MOST)
      if mode == ALTHOLD then
        vehicle:set_mode(LAND)
        gcs:send_text(4, 'steady: floor or string felt, landing')
      end
    end
    if rest > 0 then
      rest = rest - dt
      lean_f, lean_r, vf, vr = rf, rr, 0, 0
    end
    stands = mode == LAND and aloft > 1.5 and share > STANDS and stands + dt or 0
    if stands > 0.1 then
      arming:disarm()
      gcs:send_text(5, 'steady: down, motors off')
    end
  end
  roll_ch:set_override(math.floor(1500 + 400 * lean_r / lean_max + 0.5))
  pitch_ch:set_override(math.floor(1500 - 400 * lean_f / lean_max + 0.5))
  return update, 10
end

gcs:send_text(6, 'steady: ready')
return update, 1000
