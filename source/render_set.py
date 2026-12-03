"""Render the kettle drawing SVGs to PNG previews (rsvg-convert) and one A3 PDF for the whole set.
usage: python3 render_set.py [png|pdf]
"""
import glob, os, subprocess, sys
from pypdf import PdfWriter, PdfReader

here = os.path.dirname(os.path.abspath(__file__))
d = os.path.join(here, "out", "drawing")
order = ["kettle_GA_A3.svg"] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(d, "kettle_sheet*.svg")))
mode = sys.argv[1] if len(sys.argv) > 1 else "png"
if mode == "png":
    for f in order:
        src = os.path.join(d, f)
        subprocess.run(["rsvg-convert", "-w", "2480", "-b", "white", "-o", src[:-4] + ".png", src], check=True)
        print("png", f)
else:
    w = PdfWriter()
    for f in order:
        src = os.path.join(d, f)
        pdf = src[:-4] + ".pdf"
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", pdf, src], check=True)
        for p in PdfReader(pdf).pages:
            w.add_page(p)
    out = os.path.join(d, "kettle_drawings_A3.pdf")
    w.add_metadata({"/Title": "100 L tilting rotating kettle - reference drawing set (7 sheets)", "/Author": "kettle_cad.py"})
    w.write(out)
    print("pdf", out, len(order), "sheets")
