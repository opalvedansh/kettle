# 100 L Tilting Rotating Kettle (回転釜)

A design study of an electric 100 L tilting rotating kettle for commercial kitchens (school lunches, hospitals, central
kitchens). It follows the path from hand calculations, to a parametric 3D model, to checks against those calculations,
to a 7-sheet JIS drawing set.

The model here is a **reference model built in CadQuery (Python)**. It exports STEP files that open in SOLIDWORKS. The
next step is to rebuild it there as native features (revolves, weldments, sheet metal) and run SOLIDWORKS Simulation on
the load cases in `calcs/`.

![Kettle, isometric](renders/kettle_iso_0deg.png)

## Key numbers

| | |
| --- | --- |
| Working capacity | 100 L (142 L to the brim) |
| Heating | 12 kW, 3-phase 200 V, 34.6 A per line; about 51 min from 20 to 95 °C |
| Tilt | 0–95° by hand wheel, 50:1 single-start worm gear (self-locking at rest), lock pin at 0°, 45° and 95° |
| Tilt axis | 20 mm above the bowl's sphere centre, so liquid food always turns the bowl back toward upright |
| Hand-wheel force | about 40 N with liquid food, 107 N with thick food that does not pour |
| Lowest safety factor (hand calc) | 2.5, drive trunnion at the keyway |
| Smallest bowl-to-frame gap over the tilt | 53.7 mm (25 mm needed for fingers) |
| Mass | bowl group 62.2 kg (hand calc 61.3 kg), machine 134 kg empty |

## What is in this repository

| Folder | Contents |
| --- | --- |
| `calcs/` | `kettle_calcs.py`: capacity, masses and centre of gravity, tilt torque, worm gear (Lewis bending, self-locking), shaft stresses, pillar, heating. `results.json` holds its output |
| `source/` | `kettle_cad.py` (the model; every dimension is a parameter), `validate.py`, `export.py`, `drawing.py` (sheet 1), `drawing_set.py` + `sheetkit.py` (sheets 2–7), `render_set.py`, viewer builder |
| `step/` | Full assembly upright and tilted to 95° (26 named parts), plus one STEP file per part |
| `drawing/` | `kettle_drawings_A3.pdf`: the 7-sheet A3 reference set, third-angle projection, JIS. Each sheet is also in SVG and PNG |
| `renders/` | Upright, tilted 60° and 95°, cut-away, drive side and idle side |
| `viewer/kettle_viewer.html` | Offline 3D viewer: orbit, tilt slider, cut-away, part names on hover |
| `validation.json` | Masses, centre of gravity, clearances through the tilt, overlap checks |

### Drawing set

| Sheet | Drawing | Highlights |
| --- | --- | --- |
| 1 | General arrangement | Three views, BOM of 26 items, overall dimensions |
| 2 | Inner bowl | Half section, wall 3 ±0.3, food side Ra 0.8, rim weld ground flush (detail A) |
| 3 | Trunnion shafts | Fits k6 / h7, keyway 14 N9 (JIS B 1301), datums and runout |
| 4 | Worm and worm wheel | Gear data table (m4, 50:1, lead angle 3°35′), bore and keyway fits |
| 5 | Gearbox housing | Section through the bearing seats, Ø52 H7, worm axis 132 ±0.02 |
| 6 | Frame weldment | JIS Z 3021 weld symbols, cut list |
| 7 | Exploded view | All 26 items and the assembly order |

Every sheet is marked "REFERENCE DRAWING". Things the model leaves out (gearbox bolt holes and dowels, lip seal, oil
plugs, tube end caps) are listed on the sheets as items to add.

## How the model checks out

| Check | CAD model | Hand calculation |
| --- | --- | --- |
| Bowl mass | 62.2 kg | 61.3 kg |
| Bowl centre of gravity below the rim | 217 mm | 222 mm |
| Empty-bowl tilt torque at 90° | 107.8 N·m | 109 N·m |
| Smallest gap, bowl to any fixed part, 0–95° | 53.7 mm | 25 mm needed |
| Unintended overlaps, 0–95° in 14 steps | none | — |
| Worm and wheel mesh | 0.16 mm clearance | centre distance 132 mm |

The layout changed two things the hand calculation had assumed. The worm sits **above** the wheel, because below it the
72 mm worm hit the drive pillar. The bearing-to-wheel overhang is 61.5 mm, not 60, which puts the drive trunnion at
51.3 MPa von Mises (safety factor 4.0, or 2.5 at the keyway).

## Simplified on purpose

- Worm-wheel teeth are straight, with no throat.
- Pillow blocks, the hand wheel and the index plunger are envelopes: use supplier CAD.
- No fasteners, weld beads or gaskets are modelled.
- The stop tab on the index plate is a pinch point: add a sheet-metal guard.

## Opening it in SOLIDWORKS

File › Open, choose STEP, and pick `step/kettle_assembly_00deg.step`. It opens as an assembly with one part per BOM item.
Imported parts are plain solid bodies, with no feature tree.

## Rebuilding the outputs

```bash
pip install cadquery            # 2.8
(cd calcs && python3 kettle_calcs.py)   # hand calculations -> calcs/results.json
python3 source/kettle_cad.py    # checks every part is a valid solid
python3 source/validate.py      # masses, CG, clearances (about 2 minutes)
python3 source/export.py        # STEP files and the render mesh
python3 source/drawing.py       # sheet 1 (first run about 4 minutes)
python3 source/drawing_set.py   # sheets 2-7
python3 source/render_set.py pdf   # one 7-page A3 PDF (needs rsvg-convert)
```

Generated files go to `source/out/`. The viewer builder also needs three.js r149 in `source/node_modules`
(`npm install three@0.149` inside `source/`).

## Related

The kettle's HACCP temperature-control box (SUS304 sheet-metal enclosure, 3-phase power circuit with a hard-wired
safety chain, ESP32 firmware that logs the 75 °C / 1 min core-temperature check) is a separate project.
