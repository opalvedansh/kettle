"""Shared A3 sheet kit for the kettle drawing set (JIS, third-angle): frame, title block, dimensions,
section hatching, surface-texture, weld and geometric-tolerance symbols, tables, HLR views."""
import math, os
import cadquery as cq
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir

W, H = 420.0, 297.0
SHEETS = 7
DATE = "2026-12-03"
here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "out", "drawing")
os.makedirs(OUT, exist_ok=True)

STYLE = '''<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse">
<path d="M0,1.8 L10,5 L0,8.2 z" fill="#111"/></marker>
<marker id="d" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="1.6" markerHeight="1.6"><circle cx="5" cy="5" r="4" fill="#111"/></marker>
<pattern id="hs" patternUnits="userSpaceOnUse" width="1.6" height="1.6" patternTransform="rotate(45)">
<line x1="0" y1="0" x2="0" y2="1.6" stroke="#111" stroke-width="0.13"/></pattern>
<pattern id="hb" patternUnits="userSpaceOnUse" width="2.4" height="2.4" patternTransform="rotate(-45)">
<line x1="0" y1="0" x2="0" y2="2.4" stroke="#111" stroke-width="0.13"/><line x1="0.8" y1="0" x2="0.8" y2="2.4" stroke="#111" stroke-width="0.13"/></pattern>
</defs>
<style>
 .vis{fill:none;stroke:#111;stroke-width:0.25;stroke-linejoin:round;stroke-linecap:round}
 .hid{fill:none;stroke:#111;stroke-width:0.15;stroke-dasharray:1.6 0.8}
 .thin{stroke:#111;stroke-width:0.13;fill:none} .dim{stroke:#111;stroke-width:0.13;fill:none}
 .cl{stroke:#111;stroke-width:0.13;stroke-dasharray:6 1.2 1 1.2;fill:none}
 .ph{stroke:#111;stroke-width:0.13;stroke-dasharray:6 1 1 1 1 1;fill:none}
 .sec{fill:url(#hs);stroke:#111;stroke-width:0.25} .secb{fill:url(#hb);stroke:#111;stroke-width:0.25}
 .blk{fill:#111;stroke:#111;stroke-width:0.1}
 .frame{fill:none;stroke:#111;stroke-width:0.5} .tb{fill:none;stroke:#111;stroke-width:0.3}
 text{font-family:"DejaVu Sans","Noto Sans CJK JP","Noto Sans JP",Arial,sans-serif;fill:#111}
 .dt{font-size:2.6px} .vt{font-size:3.2px;font-weight:bold} .bt{font-size:2.6px;font-weight:bold}
 .bal{fill:#fff;stroke:#111;stroke-width:0.18} .dot{fill:#111}
 .tt{font-size:2.3px} .th{font-size:2.3px;font-weight:bold} .big{font-size:4.2px;font-weight:bold} .note{font-size:2.3px}
 .sm{font-size:2.0px} .ref{font-size:2.2px;fill:#555}
</style>'''


