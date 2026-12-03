"""
100 L tilting rotating kettle - parametric reference model (CadQuery).

Coordinates (mm): origin on the tilt (trunnion) axis at the kettle centre.
  x = trunnion axis (+x = drive / gearbox side), y = front-back (-y = front: pouring lip and hand wheel),
  z = up. Floor at z = -FLOOR.
Every dimension comes from the hand calculations in calcs/kettle_calcs.py.

Run:  python3 kettle_cad.py            -> builds the model, writes STEP / STL to ./out
Import:  from kettle_cad import build  -> dict of parts for checks and rendering
"""
import math
import cadquery as cq

# ------------------------------------------------------------------ parameters
R_IN = 380.0          # inner bowl sphere radius
T_IN = 3.0            # inner bowl wall (SUS304)
R_OUT = 430.0         # outer shell inner radius
T_OUT = 1.5           # outer shell wall
Z_C = -20.0           # sphere centre: the axis is 20 mm above it
Z_RIM = 40.0          # rim top (flange top): axis 40 mm below the rim
T_FL = 3.0            # rim flange thickness
R_FL = 452.5          # rim flange outer radius
FLOOR = 810.0         # floor to axis (rim at 850)

BOSS_D, BOSS_X = 80.0, 470.0          # trunnion boss diameter, outer face position
SHAFT_D_DRIVE, SHAFT_D_IDLE, IDLE_BORE = 45.0, 30.0, 14.0
X_BRG = 540.0                          # bearing centres (pillar centre lines)
H_BRG_DRIVE, H_BRG_IDLE = 54.0, 42.9  # pillow block centre height (envelope; check supplier data)

MOD, Z_WHEEL, Q = 4.0, 50, 16          # worm gear: module, wheel teeth, worm diameter factor
D_WHEEL = MOD * Z_WHEEL                # 200
D_WORM = MOD * Q                       # 64
CENTRE_DIST = (D_WHEEL + D_WORM) / 2   # 132
FACE_W = 45.0
X_GBX = 570.0                          # gearbox housing inner face = drive pillar outer face
X_WHEEL = X_GBX + 6 + 3 + 45.0 / 2      # 601.5: wheel mid-plane (6 mm wall + 3 mm gap)
Y_HANDWHEEL = -260.0
Z_WORM = +CENTRE_DIST                  # worm above the wheel (clears the drive pillar)
WORM_PHASE = 98.0                      # deg, thread phase that meshes with the wheel's tooth gap
D_HANDWHEEL = 300.0

PILLAR = (60.0, 3.0)                   # square tube size, wall
FRAME = (40.0, 3.0)
FRAME_TOP = -710.0
FRAME_X, FRAME_Y = 560.0, 400.0        # half extents of the base frame (outer)

COLORS = {
    "steel": (0.78, 0.79, 0.81),
    "steel_dark": (0.55, 0.57, 0.60),
    "bronze": (0.80, 0.55, 0.25),
    "rubber": (0.12, 0.12, 0.12),
    "heater": (0.85, 0.40, 0.15),
    "black": (0.15, 0.15, 0.17),
}

S45 = math.sin(math.radians(45))


# ------------------------------------------------------------------ helpers
def shell_revolve(r, t, z_top, z_c=Z_C):
    """hemisphere (centre z_c) + straight band up to z_top, wall t outwards from radius r."""
    w = (cq.Workplane("XZ")
         .moveTo(0, z_c - r)
         .threePointArc((r * S45, z_c - r * S45), (r, z_c)))
    if z_top > z_c + 1e-6:
        w = w.lineTo(r, z_top).lineTo(r + t, z_top)
    w = w.lineTo(r + t, z_c)
    return (w.threePointArc(((r + t) * S45, z_c - (r + t) * S45), (0, z_c - r - t))
            .close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))


def cyl(d, length, base, direction):
    return cq.Workplane().add(cq.Solid.makeCylinder(d / 2, length, cq.Vector(*base), cq.Vector(*direction)))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def tube_z(cx, cy, size, wall, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .rect(size, size).rect(size - 2 * wall, size - 2 * wall).extrude(z1 - z0))


def tube_x(x0, x1, cy, cz, size, wall):
    return (cq.Workplane("YZ").workplane(offset=x0).center(cy, cz)
            .rect(size, size).rect(size - 2 * wall, size - 2 * wall).extrude(x1 - x0))


