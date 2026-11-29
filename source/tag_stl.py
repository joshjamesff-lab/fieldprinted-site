"""Turn the Inspection Tag (concept 01) into printable STLs.

Usage: python3 -I tag_stl.py <font_dir> <out_dir> <tag_width_mm>
Writes:
  field-printed-tag_cut-through.stl   one colour, FP and eyelet cut right through
  field-printed-tag_raised.stl        FP raised on a solid tag, for a colour swap
  tag-outline-check.png               2D preview of the cut-through outline
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR, OUT, WIDTH_MM = sys.argv[1], sys.argv[2], float(sys.argv[3])
sys.argv = [sys.argv[0], FONT_DIR, os.path.join(OUT, "_svg_tmp")]
sys.path.insert(0, HERE)
import build as B  # noqa: E402

import trimesh  # noqa: E402
from fontTools.pens.basePen import BasePen  # noqa: E402
from shapely.geometry import Polygon, MultiPolygon  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

BASE_MM = 1.6      # tag thickness under raised letters
RAISE_MM = 0.8     # raised letter height (colour swap at BASE_MM)
CUT_MM = 2.0       # cut-through tag thickness


class FlattenPen(BasePen):
    """Collect contours as polylines, flattening curves."""

    def __init__(self, steps=24):
        super().__init__(None)
        self.rings, self.cur, self.steps = [], None, steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self._getCurrentPoint()
        for i in range(1, self.steps + 1):
            t = i / self.steps
            m = 1 - t
            self.cur.append((
                m ** 3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t ** 3 * p3[0],
                m ** 3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t ** 3 * p3[1],
            ))

    def _qCurveToOne(self, p1, p2):
        p0 = self._getCurrentPoint()
        for i in range(1, self.steps + 1):
            t = i / self.steps
            m = 1 - t
            self.cur.append((
                m * m * p0[0] + 2 * m * t * p1[0] + t * t * p2[0],
                m * m * p0[1] + 2 * m * t * p1[1] + t * t * p2[1],
            ))

    def _closePath(self):
        if self.cur and len(self.cur) >= 3:
            self.rings.append(self.cur)
        self.cur = None

    _endPath = _closePath


SCALE = WIDTH_MM / B.TAG_W


def to_geom(path):
    """pathops path on the 512 grid -> shapely geometry in mm, y up, centred."""
    pen = FlattenPen()
    path.draw(pen)
    geom = Polygon()
    for ring in pen.rings:
        pts = [((x - 256) * SCALE, -(y - 256) * SCALE) for x, y in ring]
        geom = geom.symmetric_difference(Polygon(pts).buffer(0))
    return geom


def polys(geom):
    return list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]


def extrude(geom, height, z0=0.0):
    meshes = []
    for p in polys(geom):
        m = trimesh.creation.extrude_polygon(p, height)
        m.apply_translation((0, 0, z0))
        meshes.append(m)
    return trimesh.util.concatenate(meshes)


def topology(g):
    ps = polys(g)
    return len(ps), sum(len(p.interiors) for p in ps)


def min_bridge(g):
    """Thinnest strip in mm: largest erosion that keeps the shape's topology."""
    ref = topology(g)
    d = 0.05
    while d < 3 and topology(g.buffer(-d, join_style=2)) == ref:
        d += 0.05
    return round(2 * (d - 0.05), 2)


tag, eyelet, fp = B.c1_parts()
cut = to_geom(B.diff(tag, eyelet, fp))
solid = to_geom(B.diff(tag, eyelet))
letters = to_geom(B.op(fp, tag, B.PathOp.INTERSECTION))

# 1) cut-through, one colour
m_cut = extrude(cut, CUT_MM)
m_cut.export(os.path.join(OUT, "field-printed-tag_cut-through.stl"))

# 2) raised letters for a filament swap at BASE_MM
base = extrude(solid, BASE_MM)
raised = extrude(letters, RAISE_MM + 0.02, BASE_MM - 0.02)
m_raised = trimesh.boolean.union([base, raised], engine="manifold")
m_raised.export(os.path.join(OUT, "field-printed-tag_raised.stl"))

minx, miny, maxx, maxy = solid.bounds
print(f"tag size: {maxx - minx:.1f} x {maxy - miny:.1f} mm")
print(f"eyelet diameter: {2 * 17 * SCALE:.1f} mm")
print(f"thinnest bridge (cut-through): {min_bridge(cut)} mm")
print(f"thinnest gap between raised letter pieces: {min_bridge(solid.difference(letters))} mm")
for name, m in (("cut-through", m_cut), ("raised", m_raised)):
    print(f"{name}: watertight={m.is_watertight} volume={m.volume:.0f} mm3 extents={[round(v, 2) for v in m.extents]}")

# 2D preview of the cut-through outline
S = 12
img = Image.new("RGB", (int((maxx - minx) * S) + 40, int((maxy - miny) * S) + 40), "white")
dr = ImageDraw.Draw(img)


def px(pt):
    return ((pt[0] - minx) * S + 20, (maxy - pt[1]) * S + 20)


for p in polys(cut):
    dr.polygon([px(q) for q in p.exterior.coords], fill="#F4C21B")
    for hole in p.interiors:
        dr.polygon([px(q) for q in hole.coords], fill="white")
img.save(os.path.join(OUT, "tag-outline-check.png"))
