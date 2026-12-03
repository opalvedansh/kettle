"""
Project A - 100 L tilting rotating kettle: hand calculations.

Coordinate system (upright kettle):
  z = 0 at the rim top, z negative downwards.
  The bowl is a hemisphere (centre at z = -H_CYL) topped by a short cylindrical band.
  The trunnion (tilt) axis is horizontal, along x, at height Z_AXIS.
  Tilting rotates the bowl about that axis; the pouring lip moves towards +y.

All units SI (m, kg, N, N*m, Pa) unless noted.
Run:  python3 kettle_calcs.py   -> prints a report and writes results.json
"""
import json
import math
import numpy as np

G = 9.81
RHO_SS = 7930.0          # SUS304 density, kg/m3
SY_SUS304 = 205e6        # SUS304 0.2% proof stress (JIS G4303/G4304 minimum), Pa
E_SS = 193e9             # SUS304 Young's modulus, Pa

# ---------------- geometry (design choices) ----------------
R_IN = 0.380             # inner bowl sphere radius
H_CYL = 0.060            # cylindrical band above the hemisphere
T_IN = 0.003             # inner bowl wall (food contact), SUS304
R_OUT = 0.430            # outer shell radius (50 mm gap for heaters + insulation)
T_OUT = 0.0015           # outer shell wall
FLANGE_W = 0.045         # rim flange width (joins inner bowl and outer shell)
T_FLANGE = 0.003
M_HEATERS_INSUL = 12.0   # sheathed heaters + insulation, kg (assumed)
Z_HEATERS = -H_CYL - 0.28
M_BOSSES = 4.0           # two trunnion bosses + reinforcing pads, kg (on the axis)

FOOD_L = 100.0           # working capacity, litres
RHO_FOOD = 1050.0        # kg/m3 (stew / soup); design case

AXIS_ABOVE_CENTRE = 0.020                # trunnion axis 20 mm above the sphere centre
Z_CENTRE = -H_CYL
Z_AXIS = Z_CENTRE + AXIS_ABOVE_CENTRE    # = -0.040 m (40 mm below rim top)

# ---------------- masses and centres of gravity ----------------
def shell_parts(R, t, h_cyl):
    """thin hemisphere + cylinder band: list of (mass, z_cg)."""
    a_hemi = 2 * math.pi * R**2
    a_cyl = 2 * math.pi * R * h_cyl
    m_hemi = a_hemi * t * RHO_SS
    m_cyl = a_cyl * t * RHO_SS
    z_hemi = Z_CENTRE - R / 2          # centroid of a hemispherical shell: R/2 from centre
    z_cyl = -h_cyl / 2
    return [(m_hemi, z_hemi), (m_cyl, z_cyl)]

parts = {}
ib = shell_parts(R_IN, T_IN, H_CYL)
ob = shell_parts(R_OUT, T_OUT, H_CYL)
parts["inner bowl (3 mm)"] = (sum(m for m, _ in ib), sum(m * z for m, z in ib) / sum(m for m, _ in ib))
parts["outer shell (1.5 mm)"] = (sum(m for m, _ in ob), sum(m * z for m, z in ob) / sum(m for m, _ in ob))
r_mid = R_IN + (R_OUT - R_IN) / 2
flange_area = math.pi * ((R_OUT + FLANGE_W / 2) ** 2 - (R_IN) ** 2)
parts["rim flange"] = (flange_area * T_FLANGE * RHO_SS, -T_FLANGE / 2)
parts["heaters + insulation"] = (M_HEATERS_INSUL, Z_HEATERS)
parts["trunnion bosses"] = (M_BOSSES, Z_AXIS)

m_bowl = sum(m for m, _ in parts.values())
z_bowl = sum(m * z for m, z in parts.values()) / m_bowl