def tube_y(y0, y1, cx, cz, size, wall):
    # XZ workplane extrudes towards -y, so start at y1 and extrude the length
    return (cq.Workplane("XZ").workplane(offset=-y1).center(cx, cz)
            .rect(size, size).rect(size - 2 * wall, size - 2 * wall).extrude(y1 - y0))


# ------------------------------------------------------------------ moving parts (tilt with the bowl)
def inner_bowl():
    return shell_revolve(R_IN, T_IN, Z_RIM - T_FL)


def outer_shell():
    shell = shell_revolve(R_OUT, T_OUT, Z_RIM - T_FL)
    z_bot = Z_C - R_OUT - T_OUT
    drain = cyl(50, 32, (0, 0, z_bot - 30), (0, 0, 1)).cut(cyl(20, 40, (0, 0, z_bot - 35), (0, 0, 1)))
    # trim the drain boss to the outside of the shell
    drain = drain.cut(cq.Workplane().sphere(R_OUT + T_OUT - 0.01).translate((0, 0, Z_C)))
    return shell.union(drain)


def rim_flange_with_lip():
    tongue = (cq.Workplane("XY").workplane(offset=Z_RIM - T_FL)
              .polyline([(-130, -400), (130, -400), (55, -515), (-55, -515)]).close().extrude(T_FL))
    ring = cq.Workplane("XY").workplane(offset=Z_RIM - T_FL).circle(R_FL).extrude(T_FL)
    top = ring.union(tongue).cut(cq.Workplane("XY").workplane(offset=Z_RIM - T_FL - 1).circle(R_IN).extrude(T_FL + 2))
    top = top.edges("|Z").fillet(20) if False else top
    skirt = (cq.Workplane("XY").workplane(offset=Z_RIM - T_FL - 15)
             .circle(R_FL).circle(R_FL - 3).extrude(15))
    skirt = skirt.cut(box(-140, 140, -600, -380, -100, 100))  # open where the lip is
    lip_edge = (cq.Workplane("XY").workplane(offset=Z_RIM - T_FL - 12)
                .polyline([(55, -515), (-55, -515), (-55, -512), (55, -512)]).close().extrude(12))
    return top.union(skirt).union(lip_edge)


def heaters_insulation():
    band = shell_revolve(R_IN + T_IN + 0.5, R_OUT - R_IN - T_IN - 1.0, Z_C)
    return band.intersect(box(-500, 500, -500, 500, -600, Z_C - 80))


def thermocouple_well():
    a = math.radians(40)  # 40 deg from the bottom, on the back (+y) side
    d = (0, math.sin(a), -math.cos(a))
    base = (0, (R_IN + T_IN) * d[1], Z_C + (R_IN + T_IN) * d[2])
    well = cyl(14, 95, base, d).cut(cyl(7, 95, base, d))
    return well


def boss_and_pad(side):
    s = 1 if side > 0 else -1
    pad_shell = shell_revolve(R_OUT + T_OUT, 6.0, Z_RIM - T_FL)
    pad = pad_shell.intersect(box(min(s * 300, s * 520), max(s * 300, s * 520), -60, 60, -60, Z_RIM - T_FL))
    x_in = s * (R_OUT - 5)
    boss = cyl(BOSS_D, abs(BOSS_X - (R_OUT - 5)), (x_in, 0, 0), (s, 0, 0))
    boss = boss.cut(cq.Workplane().sphere(R_OUT + T_OUT - 0.01).translate((0, 0, Z_C)))  # sit on the shell
    d = SHAFT_D_DRIVE if side > 0 else SHAFT_D_IDLE
    bore = cyl(d, 40, (s * (BOSS_X - 30), 0, 0), (s, 0, 0))
    return pad.union(boss).cut(bore)


def drive_trunnion():
    x0, x1 = BOSS_X - 30, X_WHEEL + FACE_W / 2
    shaft = cyl(SHAFT_D_DRIVE, x1 - x0, (x0, 0, 0), (1, 0, 0))
    key = box(X_WHEEL - 25, X_WHEEL + 25, -7, 7, SHAFT_D_DRIVE / 2 - 5.5, SHAFT_D_DRIVE / 2 + 1)  # JIS B 1301, 14 x 9 key
    return shaft.cut(key).faces(">X").chamfer(1.5)


def idle_trunnion():
    x0, x1 = -(BOSS_X - 30), -615.0
    shaft = cyl(SHAFT_D_IDLE, x0 - x1, (x1, 0, 0), (1, 0, 0))
    return shaft.cut(cyl(IDLE_BORE, x0 - x1 + 2, (x1 - 1, 0, 0), (1, 0, 0))).faces("<X").chamfer(1.0)


