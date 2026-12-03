"""Kettle drawing set, sheets 2-7 (sheet 1 is the GA in drawing.py).
Run:  python3 drawing_set.py [2 3 4 5 6 7]   -> out/drawing/kettle_sheetN_*.svg
"""
import json, math, os, sys
import cadquery as cq
import kettle_cad as k
from sheetkit import Sheet, hlr, path_of, OUT

here = os.path.dirname(os.path.abspath(__file__))
_val = os.path.join(here, "out", "validation.json")
if not os.path.exists(_val):                       # fall back to the committed copy at the repo root
    _val = os.path.join(here, "..", "validation.json")
val = json.load(open(_val))
_calc = os.path.join(here, "..", "calcs", "results.json")
if not os.path.exists(_calc):                      # older workspace layout
    _calc = os.path.join(here, "..", "hattori", "calcs", "results.json")
calc = json.load(open(_calc))
ITEM = {n: i + 1 for i, n in enumerate(["inner_bowl", "outer_shell", "rim_flange_lip", "heaters_insulation", "thermocouple_well",
        "boss_drive", "boss_idle", "trunnion_drive", "trunnion_idle", "worm_wheel", "index_plate", "pillow_block_drive",
        "pillow_block_idle", "pillar_drive", "pillar_idle", "base_frame", "feet", "gearbox_housing", "worm_and_shaft",
        "hand_wheel", "hand_wheel_grip", "lock_plunger", "lock_plunger_knob", "stop_brackets", "stop_pads", "terminal_box"])}


def kg(*names):
    return f"{sum(val['mass_kg'][n] for n in names):.1f} kg"


# ================================================================== SHEET 2: inner bowl (1:5)
def sheet2():
    sh = Sheet("kettle_sheet2_inner_bowl.svg")
    S = 0.2
    Ri, t = k.R_IN, k.T_IN
    Ro = Ri + t
    zc, ztop = k.Z_C, k.Z_RIM - k.T_FL            # -20, 37
    OX, OY = 135.0, 48.0
    X = lambda x: OX + x * S
    Y = lambda z: OY + (ztop - z) * S

    # left half: section (thin wall shown solid, JIS B 0001)
    sec = (f"M{X(-Ri):.2f},{Y(ztop):.2f} L{X(-Ri):.2f},{Y(zc):.2f} "
           f"A{Ri * S:.2f},{Ri * S:.2f} 0 0 0 {X(0):.2f},{Y(zc - Ri):.2f} L{X(0):.2f},{Y(zc - Ro):.2f} "
           f"A{Ro * S:.2f},{Ro * S:.2f} 0 0 1 {X(-Ro):.2f},{Y(zc):.2f} L{X(-Ro):.2f},{Y(ztop):.2f} Z")
    sh.pathd(sec, "blk")
    sh.line(X(-Ri), Y(ztop), X(0), Y(ztop))                       # far rim edge seen through the opening
    # right half: outside view
    sh.pathd(f"M{X(0):.2f},{Y(ztop):.2f} L{X(Ro):.2f},{Y(ztop):.2f} L{X(Ro):.2f},{Y(zc):.2f} "
             f"A{Ro * S:.2f},{Ro * S:.2f} 0 0 1 {X(0):.2f},{Y(zc - Ro):.2f}")
    # axis, sphere centre
    sh.line(X(0), Y(ztop) - 14, X(0), Y(zc - Ro) + 6, "cl")
    sh.cross(X(0), Y(zc), 3)
    sh.text(X(0) + 2, Y(zc) - 1.5, "sphere centre", "sm")
    sh.text(X(-Ro) + 2, Y(zc - Ro) + 10, "SECTION (left half)", "sm")
    sh.text(X(Ro) - 2, Y(zc - Ro) + 10, "OUTSIDE (right half)", "sm", "end")

    # working level
    zl = (zc - Ri) + calc["geometry"]["fill_depth_mm"]
    xl = math.sqrt(Ri ** 2 - (zl - zc) ** 2)
    sh.line(X(-xl), Y(zl), X(0), Y(zl), "ph")
    sh.leader(X(-300), Y(zl), X(-250), Y(-120), "100 L working level, 344 from bottom")

    # dimensions
    sh.hdim(X(-Ro), X(Ro), Y(ztop), Y(ztop), Y(ztop) - 9, "Ø766 (outside)")
    yd = Y(ztop) + 5.5
    sh.add(f'<line class="dim" x1="{X(-Ri):.2f}" y1="{yd:.2f}" x2="{X(0) + 10:.2f}" y2="{yd:.2f}" marker-start="url(#a)"/>')
    sh.text(X(-Ri) + 24, yd - 1.1, "Ø760 (inside)", anchor="middle")
    sh.vdim(Y(ztop), Y(zc), X(Ro), X(Ro), X(Ro) + 7, "57")
    sh.vdim(Y(ztop), Y(zc - Ro), X(Ro), X(0), X(Ro) + 15, "440")
    a = math.radians(225)
    px, pz = Ri * math.cos(a), zc + Ri * math.sin(a)
    sh.add(f'<line class="dim" x1="{X(0):.2f}" y1="{Y(zc):.2f}" x2="{X(px):.2f}" y2="{Y(pz):.2f}" marker-end="url(#a)"/>')
    sh.text(X(px * 0.55) + 1.5, Y(zc + (pz - zc) * 0.55) - 1.5, "SR380 (inside)", rot=45)
    at = math.radians(200)
    sh.leader(X(Ro * math.cos(at)), Y(zc + Ro * math.sin(at)), X(-Ro) - 4, Y(-190), "t3 ±0.3 (spun)", anchor="end", shelf=21)
    # surface: food side
    pxs, pzs = Ri * math.cos(math.radians(252)), zc + Ri * math.sin(math.radians(252))
    sx, sy = X(-60), Y(-300)
    sh.add(f'<line class="dim" x1="{sx:.2f}" y1="{sy:.2f}" x2="{X(pxs):.2f}" y2="{Y(pzs) - 0.3:.2f}" marker-end="url(#a)"/>')
    sh.line(sx, sy, sx + 16, sy, "thin")
    sh.surface(sx + 3, sy, "0.8", note="food side")
    # detail A marker at the rim joint
    sh.circle(X(-Ri), Y(ztop), 6.5, "thin")
    sh.text(X(-Ri) - 7.5, Y(ztop) - 5, "A", "vt", "end")
    sh.text(X(0), Y(zc - Ro) + 17, "FRONT VIEW, HALF SECTION  正面図（半断面）  1:5", "vt", "middle")

    # ---- detail A (2:1): rim joint with the rim flange (item 3, phantom)
    D = 2.0
    DX, DY = 32.0, 175.0
    x0, z1 = -398.0, 46.0
    dX = lambda x: DX + (x - x0) * D
    dY = lambda z: DY + (z1 - z) * D
    zb = 20.0
    sh.add(f'<rect class="sec" x="{dX(-Ro):.2f}" y="{dY(ztop):.2f}" width="{t * D:.2f}" height="{(ztop - zb) * D:.2f}"/>')
    sh.pathd(f"M{dX(-Ro) - 2:.2f},{dY(zb):.2f} q2,-2 4,0 t4,0", "thin")   # break line
    sh.poly([(dX(x0), dY(ztop)), (dX(-Ri), dY(ztop)), (dX(-Ri), dY(ztop + k.T_FL)), (dX(x0), dY(ztop + k.T_FL))], "ph")
    sh.text(dX(x0) + 1, dY(ztop + k.T_FL) - 1.5, "rim flange, item 3 (phantom)", "sm")
    sh.hdim(dX(-Ro), dX(-Ri), dY(ztop), dY(ztop), dY(ztop) - 11, "3")
    sh.weld(dX(-Ri), dY(ztop) + 0.2, dX(-Ri) + 14, dY(ztop) - 7, "", allround=True, sym="butt", flush=True,
            length=20, tail="food side")
    sx, sy = dX(-Ri) + 12, dY(25) + 4
    sh.add(f'<line class="dim" x1="{sx:.2f}" y1="{sy:.2f}" x2="{dX(-Ri) + 0.2:.2f}" y2="{dY(25):.2f}" marker-end="url(#a)"/>')
    sh.line(sx, sy, sx + 18, sy, "thin")
    sh.surface(sx + 3, sy, "0.8", note="inside")
    sh.text(DX + 2, DY + 58, "DETAIL A  詳細A  2:1", "vt")
    sh.text(DX + 2, DY + 62.5, "Weld the bowl edge to the flange bore flush on the food side,", "sm")
    sh.text(DX + 2, DY + 65.5, "grind (G) and repolish to Ra 0.8. No crevice at the joint.", "sm")

    # ---- notes and data (right column)
    y = sh.notes(292, 22, [
        "NOTES  注記",
        "1. Material SUS304 2B, t3, spin-formed. Dimensions in mm.",
        "2. Food side (inside) Ra ≤ 0.8 µm, polished: no pits, laps",
        "    or tool marks.",
        "3. Wall after spinning 3.0 ±0.3: measure at 5 points on one",
        "    meridian and record.",
        "4. Inside profile: sphere SR380 tangent to cylinder Ø760 × 57.",
        "5. Sphere centre is 20 mm below the trunnion axis",
        "    (KT100-GA-001): datum for every bowl dimension.",
        "6. Brim 142.2 L; working 100 L at 344 mm depth.",
        "    Etch the level mark inside, flush.",
        "7. Thermowell (item 5) is welded to the OUTSIDE, 40° from the",
        "    bottom on the back: no hole through the bowl.",
        "8. Unspecified tolerances JIS B 0405-c (spun part).",
        "9. Outside as spun; pickle and passivate after welding.",
    ])
    sh.table(292, y + 8, [(48, "Check"), (36, "Value"), (34, "Source")], [
        ["Volume to brim", "142.2 L", "hand calc"],
        ["Working volume / depth", "100 L / 344 mm", "hand calc"],
        ["Mass (part)", kg("inner_bowl"), "CAD model"],
        ["Bowl group mass", f"{val['bowl_group']['mass_kg']} kg", "CAD (calc 61.3)"],
        ["Group CG below rim", f"{val['bowl_group']['cg_below_rim_mm']:.0f} mm", "CAD (calc 222)"],
    ], title="CHECK VALUES")
    sh.title_block("INNER BOWL  内釜", "Item 1 · spun shell, food contact", "KT100-002", "1:5", 2,
                   kg("inner_bowl"), "SUS304 t3")
    return sh.save()