# ---------------- food: voxel model ----------------
VOX = 0.004
xs = np.arange(-R_IN + VOX / 2, R_IN, VOX)
zs = np.arange(-(H_CYL + R_IN) + VOX / 2, 0, VOX)
X, Y, Z = np.meshgrid(xs, xs, zs, indexing="ij")
inside = np.where(Z >= Z_CENTRE, X**2 + Y**2 <= R_IN**2,
                  X**2 + Y**2 + (Z - Z_CENTRE) ** 2 <= R_IN**2)
Yv = Y[inside].ravel()
Zv = Z[inside].ravel()
dV = VOX**3
cap_total_L = inside.sum() * dV * 1000
V_food = FOOD_L / 1000.0
n_food = int(round(V_food / dV))

# upright fill: lowest n_food voxels
order0 = np.argsort(Zv)
food_idx0 = order0[:n_food]
z_food_cg = Zv[food_idx0].mean()
fill_depth = Zv[food_idx0].max() - Zv.min()
m_food = V_food * RHO_FOOD

def rotate(y, z, th):
    """rotate (y, z) about the axis point (0, Z_AXIS) by th.
    The rim at -y (the pouring lip) goes down; the bowl bottom swings to +y."""
    yr = y * math.cos(th) - (z - Z_AXIS) * math.sin(th)
    zr = y * math.sin(th) + (z - Z_AXIS) * math.cos(th) + Z_AXIS
    return yr, zr

def lip_level(th):
    """lowest z of the rim circle after rotation -> liquid spills above this level."""
    phi = np.linspace(0, 2 * math.pi, 721)
    y = R_IN * np.sin(phi)
    z = np.zeros_like(phi)
    _, zr = rotate(y, z, th)
    return zr.min()

def torque_curves(th):
    """return (T_empty, T_liquid, T_rigid, litres_left) about the axis, N*m.
    sign: positive = load pulls the bowl back towards upright (stable)."""
    # empty bowl: point mass at its CG
    yb, _ = rotate(0.0, z_bowl, th)
    T_empty = m_bowl * G * yb
    # liquid food: free surface stays horizontal, spills over the lip
    yr, zr = rotate(Yv, Zv, th)
    order = np.argsort(zr)
    lip = lip_level(th)
    below_lip = int(np.searchsorted(zr[order], lip))
    n = min(n_food, below_lip)
    sel = order[:n]
    m_liq = n * dV * RHO_FOOD
    T_liq = m_liq * G * yr[sel].mean() if n else 0.0
    # rigid food (sticky solids that do not flow): moves with the bowl, no spill (upper bound)
    yrr, _ = rotate(Yv[food_idx0], Zv[food_idx0], th)
    T_rigid = m_food * G * yrr.mean()
    return T_empty, T_empty + T_liq, T_empty + T_rigid, n * dV * 1000

angles = list(range(0, 101, 5))
curve = []
spill_start = None
for a in angles:
    te, tl, tr, left = torque_curves(math.radians(a))
    curve.append({"angle_deg": a, "empty_Nm": round(te, 1), "full_liquid_Nm": round(tl, 1),
                  "full_rigid_Nm": round(tr, 1), "litres_left": round(left, 1)})
for a in np.arange(0, 100.5, 0.5):
    if torque_curves(math.radians(a))[3] < FOOD_L - 0.5:
        spill_start = float(a)
        break

# ---- where to put the axis: compare heights relative to the sphere centre ----
axis_options = []
_Z_SAVE = Z_AXIS
for off in (-0.020, 0.0, 0.020, 0.060):
    Z_AXIS = Z_CENTRE + off
    rows = [torque_curves(math.radians(a)) for a in range(0, 101, 5)]
    axis_options.append({
        "axis_vs_centre_mm": round(off * 1e3), "axis_below_rim_mm": round(-Z_AXIS * 1e3),
        "max_liquid_Nm": round(max(r[1] for r in rows)), "min_liquid_Nm": round(min(r[1] for r in rows)),
        "max_rigid_Nm": round(max(r[2] for r in rows)),
        "food_only_liquid_min_Nm": round(min(r[1] - r[0] for r in rows), 1)})