def worm_wheel():
    """50-tooth bronze rim (simplified straight teeth) on a hub; turns with the drive trunnion."""
    ra, rf = D_WHEEL / 2 + MOD, D_WHEEL / 2 - 1.25 * MOD
    alpha = 2 * math.pi / Z_WHEEL
    pts = []
    for i in range(Z_WHEEL):
        th = i * alpha
        for frac, r in ((-0.30, rf), (-0.13, ra), (0.13, ra), (0.30, rf)):
            a = th + frac * alpha
            pts.append((r * math.cos(a), r * math.sin(a)))
    rim = (cq.Workplane("YZ").workplane(offset=X_WHEEL - FACE_W / 2)
           .polyline(pts).close().extrude(FACE_W))
    rim = rim.cut(cyl(150, FACE_W + 2, (X_WHEEL - FACE_W / 2 - 1, 0, 0), (1, 0, 0)))
    web = cyl(152, 16, (X_WHEEL - 8, 0, 0), (1, 0, 0))
    hub = cyl(90, FACE_W, (X_WHEEL - FACE_W / 2, 0, 0), (1, 0, 0))
    wheel = rim.union(web).union(hub).cut(cyl(SHAFT_D_DRIVE, FACE_W + 10, (X_WHEEL - FACE_W / 2 - 5, 0, 0), (1, 0, 0)))
    key = box(X_WHEEL - FACE_W / 2 - 1, X_WHEEL + FACE_W / 2 + 1, -7, 7, SHAFT_D_DRIVE / 2 - 1, SHAFT_D_DRIVE / 2 + 3.8)
    return wheel.cut(key)


def index_plate():
    """lock-pin index plate on the idle trunnion, holes for 0, 45 and 95 deg, plus the stop tab."""
    x0 = -508.0
    plate = cyl(200, 6, (x0, 0, 0), (1, 0, 0))
    hub = cyl(56, 24, (x0 - 6, 0, 0), (1, 0, 0))
    plate = plate.union(hub).cut(cyl(SHAFT_D_IDLE, 40, (x0 - 10, 0, 0), (1, 0, 0)))
    for deg in (0, 45, 95):
        t = math.radians(deg)
        y, z = -80 * math.cos(t), 80 * math.sin(t)
        plate = plate.cut(cyl(12.5, 10, (x0 - 2, y, z), (1, 0, 0)))
    tab = box(x0, x0 + 6, -10, 10, 95, 130)
    return plate.union(tab)


# ------------------------------------------------------------------ fixed parts
def pillow_block(d, h, x_c):
    od, w, length, tb = 2.4 * d, d + 5, 4 * d, 0.35 * d
    ring = cyl(od, w, (x_c - w / 2, 0, 0), (1, 0, 0))
    ped = box(x_c - w / 2, x_c + w / 2, -od / 2 * 0.8, od / 2 * 0.8, -h + tb, 0)
    base = box(x_c - w / 2, x_c + w / 2, -length / 2, length / 2, -h, -h + tb)
    blk = ring.union(ped).union(base).cut(cyl(d, w + 2, (x_c - w / 2 - 1, 0, 0), (1, 0, 0)))
    for s in (-1, 1):
        blk = blk.cut(cyl(0.4 * d, tb + 2, (x_c, s * (length / 2 - 0.35 * d), -h - 1), (0, 0, 1)))
    return blk


def pillar(side):
    s = 1 if side > 0 else -1
    h = H_BRG_DRIVE if side > 0 else H_BRG_IDLE
    size, wall = PILLAR
    top_z = -h - 10
    col = tube_z(s * X_BRG, 0, size, wall, FRAME_TOP, top_z)
    if s > 0:   # stops at the pillar's outer face so the worm wheel clears it
        plate = box(X_BRG - 35, X_GBX, -110, 110, top_z, -h)
    else:       # main plate stops 2 mm short of the index plate; ears carry the stop brackets
        plate = box(-655, -510, -145, 145, top_z, -h)
        for y0, y1 in ((100, 145), (-145, -100)):
            plate = plate.union(box(-510, -496, y0, y1, top_z, -h))
    gussets = cq.Workplane()
    for sy in (-1, 1):
        g = (cq.Workplane("YZ").workplane(offset=s * X_BRG - 3)
             .polyline([(sy * 30, FRAME_TOP), (sy * 130, FRAME_TOP), (sy * 30, FRAME_TOP + 100)]).close().extrude(6))
        gussets = gussets.union(g) if gussets.vals() else g
    return col.union(plate).union(gussets)