# ================================================================== SHEET 3: trunnion shafts (1:1)
def _shaft_outline(sh, X0, CY, L, D, key=None, chamfer=1.0, bore=None, chamfer_bore=False):
    """elevation of a plain shaft, u = 0 at the left (inner) end. key = (u0, u1, depth) on top, open at the right end."""
    r = D / 2
    c = chamfer
    top = [(X0, CY - r)]
    if key:
        u0, u1, dep = key
        top += [(X0 + u0, CY - r), (X0 + u0, CY - r + dep), (X0 + L, CY - r + dep)]
        right_top = CY - r + dep
    else:
        top += [(X0 + L - c, CY - r)]
        right_top = CY - r + c
    pts = top + ([(X0 + L, right_top)] if not key else []) + [(X0 + L, CY + r - c), (X0 + L - c, CY + r), (X0, CY + r)]
    sh.poly(pts, close=True)
    if not key:
        sh.line(X0 + L - c, CY - r, X0 + L - c, CY + r)          # chamfer edge line
    else:
        sh.line(X0 + L - c, CY - r + dep, X0 + L - c, CY + r)
    if bore:
        b = bore / 2
        sh.line(X0, CY - b, X0 + L, CY - b, "hid")
        sh.line(X0, CY + b, X0 + L, CY + b, "hid")
    sh.line(X0 - 5, CY, X0 + L + 5, CY, "cl")


def _chain(sh, X0, yref, yd, marks):
    for a, b_ in zip(marks, marks[1:]):
        sh.hdim(X0 + a, X0 + b_, yref, yref, yd, f"{b_ - a:g}")


