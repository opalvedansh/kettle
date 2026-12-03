"""A3 general-arrangement drawing (third-angle projection, JIS) from the CAD model.
Hidden-line-removed views via OpenCascade HLR, laid out at 1:10 with key dimensions, balloons, BOM and title block.
Run:  python3 drawing.py   -> out/drawing/kettle_GA_A3.svg (convert to PDF with the render step)
"""
import json, math, os
import cadquery as cq
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
import kettle_cad as k

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "out", "drawing")
os.makedirs(out, exist_ok=True)
parts = k.build()
_val = os.path.join(here, "out", "validation.json")
if not os.path.exists(_val):                       # fall back to the committed copy at the repo root
    _val = os.path.join(here, "..", "validation.json")
val = json.load(open(_val))
compound = cq.Compound.makeCompound([wp.val() for wp in parts.values()])

S = 0.1                      # 1:10 on an A3 sheet in mm
W, H = 420.0, 297.0
FX, FY = 85.0, 175.0         # front view: model (x, z) origin on the sheet
TY = 80.0                    # top view: model y = 0 here, x shares FX
SX = 244.0                   # right side view: model y = 0 here, z shares FY


def hlr_polylines(shape, normal, xdir):
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*normal), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    lines = []
    for comp in (h.VCompound(), h.OutLineVCompound()):
        if comp.IsNull():
            continue
        for e in cq.Shape.cast(comp).Edges():
            n = 2 if e.geomType() == "LINE" else max(6, int(e.Length() / 6))
            pts = e.positions([i / (n - 1) for i in range(n)])
            lines.append([(p.x, p.y) for p in pts])
    return lines


def path(lines, to_sheet, cls="vis"):
    d = []
    for pl in lines:
        pts = [to_sheet(x, y) for x, y in pl]
        d.append("M" + " L".join(f"{a:.2f},{b:.2f}" for a, b in pts))
    return f'<path class="{cls}" d="{" ".join(d)}"/>'


svg = []
add = svg.append
cache = os.path.join(out, "views_cache.json")
if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(os.path.join(here, "kettle_cad.py")):
    front, top, side = json.load(open(cache))
else:
    front = hlr_polylines(compound, (0, -1, 0), (1, 0, 0))   # viewer at the front, x to the right, z up
    top = hlr_polylines(compound, (0, 0, 1), (1, 0, 0))      # viewer above, x to the right, y up (back of machine at top)
    side = hlr_polylines(compound, (1, 0, 0), (0, 1, 0))     # viewer at the drive side, front of machine to the left
    json.dump([front, top, side], open(cache, "w"))

fs = lambda x, z: (FX + x * S, FY - z * S)
ts = lambda x, y: (FX + x * S, TY - y * S)
ss = lambda y, z: (SX + y * S, FY - z * S)