def base_frame():
    size, wall = FRAME
    zc = FRAME_TOP - size / 2
    yc = FRAME_Y - size / 2
    parts = [tube_x(-FRAME_X, FRAME_X, s * yc, zc, size, wall) for s in (-1, 1)]
    parts += [tube_y(-yc + size / 2, yc - size / 2, x, zc, size, wall) for x in (-X_BRG, 0.0, X_BRG)]
    frame = parts[0]
    for p in parts[1:]:
        frame = frame.union(p)
    return frame


def foot(x, y):
    z_bot = FRAME_TOP - FRAME[0]
    nut_plate = box(x - 30, x + 30, y - 30, y + 30, z_bot - 6, z_bot)
    stud = cyl(16, (z_bot - 6) - (-FLOOR + 20), (x, y, -FLOOR + 20), (0, 0, 1))  # into the weld nut plate
    nut = cq.Workplane("XY").workplane(offset=-FLOOR + 36).center(x, y).polygon(6, 27).extrude(13)
    pad = cyl(80, 20, (x, y, -FLOOR), (0, 0, 1))
    pad = pad.cut(cyl(14, 22, (x + 28, y, -FLOOR - 1), (0, 0, 1))).cut(cyl(14, 22, (x - 28, y, -FLOOR - 1), (0, 0, 1)))
    return nut_plate.union(stud).union(nut).union(pad)


def gearbox_housing():
    """welded box bolted to the drive pillar's outer face: a narrow lower part round the wheel and a wider
    upper part round the worm, which sits above the wheel so it clears the pillar."""
    wall = 6.0
    zw = Z_WORM
    x0, x1 = X_GBX, X_WHEEL + FACE_W / 2 + 3 + wall              # 570 .. 633
    y_in = D_WHEEL / 2 + MOD + 8                                    # 112
    r_w = D_WORM / 2 + MOD + 5                                      # worm tip + 5
    lower_in = box(x0 + wall, x1 - wall, -y_in, y_in, -y_in, y_in)
    lower_out = box(x0, x1, -y_in - wall, y_in + wall, -y_in - wall, y_in)
    upper_in = box(X_WHEEL - r_w, X_WHEEL + r_w, -y_in, y_in, zw - r_w, zw + r_w)
    upper_out = box(X_WHEEL - r_w - wall, X_WHEEL + r_w + wall, -y_in - wall, y_in + wall, zw - r_w - wall, zw + r_w + wall)
    hsg = lower_out.union(upper_out).cut(lower_in.union(upper_in))
    hsg = hsg.cut(cyl(SHAFT_D_DRIVE + 4, wall + 2, (x0 - 1, 0, 0), (1, 0, 0)))          # trunnion enters through a lip seal
    yb = y_in + wall
    for s in (-1, 1):
        hsg = hsg.union(cyl(72, 22, (X_WHEEL, s * yb, zw), (0, s, 0)))                  # bearing bosses
    hsg = hsg.cut(cyl(52, 2 * yb + 50, (X_WHEEL, -yb - 25, zw), (0, 1, 0)))           # 30205 bearing seats
    return hsg