def sheet3():
    sh = Sheet("kettle_sheet3_trunnion_shafts.svg")
    # ---------------- drive trunnion (item 8): x = 440 .. 624 in the model
    X0, CY = 40.0, 78.0
    L, D = k.X_WHEEL + k.FACE_W / 2 - (k.BOSS_X - 30), k.SHAFT_D_DRIVE          # 184, 45
    u_key0 = (k.X_WHEEL - 25) - (k.BOSS_X - 30)                                  # 136.5
    u_brg0, u_brg1 = k.X_BRG - 25 - (k.BOSS_X - 30), k.X_BRG + 25 - (k.BOSS_X - 30)   # 75, 125
    u_whl0 = k.X_WHEEL - k.FACE_W / 2 - (k.BOSS_X - 30)                           # 139
    _shaft_outline(sh, X0, CY, L, D, key=(u_key0, L, 5.5), chamfer=1.5)
    for u in (40, u_brg0, u_brg1, u_whl0):                                       # zone boundaries (thin)
        sh.line(X0 + u, CY - D / 2 + (5.5 if u >= u_key0 else 0), X0 + u, CY + D / 2, "thin")
    _chain(sh, X0, CY - D / 2, CY - D / 2 - 14, [0, 40, u_brg0, u_brg1, u_whl0, L])
    sh.hdim(X0, X0 + L, CY + D / 2, CY + D / 2, CY + D / 2 + 17, f"{L:g}")
    sh.hdim(X0 + u_key0, X0 + L, CY - D / 2 + 5.5, CY - D / 2 + 5.5, CY - D / 2 - 22, f"keyway {L - u_key0:g}")
    for u, txt in ((20, "Ø45 k6"), (u_brg0 + 6, "Ø45 h7"), (u_whl0 + 8, "Ø45 k6")):
        sh.leader(X0 + u, CY + D / 2, X0 + u + 4, CY + D / 2 + 9, txt, shelf=13)
    for u in (20, (u_brg0 + u_brg1) / 2, u_whl0 + 12):
        sh.surface(X0 + u - 7, CY - D / 2 - 0.1 + (5.5 if u > u_key0 else 0), "1.6")
    sh.datum(X0 + u_brg1 - 6, CY + D / 2, "A", 0, 5)
    sh.gtol(X0 + 2, CY + D / 2 + 26, ["↗", "0.02", "A"], X0 + 12, CY + D / 2 + 0.3)
    sh.gtol(X0 + u_whl0 - 2, CY + D / 2 + 26, ["↗", "0.02", "A"], X0 + u_whl0 + 30, CY + D / 2 + 0.3)
    sh.leader(X0 + L - 0.6, CY + D / 2 - 0.6, X0 + L + 4, CY + D / 2 + 13, "C1.5", shelf=8)
    sh.section_mark(X0 + 165, CY - D / 2 - 4, X0 + 165, CY + D / 2 + 4, "A")
    sh.text(X0 + L / 2, CY + D / 2 + 38, "DRIVE TRUNNION  駆動側トラニオン軸 (item 8)  1:1", "vt", "middle")
    # section A-A through the wheel seat
    SX, r = 262.0, D / 2
    kw, dep = 14.0, 5.5
    ang = math.degrees(math.asin((kw / 2) / r))
    xk = r * math.cos(math.radians(90 - ang))
    yk = math.sqrt(r * r - (kw / 2) ** 2)
    sec = (f"M{SX - kw / 2:.2f},{CY - yk:.2f} A{r},{r} 0 1 0 {SX + kw / 2:.2f},{CY - yk:.2f} "
           f"L{SX + kw / 2:.2f},{CY - r + dep:.2f} L{SX - kw / 2:.2f},{CY - r + dep:.2f} Z")
    sh.pathd(sec, "sec")
    sh.cross(SX, CY, r + 4)
    sh.hdim(SX - kw / 2, SX + kw / 2, CY - r + dep, CY - r + dep, CY - r - 7, "14 N9")
    sh.vdim(CY + r, CY - r + dep, SX - r, SX - kw / 2, SX - r - 7, "39.5 ⁰₋₀.₂")
    sh.leader(SX + r * 0.7, CY + r * 0.7, SX + 9, CY + r + 12, "Ø45 k6", shelf=12)
    sh.text(SX, CY + r + 21, "SECTION A-A  A-A断面", "vt", "middle")

    # ---------------- idle trunnion (item 9): x = -440 .. -615
    X0, CY = 40.0, 184.0
    L, D = 615.0 - (k.BOSS_X - 30), k.SHAFT_D_IDLE                                # 175, 30
    u_idx0, u_idx1 = 490 - 440, 514 - 440                                        # 50, 74 index plate hub
    u_brg0, u_brg1 = 540 - 17.5 - 440, 540 + 17.5 - 440                          # 82.5, 117.5
    _shaft_outline(sh, X0, CY, L, D, chamfer=1.0, bore=k.IDLE_BORE)
    for u in (40, u_idx0, u_idx1, u_brg0, u_brg1):
        sh.line(X0 + u, CY - D / 2, X0 + u, CY + D / 2, "thin")
    _chain(sh, X0, CY - D / 2, CY - D / 2 - 14, [0, 40, u_idx0, u_idx1, u_brg0, u_brg1, L])
    sh.hdim(X0, X0 + L, CY + D / 2, CY + D / 2, CY + D / 2 + 17, f"{L:g}")
    for u, txt in ((20, "Ø30 k6"), ((u_idx0 + u_idx1) / 2, "Ø30 h7"), (u_brg0 + 4, "Ø30 h7")):
        sh.leader(X0 + u, CY + D / 2, X0 + u + 4, CY + D / 2 + 9, txt, shelf=13)
    for u in (20, (u_idx0 + u_idx1) / 2, (u_brg0 + u_brg1) / 2):
        sh.surface(X0 + u - 7, CY - D / 2 - 0.1, "1.6")
    sh.datum(X0 + u_brg1 - 5, CY + D / 2, "B", 0, 5)
    sh.gtol(X0 + 2, CY + D / 2 + 26, ["↗", "0.02", "B"], X0 + 12, CY + D / 2 + 0.3)
    sh.leader(X0 + L - 0.5, CY - D / 2 + 0.5, X0 + L + 6, CY - D / 2 - 7, "C1 (both edges)", shelf=20)
    sh.leader(X0 + 140, CY + k.IDLE_BORE / 2, X0 + 150, CY + D / 2 + 9, "Ø14 thru (cable)", shelf=21)
    sh.text(X0 + L / 2, CY + D / 2 + 38, "IDLE TRUNNION  従動側トラニオン軸 (item 9)  1:1", "vt", "middle")
    # end view of the bore
    SX, r = 262.0, D / 2
    sh.pathd(f"M{SX + r:.2f},{CY:.2f} A{r},{r} 0 1 0 {SX - r:.2f},{CY:.2f} A{r},{r} 0 1 0 {SX + r:.2f},{CY:.2f} "
             f"M{SX + 7:.2f},{CY:.2f} A7,7 0 1 1 {SX - 7:.2f},{CY:.2f} A7,7 0 1 1 {SX + 7:.2f},{CY:.2f} Z",
             "sec\" fill-rule=\"evenodd")
    sh.cross(SX, CY, r + 4)
    sh.hdim(SX - r, SX + r, CY - r, CY - r, CY - r - 7, "Ø30")
    sh.leader(SX + 4.9, CY + 4.9, SX + r + 6, CY + r + 4, "Ø14", shelf=6)
    sh.text(SX, CY + r + 14, "VIEW B (outer end)  B矢視", "vt", "middle")

    y = sh.notes(292, 22, [
        "NOTES  注記",
        "1. SUS304 cold-drawn bar (stock Ø50 / Ø35). Dimensions in mm.",
        "2. Seats ground Ra 1.6 as shown; elsewhere Ra 3.2.",
        "3. Thin lines mark the limits of each seat (same diameter).",
        "    Between seats: −0.05 to −0.10 relief, so fits are not",
        "    dragged over the whole length.",
        "4. Inner 40 mm goes into the trunnion boss (items 6, 7);",
        "    fillet weld at the boss face, see KT100-GA-001.",
        "5. Wheel key JIS B 1301, 14 × 9 × 45, normal class.",
        "6. Idle bore Ø14 thru for the heater cable: deburr, R0.5.",
        "7. Lowest hand-calc safety factor 2.5: drive trunnion at",
        "    the keyway (Kt 1.6). Check in SOLIDWORKS Simulation.",
        "8. Unspecified chamfers C0.5; tolerances JIS B 0405-m.",
    ])
    sh.table(292, y + 8, [(34, "Fit"), (42, "Limits (mm)"), (42, "Where")], [
        ["Ø45 k6", "+0.018 / +0.002", "boss, wheel seat"],
        ["Ø45 h7", "0 / −0.025", "bearing UC209"],
        ["Ø30 k6", "+0.015 / +0.002", "boss"],
        ["Ø30 h7", "0 / −0.021", "index plate, UC206"],
        ["14 N9", "0 / −0.043", "keyway width"],
        ["t1 5.5", "+0.2 / 0", "keyway depth"],
    ], title="FITS (JIS B 0401)")
    sh.title_block("TRUNNION SHAFTS  トラニオン軸", "Items 8 (drive) and 9 (idle)", "KT100-003", "1:1", 3,
                   kg("trunnion_drive", "trunnion_idle"), "SUS304")
    return sh.save()


