"""Writes STEP files (assembly at 0 and 95 deg, plus one file per part) and a tessellated mesh for rendering.
Run:  python3 export.py
"""
import json, os, struct
import cadquery as cq
import kettle_cad as k

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "out")
os.makedirs(os.path.join(out, "step", "parts"), exist_ok=True)
parts = k.build()

# assemblies: the tilting group is a sub-assembly rotated about the trunnion axis
for deg in (0, 95):
    k.assembly(parts, deg).save(os.path.join(out, "step", f"kettle_assembly_{deg:02d}deg.step"))
for name, wp in parts.items():
    cq.exporters.export(wp, os.path.join(out, "step", "parts", f"{name}.step"))

# mesh for the renderer / viewer: one binary file, a JSON index
blob = bytearray()
index = []
for name, wp in parts.items():
    shape = wp.val()
    tol = 0.6 if name in ("worm_wheel", "worm_and_shaft", "index_plate", "lock_plunger", "stop_pads") else 1.2
    verts, tris = shape.tessellate(tol, 0.25)
    pos = [c for v in verts for c in (v.x, v.y, v.z)]
    idx = [i for t in tris for i in t]
    entry = {"name": name, "color": k.COLORS[k.MATERIAL[name][2]], "moving": name in k.MOVING,
             "material": k.MATERIAL[name][0],
             "pos_offset": len(blob), "pos_count": len(pos)}
    blob += struct.pack(f"<{len(pos)}f", *pos)
    entry["idx_offset"] = len(blob)
    entry["idx_count"] = len(idx)
    blob += struct.pack(f"<{len(idx)}I", *idx)
    index.append(entry)
open(os.path.join(out, "mesh.bin"), "wb").write(blob)
json.dump(index, open(os.path.join(out, "mesh.json"), "w"), indent=0)
tri_total = sum(e["idx_count"] // 3 for e in index)
print(f"STEP written; mesh {len(blob) / 1e6:.1f} MB, {tri_total} triangles")