def worm_and_shaft():
    rf, ra = D_WORM / 2 - 1.25 * MOD, D_WORM / 2 + MOD
    length, lead = 100.0, math.pi * MOD
    core = cq.Workplane().add(cq.Solid.makeCylinder(rf, length, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
    try:
        helix = cq.Wire.makeHelix(pitch=lead, height=length, radius=rf - 0.5)
        half_root, half_tip = 0.36 * lead, 0.12 * lead
        prof = (cq.Workplane("XZ").polyline([(rf - 0.5, -half_root), (ra, -half_tip), (ra, half_tip), (rf - 0.5, half_root)])
                .close())
        thread = prof.sweep(cq.Workplane().add(helix), isFrenet=True)
        thread = thread.intersect(cq.Workplane().add(cq.Solid.makeCylinder(ra + 1, length, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))))
        worm = core.union(thread)
        if not worm.val().isValid():
            raise ValueError("invalid sweep")
    except Exception:
        rings = core
        for i in range(int(length / lead)):
            rings = rings.union(cq.Workplane().add(cq.Solid.makeCylinder(ra, 0.25 * lead, cq.Vector(0, 0, i * lead + 0.4 * lead), cq.Vector(0, 0, 1))))
        worm = rings
    # phase the thread into the wheel's tooth gap (found by minimising overlap), then turn to y, place under the wheel
    worm = worm.rotate((0, 0, 0), (0, 0, 1), WORM_PHASE)
    worm = worm.translate((0, 0, -length / 2)).rotate((0, 0, 0), (1, 0, 0), -90).translate((X_WHEEL, 0, Z_WORM))
    shaft = cyl(25, 440, (X_WHEEL, Y_HANDWHEEL - 10, Z_WORM), (0, 1, 0))
    return worm.union(shaft)


def hand_wheel():
    """built about the local z axis, then turned so its axis lies along y at the worm shaft end."""
    r_rim, r_sec = D_HANDWHEEL / 2 - 12.5, 12.5
    # rim: 25 x 25 section with 8 mm edge fillets (a torus primitive does not union cleanly with the spokes)
    wheel = (cq.Workplane("XY").circle(r_rim + r_sec).circle(r_rim - r_sec).extrude(2 * r_sec)
             .translate((0, 0, -r_sec)).edges().fillet(8))
    wheel = wheel.union(cyl(56, 45, (0, 0, -40), (0, 0, 1)))                      # hub, towards the gearbox
    for deg in (90, 210, 330):
        t = math.radians(deg)
        d = (math.cos(t), math.sin(t), 0)
        wheel = wheel.union(cyl(18, r_rim - 22, (22 * d[0], 22 * d[1], 0), d))
    t = math.radians(30)
    hx, hy = r_rim * math.cos(t), r_rim * math.sin(t)
    wheel = wheel.union(cyl(12, 30, (hx, hy, 0), (0, 0, 1)))                     # handle pin, towards the operator
    wheel = wheel.cut(cyl(25, 60, (0, 0, -45), (0, 0, 1)))                         # bore for the worm shaft (keyed)
    grip = cyl(28, 95, (hx, hy, 25), (0, 0, 1))
    place = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 90).translate((X_WHEEL, Y_HANDWHEEL, Z_WORM))
    return place(wheel), place(grip)


def lock_plunger():
    """spring index plunger on a bracket from the idle top plate; pin engages the index plate at (y=-80, z=0)."""
    body = cyl(22, 32, (-548, -80, 0), (1, 0, 0))
    pin = cyl(12, 8, (-516, -80, 0), (1, 0, 0))
    knob = cyl(30, 14, (-562, -80, 0), (1, 0, 0))
    block = box(-554, -528, -98, -62, -14, 14)
    post = box(-554, -528, -112, -98, -H_BRG_IDLE, 14)
    return block.union(post).union(body).union(pin), knob


def stop_brackets():
    """0 deg stop: L-bracket above the axis; 95 deg stop: block in front, both at the index plate's x."""
    x0, x1 = -512.0, -498.0
    post_a = box(x0, x1, 108, 120, -H_BRG_IDLE, 130)
    arm_a = box(x0, x1, 15, 120, 110, 130)
    post_b = box(x0, x1, -135, -105, -H_BRG_IDLE, -27)
    steel = post_a.union(arm_a).union(post_b)
    pad_a = box(x0, x1, 11, 15, 110, 130)
    pad_b = box(x0, x1, -135, -105, -27, -22)
    return steel, pad_a.union(pad_b)


def terminal_box():
    zb = -H_BRG_IDLE
    b = box(-655, -612, -55, 55, zb, zb + 105)
    b = b.cut(box(-652, -615, -52, 52, zb + 3, zb + 102))
    b = b.cut(cyl(IDLE_BORE + 22, 10, (-616, 0, 0), (1, 0, 0)))   # rotating shaft enters with clearance
    gland = cyl(24, 18, (-673, 0, 20), (1, 0, 0))
    return b.union(gland)


# ------------------------------------------------------------------ assembly
MOVING = ["inner_bowl", "outer_shell", "rim_flange_lip", "heaters_insulation", "thermocouple_well",
          "boss_drive", "boss_idle", "trunnion_drive", "trunnion_idle", "worm_wheel", "index_plate"]