# ================================================================== SHEET 4: worm and worm wheel (1:2)
def sheet4():
    sh = Sheet("kettle_sheet4_worm_gear.svg")
    S = 0.5
    m, z2, q = k.MOD, k.Z_WHEEL, k.Q
    d2, d1 = k.D_WHEEL, k.D_WORM
    ra2, rf2 = d2 / 2 + m, d2 / 2 - 1.25 * m
    # ---------------- wheel, axial view
    CX, CY = 72.0, 82.0
    sh.circle(CX, CY, ra2 * S)
    sh.circle(CX, CY, d2 / 2 * S, "cl")
    sh.circle(CX, CY, rf2 * S, "thin")
    sh.circle(CX, CY, 75 * S)
    sh.circle(CX, CY, 45 * S)
    rb, kw, t2 = 22.5, 14.0, 3.8
    yk = math.sqrt(rb * rb - (kw / 2) ** 2)
    sh.pathd(f"M{CX - kw / 2 * S:.2f},{CY - yk * S:.2f} A{rb * S},{rb * S} 0 1 0 {CX + kw / 2 * S:.2f},{CY - yk * S:.2f} "
             f"L{CX + kw / 2 * S:.2f},{CY - (rb + t2) * S:.2f} L{CX - kw / 2 * S:.2f},{CY - (rb + t2) * S:.2f} Z")
    sh.cross(CX, CY, ra2 * S + 5)
    sh.leader(CX + ra2 * S * 0.72, CY - ra2 * S * 0.72, CX + 52, CY - 60, "Ø208 tip (throat)", shelf=24)
    sh.leader(CX + 37.5 * 0.71, CY + 37.5 * 0.71, CX + 46, CY + 50, "Ø150", shelf=9)
    sh.leader(CX - 22.5 * 0.71, CY + 22.5 * 0.71, CX - 36, CY + 50, "Ø90 hub", anchor="end", shelf=12)
    sh.text(CX, CY + ra2 * S + 16, "WORM WHEEL  ウォームホイール (item 10)", "vt", "middle")
    # ---------------- wheel, axial section (rim and web, teeth not sectioned)
    SX = 170.0
    fw, web = k.FACE_W, 16.0
    X = lambda a: SX + a * S
    Yr = lambda r_: CY - r_ * S
    for sgn in (1, -1):
        Y = (lambda r_: CY - r_ * S) if sgn > 0 else (lambda r_: CY + r_ * S)
        bore_r = rb + t2 if sgn > 0 else rb
        poly = [(-fw / 2, bore_r), (-fw / 2, 45), (-web / 2, 45), (-web / 2, 75), (-fw / 2, 75), (-fw / 2, rf2),
                (fw / 2, rf2), (fw / 2, 75), (web / 2, 75), (web / 2, 45), (fw / 2, 45), (fw / 2, bore_r)]
        sh.poly([(X(a), Y(r_)) for a, r_ in poly], "secb", close=True)
        sh.poly([(X(-fw / 2), Y(rf2)), (X(-fw / 2), Y(ra2)), (X(fw / 2), Y(ra2)), (X(fw / 2), Y(rf2))])
        sh.line(X(-fw / 2), Y(rf2), X(fw / 2), Y(rf2))
        sh.line(X(-fw / 2) - 3, Y(d2 / 2), X(fw / 2) + 3, Y(d2 / 2), "cl")
    sh.line(X(-fw / 2) - 6, CY, X(fw / 2) + 6, CY, "cl")
    sh.hdim(X(-fw / 2), X(fw / 2), Yr(ra2), Yr(ra2), Yr(ra2) - 7, "45")
    sh.hdim(X(-web / 2), X(web / 2), Yr(60), Yr(60), Yr(60) + 1.5, "16", ext=False)
    sh.vdim(CY + ra2 * S, CY - ra2 * S, X(fw / 2), X(fw / 2), X(fw / 2) + 9, "Ø208")
    sh.vdim(CY + rf2 * S, CY - rf2 * S, X(fw / 2), X(fw / 2), X(fw / 2) + 16, "Ø190")
    sh.vdim(CY + rb * S, CY - (rb + t2) * S, X(-fw / 2), X(-fw / 2), X(-fw / 2) - 7, "48.8 ⁺⁰·²₀")
    sh.leader(X(fw / 2) - 1, CY + rb * S, X(fw / 2) + 22, CY + 18, "Ø45 H7", shelf=11)
    sh.leader(X(0), CY - (rb + t2) * S, X(fw / 2) + 22, CY - 18, "14 Js9", shelf=11)
    sh.datum(X(-fw / 2) + 3, CY + rb * S, "C", -6, 10)
    sh.gtol(X(fw / 2) + 24, CY - ra2 * S - 4, ["↗", "0.03", "C"], X(fw / 2), CY - ra2 * S + 2)
    sh.text(SX, CY + ra2 * S + 16, "SECTION, TEETH NOT CUT  断面", "vt", "middle")

    # ---------------- worm and shaft (item 19), along the shaft from the hand-wheel end
    WX, WY = 28.0, 205.0
    Wx = lambda w: WX + w * S
    L, ds = 440.0, 25.0
    w_hw0, w_hw1 = 5.0, 50.0
    w_b1, w_b2 = 270 - 140, 270 + 120                     # bearing seats (30205) at the housing bosses
    w_t0, w_t1 = 220.0, 320.0                             # thread
    ra1, rf1 = d1 / 2 + m, d1 / 2 - 1.25 * m
    r = ds / 2
    sh.poly([(Wx(0), WY - r * S), (Wx(w_t0), WY - r * S), (Wx(w_t0), WY - ra1 * S), (Wx(w_t1), WY - ra1 * S),
             (Wx(w_t1), WY - r * S), (Wx(L), WY - r * S), (Wx(L), WY + r * S), (Wx(w_t1), WY + r * S),
             (Wx(w_t1), WY + ra1 * S), (Wx(w_t0), WY + ra1 * S), (Wx(w_t0), WY + r * S), (Wx(0), WY + r * S)], close=True)
    for sgn in (1, -1):
        sh.line(Wx(w_t0), WY + sgn * rf1 * S, Wx(w_t1), WY + sgn * rf1 * S, "thin")
        sh.line(Wx(w_t0) - 2, WY + sgn * d1 / 2 * S, Wx(w_t1) + 2, WY + sgn * d1 / 2 * S, "cl")
    sh.line(Wx(0) - 4, WY, Wx(L) + 4, WY, "cl")
    for w in (w_hw1, w_b1, w_b1 + 20, w_b2, w_b2 + 20):
        sh.line(Wx(w), WY - r * S, Wx(w), WY + r * S, "thin")
    sh.poly([(Wx(w_hw0), WY - r * S), (Wx(w_hw0), WY - r * S + 4 * S), (Wx(w_hw0 + 40), WY - r * S + 4 * S),
             (Wx(w_hw0 + 40), WY - r * S)], "vis")
    _chain(sh, WX, WY - ra1 * S, WY - ra1 * S - 8, [0, w_b1 * S / S * 0 + 0, 0][:1] + [w_b1 * S, (w_b1 + 20) * S, w_t0 * S,
           w_t1 * S, w_b2 * S, (w_b2 + 20) * S, L * S]) if False else None
    for a, b_, txt, lvl in ((0, w_b1, "130", 1), (w_b1, w_b1 + 20, "20", 1), (w_t0, w_t1, "100", 1),
                            (w_b2, w_b2 + 20, "20", 1), (0, w_t0, "220", 2), (0, w_b2, "390", 3)):
        yd = WY - ra1 * S - 2 - 6 * lvl
        sh.hdim(Wx(a), Wx(b_), WY - (ra1 if w_t0 <= a <= w_t1 else r) * S, WY - r * S, yd, txt)
    sh.hdim(Wx(0), Wx(L), WY + r * S, WY + r * S, WY + ra1 * S + 8, "440")
    sh.leader(Wx(w_t0 + 70), WY + ra1 * S, Wx(w_t0 + 90), WY + ra1 * S + 14, "Ø72 tip, Ø54 root", shelf=24)
    for w, txt in ((w_b1 + 10, "Ø25 k6"), (w_b2 + 10, "Ø25 k6"), (25, "Ø25 h7, key 8 N9 × 40")):
        sh.leader(Wx(w), WY + r * S, Wx(w) + 3, WY + r * S + 10 + (6 if w > 300 else 0), txt,
                  shelf=12 if "key" not in txt else 30)
    sh.text(Wx(L / 2), WY + ra1 * S + 26, "WORM AND SHAFT  ウォーム軸 (item 19)  1:2", "vt", "middle")
    sh.text(Wx(w_hw0), WY - ra1 * S - 28, "hand wheel end", "sm")

    # ---------------- gear data table and notes
    rows = [["Tooth form", "ZA (straight axial)", "to suit worm"], ["Module (axial)", "4", "4"],
            ["Threads / teeth", "1, right hand", "50"], ["Pressure angle", "20°", "20°"],
            ["Diameter factor q", "16", "–"], ["Pitch diameter", "64", "200"], ["Tip diameter", "72", "208 (throat)"],
            ["Root diameter", "54", "190"], ["Lead / lead angle", "12.566 / 3°35′", "–"],
            ["Length / face width", "100", "45"], ["Centre distance", "132", "132"], ["Ratio", "50 : 1", ""],
            ["Material", "S45C, hardened", "CAC502 bronze"]]
    y = sh.table(292, 24, [(36, "Item"), (41, "Worm (19)"), (41, "Wheel (10)")], rows, row_h=4.0, title="GEAR DATA  歯車要目表")
    y = sh.notes(292, y + 8, [
        "NOTES  注記",
        "1. Wheel teeth hob-cut to suit the worm; the model shows",
        "    straight teeth (simplified).",
        "2. Self-locking at rest only: lead angle 3.6° < friction angle",
        "    6.1° (μ 0.10), but not when running (μ 0.05, 3.1°):",
        "    keep the lock pin (item 22).",
        "3. Set backlash 0.15–0.30 at assembly; check the contact",
        "    pattern with marking blue.",
        "4. Bearings: two 30205 tapered roller, in the housing",
        "    (KT100-005). Hand wheel keyed on the shaft end.",
        "5. Unspecified tolerances JIS B 0405-m.",
    ])
    sh.table(292, y + 6, [(30, "Fit"), (40, "Limits (mm)"), (48, "Where")], [
        ["Ø45 H7", "+0.025 / 0", "wheel bore"], ["14 Js9", "±0.0215", "wheel keyway"],
        ["Ø25 k6", "+0.015 / +0.002", "bearing seats"], ["Ø25 h7, 8 N9", "0/−0.021, 0/−0.036", "hand-wheel seat"],
    ], row_h=4.0)
    sh.title_block("WORM AND WORM WHEEL  ウォームギヤ", "Items 19 (worm) and 10 (wheel) · m4, 50:1", "KT100-004", "1:2", 4,
                   kg("worm_wheel", "worm_and_shaft"), "S45C / CAC502")
    return sh.save()


