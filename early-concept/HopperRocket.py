"""HopperRocket: builds the small 4S electric hopper rocket concept in Fusion 360.

Run from Utilities > Add-Ins > Scripts and Add-Ins. It opens a new design and
builds every part as its own component (Z is up, units in mm).
Edit the numbers in P below and run again to regenerate.
"""
import adsk.core
import adsk.fusion
import math
import traceback

MM = 0.1  # Fusion's API works in cm

P = {
    # body
    'body_ro': 42.0, 'body_ri': 34.0, 'ring_h': 5.0,
    'rod_d': 6.0, 'rod_r': 39.0, 'boss_d': 13.0,
    'z_plate': 195.0, 'body_len': 450.0,
    'ring_z': [235.0, 300.0, 390.0, 470.0, 560.0],
    # gimbal / propulsion
    'z_pivot': 105.0, 'prop_d': 129.5, 'prop_gap': 66.0,
    'guard_ri': 71.8, 'guard_ro': 74.8, 'guard_half_h': 42.0,
    'oring_ri': 80.8, 'oring_ro': 86.8,
    'motor_d': 28.6, 'motor_h': 18.0,
    # legs
    'leg_d': 6.0, 'leg_top_r': 46.0, 'leg_top_z': 300.0,
    'foot_r': 250.0, 'foot_z': 8.0,
    'brace_body_z': 235.0, 'brace_leg_z': 110.0,
    # payload
    'batt': (36.6, 35.6, 70.1), 'batt_z0': 320.0,
    'antenna_len': 90.0,
    # clip-on prop guard (upper/lower hoops); the middle ring is structural and always built
    'guard': False,
}

COLORS = {
    'printed': (233, 231, 226),
    'carbon': (28, 30, 33),
    'battery': (42, 61, 143),
    'pcb': (31, 77, 43),
    'motor_up': (192, 57, 43),
    'motor_lo': (46, 95, 161),
    'prop': (138, 143, 150),
    'servo': (20, 20, 20),
    'accent': (255, 106, 19),
    'xt60': (240, 200, 0),
    'pi': (90, 170, 90),
    'metal': (170, 176, 184),
}


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        Builder(app).build()
    except Exception:
        if ui:
            ui.messageBox('HopperRocket failed:\n{}'.format(traceback.format_exc()))


