"""Builds a self-contained HTML viewer (three.js + mesh inlined) from out/mesh.bin and out/mesh.json."""
import base64, json, os
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "out")
tpl = open(os.path.join(here, "viewer_template.html")).read()
three = open(os.path.join(here, "node_modules", "three", "build", "three.min.js")).read()
index = json.load(open(os.path.join(out, "mesh.json")))
b64 = base64.b64encode(open(os.path.join(out, "mesh.bin"), "rb").read()).decode()
val = json.load(open(os.path.join(out, "validation.json")))
stats = [
    ["Working capacity", "100 L"],
    ["Tilt range", "0–95°"],
    ["Rim height", "850 mm"],
    ["Bowl (empty)", f"{val['bowl_group']['mass_kg']} kg"],
    ["Machine (empty)", f"{round(val['machine_mass_kg'])} kg"],
    ["Hand-wheel force, liquid", "≈ 40 N"],
    ["Min. bowl-to-frame gap", f"{val['min_finger_gap_mm']:.1f} mm"],
]
html = (tpl.replace("/*THREE_MIN_JS*/", three)
           .replace("/*MESH_INDEX*/", json.dumps(index))
           .replace("/*MESH_B64*/", b64)
           .replace("/*STATS*/", json.dumps(stats, ensure_ascii=False)))
dst = os.path.join(out, "kettle_viewer.html")
open(dst, "w").write(html)
print(f"{dst}: {len(html) / 1e6:.2f} MB")