def _face_path(face, f):
    """SVG path (evenodd) of a planar face: outer + inner wires, mapped by f(point) -> sheet (x, y)."""
    d = []
    for w in [face.outerWire()] + face.innerWires():
        pts = []
        for e in w.Edges():
            n = 2 if e.geomType() == "LINE" else max(8, int(e.Length() / 2))
            ps = e.positions([i / (n - 1) for i in range(n)])
            if pts and (abs(pts[-1].x - ps[0].x) + abs(pts[-1].y - ps[0].y) + abs(pts[-1].z - ps[0].z)) > 1e-3:
                ps = list(reversed(ps))
            pts += ps
        d.append("M" + " L".join(f"{f(p)[0]:.2f},{f(p)[1]:.2f}" for p in pts) + " Z")
    return " ".join(d)


def _cached(name, fn):
    p = os.path.join(OUT, f"cache_{name}.json")
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(os.path.join(here, "kettle_cad.py")):
        return json.load(open(p))
    r = fn()
    json.dump(r, open(p, "w"))
    return r


# ================================================================== SHEET 5: gearbox housing (1:2.5)
def sheet5():
    sh = Sheet("kettle_sheet5_gearbox_housing.svg")
    S = 1 / 3
    hsg = k.gearbox_housing()
    xw, zw = k.X_WHEEL, k.Z_WORM
    FX, FY = 95.0, 165.0                    # front view: model x = X_WHEEL, z = 0 (trunnion axis)
    fx = lambda x, z: (FX + (x - xw) * S, FY - z * S)
    vis, hid = _cached("hsg_front", lambda: hlr(hsg.val(), (0, -1, 0), (1, 0, 0), hidden=True, seg=2))
    sh.add(path_of(hid, lambda x, y: fx(x, y), "hid"))
    sh.add(path_of(vis, lambda x, y: fx(x, y)))
    # section A-A at the worm axis plane x = X_WHEEL, viewed from +x (right side position)
    SX = 212.0
    sx = lambda y, z: (SX + y * S, FY - z * S)
    half = hsg.cut(cq.Workplane().box(400, 800, 800).translate((xw + 200, 0, 0)))
    svis, _ = _cached("hsg_secA", lambda: hlr(half.val(), (1, 0, 0), (0, 1, 0), seg=2))
    sh.add(path_of(svis, lambda y, z: sx(y, z)))
    for fc in half.faces(">X").vals():
        sh.add(f'<path class="sec" fill-rule="evenodd" d="{_face_path(fc, lambda p: sx(p.y, p.z))}"/>')
    # centre lines
    sh.line(*fx(xw - 70, 0), *fx(xw + 70, 0), "cl")
    sh.line(*fx(xw - 70, zw), *fx(xw + 70, zw), "cl")
    sh.line(*fx(xw, -130), *fx(xw, 195), "cl")
    sh.line(*sx(-160, zw), *sx(160, zw), "cl")
    sh.line(*sx(-130, 0), *sx(130, 0), "cl")
    # section marks on the front view
    sh.line(*fx(xw, 250), *fx(xw, 242), "vis")
    sh.line(*fx(xw, -190), *fx(xw, -182), "vis")
    for z_ in (250, -190):
        x_, y_ = fx(xw, z_)
        sh.add(f'<line class="dim" x1="{x_:.2f}" y1="{y_:.2f}" x2="{x_ - 6:.2f}" y2="{y_:.2f}" marker-end="url(#a)"/>')
        sh.text(x_ - 8, y_ + 1, "A", "vt", "end")
    # ---- dimensions, front view
    x0, x1 = k.X_GBX, k.X_WHEEL + k.FACE_W / 2 + 3 + 6
    r_w = k.D_WORM / 2 + k.MOD + 5
    xu0, xu1 = xw - r_w - 6, xw + r_w + 6
    yb = fx(0, -118)[1]
    sh.hdim(fx(x0, 0)[0], fx(x1, 0)[0], yb, yb, yb + 8, f"{x1 - x0:g}")
    yt = fx(0, zw + r_w + 6)[1]
    sh.hdim(fx(xu0, 0)[0], fx(xu1, 0)[0], yt, yt, yt - 7, f"{xu1 - xu0:g}")
    sh.hdim(fx(x0, 0)[0], fx(xw, 0)[0], yt, yt, yt - 14, f"{xw - x0:g}")
    xr = fx(xu1, 0)[0]
    sh.vdim(fx(0, -118)[1], fx(0, 0)[1], fx(x1, 0)[0], fx(x1, 0)[0], xr + 8, "118")
    sh.vdim(fx(0, 0)[1], fx(0, zw)[1], xr, xr, xr + 8, "132 ±0.02")
    sh.vdim(fx(0, -118)[1], fx(0, zw + r_w + 6)[1], xr, xr, xr + 16, f"{118 + zw + r_w + 6:g}")
    px, py = fx(x0 + 3, 24.5)
    sh.leader(px, py, px - 18, py - 22, "Ø49 thru (trunnion; add lip seal)", anchor="end", shelf=44)
    sh.datum(*fx(x0, -80), "D", -7, 0)
    sh.text(FX, FY + 70, "FRONT VIEW  正面図", "vt", "middle")
    # ---- dimensions, section A-A
    yo = 118.0
    sh.hdim(sx(-yo, 0)[0], sx(yo, 0)[0], sx(0, -118)[1], sx(0, -118)[1], sx(0, -118)[1] + 8, f"{2 * yo:g}")
    sh.hdim(sx(-140, 0)[0], sx(140, 0)[0], sx(0, zw + 36)[1], sx(0, zw + 36)[1], sx(0, zw + r_w + 6)[1] - 8, "280")
    sh.leader(*sx(-129, zw + 26), sx(-70, 0)[0], sx(0, zw + 95)[1], "Ø52 H7 (30205), both seats", shelf=38)
    sh.leader(*sx(-131, zw - 36), sx(-150, 0)[0] - 4, sx(0, zw - 70)[1], "Ø72 boss", anchor="end", shelf=14)
    sh.datum(*sx(-129, zw - 26), "E", -6, 7)
    sh.gtol(sx(146, 0)[0] - 2, sx(0, zw + 60)[1], ["◎", "Ø0.02", "E"], *sx(135, zw + 26))
    sh.gtol(sx(146, 0)[0] - 2, sx(0, zw + 84)[1], ["⫽", "0.03", "D"], *sx(140, zw + 30))
    sh.vdim(sx(0, 0)[1], sx(0, zw)[1], sx(yo, 0)[0], sx(yo, 0)[0], sx(150, 0)[0] + 6, "132 ±0.02")
    sh.leader(*sx(-115, -60), sx(-115, 0)[0] - 6, sx(0, -100)[1], "t6", anchor="end", shelf=6)
    sh.text(SX, FY + 70, "SECTION A-A  A-A断面", "vt", "middle")
    # weld symbol on the outside corner of the lower box
    wx, wy = fx(x1, -118)
    sh.weld(wx, wy, wx + 14, wy + 14, "a4", allround=True, both=True, length=18, tail="all joints")

    y = sh.notes(292, 22, [
        "NOTES  注記",
        "1. Welded box, SUS304 plate t6. Dimensions in mm.",
        "2. All plate joints: fillet a4 inside and outside, continuous",
        "    and oil-tight (JIS Z 3021). Leak-test before machining.",
        "3. Line-bore both Ø52 H7 seats in one set-up after welding.",
        "4. Worm axis 132 ±0.02 above the trunnion axis: sets the",
        "    worm-gear centre distance (KT100-004).",
        "5. Bearings: two 30205 tapered roller, face to face.",
        "6. Not in the reference model, add them in yours:",
        "    4 × M10 holes + 2 dowels to the drive pillar (datum D),",
        "    lip seal at Ø49, oil fill / level / drain plugs, end covers.",
        "7. Unspecified tolerances JIS B 0405-m; welded sizes",
        "    JIS B 0417-B.",
    ])
    sh.table(292, y + 8, [(40, "Fit / tolerance"), (36, "Limits (mm)"), (42, "Where")], [
        ["Ø52 H7", "+0.030 / 0", "bearing seats"], ["◎ Ø0.02 E", "coaxial", "second seat"],
        ["⫽ 0.03 D", "parallel", "worm axis to face D"], ["132 ±0.02", "position", "worm axis height"],
    ])
    sh.title_block("GEARBOX HOUSING  ギヤボックス", "Item 18 · welded box, worm bearings", "KT100-005", "1:3", 5,
                   kg("gearbox_housing"), "SUS304 t6")
    return sh.save()