Z_AXIS = _Z_SAVE

T_max_liquid = max(abs(c["full_liquid_Nm"]) for c in curve)
T_max_rigid = max(abs(c["full_rigid_Nm"]) for c in curve)
T_max_empty = max(abs(c["empty_Nm"]) for c in curve)
K_SERVICE = 1.25
T_design = K_SERVICE * max(T_max_rigid, T_max_liquid)

# ---------------- worm gear (hand-wheel tilt) ----------------
m_mod = 4.0e-3           # module
z1, z2 = 1, 50           # single-start worm, 50-tooth bronze wheel -> i = 50
q = 16                   # diameter factor
d1 = q * m_mod           # worm pitch diameter
d2 = z2 * m_mod          # wheel pitch diameter
a_centre = (d1 + d2) / 2
i_ratio = z2 / z1
lam = math.atan(z1 / q)                       # lead angle
alpha_n = math.radians(20)
def eff(mu):
    phi = math.atan(mu / math.cos(alpha_n))
    return math.tan(lam) / math.tan(lam + phi), math.degrees(phi)
eta_slow, phi_slow = eff(0.10)               # hand-turned, low sliding speed
eta_run, phi_run = eff(0.05)                 # well lubricated, vibrating
self_lock_static = math.degrees(lam) < phi_slow
self_lock_running = math.degrees(lam) < phi_run

R_HANDWHEEL = 0.150      # 300 mm hand wheel
turns_95 = i_ratio * 95 / 360
def hand_force(T_load):
    return T_load / (i_ratio * eta_slow) / R_HANDWHEEL

F_hand_liquid = hand_force(T_max_liquid)
F_hand_rigid = hand_force(T_max_rigid)

# Lewis bending on the bronze wheel at design torque
b_face = 0.045
Y_lewis = 0.409          # Lewis form factor, 20 deg, 50 teeth (module-based form)
Ft2 = 2 * T_design / d2
sigma_wheel = Ft2 / (b_face * m_mod * Y_lewis)
Fr2 = Ft2 * math.tan(alpha_n) / math.cos(lam)

# ---------------- trunnion shafts ----------------
W_moving = (m_bowl + m_food) * G
K_DYN = 1.5              # impact / someone leaning on the rim
R_v = K_DYN * W_moving / 2
L1 = 0.070               # boss weld to bearing centre
L2 = 0.0615              # bearing centre to worm wheel (overhung, drive side), from the CAD layout

def shaft_check(d, M, T, kt=1.0):
    Zb = math.pi * d**3 / 32
    Zp = math.pi * d**3 / 16
    s = kt * M / Zb
    tau = kt * T / Zp
    vm = math.sqrt(s**2 + 3 * tau**2)
    return s, tau, vm, SY_SUS304 / vm

M_idle = R_v * L1
M_drive = R_v * L1 + math.hypot(Ft2, Fr2) * L2
shaft_idle = shaft_check(0.030, M_idle, 0.0)
shaft_drive = shaft_check(0.045, M_drive, T_design)
shaft_drive_key = shaft_check(0.045, M_drive, T_design, kt=1.6)   # keyway / shoulder

bearing_load = R_v + math.hypot(Ft2, Fr2)

# ---------------- side pillar (drive side) ----------------
b_t, t_t = 0.060, 0.003   # 60 x 60 x 3 square tube
I_t = (b_t**4 - (b_t - 2 * t_t) ** 4) / 12
Z_t = I_t / (b_t / 2)
H_axis = 0.810            # floor to trunnion axis (rim at 850 mm)
sigma_pillar = T_design / Z_t + R_v / (b_t**2 - (b_t - 2 * t_t) ** 2)
defl_pillar = T_design * H_axis**2 / (2 * E_SS * I_t)

# ---------------- heating ----------------
P_heater = 12e3
eff_heat = 0.85
t_heat = (FOOD_L * 4.186e3 * (95 - 20)) / (P_heater * eff_heat)
I_line = P_heater / (math.sqrt(3) * 200)

