"""Checks the CAD model against the hand calculations and through the tilt range.
Run:  python3 validate.py   -> prints a report and writes out/validation.json
"""
import json, math, os, time
import cadquery as cq
import kettle_cad as k

G = 9.81
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(out_dir, exist_ok=True)
t0 = time.time()
parts = k.build()

# ------------------------------------------------------------------ mass properties
def mass_of(name):
    mat, rho, _ = k.MATERIAL[name]
    v = parts[name].val()
    vol = v.Volume() * 1e-9
    m = 12.0 if rho is None else vol * rho
    com = cq.Shape.centerOfMass(v)
    return m, com

masses = {n: mass_of(n) for n in parts}
BOWL = ["inner_bowl", "outer_shell", "rim_flange_lip", "heaters_insulation", "thermocouple_well", "boss_drive", "boss_idle"]

def group(names):
    m = sum(masses[n][0] for n in names)
    cz = sum(masses[n][0] * masses[n][1].z for n in names) / m
    cy = sum(masses[n][0] * masses[n][1].y for n in names) / m
    return m, cy, cz

m_bowl, cy_bowl, cz_bowl = group(BOWL)
m_moving, _, cz_moving = group(k.MOVING)
m_total = sum(v[0] for v in masses.values())
hand = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calcs", "results.json")))
# hand calc: bowl 61.3 kg with CG 222 mm below the rim (rim at z = +40 here)
hand_cg_z = k.Z_RIM - 222.0
# empty-bowl tilt torque from the model: weight x distance from axis to CG (max at 90 deg)
T_empty_model = m_bowl * G * math.hypot(cy_bowl, cz_bowl) / 1000.0

# ------------------------------------------------------------------ clearance through the tilt
BODY = ["inner_bowl", "outer_shell", "rim_flange_lip", "heaters_insulation", "thermocouple_well"]  # swings past fixed parts
SPINNING = ["boss_drive", "boss_idle", "index_plate", "worm_wheel", "trunnion_drive", "trunnion_idle"]  # turn in place
FIXED = [n for n in parts if n not in k.MOVING]
DESIGNED_CONTACT = {           # fits and meshes that are meant to touch
    ("trunnion_drive", "pillow_block_drive"), ("trunnion_idle", "pillow_block_idle"),
    ("worm_wheel", "worm_and_shaft"), ("index_plate", "lock_plunger"), ("index_plate", "stop_pads"),
}
FIXED_JOINTS = {               # fixed parts that are bolted, welded or fitted together
    ("hand_wheel", "hand_wheel_grip"), ("lock_plunger", "lock_plunger_knob"), ("stop_brackets", "stop_pads"),
    ("worm_and_shaft", "hand_wheel"),
}

def bbox(v):
    b = v.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

def bb_gap(a, b):
    dx = max(a[0] - b[1], b[0] - a[1], 0)
    dy = max(a[2] - b[3], b[2] - a[3], 0)
    dz = max(a[4] - b[5], b[4] - a[5], 0)
    return math.sqrt(dx * dx + dy * dy + dz * dz)

fixed_v = {n: parts[n].val() for n in FIXED}
fixed_bb = {n: bbox(v) for n, v in fixed_v.items()}
angles = [0, 5, 10, 15, 20, 30, 40, 45, 50, 60, 70, 80, 90, 95]
finger = []          # (angle, min gap, pair)
spin = []            # rotating-in-place parts: min gap to fixed parts
clashes = []         # unintended overlaps
contacts = {}        # designed pairs: min distance per angle
for a in angles:
    best = (1e9, None)
    best_spin = (1e9, None)
    for n in k.MOVING:
        mv = k.tilted(parts[n], a).val()
        mbb = bbox(mv)
        for f in FIXED:
            if bb_gap(mbb, fixed_bb[f]) > 60:
                continue
            d = mv.distance(fixed_v[f])
            pair = (n, f)
            if pair in DESIGNED_CONTACT:
                contacts.setdefault(f"{n} / {f}", []).append((a, round(d, 2)))
                continue
            if d < 1e-6:
                inter = mv.intersect(fixed_v[f])
                vol = inter.Volume() if inter.Solids() else 0.0
                if vol > 1.0:
                    clashes.append({"angle": a, "moving": n, "fixed": f, "overlap_mm3": round(vol, 1)})
            if n in BODY and d < best[0]:
                best = (d, f"{n} / {f}")
            if n in SPINNING and d < best_spin[0]:
                best_spin = (d, f"{n} / {f}")
    finger.append({"angle": a, "min_gap_mm": round(best[0], 1), "pair": best[1]})
    spin.append({"angle": a, "min_gap_mm": round(best_spin[0], 1), "pair": best_spin[1]})