# ================================================================== SHEET 6: frame weldment (1:10)
def sheet6():
    sh = Sheet("kettle_sheet6_frame_weldment.svg")
    S = 0.1
    frame = k.base_frame().union(k.pillar(+1)).union(k.pillar(-1))
    FX, FY = 128.0, 152.0
    TY, SX = 64.0, 236.0
    fz = lambda z: FY - (z + 400) * S
    fv, fh = _cached("frame_front", lambda: hlr(frame.val(), (0, -1, 0), (1, 0, 0), hidden=False))
    tv, _ = _cached("frame_top", lambda: hlr(frame.val(), (0, 0, 1), (1, 0, 0)))
    sv, _ = _cached("frame_side", lambda: hlr(frame.val(), (1, 0, 0), (0, 1, 0)))
    sh.add(path_of(fv, lambda x, z: (FX + x * S, fz(z))))
    sh.add(path_of(tv, lambda x, y: (FX + x * S, TY - y * S)))
    sh.add(path_of(sv, lambda y, z: (SX + y * S, fz(z))))
    for x_ in (-k.X_BRG, k.X_BRG):
        sh.line(FX + x_ * S, fz(-30), FX + x_ * S, fz(-770), "cl")
        sh.line(FX + x_ * S, TY - 48, FX + x_ * S, TY + 48, "cl")
    sh.line(FX - 64, TY, FX + 64, TY, "cl")
    sh.line(SX, fz(-30), SX, fz(-770), "cl")
    sh.text(FX, fz(-750) + 21, "FRONT VIEW  正面図", "vt", "middle")
    sh.text(SX, TY + 2, "TOP VIEW  平面図", "vt", "middle")
    sh.text(SX, fz(-750) + 21, "RIGHT SIDE VIEW  右側面図", "vt", "middle")
    zb = k.FRAME_TOP - k.FRAME[0]
    # dims front
    sh.hdim(FX - 560 * S, FX + 560 * S, fz(zb), fz(zb), fz(zb) + 8, "1120")
    sh.hdim(FX - k.X_BRG * S, FX + k.X_BRG * S, fz(zb), fz(zb), fz(zb) + 14, "1080 (pillar centres)")
    hd, hi = -k.H_BRG_DRIVE, -k.H_BRG_IDLE
    sh.vdim(fz(zb), fz(hd), FX + 570 * S, FX + 570 * S, FX + 570 * S + 8, f"{hd - zb:g}")
    sh.vdim(fz(zb), fz(hi), FX - 655 * S, FX - 655 * S, FX - 655 * S - 6, f"{hi - zb:.1f}")
    # dims top
    sh.vdim(TY + 400 * S, TY - 400 * S, FX + 560 * S, FX + 560 * S, FX + 560 * S + 8, "800")
    sh.hdim(FX + 505 * S, FX + 570 * S, TY - 110 * S, TY - 110 * S, TY - 110 * S - 6, "65")
    sh.hdim(FX - 655 * S, FX - 496 * S, TY - 145 * S, TY - 145 * S, TY - 145 * S - 6, "159")
    # dims side
    sh.hdim(SX - 145 * S, SX + 145 * S, fz(hi), fz(hi), fz(hi) - 6, "290 (idle plate)")
    sh.hdim(SX - 400 * S, SX + 400 * S, fz(zb), fz(zb), fz(zb) + 8, "800")
    # welds (JIS Z 3021, a = throat)
    sh.weld(FX - 510 * S, fz(k.FRAME_TOP) - 0.4, FX - 380 * S, fz(-600), "a3", length=16, tail="pillar to rail")
    sh.weld(FX - 510 * S, fz(hi - 10) + 0.4, FX - 510 * S + 26, fz(hi - 10) + 12, "a4", length=16, tail="plate to pillar")
    sh.weld(SX + 80 * S, fz(k.FRAME_TOP + 40), SX + 80 * S + 14, fz(k.FRAME_TOP + 40) - 16, "a3", allround=False, both=True,
            length=16, tail="gussets")
    sh.weld(FX + 560 * S - 1, TY - 400 * S + 1, FX + 560 * S + 22, TY - 260 * S, "a3", length=16, tail="rail joints")
    # cut list
    rows = [["1", "Long rail", "□40×40×3", "1120", "2"], ["2", "Cross rail", "□40×40×3", "720", "3"],
            ["3", "Pillar, drive", "□60×60×3", f"{hd - 10 - k.FRAME_TOP:g}", "1"],
            ["4", "Pillar, idle", "□60×60×3", f"{hi - 10 - k.FRAME_TOP:.0f}", "1"],
            ["5", "Top plate, drive", "PL10", "65 × 220", "1"], ["6", "Top plate, idle", "PL10", "159 × 290, 14 × 200 notch", "1"],
            ["7", "Gusset", "PL6", "100 × 100 right triangle", "4"], ["8", "End cap (add: not in model)", "PL3", "40 × 40", "4"]]
    sh.table(22, 222, [(9, "No."), (52, "Member"), (25, "Section"), (52, "Length / size (mm)"), (10, "Qty")], rows,
             title="CUT LIST  切断リスト (SUS304)")
    y = sh.notes(292, 22, [
        "NOTES  注記",
        "1. SUS304 weldment: base rails □40×40×3, pillars □60×60×3,",
        "    plates PL10, gussets PL6. Dimensions in mm.",
        "2. TIG weld; fillet sizes are throat a (JIS Z 3021).",
        "    Cross rails butt between long rails, weld all round.",
        "3. Machine both top plates flat and parallel to the base",
        "    within 0.2 after welding: they carry the pillow blocks.",
        "4. Cap every open tube end (item 8) and seal-weld: no",
        "    hollow sections open to the kitchen (hygiene).",
        "5. Weld nut plates for the M16 levelling feet under the",
        "    pillars (item 17, see KT100-GA-001).",
        "6. Pickle and passivate after welding.",
        "7. Drive plate carries the gearbox (KT100-005): keep the",
        "    outer face square to the trunnion axis.",
        "8. Unspecified tolerances JIS B 0417-B (welded).",
    ])
    sh.table(292, y + 8, [(48, "Check"), (36, "Value"), (34, "Source")], [
        ["Pillar top deflection", "about 1.7 mm", "hand calc"], ["Pillar stress", "31.7 MPa", "hand calc"],
        ["Pillar safety factor", "6.5", "hand calc"], ["Weldment mass", kg("base_frame", "pillar_drive", "pillar_idle"), "CAD model"],
    ], title="CHECK VALUES")
    sh.title_block("FRAME WELDMENT  フレーム溶接構造", "Items 14, 15, 16 · base frame and pillars", "KT100-006", "1:10", 6,
                   kg("base_frame", "pillar_drive", "pillar_idle"), "SUS304")
    return sh.save()