res = {
    "geometry": {"R_in_mm": R_IN * 1e3, "H_cyl_mm": H_CYL * 1e3, "R_out_mm": R_OUT * 1e3,
                 "capacity_total_L": round(cap_total_L, 1), "working_L": FOOD_L,
                 "fill_depth_mm": round(fill_depth * 1e3), "axis_below_rim_mm": round(-Z_AXIS * 1e3)},
    "masses_kg": {k: round(v[0], 1) for k, v in parts.items()},
    "m_bowl_kg": round(m_bowl, 1), "z_bowl_cg_mm": round(z_bowl * 1e3),
    "m_food_kg": round(m_food, 1), "z_food_cg_mm": round(z_food_cg * 1e3),
    "moving_total_kg": round(m_bowl + m_food, 1),
    "spill_start_deg": spill_start,
    "T_max_empty_Nm": round(T_max_empty), "T_max_liquid_Nm": round(T_max_liquid),
    "T_max_rigid_Nm": round(T_max_rigid), "T_design_Nm": round(T_design),
    "worm": {"module_mm": m_mod * 1e3, "ratio": i_ratio, "d1_mm": d1 * 1e3, "d2_mm": d2 * 1e3,
             "centre_distance_mm": a_centre * 1e3, "lead_angle_deg": round(math.degrees(lam), 2),
             "friction_angle_slow_deg": round(phi_slow, 2), "friction_angle_running_deg": round(phi_run, 2),
             "eff_slow": round(eta_slow, 3), "self_lock_static": self_lock_static,
             "self_lock_running": self_lock_running, "turns_for_95deg": round(turns_95, 1),
             "F_hand_liquid_N": round(F_hand_liquid), "F_hand_rigid_N": round(F_hand_rigid),
             "Ft2_N": round(Ft2), "Fr2_N": round(Fr2), "sigma_wheel_MPa": round(sigma_wheel / 1e6, 1)},
    "shaft": {"R_v_N": round(R_v), "M_idle_Nm": round(M_idle, 1), "M_drive_Nm": round(M_drive, 1),
              "idle_d30_vm_MPa": round(shaft_idle[2] / 1e6, 1), "idle_d30_SF": round(shaft_idle[3], 1),
              "drive_d45_vm_MPa": round(shaft_drive[2] / 1e6, 1), "drive_d45_SF": round(shaft_drive[3], 1),
              "drive_d45_with_kt1.6_SF": round(shaft_drive_key[3], 1),
              "bearing_radial_N": round(bearing_load)},
    "pillar": {"sigma_MPa": round(sigma_pillar / 1e6, 1), "SF": round(SY_SUS304 / sigma_pillar, 1),
               "top_deflection_mm": round(defl_pillar * 1e3, 2)},
    "axis_options": axis_options,
    "tip_over": {"unit_mass_kg": round(m_bowl + m_food + 45 + 12), "cg_shift_mm": round((m_bowl + m_food) / (m_bowl + m_food + 57) * (Z_AXIS - min(z_bowl, z_food_cg)) * 1e3),
                 "half_base_depth_mm": 400},
    "heating": {"P_kW": P_heater / 1e3, "heat_up_min_20_to_95C": round(t_heat / 60),
                "line_current_A_3ph_200V": round(I_line, 1)},
    "torque_curve": curve,
}

if __name__ == "__main__":
    with open("results.json", "w") as f:
        json.dump(res, f, indent=2)
    for k, v in res.items():
        if k != "torque_curve":
            print(f"{k}: {v}")
    print("\nangle  empty  liquid  rigid  litres_left")
    for c in curve:
        print(f"{c['angle_deg']:5d} {c['empty_Nm']:7.1f} {c['full_liquid_Nm']:7.1f} {c['full_rigid_Nm']:7.1f} {c['litres_left']:7.1f}")