# ------------------------------------------------------------------ dimension helpers (sheet mm)
def hdim(x1, x2, y_feat1, y_feat2, y_dim, text):
    """horizontal dimension between sheet x1 and x2; extension lines from the feature heights to y_dim."""
    g = []
    for x, yf in ((x1, y_feat1), (x2, y_feat2)):
        sgn = 1 if y_dim > yf else -1
        g.append(f'<line class="thin" x1="{x:.2f}" y1="{yf + sgn * 1.5:.2f}" x2="{x:.2f}" y2="{y_dim + sgn * 2:.2f}"/>')
    g.append(f'<line class="dim" x1="{x1:.2f}" y1="{y_dim:.2f}" x2="{x2:.2f}" y2="{y_dim:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
    g.append(f'<text class="dt" x="{(x1 + x2) / 2:.2f}" y="{y_dim - 1.2:.2f}" text-anchor="middle">{text}</text>')
    return "".join(g)


def vdim(y1, y2, x_feat1, x_feat2, x_dim, text):
    g = []
    for y, xf in ((y1, x_feat1), (y2, x_feat2)):
        sgn = 1 if x_dim > xf else -1
        g.append(f'<line class="thin" x1="{xf + sgn * 1.5:.2f}" y1="{y:.2f}" x2="{x_dim + sgn * 2:.2f}" y2="{y:.2f}"/>')
    g.append(f'<line class="dim" x1="{x_dim:.2f}" y1="{y1:.2f}" x2="{x_dim:.2f}" y2="{y2:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
    cy = (y1 + y2) / 2
    g.append(f'<text class="dt" x="{x_dim - 1.2:.2f}" y="{cy:.2f}" text-anchor="middle" transform="rotate(-90 {x_dim - 1.2:.2f} {cy:.2f})">{text}</text>')
    return "".join(g)


def balloon(n, tx, ty, px, py):
    return (f'<line class="thin" x1="{px:.2f}" y1="{py:.2f}" x2="{tx:.2f}" y2="{ty:.2f}"/>'
            f'<circle class="dot" cx="{px:.2f}" cy="{py:.2f}" r="0.5"/>'
            f'<circle class="bal" cx="{tx:.2f}" cy="{ty:.2f}" r="3"/>'
            f'<text class="bt" x="{tx:.2f}" y="{ty + 1.1:.2f}" text-anchor="middle">{n}</text>')


# ------------------------------------------------------------------ sheet
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">')
add('''<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse">
<path d="M0,1.8 L10,5 L0,8.2 z" fill="#111"/></marker></defs>
<style>
 .vis{fill:none;stroke:#111;stroke-width:0.22;stroke-linejoin:round;stroke-linecap:round}
 .thin{stroke:#111;stroke-width:0.13} .dim{stroke:#111;stroke-width:0.13;fill:none}
 .cl{stroke:#111;stroke-width:0.13;stroke-dasharray:6 1.2 1 1.2;fill:none}
 .frame{fill:none;stroke:#111;stroke-width:0.5} .tb{fill:none;stroke:#111;stroke-width:0.3}
 text{font-family:"DejaVu Sans","Noto Sans JP",Arial,sans-serif;fill:#111}
 .dt{font-size:2.6px} .vt{font-size:3.2px;font-weight:bold} .bt{font-size:2.6px;font-weight:bold}
 .bal{fill:#fff;stroke:#111;stroke-width:0.18} .dot{fill:#111}
 .tt{font-size:2.3px} .th{font-size:2.3px;font-weight:bold} .big{font-size:4.2px;font-weight:bold} .note{font-size:2.3px}
</style>''')
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>')
add(f'<rect class="frame" x="10" y="10" width="{W - 20}" height="{H - 20}"/>')
add('<text x="13" y="14.5" style="font-size:2.2px;fill:#555">REFERENCE DRAWING · generated from the kettle_cad.py model · redraw in SOLIDWORKS before use</text>')

# views
add(path(front, fs))
add(path(top, ts))
add(path(side, ss))

# centre lines: trunnion axis in front and top views; bowl centre lines
add(f'<line class="cl" x1="{FX - 70:.2f}" y1="{FY:.2f}" x2="{FX + 70:.2f}" y2="{FY:.2f}"/>')
add(f'<line class="cl" x1="{FX:.2f}" y1="{FY - 8:.2f}" x2="{FX:.2f}" y2="{FY + 52:.2f}"/>')
add(f'<line class="cl" x1="{FX - 70:.2f}" y1="{TY:.2f}" x2="{FX + 70:.2f}" y2="{TY:.2f}"/>')
add(f'<line class="cl" x1="{FX:.2f}" y1="{TY - 48:.2f}" x2="{FX:.2f}" y2="{TY + 55:.2f}"/>')
add(f'<line class="cl" x1="{SX - 6:.2f}" y1="{FY:.2f}" x2="{SX + 6:.2f}" y2="{FY:.2f}"/><line class="cl" x1="{SX:.2f}" y1="{FY - 6:.2f}" x2="{SX:.2f}" y2="{FY + 6:.2f}"/>')

# view labels
add(f'<text class="vt" x="{FX:.2f}" y="{FY + 106:.2f}" text-anchor="middle">FRONT VIEW  正面図</text>')
add(f'<text class="vt" x="{FX:.2f}" y="{TY - 48:.2f}" text-anchor="middle">TOP VIEW  平面図</text>')
add(f'<text class="vt" x="{SX:.2f}" y="{FY + 106:.2f}" text-anchor="middle">RIGHT SIDE VIEW  右側面図</text>')

# ---- dimensions: front view
floor_y = FY + k.FLOOR * S
add(f'<line class="thin" x1="{FX - 66:.2f}" y1="{floor_y:.2f}" x2="{FX + 76:.2f}" y2="{floor_y:.2f}"/>')
xr = FX + 80                                   # vertical dims to the right of the front view
rim_y = FY - k.Z_RIM * S
hw_y = FY - k.Z_WORM * S
add(vdim(floor_y, rim_y, FX + 45.3, FX + 45.3, xr, "850 (rim)"))
add(vdim(floor_y, FY, FX + 58, FX + 58, xr + 7, "810 (axis)"))
add(vdim(floor_y, hw_y, FX + 75.2, FX + 75.2, xr + 14, "942 (hand wheel)"))
fr_l, fr_r = FX - k.FRAME_X * S, FX + k.FRAME_X * S
add(hdim(fr_l, fr_r, floor_y - 6, floor_y - 6, floor_y + 9, "1120 (frame)"))
add(hdim(FX - k.X_BRG * S, FX + k.X_BRG * S, FY + 10, FY + 10, floor_y + 16, "1080 (pillar centres)"))
fl = k.R_FL * S
add(hdim(FX - fl, FX + fl, rim_y - 1, rim_y - 1, rim_y - 9, "Ø905 (rim)"))

# ---- dimensions: top view
add(hdim(FX - k.R_IN * S, FX + k.R_IN * S, TY, TY, TY - 41, "Ø760 inside, 100 L working (142 L brim)"))

# ---- dimensions: side view (front of machine to the left)
fr_f, fr_b = SX - k.FRAME_Y * S, SX + k.FRAME_Y * S
add(hdim(fr_f, fr_b, floor_y - 6, floor_y - 6, floor_y + 9, "800 (frame)"))
lip_x = SX - 515 * S
add(hdim(lip_x, SX, FY - 4, FY - 1, FY - 37, "515 (lip to axis)"))
# tilt arc
r_arc = 58.0
a0, a1 = math.radians(0), math.radians(95)
# lip direction at 0 deg points to -y (sheet left); tilt turns it downwards
pt = lambda a: (SX - r_arc * math.cos(a), FY + r_arc * math.sin(a))
(x0, y0), (x1, y1) = pt(a0), pt(a1)
add(f'<path class="dim" d="M{x0:.2f},{y0:.2f} A{r_arc},{r_arc} 0 0 0 {x1:.2f},{y1:.2f}" marker-end="url(#a)"/>')
xm, ym = pt(math.radians(40))
add(f'<text class="dt" x="{xm - 2:.2f}" y="{ym + 4:.2f}" text-anchor="end">tilt 0–95°</text>')

# ---- balloons (item numbers match the BOM); anchor and balloon given in each view's model coordinates
ITEMS = list(parts.keys())
num = {n: i + 1 for i, n in enumerate(ITEMS)}
BALLOONS = [  # (part, view, anchor, balloon)
    ("outer_shell", fs, (305, -325), (430, -560)),
    ("rim_flange_lip", fs, (-430, 40), (-560, 200)),
    ("pillar_idle", fs, (-570, -400), (-680, -400)),
    ("pillar_drive", fs, (570, -400), (690, -400)),
    ("base_frame", fs, (-300, -730), (-300, -610)),
    ("feet", fs, (-560, -800), (-680, -760)),
    ("gearbox_housing", fs, (625, -80), (720, -210)),
    ("hand_wheel", fs, (727, 200), (770, 320)),
    ("inner_bowl", ts, (-269, 269), (-170, 160)),
    ("pillow_block_drive", ts, (540, 45), (470, 270)),
    ("pillow_block_idle", ts, (-540, 45), (-470, 270)),
    ("stop_brackets", ts, (-505, 114), (-610, 270)),
    ("index_plate", ts, (-505, -90), (-470, -300)),
    ("lock_plunger", ts, (-552, -80), (-650, -300)),
    ("terminal_box", ts, (-655, 40), (-705, 170)),
    ("thermocouple_well", ss, (300, -380), (330, -560)),
]
for name, view, (ax, ay), (bx_, by_) in BALLOONS:
    px, py = view(ax, ay)
    tx, ty = view(bx_, by_)
    add(balloon(num[name], tx, ty, px, py))

# ---- BOM (right column)
bx, by = 292.0, 18.0
cols = [(0, 7, "No."), (7, 37, "Part 部品"), (44, 44, "Material / spec"), (88, 7, "Qty"), (95, 15, "kg")]
row_h = 4.2
SHORT = {"heaters_insulation": "12 kW heaters + insulation", "pillow_block_drive": "Stainless, 45 bore (envelope)",
         "pillow_block_idle": "Stainless, 30 bore (envelope)", "feet": "Stainless levelling foot M16",
         "worm_and_shaft": "S45C hardened, m4 q16, 1 start", "lock_plunger": "Spring index plunger + bracket",
         "terminal_box": "SUS304 1.2 mm, cable gland"}
qty = {n: 1 for n in ITEMS}
qty["feet"] = 4
add(f'<text class="th" x="{bx}" y="{by - 2}">BILL OF MATERIALS  部品表</text>')
add(f'<rect class="tb" x="{bx}" y="{by}" width="110" height="{row_h * (len(ITEMS) + 1):.2f}"/>')
for cx, cw, label in cols:
    add(f'<text class="th" x="{bx + cx + 1:.2f}" y="{by + 3:.2f}">{label}</text>')
    if cx:
        add(f'<line class="thin" x1="{bx + cx:.2f}" y1="{by}" x2="{bx + cx:.2f}" y2="{by + row_h * (len(ITEMS) + 1):.2f}"/>')
for i, n in enumerate(ITEMS):
    y = by + row_h * (i + 1)
    add(f'<line class="thin" x1="{bx}" y1="{y:.2f}" x2="{bx + 110}" y2="{y:.2f}"/>')
    mat = SHORT.get(n, k.MATERIAL[n][0])
    m = val["mass_kg"][n]
    vals = [str(i + 1), n.replace("_", " "), mat, str(qty[n]), f"{m:.1f}" if m >= 0.05 else "&lt;0.1"]
    for (cx, cw, _), v in zip(cols, vals):
        add(f'<text class="tt" x="{bx + cx + 1:.2f}" y="{y + 3:.2f}">{v}</text>')
by_end = by + row_h * (len(ITEMS) + 1)

# ---- notes
notes = [
    "NOTES  注記",
    "1. Material SUS304 unless stated. Dimensions in mm.",
    "2. Food-contact surface Ra ≤ 0.8 µm; welds ground flush.",
    "3. Bought-out parts (bearings, plunger, hand wheel) shown",
    "    as envelopes: replace with supplier CAD.",
    "4. Worm wheel teeth simplified (straight); centre distance 132.",
    "5. Hard stops at 0° and about 95°; lock pin at 0 / 45 / 95°.",
    f"6. Bowl {val['bowl_group']['mass_kg']} kg, CG {val['bowl_group']['cg_below_rim_mm']:.0f} below rim (hand calc 61.3 kg, 222).",
    f"7. Min. bowl-to-frame gap {val['min_finger_gap_mm']:.1f} mm over 0–95° tilt (≥ 25 required).",
    "8. Items without balloons (4, 6–10, 19, 21, 23, 25) are internal",
    "    or small: see the 3D model.",
]
for i, t in enumerate(notes):
    add(f'<text class="{"th" if i == 0 else "note"}" x="{bx}" y="{by_end + 7 + i * 3.6:.2f}">{t}</text>')

# ---- title block (bottom right)
tx0, ty0, tw, th_ = 292.0, 239.0, 118.0, 48.0
add(f'<rect class="tb" x="{tx0}" y="{ty0}" width="{tw}" height="{th_}"/>')
for yy in (ty0 + 12, ty0 + 24, ty0 + 36):
    add(f'<line class="thin" x1="{tx0}" y1="{yy}" x2="{tx0 + tw}" y2="{yy}"/>')
add(f'<line class="thin" x1="{tx0 + 59}" y1="{ty0 + 12}" x2="{tx0 + 59}" y2="{ty0 + th_}"/>')
add(f'<text class="big" x="{tx0 + 2}" y="{ty0 + 5.5}">100 L TILTING ROTATING KETTLE</text>')
add(f'<text class="tt" x="{tx0 + 2}" y="{ty0 + 10}">General arrangement  組立図 (回転釜 100L)</text>')
cells = [
    (tx0 + 2, ty0 + 16, "DWG No.", "KT100-GA-001  Rev A"), (tx0 + 61, ty0 + 16, "SCALE / SHEET", "1:10   A3   1/7"),
    (tx0 + 2, ty0 + 28, "PROJECTION", "Third angle (JIS B 0001)"), (tx0 + 61, ty0 + 28, "MASS (empty)", f"{round(val['machine_mass_kg'])} kg"),
    (tx0 + 2, ty0 + 40, "DRAWN / CHECKED", "____________ / ____________"), (tx0 + 61, ty0 + 40, "SOURCE", "kettle_cad.py reference model"),
]
for x, y, a, b in cells:
    add(f'<text class="tt" x="{x}" y="{y}">{a}</text><text class="th" x="{x}" y="{y + 4.5}">{b}</text>')
# third-angle symbol
sx0, sy0 = tx0 + 46, ty0 + 30
add(f'<circle class="thin" cx="{sx0 + 9}" cy="{sy0}" r="2.6" fill="none"/><circle class="thin" cx="{sx0 + 9}" cy="{sy0}" r="1.2" fill="none"/>')
add(f'<path class="thin" fill="none" d="M{sx0 - 2},{sy0 - 2.6} L{sx0 + 3},{sy0 - 1.2} L{sx0 + 3},{sy0 + 1.2} L{sx0 - 2},{sy0 + 2.6} Z"/>')

add("</svg>")
open(os.path.join(out, "kettle_GA_A3.svg"), "w").write("\n".join(svg))
print("views:", len(front), len(top), len(side), "polylines")