# ================================================================== SHEET 7: exploded view (NTS)
EXPLODE = {
    "inner_bowl": (0, 0, 760), "rim_flange_lip": (0, 0, 980), "outer_shell": (0, 0, 430), "heaters_insulation": (0, 0, 430),
    "thermocouple_well": (0, 0, 430), "boss_drive": (0, 0, 430), "boss_idle": (0, 0, 430),
    "trunnion_drive": (230, 0, 430), "trunnion_idle": (-230, 0, 430), "worm_wheel": (330, 0, 430), "index_plate": (-330, 0, 430),
    "pillow_block_drive": (0, 0, 160), "pillow_block_idle": (-260, -120, 120), "pillar_drive": (0, 0, 0), "pillar_idle": (0, 0, 0),
    "base_frame": (0, 0, 0), "feet": (0, 0, -160), "gearbox_housing": (820, 0, 0), "worm_and_shaft": (820, 0, 330),
    "hand_wheel": (820, -260, 330), "hand_wheel_grip": (820, -260, 330), "lock_plunger": (-330, -230, 0),
    "lock_plunger_knob": (-330, -230, 0), "stop_brackets": (-470, 330, -120), "stop_pads": (-470, 330, -120), "terminal_box": (-450, 0, 0),
}


def sheet7():
    sh = Sheet("kettle_sheet7_exploded.svg")
    N, XD = (1, -1, 0.8), (1, 1, 0)
    nn = math.sqrt(sum(c * c for c in N))
    n_ = [c / nn for c in N]
    xd = [c / math.sqrt(2) for c in XD]
    yd = [n_[1] * xd[2] - n_[2] * xd[1], n_[2] * xd[0] - n_[0] * xd[2], n_[0] * xd[1] - n_[1] * xd[0]]
    proj = lambda p: (sum(a * b for a, b in zip(p, xd)), sum(a * b for a, b in zip(p, yd)))

    def build():
        parts = k.build()
        moved = {n: wp.translate(EXPLODE[n]) for n, wp in parts.items()}
        comp = cq.Compound.makeCompound([wp.val() for wp in moved.values()])
        vis, _ = hlr(comp, N, XD, seg=6)
        cents = {}
        for n, wp in moved.items():
            if n in ANCHOR:
                p = [a + b for a, b in zip(ANCHOR[n], EXPLODE[n])]
            else:
                bb = wp.val().BoundingBox()
                p = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
            cents[n] = proj(p)
        return vis, cents

    vis, cents = _cached("exploded", build)
    us = [p[0] for pl in vis for p in pl]
    vs = [p[1] for pl in vis for p in pl]
    umin, umax, vmin, vmax = min(us), max(us), min(vs), max(vs)
    S = min(250 / (umax - umin), 236 / (vmax - vmin))
    OXs, OYs = 25 + (250 - (umax - umin) * S) / 2, 26 + (236 - (vmax - vmin) * S) / 2
    f = lambda u, v: (OXs + (u - umin) * S, OYs + (vmax - v) * S)
    sh.add(path_of(vis, f))
    cx0, cy0 = f((umin + umax) / 2, (vmin + vmax) / 2)
    for n, (u, v) in cents.items():
        px, py = f(u, v)
        dx, dy = px - cx0, py - cy0
        L = math.hypot(dx, dy) or 1
        off = BALLOON_OFF.get(n, (dx / L * 16, dy / L * 16))
        sh.balloon(ITEM[n], px + off[0], py + off[1], px, py)
    sh.text(150, 284, f"EXPLODED VIEW  分解図  (isometric, about 1:{round(1 / S)})", "vt", "middle")
    y = sh.notes(292, 22, [
        "ASSEMBLY ORDER  組立手順",
        "1. Weld and machine the frame (KT100-006); fit the feet (17).",
        "2. Bolt the pillow blocks (12, 13) to the top plates, loose.",
        "3. Weld the bosses (6, 7) and thermowell (5) to the outer",
        "    shell (2); fit the heaters and insulation (4).",
        "4. Fit the inner bowl (1); weld the rim flange (3) and grind",
        "    the food side flush (KT100-002).",
        "5. Weld the trunnions (8, 9) into the bosses; check runout",
        "    at the bearing seats (KT100-003).",
        "6. Lower the bowl into the pillow blocks; align, tighten.",
        "7. Fit the index plate (11) and the keyed worm wheel (10).",
        "8. Bolt and dowel the gearbox (18) to the drive pillar; fit",
        "    the worm shaft (19) on two 30205 bearings; set backlash.",
        "9. Fit the hand wheel (20, 21), lock plunger (22, 23), stops",
        "    (24, 25) and terminal box (26).",
        "10. Check: tilt 0–95° on the stops, lock pin at 0/45/95°,",
        "    hand-wheel force, every finger gap ≥ 25 mm.",
    ])
    y = sh.notes(292, y + 6, [
        "NOTES  注記",
        "1. Item numbers match the BOM on KT100-GA-001.",
        "2. Parts moved apart along their assembly directions;",
        "    not to scale between groups.",
        "3. Items 4, 5 and 7 sit behind the outer shell in this view:",
        "    their leaders point to hidden parts.",
    ])
    sh.title_block("EXPLODED VIEW  分解図", "Assembly order · 26 parts", "KT100-007", "NTS", 7,
                   f"{round(val['machine_mass_kg'])} kg", "assembly")
    return sh.save()