# fixed parts against each other: overlaps that are not designed joints
fixed_clashes = []
names = list(FIXED)
for i, a_ in enumerate(names):
    for b_ in names[i + 1:]:
        if (a_, b_) in FIXED_JOINTS or (b_, a_) in FIXED_JOINTS:
            continue
        if bb_gap(fixed_bb[a_], fixed_bb[b_]) > 0.5:
            continue
        inter = fixed_v[a_].intersect(fixed_v[b_])
        vol = inter.Volume() if inter.Solids() else 0.0
        if vol > 1.0:
            fixed_clashes.append({"a": a_, "b": b_, "overlap_mm3": round(vol, 1)})

# worm / wheel mesh at 0 deg: overlap volume of the simplified teeth
mesh_overlap = parts["worm_wheel"].val().intersect(parts["worm_and_shaft"].val())
mesh_vol = mesh_overlap.Volume() if mesh_overlap.Solids() else 0.0

res = {
    "mass_kg": {n: round(m, 2) for n, (m, _) in masses.items()},
    "bowl_group": {"mass_kg": round(m_bowl, 1), "cg_z_mm": round(cz_bowl, 1), "cg_below_rim_mm": round(k.Z_RIM - cz_bowl, 1),
                   "hand_calc_mass_kg": hand["m_bowl_kg"], "hand_calc_cg_below_rim_mm": 222},
    "moving_mass_without_food_kg": round(m_moving, 1),
    "machine_mass_kg": round(m_total, 1),
    "empty_tilt_torque_model_Nm": round(T_empty_model, 1), "empty_tilt_torque_hand_Nm": hand["T_max_empty_Nm"],
    "finger_gap": finger,
    "min_finger_gap_mm": min(f["min_gap_mm"] for f in finger),
    "unintended_overlaps": clashes,
    "fixed_part_overlaps": fixed_clashes,
    "spinning_part_gap": spin,
    "min_spinning_gap_mm": min(f["min_gap_mm"] for f in spin),
    "overhang_bearing_to_wheel_mm": k.X_WHEEL - k.X_BRG,
    "designed_contacts": contacts,
    "worm_mesh_overlap_mm3": round(mesh_vol, 1),
    "seconds": round(time.time() - t0, 1),
}
json.dump(res, open(os.path.join(out_dir, "validation.json"), "w"), indent=1)
for key in ("bowl_group", "moving_mass_without_food_kg", "machine_mass_kg", "empty_tilt_torque_model_Nm",
            "empty_tilt_torque_hand_Nm", "min_finger_gap_mm", "min_spinning_gap_mm", "unintended_overlaps", "fixed_part_overlaps",
            "worm_mesh_overlap_mm3", "overhang_bearing_to_wheel_mm", "seconds"):
    print(f"{key}: {res[key]}")
print("finger gap by angle:", [(f['angle'], f['min_gap_mm'], f['pair']) for f in finger])
print("spinning parts gap:", sorted({(f['min_gap_mm'], f['pair']) for f in spin}))
print("designed contacts:", {k_: v[:3] + v[-2:] for k_, v in contacts.items()})