class Sheet:
    def __init__(self, name):
        self.name = name
        self.s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">', STYLE,
                  f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>',
                  f'<rect class="frame" x="10" y="10" width="{W - 20}" height="{H - 20}"/>',
                  '<text class="ref" x="13" y="14.5">REFERENCE DRAWING · generated from the kettle_cad.py model · '
                  'redraw in SOLIDWORKS before use</text>']

    def add(self, x):
        self.s.append(x)

    # ------------------------------------------------------------------ primitives (sheet mm)
    def line(self, x1, y1, x2, y2, cls="vis"):
        self.add(f'<line class="{cls}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"/>')

    def poly(self, pts, cls="vis", close=False):
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if close else "")
        self.add(f'<path class="{cls}" d="{d}"/>')

    def pathd(self, d, cls="vis"):
        self.add(f'<path class="{cls}" d="{d}"/>')

    def circle(self, cx, cy, r, cls="vis"):
        self.add(f'<circle class="{cls}" cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none"/>')

    def text(self, x, y, t, cls="dt", anchor="start", rot=None):
        tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ""
        t = str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}"{tr}>{t}</text>')

    def cross(self, cx, cy, r):
        self.line(cx - r, cy, cx + r, cy, "cl")
        self.line(cx, cy - r, cx, cy + r, "cl")

    # ------------------------------------------------------------------ dimensions
    def hdim(self, x1, x2, yf1, yf2, yd, text, ext=True):
        if ext:
            for x, yf in ((x1, yf1), (x2, yf2)):
                s = 1 if yd > yf else -1
                if abs(yd - yf) > 1.0:
                    self.line(x, yf + s * 1.2, x, yd + s * 2, "thin")
        self.add(f'<line class="dim" x1="{x1:.2f}" y1="{yd:.2f}" x2="{x2:.2f}" y2="{yd:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
        self.text((x1 + x2) / 2, yd - 1.1, text, anchor="middle")

    def vdim(self, y1, y2, xf1, xf2, xd, text, ext=True):
        if ext:
            for y, xf in ((y1, xf1), (y2, xf2)):
                s = 1 if xd > xf else -1
                if abs(xd - xf) > 1.0:
                    self.line(xf + s * 1.2, y, xd + s * 2, y, "thin")
        self.add(f'<line class="dim" x1="{xd:.2f}" y1="{y1:.2f}" x2="{xd:.2f}" y2="{y2:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
        cy = (y1 + y2) / 2
        self.text(xd - 1.1, cy, text, anchor="middle", rot=-90)

    def leader(self, px, py, tx, ty, text, anchor="start", shelf=None):
        """arrow at (px, py), text at (tx, ty) on a short shelf."""
        self.add(f'<line class="dim" x1="{tx:.2f}" y1="{ty:.2f}" x2="{px:.2f}" y2="{py:.2f}" marker-end="url(#a)"/>')
        w = shelf if shelf is not None else 0.55 * 2.6 * len(text) * 0.62
        x2 = tx + w if anchor == "start" else tx - w
        self.line(tx, ty, x2, ty, "thin")
        self.text(tx + (0.4 if anchor == "start" else -0.4), ty - 0.8, text, anchor=anchor)

    def dia_leader(self, px, py, tx, ty, text, anchor="start"):
        self.leader(px, py, tx, ty, text, anchor)

    # ------------------------------------------------------------------ symbols
    def surface(self, x, y, ra, removal=True, rot=0, note=None):
        """JIS B 0031 / ISO 1302 surface-texture symbol, vertex touching the surface at (x, y)."""
        g = [f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot})">',
             '<path class="thin" style="stroke-width:0.18" d="M-2.0,-3.46 L0,0 L4.6,-7.97 L11,-7.97"/>']
        if removal:
            g.append('<line class="thin" style="stroke-width:0.18" x1="-2.0" y1="-3.46" x2="2.0" y2="-3.46"/>')
        g.append(f'<text class="sm" x="5.2" y="-8.6">Ra {ra}</text>')
        if note:
            g.append(f'<text class="sm" x="5.2" y="-5.4">{note}</text>')
        g.append('</g>')
        self.add("".join(g))

    def datum(self, x, y, letter, dx=0, dy=6):
        """datum feature: filled triangle on the feature at (x, y), letter box offset by (dx, dy)."""
        bx, by = x + dx, y + dy
        ang = math.atan2(dy, dx)
        px, py = -math.sin(ang), math.cos(ang)
        tri = [(x + 1.2 * px, y + 1.2 * py), (x - 1.2 * px, y - 1.2 * py), (x + 1.8 * math.cos(ang), y + 1.8 * math.sin(ang))]
        self.add(f'<path class="blk" d="M{tri[0][0]:.2f},{tri[0][1]:.2f} L{tri[1][0]:.2f},{tri[1][1]:.2f} L{tri[2][0]:.2f},{tri[2][1]:.2f} Z"/>')
        self.line(x, y, bx, by, "thin")
        self.add(f'<rect class="thin" x="{bx - 2.2:.2f}" y="{by:.2f}" width="4.4" height="4.4" fill="#fff"/>' if dy >= 0 else
                 f'<rect class="thin" x="{bx - 2.2:.2f}" y="{by - 4.4:.2f}" width="4.4" height="4.4" fill="#fff"/>')
        self.text(bx, by + 3.3 if dy >= 0 else by - 1.1, letter, "th", "middle")

    def gtol(self, x, y, cells, px=None, py=None):
        """feature-control frame; cells = list of strings; optional leader to (px, py)."""
        widths = [max(5.0, 1.45 * len(c) + 2.0) for c in cells]
        h = 4.6
        xx = x
        for c, w in zip(cells, widths):
            self.add(f'<rect class="thin" x="{xx:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h}" fill="#fff"/>')
            self.text(xx + w / 2, y + 3.3, c, "tt", "middle")
            xx += w
        if px is not None:
            self.add(f'<line class="dim" x1="{x:.2f}" y1="{y + h / 2:.2f}" x2="{px:.2f}" y2="{py:.2f}" marker-end="url(#a)"/>')

    def weld(self, px, py, kx, ky, size, allround=True, both=False, length=16, tail=None, sym="fillet", flush=False):
        """JIS Z 3021 weld symbol: arrow to (px, py), knee at (kx, ky), reference line to the right."""
        self.add(f'<line class="dim" x1="{kx:.2f}" y1="{ky:.2f}" x2="{px:.2f}" y2="{py:.2f}" marker-end="url(#a)"/>')
        self.line(kx, ky, kx + length, ky, "thin")
        if allround:
            self.circle(kx, ky, 1.3, "thin")
        sx = kx + 6
        if sym == "fillet":
            self.poly([(sx, ky), (sx, ky + 3.2), (sx + 3.2, ky)], "thin", close=True)
            if both:
                self.poly([(sx, ky), (sx, ky - 3.2), (sx + 3.2, ky)], "thin", close=True)
        elif sym == "butt":   # square (I) groove
            self.line(sx, ky, sx, ky + 3.2, "thin")
            self.line(sx + 1.6, ky, sx + 1.6, ky + 3.2, "thin")
            if flush:
                self.line(sx - 0.8, ky + 4.4, sx + 2.4, ky + 4.4, "thin")
                self.text(sx + 0.8, ky + 7.2, "G", "sm", "middle")
        self.text(sx - 0.8, ky + 2.6, size, "sm", "end")
        if tail:
            self.line(kx + length, ky, kx + length + 2, ky - 2, "thin")
            self.line(kx + length, ky, kx + length + 2, ky + 2, "thin")
            self.text(kx + length + 2.6, ky + 0.8, tail, "sm")

    def balloon(self, n, tx, ty, px, py):
        self.add(f'<line class="thin" x1="{px:.2f}" y1="{py:.2f}" x2="{tx:.2f}" y2="{ty:.2f}"/>'
                 f'<circle class="dot" cx="{px:.2f}" cy="{py:.2f}" r="0.5"/>'
                 f'<circle class="bal" cx="{tx:.2f}" cy="{ty:.2f}" r="3"/>')
        self.text(tx, ty + 1.0, str(n), "bt", "middle")

    def section_mark(self, x1, y1, x2, y2, letter):
        """cutting plane: thick ends with arrows pointing in the viewing direction (+x on the sheet unless set)."""
        self.line(x1, y1, x2, y2, "cl")
        for (x, y), s in (((x1, y1), -1), ((x2, y2), 1)):
            self.line(x, y - 3 * s * 0 + 0, x, y + (3 if s > 0 else -3), "vis")
        self.text(x1 - 1.8, y1 - 1.2, letter, "vt", "middle")
        self.text(x2 - 1.8, y2 + 3.6, letter, "vt", "middle")

    def table(self, x, y, cols, rows, row_h=4.2, title=None, bold_first=True):
        """cols = [(width, header)], rows = list of lists of strings."""
        tw = sum(w for w, _ in cols)
        if title:
            self.text(x, y - 2, title, "th")
        n = len(rows) + 1
        self.add(f'<rect class="tb" x="{x:.2f}" y="{y:.2f}" width="{tw:.2f}" height="{row_h * n:.2f}"/>')
        cx = x
        for i, (w, hd) in enumerate(cols):
            self.text(cx + 1, y + 3.0, hd, "th")
            if i:
                self.line(cx, y, cx, y + row_h * n, "thin")
            cx += w
        for r, row in enumerate(rows):
            yy = y + row_h * (r + 1)
            self.line(x, yy, x + tw, yy, "thin")
            cx = x
            for (w, _), v in zip(cols, row):
                self.text(cx + 1, yy + 3.0, v, "tt")
                cx += w
        return y + row_h * n

    def notes(self, x, y, lines, step=3.6):
        for i, t in enumerate(lines):
            ind = 3.6 if t.startswith("    ") else 0.0
            self.text(x + ind, y + i * step, t.strip(), "th" if i == 0 else "note")
        return y + len(lines) * step

    def title_block(self, title, sub, dwg, scale, n, mass, material):
        x0, y0, w, h = 292.0, 239.0, 118.0, 48.0
        a = self.add
        a(f'<rect class="tb" x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#fff"/>')
        for yy in (y0 + 12, y0 + 24, y0 + 36):
            self.line(x0, yy, x0 + w, yy, "thin")
        self.line(x0 + 59, y0 + 12, x0 + 59, y0 + h, "thin")
        self.text(x0 + 2, y0 + 5.5, title, "big")
        self.text(x0 + 2, y0 + 10, sub, "tt")
        cells = [(x0 + 2, y0 + 16, "DWG No.", f"{dwg}  Rev A"), (x0 + 61, y0 + 16, "SCALE / SHEET", f"{scale}   A3   {n}/{SHEETS}"),
                 (x0 + 2, y0 + 28, "PROJECTION", "Third angle (JIS B 0001)"), (x0 + 61, y0 + 28, "MATERIAL / MASS", f"{material}  {mass}"),
                 (x0 + 2, y0 + 40, "DRAWN / CHECKED", "____________ / ____________"), (x0 + 61, y0 + 40, "DATE / SOURCE", f"{DATE}  kettle_cad.py")]
        for x, y, k_, v_ in cells:
            self.text(x, y, k_, "tt")
            self.text(x, y + 4.5, v_, "th")
        sx0, sy0 = x0 + 46, y0 + 30
        self.circle(sx0 + 9, sy0, 2.6, "thin")
        self.circle(sx0 + 9, sy0, 1.2, "thin")
        self.pathd(f"M{sx0 - 2},{sy0 - 2.6} L{sx0 + 3},{sy0 - 1.2} L{sx0 + 3},{sy0 + 1.2} L{sx0 - 2},{sy0 + 2.6} Z", "thin")

    def save(self):
        self.s.append("</svg>")
        p = os.path.join(OUT, self.name)
        open(p, "w").write("\n".join(self.s))
        return p


# ------------------------------------------------------------------ HLR
def hlr(shape, normal, xdir, hidden=False, seg=4.0):
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*normal), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)

    def grab(comps):
        lines = []
        for comp in comps:
            if comp.IsNull():
                continue
            for e in cq.Shape.cast(comp).Edges():
                n = 2 if e.geomType() == "LINE" else max(6, int(e.Length() / seg))
                pts = e.positions([i / (n - 1) for i in range(n)])
                lines.append([(p.x, p.y) for p in pts])
        return lines

    vis = grab((h.VCompound(), h.OutLineVCompound()))
    hid = grab((h.HCompound(), h.OutLineHCompound())) if hidden else []
    return vis, hid


def path_of(lines, f, cls="vis"):
    d = []
    for pl in lines:
        pts = [f(x, y) for x, y in pl]
        d.append("M" + " L".join(f"{a:.2f},{b:.2f}" for a, b in pts))
    return f'<path class="{cls}" d="{" ".join(d)}"/>'