ANCHOR = {  # model points (before exploding) for balloons whose part centre is hidden or between pieces
    "feet": (-540, -380, -800), "heaters_insulation": (0, -330, -230), "boss_idle": (-470, 0, 0),
    "pillow_block_idle": (-540, -60, -30), "stop_brackets": (-505, 118, 60), "stop_pads": (-505, -120, -25),
    "outer_shell": (300, -300, -200), "thermocouple_well": (0, 300, -330),
}
BALLOON_OFF = {  # sheet mm offsets of the balloon from its anchor
    "lock_plunger": (-12, 9), "lock_plunger_knob": (-14, -7), "index_plate": (-10, -12), "trunnion_idle": (8, -14),
    "stop_brackets": (-16, -8), "stop_pads": (-16, 8), "pillow_block_idle": (-18, 6), "hand_wheel": (-16, 8),
    "hand_wheel_grip": (14, 8), "outer_shell": (14, 10), "heaters_insulation": (-14, 12), "boss_idle": (-14, -10),
    "thermocouple_well": (12, -10), "feet": (-14, 8),
}


SHEETS = {2: sheet2, 3: sheet3, 4: sheet4, 5: sheet5, 6: sheet6, 7: sheet7}

if __name__ == "__main__":
    wanted = [int(a) for a in sys.argv[1:]] or sorted(SHEETS)
    for n in wanted:
        print(SHEETS[n]())