MATERIAL = {  # part -> (material, density kg/m3 or None if a fixed mass is assigned, colour)
    "inner_bowl": ("SUS304 3 mm", 7930, "steel"),
    "outer_shell": ("SUS304 1.5 mm", 7930, "steel_dark"),
    "rim_flange_lip": ("SUS304 3 mm", 7930, "steel"),
    "heaters_insulation": ("12 kW heaters + ceramic fibre (12 kg assigned)", None, "heater"),
    "thermocouple_well": ("SUS304 tube 14x3.5", 7930, "steel"),
    "boss_drive": ("SUS304", 7930, "steel"),
    "boss_idle": ("SUS304", 7930, "steel"),
    "trunnion_drive": ("SUS304 dia 45", 7930, "steel"),
    "trunnion_idle": ("SUS304 dia 30, bore 14", 7930, "steel"),
    "worm_wheel": ("Phosphor bronze CAC502, m4 z50", 8800, "bronze"),
    "index_plate": ("SUS304 6 mm", 7930, "steel"),
    "pillow_block_drive": ("Stainless pillow block, 45 bore (envelope)", 7900, "steel_dark"),
    "pillow_block_idle": ("Stainless pillow block, 30 bore (envelope)", 7900, "steel_dark"),
    "pillar_drive": ("SUS304 60x60x3 + 10 mm plate", 7930, "steel"),
    "pillar_idle": ("SUS304 60x60x3 + 10 mm plate", 7930, "steel"),
    "base_frame": ("SUS304 40x40x3", 7930, "steel"),
    "feet": ("Stainless levelling feet M16", 7930, "steel_dark"),
    "gearbox_housing": ("SUS304 6 mm plate, welded", 7930, "steel"),
    "worm_and_shaft": ("S45C hardened, m4 q16 single start", 7850, "steel_dark"),
    "hand_wheel": ("Stainless hand wheel 300", 7930, "steel"),
    "hand_wheel_grip": ("Revolving handle, PA", 1150, "black"),
    "lock_plunger": ("Spring index plunger + bracket", 7930, "steel_dark"),
    "lock_plunger_knob": ("Plunger knob", 1150, "black"),
    "stop_brackets": ("SUS304 stop brackets", 7930, "steel"),
    "stop_pads": ("Rubber stop pads", 1200, "rubber"),
    "terminal_box": ("SUS304 1.2 mm cable terminal box", 7930, "steel"),
}


def build():
    p = {}
    p["inner_bowl"] = inner_bowl()
    p["outer_shell"] = outer_shell()
    p["rim_flange_lip"] = rim_flange_with_lip()
    p["heaters_insulation"] = heaters_insulation()
    p["thermocouple_well"] = thermocouple_well()
    p["boss_drive"] = boss_and_pad(+1)
    p["boss_idle"] = boss_and_pad(-1)
    p["trunnion_drive"] = drive_trunnion()
    p["trunnion_idle"] = idle_trunnion()
    p["worm_wheel"] = worm_wheel()
    p["index_plate"] = index_plate()
    p["pillow_block_drive"] = pillow_block(SHAFT_D_DRIVE, H_BRG_DRIVE, X_BRG)
    p["pillow_block_idle"] = pillow_block(SHAFT_D_IDLE, H_BRG_IDLE, -X_BRG)
    p["pillar_drive"] = pillar(+1)
    p["pillar_idle"] = pillar(-1)
    p["base_frame"] = base_frame()
    feet = None
    for x in (-X_BRG, X_BRG):
        for y in (-(FRAME_Y - FRAME[0] / 2), FRAME_Y - FRAME[0] / 2):
            f = foot(x, y)
            feet = f if feet is None else feet.union(f)
    p["feet"] = feet
    p["gearbox_housing"] = gearbox_housing()
    p["worm_and_shaft"] = worm_and_shaft()
    p["hand_wheel"], p["hand_wheel_grip"] = hand_wheel()
    p["lock_plunger"], p["lock_plunger_knob"] = lock_plunger()
    p["stop_brackets"], p["stop_pads"] = stop_brackets()
    p["terminal_box"] = terminal_box()
    return p


def tilted(shape_wp, deg):
    """rotate a moving part about the trunnion axis; +deg brings the pouring lip (front, -y) down."""
    return shape_wp.rotate((0, 0, 0), (1, 0, 0), deg)


def assembly(parts, tilt_deg=0.0):
    assy = cq.Assembly(name="rotating_kettle_100L")
    moving = cq.Assembly(name="tilting_bowl", loc=cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), tilt_deg))
    for name, wp in parts.items():
        color = cq.Color(*COLORS[MATERIAL[name][2]])
        if name in MOVING:
            moving.add(wp, name=name, color=color)
        else:
            assy.add(wp, name=name, color=color)
    assy.add(moving)
    return assy


if __name__ == "__main__":
    import os, sys
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    parts = build()
    for name, wp in parts.items():
        v = wp.val()
        print(f"{name:22s} valid={v.isValid()}  volume={v.Volume() / 1e6:8.3f} dm3")