class Builder:
    def __init__(self, app):
        self.app = app
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        self.design = adsk.fusion.Design.cast(app.activeProduct)
        self.design.designType = adsk.fusion.DesignTypes.DirectDesignType
        self.root = self.design.rootComponent
        self.tbm = adsk.fusion.TemporaryBRepManager.get()
        self.appear = {}
        self._base_appearance = None

    # ---------- geometry helpers (mm in, cm out) ----------
    @staticmethod
    def pt(x, y, z):
        return adsk.core.Point3D.create(x * MM, y * MM, z * MM)

    @staticmethod
    def vec(x, y, z):
        v = adsk.core.Vector3D.create(x, y, z)
        v.normalize()
        return v

    def cyl(self, p1, p2, r):
        return self.tbm.createCylinderOrCone(self.pt(*p1), r * MM, self.pt(*p2), r * MM)

    def box(self, c, ldir, wdir, L, W, H):
        obb = adsk.core.OrientedBoundingBox3D.create(
            self.pt(*c), self.vec(*ldir), self.vec(*wdir), L * MM, W * MM, H * MM)
        return self.tbm.createBox(obb)

    def tube(self, z0, z1, ro, ri, x=0.0, y=0.0):
        outer = self.cyl((x, y, z0), (x, y, z1), ro)
        if ri > 0:
            self.diff(outer, self.cyl((x, y, z0 - 1), (x, y, z1 + 1), ri))
        return outer

    def union(self, a, b):
        self.tbm.booleanOperation(a, b, adsk.fusion.BooleanTypes.UnionBooleanType)
        return a

    def diff(self, a, b):
        self.tbm.booleanOperation(a, b, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        return a

    # ---------- components / appearance ----------
    def comp(self, name, parent=None):
        parent = parent or self.root
        occ = parent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        return occ.component

    def add(self, comp, body, name, color):
        b = comp.bRepBodies.add(body)
        b.name = name
        a = self.appearance(color)
        if a:
            try:
                b.appearance = a
            except Exception:
                pass
        return b

    def _find_base(self):
        if self._base_appearance is not None:
            return self._base_appearance
        libs = self.app.materialLibraries
        wanted = ('Plastic - Matte (Yellow)', 'Plastic - Glossy (Yellow)',
                  'Paint - Enamel Glossy (Yellow)', 'Plastic - Matte (White)')
        for i in range(libs.count):
            lib = libs.item(i)
            for w in wanted:
                try:
                    a = lib.appearances.itemByName(w)
                except Exception:
                    a = None
                if a:
                    self._base_appearance = a
                    return a
        for i in range(libs.count):
            lib = libs.item(i)
            for j in range(min(lib.appearances.count, 300)):
                a = lib.appearances.item(j)
                for k in range(a.appearanceProperties.count):
                    if adsk.core.ColorProperty.cast(a.appearanceProperties.item(k)):
                        self._base_appearance = a
                        return a
        return None

    def appearance(self, key):
        if key in self.appear:
            return self.appear[key]
        result = None
        try:
            base = self._find_base()
            if base:
                name = 'HR ' + key
                result = self.design.appearances.itemByName(name)
                if not result:
                    result = self.design.appearances.addByCopy(base, name)
                    r, g, b = COLORS[key]
                    for k in range(result.appearanceProperties.count):
                        cp = adsk.core.ColorProperty.cast(result.appearanceProperties.item(k))
                        if cp:
                            cp.value = adsk.core.Color.create(r, g, b, 255)
                            break
        except Exception:
            result = None
        self.appear[key] = result
        return result

    # ---------- the rocket ----------
    def build(self):
        self.build_body()
        self.build_legs()
        self.build_gimbal()
        self.build_electronics()
        self.set_view()
        self.app.userInterface.messageBox(
            'Hopper rocket built.\n\nHeight ~735 mm, body 84 mm, feet on a 500 mm circle.\n'
            'Each part is its own component in the Browser. Z is up.\n'
            'Edit the numbers in P at the top of HopperRocket.py and re-run to change it.')

    def rod_angles(self):
        return [math.radians(45 + 90 * k) for k in range(4)]

    def ring(self, z, h, plate=False, center_hole=22.0):
        ro, ri, rr = P['body_ro'], P['body_ri'], P['rod_r']
        body = self.tube(z, z + h, ro, 0 if plate else ri)
        if plate:
            self.diff(body, self.cyl((0, 0, z - 1), (0, 0, z + h + 1), center_hole / 2))
            # four wire pass-throughs (10 mm) between the rods
            for k in range(4):
                a = math.radians(90 * k)
                self.diff(body, self.cyl((27 * math.cos(a), 27 * math.sin(a), z - 1),
                                         (27 * math.cos(a), 27 * math.sin(a), z + h + 1), 5))
        else:
            # zip-tie slots (4 x 2.5 mm) on both sides for strapping the harness
            for k in range(4):
                a = math.radians(90 * k)
                self.diff(body, self.box((38 * math.cos(a), 38 * math.sin(a), z + h / 2),
                                         (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0),
                                         2.5, 4.0, h + 2))
        for a in self.rod_angles():
            x, y = rr * math.cos(a), rr * math.sin(a)
            self.union(body, self.cyl((x, y, z), (x, y, z + h), P['boss_d'] / 2))
        for a in self.rod_angles():
            x, y = rr * math.cos(a), rr * math.sin(a)
            self.diff(body, self.cyl((x, y, z - 1), (x, y, z + h + 1), P['rod_d'] / 2 + 0.15))
        return body

    def build_body(self):
        c = self.comp('Body frame')
        zp, L = P['z_plate'], P['body_len']
        self.add(c, self.ring(zp, 3.0, plate=True, center_hole=26.0), 'Thrust plate', 'printed')
        for i, z in enumerate(P['ring_z']):
            h = 10.0 if z in (P['leg_top_z'], P['brace_body_z']) else P['ring_h']
            self.add(c, self.ring(z - h / 2, h), 'Ring {}'.format(i + 1), 'printed')
        self.add(c, self.ring(P['leg_top_z'] - 1.5 - 2.0, 2.0, plate=True, center_hole=30.0),
                 'Flight controller deck', 'printed')
        self.add(c, self.ring(P['batt_z0'] - 2.0, 2.0, plate=True, center_hole=20.0),
                 'Battery tray', 'printed')
        self.add(c, self.ring(zp + L - 3.0, 3.0, plate=True, center_hole=20.0), 'Top deck', 'printed')
        rods = self.comp('Body rods (carbon 6x4)')
        for k, a in enumerate(self.rod_angles()):
            x, y = P['rod_r'] * math.cos(a), P['rod_r'] * math.sin(a)
            self.add(rods, self.cyl((x, y, zp), (x, y, zp + L), P['rod_d'] / 2), 'Rod {}'.format(k + 1), 'carbon')

    def leg_point(self, a, r, z):
        return (r * math.cos(a), r * math.sin(a), z)

    def leg_r_at(self, z):
        r0, z0, r1, z1 = P['leg_top_r'], P['leg_top_z'], P['foot_r'], P['foot_z']
        return r0 + (z0 - z) / (z0 - z1) * (r1 - r0)

    def build_legs(self):
        c = self.comp('Legs (carbon 6x4)')
        joints = self.comp('Leg joints and feet')
        for k, a in enumerate(self.rod_angles()):
            top = self.leg_point(a, P['leg_top_r'], P['leg_top_z'])
            foot = self.leg_point(a, P['foot_r'], P['foot_z'])
            self.add(c, self.cyl(top, foot, P['leg_d'] / 2), 'Leg {}'.format(k + 1), 'carbon')
            bz, lz = P['brace_body_z'], P['brace_leg_z']
            b0 = self.leg_point(a, P['leg_top_r'], bz)
            b1 = self.leg_point(a, self.leg_r_at(lz), lz)
            self.add(c, self.cyl(b0, b1, P['leg_d'] / 2), 'Brace {}'.format(k + 1), 'carbon')
            # printed sockets at the body end of each leg and brace
            for p_from, p_to, nm in ((top, foot, 'Leg socket'), (b0, b1, 'Brace socket')):
                d = [p_to[i] - p_from[i] for i in range(3)]
                n = math.sqrt(sum(v * v for v in d))
                end = tuple(p_from[i] + d[i] / n * 18 for i in range(3))
                sock = self.cyl(p_from, end, 5.5)
                self.diff(sock, self.cyl(p_from, end, P['leg_d'] / 2 + 0.15))
                self.add(joints, sock, '{} {}'.format(nm, k + 1), 'printed')
            # brace-to-leg clamp and foot pad
            self.add(joints, self.tbm.createSphere(self.pt(*b1), 6.5 * MM), 'Brace clamp {}'.format(k + 1), 'printed')
            fx, fy, _ = foot
            self.add(joints, self.cyl((fx, fy, 0), (fx, fy, P['foot_z'] + 4), 11), 'Foot pad {}'.format(k + 1), 'accent')

    def build_gimbal(self):
        zp, zv = P['z_plate'], P['z_pivot']
        g = self.comp('Gimbal')
        # thrust frame: on each side two struts drop vertically from the pitch-axis pivot block,
        # then angle in to the edge of the thrust plate above the props (open truss like the reference rocket)
        arm_x = P['oring_ro'] + 8.0
        knee_z = zv + P['prop_gap'] / 2 + P['prop_d'] / 2 * math.sin(math.radians(12)) + 15  # above the tilted upper prop
        frame = self.box((arm_x, 0, zv), (1, 0, 0), (0, 1, 0), 8, 16, 16)
        self.union(frame, self.box((-arm_x, 0, zv), (1, 0, 0), (0, 1, 0), 8, 16, 16))
        for s in (1, -1):
            for yy in (9, -9):
                a = (s * arm_x, yy, zv + 6)
                b = (s * arm_x, yy, knee_z)
                c = (s * (P['body_ro'] - 2), yy * 1.6, zp)
                self.union(frame, self.cyl(a, b, 3.0))
                self.union(frame, self.tbm.createSphere(self.pt(*b), 3.0 * MM))
                self.union(frame, self.cyl(b, c, 3.0))
        self.add(g, frame, 'Thrust frame', 'printed')
        # outer ring (tilts about X)
        self.add(g, self.tube(zv - 4, zv + 4, P['oring_ro'], P['oring_ri']), 'Outer gimbal ring', 'printed')
        for s in (1, -1):
            self.add(g, self.cyl((s * (P['oring_ri'] - 1), 0, zv), (s * (arm_x + 4), 0, zv), 1.5), 'X pin', 'metal')
            self.add(g, self.cyl((0, s * (P['guard_ri'] - 1), zv), (0, s * (P['oring_ro'] + 1), zv), 1.5), 'Y pin', 'metal')
            # bearings (F623ZZ, 10 mm OD) where the pins pass through
            self.add(g, self.cyl((s * (arm_x - 4), 0, zv), (s * (arm_x + 4), 0, zv), 5), 'Bearing X', 'metal')
            self.add(g, self.cyl((0, s * P['oring_ri'], zv), (0, s * P['oring_ro'], zv), 5), 'Bearing Y', 'metal')
        servos = self.comp('Gimbal servos (FrSky M5213H)')
        # servo 1 on the +X yoke arm drives the outer ring; servo 2 rides on the ring at +Y and drives the cage
        self.add(servos, self.box((arm_x + 4 + 6, 0, zv), (1, 0, 0), (0, 1, 0), 12, 23, 27.5), 'Pitch servo', 'servo')
        self.add(servos, self.box((0, P['oring_ro'] + 6, zv), (0, 1, 0), (1, 0, 0), 12, 23, 27.5), 'Roll servo', 'servo')

        cage = self.comp('Prop cage (tilts)')
        hub = self.cyl((0, 0, zv - 2), (0, 0, zv + 2), 20)
        for k in range(4):
            a = math.radians(90 * k)
            self.union(hub, self.box((50 * math.cos(a), 50 * math.sin(a), zv), (math.cos(a), math.sin(a), 0),
                                     (-math.sin(a), math.cos(a), 0), 56, 6, 4))
        self.union(hub, self.tube(zv - 2, zv + 2, P['guard_ro'], P['guard_ri']))
        self.add(cage, hub, 'Motor plate and middle hoop', 'printed')
        h = P['guard_half_h']
        if P['guard']:
            guard = self.comp('Clip-on prop guard (tests only)', cage)
            for s, nm in ((1, 'Upper guard hoop'), (-1, 'Lower guard hoop')):
                self.add(guard, self.tube(zv + s * h - 1.5, zv + s * h + 1.5, P['guard_ro'], P['guard_ri']), nm, 'printed')
        rp = (P['guard_ro'] + P['guard_ri']) / 2
        for k in (range(8) if P['guard'] else []):
            a = math.radians(22.5 + 45 * k)
            x, y = rp * math.cos(a), rp * math.sin(a)
            self.add(guard, self.cyl((x, y, zv - h), (x, y, zv + h), 1.5), 'Guard post {}'.format(k + 1), 'printed')
        # motors back to back on the plate
        for s, nm, col in ((1, 'Upper motor (CCW)', 'motor_up'), (-1, 'Lower motor (CW)', 'motor_lo')):
            z0 = zv + s * 2
            z1 = z0 + s * P['motor_h']
            self.add(cage, self.cyl((0, 0, z0), (0, 0, z1), P['motor_d'] / 2), nm, col)
            zprop = zv + s * P['prop_gap'] / 2
            self.add(cage, self.cyl((0, 0, z1), (0, 0, zprop + s * 4), 2.5), nm + ' shaft', 'metal')
            self.add(cage, self.prop(zprop, s), 'Prop {}'.format('upper' if s > 0 else 'lower'), 'prop')

    def prop(self, z, s):
        r = P['prop_d'] / 2
        body = self.cyl((0, 0, z - 3.5), (0, 0, z + 3.5), 7)
        pitch = math.radians(14) * s
        for k in range(3):
            a = math.radians(120 * k + (0 if s > 0 else 60))
            rd = (math.cos(a), math.sin(a), 0)
            tg = (-math.sin(a), math.cos(a), 0)
            w = (tg[0] * math.cos(pitch), tg[1] * math.cos(pitch), math.sin(pitch))
            L = r - 6
            c = (rd[0] * (6 + L / 2), rd[1] * (6 + L / 2), z)
            self.union(body, self.box(c, rd, w, L, 12, 1.6))
        return body

    def build_electronics(self):
        e = self.comp('Electronics')
        zp, L = P['z_plate'], P['body_len']
        bx, by, bz = P['batt']
        z0 = P['batt_z0']
        self.add(e, self.box((0, 0, z0 + bz / 2), (1, 0, 0), (0, 1, 0), bx, by, bz), 'Battery 4S 1500 (Zeee)', 'battery')
        zfc = P['leg_top_z'] - 1.5
        self.add(e, self.box((0, 0, zfc + 4), (1, 0, 0), (0, 1, 0), 36, 36, 6), 'MicoAir H743 v2 AIO', 'pcb')
        self.add(e, self.box((0, -22, zp + 3 + 2.5), (1, 0, 0), (0, 1, 0), 26, 21, 5), 'Matek servo BEC', 'pcb')
        top = zp + L
        esp = self.comp('ESP32 dev board (with headers)')
        self.add(esp, self.box((0, 0, top + 8.8), (1, 0, 0), (0, 1, 0), 55, 28, 1.6), 'ESP32 PCB', 'servo')
        self.add(esp, self.box((5, 0, top + 11.6), (1, 0, 0), (0, 1, 0), 18, 25.5, 3.2), 'ESP32 module can', 'metal')
        for s in (1, -1):
            self.add(esp, self.box((0, s * 12.7, top + 4), (1, 0, 0), (0, 1, 0), 48, 2.6, 8), 'Header row', 'servo')
        for x in (-23, 23):
            for y in (-10, 10):
                self.add(esp, self.cyl((x, y, top), (x, y, top + 8), 2.5), 'Standoff', 'printed')
        # keep-out for jumper wires leaving the headers (down through the top deck)
        self.add(esp, self.box((0, 0, top - 15), (1, 0, 0), (0, 1, 0), 40, 30, 30), 'Jumper wire space (keep clear)', 'accent')
        for k in range(3):
            a = math.radians(90 + 120 * k)
            ax, ay = 33 * math.cos(a), 33 * math.sin(a)
            self.add(e, self.cyl((ax, ay, top), (ax, ay, top + P['antenna_len']), 1.5), 'Antenna {}'.format(k + 1), 'servo')
        self.add(fut_top := self.comp('Future GPS mast (optional)'), self.cyl((0, 0, top + 14), (0, 0, top + 70), 2.5), 'GPS mast', 'carbon')
        self.add(fut_top, self.cyl((0, 0, top + 70), (0, 0, top + 78), 12.5), 'GPS puck', 'servo')
        # arming loop on the outside of the body at mid height, away from the props
        self.add(e, self.box((P['body_ro'] + 6, 0, 318), (1, 0, 0), (0, 1, 0), 10, 16, 16), 'XT60 arming loop', 'xt60')
        self.add(e, self.box((-(P['body_ro'] + 5), 0, 330), (1, 0, 0), (0, 1, 0), 8, 12, 30), '40 A fuse holder', 'accent')
        self.build_harness()
        fut = self.comp('Future Raspberry Pi 5 (hide until fitted)')
        self.add(fut, self.box((0, 0, 400 + 42.5), (0, 0, 1), (1, 0, 0), 85, 56, 20), 'Pi 5 with cooler (space claim)', 'pi')

    def path(self, comp, pts, r, name, color):
        clean = [pts[0]]
        for p in pts[1:]:
            if math.dist(p, clean[-1]) > 0.5:
                clean.append(p)
        pts = clean
        for i in range(len(pts) - 1):
            seg = self.cyl(pts[i], pts[i + 1], r)
            if i < len(pts) - 2:
                self.union(seg, self.tbm.createSphere(self.pt(*pts[i + 1]), r * MM))
            self.add(comp, seg, '{} {}'.format(name, i + 1), color)

    def build_harness(self):
        h = self.comp('Wiring (keep-out)')
        zp, zv = P['z_plate'], P['z_pivot']
        arm_x = P['oring_ro'] + 8.0
        top = zp + P['body_len']
        # main trunk up the inside of the body at 0 deg: power, servo and ESP32 wires
        self.path(h, [(27, 0, zp + 3), (27, 0, top - 3)], 4.0, 'Main trunk', 'xt60')
        # motor wires: out under the plate, along the yoke, down the +X arm, along the pitch axis,
        # around the ring to the +Y pin, along the roll axis to the cage, then out a spoke to the hub.
        # Crossing each pivot on its axis means the wires twist instead of bend when the gimbal moves.
        knee_z = zv + P['prop_gap'] / 2 + P['prop_d'] / 2 * math.sin(math.radians(12)) + 15
        self.path(h, [(27, 0, zp + 3), (27, 0, zp - 5), (P['body_ro'] - 2, 0, zp - 5),
                      (arm_x - 5, 0, knee_z), (arm_x - 5, 0, zv + 12), (P['oring_ro'] + 2, 0, zv + 12),
                      (P['oring_ro'] + 2, 0, zv + 6)], 3.0, 'Motor wires A', 'motor_up')
        ring_r = P['oring_ro'] + 2
        arc = [(ring_r * math.cos(math.radians(a)), ring_r * math.sin(math.radians(a)), zv + 6) for a in range(0, 91, 15)]
        self.path(h, arc + [(0, P['guard_ro'] + 1, zv + 6), (0, P['guard_ri'] - 1, zv + 3),
                            (0, 22, zv + 3)], 3.0, 'Motor wires B (service loop)', 'motor_up')
        # power lead: fuse to arming loop to flight controller
        self.path(h, [(-(P['body_ro'] + 5), 0, 345), (-30, 0, 345), (-20, 0, 310)], 3.0, 'Battery lead', 'xt60')
        self.path(h, [(P['body_ro'] + 6, 0, 318), (20, 0, 312), (10, 0, 306)], 3.0, 'Arming loop lead', 'xt60')

    def set_view(self):
        vp = self.app.activeViewport
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.target = self.pt(0, 0, 360)
        cam.eye = self.pt(1300, -1600, 900)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        vp.camera = cam
        vp.fit()
