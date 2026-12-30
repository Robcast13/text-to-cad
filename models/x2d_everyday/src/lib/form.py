"""Sculpted shapes: outlines drawn with shapely, solids built as meshes with manifold.

`shapes.py` is for plain mechanical parts. This is for skins that ripple, swell, twist or carry reeds
and slats, and for patterns laid into a face. Every solid stands on z=0 in the pose it prints in.
"""

import math
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely
import shapely.affinity as aff
from manifold3d import CrossSection, Manifold, Mesh, OpType, triangulate

FONTS = Path(__file__).resolve().parent.parent.parent / "fonts"  # fetched by fonts.py
PLAIN = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
SMOOTH = 0.02  # how far a facet may stray from its curve, mm


class Form:
    """A solid. `+` joins, `-` cuts, `&` keeps what is common."""

    def __init__(self, manifold):
        self.m = manifold
        assert manifold.status().name == "NoError", manifold.status()

    def __add__(self, other):
        return Form(self.m + other.m)

    def __sub__(self, other):
        return Form(self.m - other.m)

    def __and__(self, other):
        return Form(self.m ^ other.m)

    def at(self, x=0.0, y=0.0, z=0.0, rz=0.0, rx=0.0, ry=0.0):
        """Turned about x, then y, then z, then moved."""
        return Form(self.m.rotate((rx, ry, rz)).translate((x, y, z)))

    def mirror(self, x=1.0, y=0.0, z=0.0):
        return Form(self.m.mirror((x, y, z)))

    def flip(self, t):
        """Turned over left to right and stood back on z=0: how a part of thickness t printed face down is seen."""
        return self.at(ry=180).at(z=t)

    @property
    def volume(self):
        return self.m.volume()

    @property
    def count(self):
        return len(self.m.decompose())

    def bounding_box(self):
        b = self.m.bounding_box()
        low, high = SimpleNamespace(X=b[0], Y=b[1], Z=b[2]), SimpleNamespace(X=b[3], Y=b[4], Z=b[5])
        size = SimpleNamespace(X=b[3] - b[0], Y=b[4] - b[1], Z=b[5] - b[2])
        middle = SimpleNamespace(X=(b[0] + b[3]) / 2, Y=(b[1] + b[4]) / 2, Z=(b[2] + b[5]) / 2)
        return SimpleNamespace(min=low, max=high, size=size, center=lambda: middle)

    def mesh(self):
        """(points, triangles)"""
        data = self.m.to_mesh()
        return np.asarray(data.vert_properties)[:, :3], np.asarray(data.tri_verts)

    @classmethod
    def of(cls, shape, fine=0.02):
        """A build123d solid as a mesh."""
        if isinstance(shape, cls):
            return shape
        from OCP.BRepTools import BRepTools

        whole = Manifold()
        for piece in shape.solids():
            BRepTools.Clean_s(piece.wrapped)  # a mesh left by an earlier call can join this one with gaps
            points, faces = piece.tessellate(fine, 0.15)
            points = np.array([tuple(p) for p in points], dtype=np.float32)
            points, index = np.unique(points.round(5), axis=0, return_inverse=True)
            faces = index.reshape(-1)[np.array(faces, dtype=np.uint32)]
            faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])]
            whole = whole + Manifold(Mesh(points, faces.astype(np.uint32)))
        return cls(whole)


def lock(body, ink, deep=0.8, lip=0.25):
    """Letters of one plastic held in another that it does not stick to: they widen by `lip` half-way
    down, under the face, so they cannot drop out. Returns the body and the letters, `deep` thick."""
    try:
        solid = Form.of(body)
    except Exception:  # letters that touch at a corner: start from the part before they were cut
        solid = Form.of(body + ink) - Form.of(ink)
    body, ink = solid, Form.of(ink)
    low, levels, out = body.bounding_box().min.Z, {}, []
    for piece in ink.m.decompose():  # letters on the bed, and letters at one or more heights facing up
        z0, z1 = piece.bounding_box()[2], piece.bounding_box()[5]
        levels.setdefault((low, 1) if z0 < low + 0.05 else (round(z1, 2), -1), []).append(Form(piece))
    for (side, inside), pieces in levels.items():
        face = _shape(union(pieces).m.slice(side + inside * 0.1))
        wide = face.buffer(lip, join_style="mitre")
        for polygon in shapely.get_parts(face):  # the middle of an O stays whole where it is small
            for hole in getattr(polygon, "interiors", ()):
                hole = shapely.Polygon(hole)
                core = hole.buffer(-lip - 0.25)
                if core.is_empty or core.area < 0.15:
                    wide = wide.difference(hole.buffer(0.001))
        top = side if inside > 0 else side - deep / 2
        out += [prism(face, deep / 2 + 0.01, top - 0.01 * (inside < 0)), prism(wide, deep / 2, side + deep / 2 if inside > 0 else side - deep)]
    ink = union(out)
    return body - ink, ink


def union(forms):
    return Form(Manifold.batch_boolean([f.m for f in forms], OpType.Add))


# ---------------------------------------------------------------- outlines


def segments(r):
    if r <= 0.05:
        return 4
    return max(4, int(math.ceil(math.pi / 2 / math.acos(max(0.0, 1 - SMOOTH / r)) / 2)) * 2)


def circle(d, x=0.0, y=0.0):
    return shapely.Point(x, y).buffer(d / 2, quad_segs=segments(d / 2))


def rect(w, d, x=0.0, y=0.0, r=0.0):
    face = shapely.box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)
    return rounded(face, min(r, w / 2 - 1e-3, d / 2 - 1e-3)) if r else face


def rounded(face, r, inside=None):
    """Rounds outer corners by r and inner ones by `inside` (r when not given)."""
    s = segments(r)
    face = face.buffer(-r, join_style="mitre", mitre_limit=20).buffer(r, quad_segs=s)
    q = r if inside is None else inside
    return face.buffer(q, join_style="mitre", mitre_limit=20).buffer(-q, quad_segs=segments(q)) if q else face


def cut_rect(w, d, cuts, x=0.0, y=0.0):
    """A rectangle with its corners cut at 45 degrees: cuts are (front left, front right, back right, back left)."""
    a, b, c, e = cuts
    points = [(-w / 2 + a, -d / 2), (w / 2 - b, -d / 2), (w / 2, -d / 2 + b), (w / 2, d / 2 - c),
              (w / 2 - c, d / 2), (-w / 2 + e, d / 2), (-w / 2, d / 2 - e), (-w / 2, -d / 2 + a)]
    return shapely.make_valid(shapely.Polygon([(px + x, py + y) for px, py in points]))


def squircle(w, d, n=3.0, count=360):
    """A superellipse: no straight edge and no corner."""
    t = np.linspace(0, 2 * np.pi, count, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    return shapely.Polygon(np.column_stack([w / 2 * np.sign(c) * np.abs(c) ** (2 / n), d / 2 * np.sign(s) * np.abs(s) ** (2 / n)]))


def ring(outer, inner, x=0.0, y=0.0):
    return circle(outer, x, y).difference(circle(inner, x, y))


def sector(r0, r1, a0, a1, x=0.0, y=0.0):
    """Part of a ring between two angles in degrees."""
    n = max(4, int(abs(a1 - a0) / 2))
    t = np.radians(np.linspace(a0, a1, n + 1))
    outer = np.column_stack([r1 * np.cos(t), r1 * np.sin(t)])
    inner = np.column_stack([r0 * np.cos(t[::-1]), r0 * np.sin(t[::-1])]) if r0 > 0 else np.zeros((1, 2))
    return aff.translate(shapely.Polygon(np.vstack([outer, inner])), x, y)


def line(points, width, cap="round"):
    return shapely.LineString(points).buffer(width / 2, cap_style=cap, join_style="round" if cap == "round" else "mitre", quad_segs=12)


def move(face, x=0.0, y=0.0, turn=0.0):
    return aff.translate(aff.rotate(face, turn, origin=(0, 0)), x, y)


def merge(faces):
    return shapely.unary_union(list(faces))


# ---------------------------------------------------------------- lettering


@lru_cache(None)
def _face(name):
    from fontTools.ttLib import TTFont

    path = FONTS / f"{name}.ttf"
    if not path.exists():
        path = next(Path(p) for p in PLAIN if Path(p).exists())
    return TTFont(str(path))


def _glyph(font, name):
    from fontTools.pens.basePen import BasePen

    class Pen(BasePen):
        def __init__(self, glyphs):
            super().__init__(glyphs)
            self.lines = []

        def _moveTo(self, p):
            self.lines.append([p])

        def _lineTo(self, p):
            self.lines[-1].append(p)

        def _curveToOne(self, a, b, c):
            p = np.array(self.lines[-1][-1], float)
            for t in np.linspace(0, 1, 11)[1:]:
                self.lines[-1].append(tuple((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * np.array(a) + 3 * (1 - t) * t**2 * np.array(b) + t**3 * np.array(c)))

        def _qCurveToOne(self, a, b):
            p = np.array(self.lines[-1][-1], float)
            for t in np.linspace(0, 1, 9)[1:]:
                self.lines[-1].append(tuple((1 - t) ** 2 * p + 2 * (1 - t) * t * np.array(a) + t**2 * np.array(b)))

    glyphs = font.getGlyphSet()
    pen = Pen(glyphs)
    glyphs[name].draw(pen)
    return [np.array(q, float) for q in pen.lines if len(q) > 2], glyphs[name].width


def letters(words, font, cap, x=0.0, y=0.0, align="center", track=0.0, wide=None):
    """Words as an outline: capitals `cap` tall and centred on y, squeezed to `wide` if longer."""
    face = _face(font)
    table = face.getBestCmap()
    tall = np.vstack(_glyph(face, table[ord("H")])[0])[:, 1].max()
    k, pen, rings = cap / tall, 0.0, []
    for letter in words:
        outlines, width = _glyph(face, table[ord(letter)])
        rings += [q * k + (pen, 0) for q in outlines]
        pen += width * k + track
    turning = sum(np.dot(r[:, 0], np.roll(r[:, 1], -1)) - np.dot(r[:, 1], np.roll(r[:, 0], -1)) for r in rings)
    shape = _shape(CrossSection([r[::-1] if turning < 0 else r for r in rings]))  # TrueType runs clockwise
    x0, _, x1, _ = shape.bounds
    if wide and x1 - x0 > wide:
        shape = aff.scale(shape, wide / (x1 - x0), wide / (x1 - x0), origin=(x0, cap / 2))
        x1 = x0 + wide
    shift = {"center": -(x0 + x1) / 2, "left": -x0, "right": -x1}[align]
    return aff.translate(shape, x + shift, y - cap / 2)


def _shape(section):
    """A manifold cross-section as a shapely outline."""
    whole = shapely.Polygon()
    for contour in sorted((shapely.Polygon(c) for c in section.to_polygons()), key=lambda p: -p.area):
        whole = whole.symmetric_difference(contour.buffer(0))
    return whole


# ---------------------------------------------------------------- solids


def _rings(face):
    for polygon in shapely.get_parts(face):
        if polygon.geom_type == "Polygon" and not polygon.is_empty:
            polygon = shapely.geometry.polygon.orient(polygon)
            yield np.array(polygon.exterior.coords)[:-1]
            for hole in polygon.interiors:
                yield np.array(hole.coords)[:-1]


def section(face):
    return CrossSection(list(_rings(face)))


def prism(face, h, z=0.0):
    """An outline pulled straight up."""
    return Form(Manifold.extrude(section(face), h).translate((0, 0, z)))


def rod(d, h, x=0.0, y=0.0, z=0.0):
    return prism(circle(d, x, y), h, z)


def block(w, d, h, x=0.0, y=0.0, z=0.0, r=0.0):
    return prism(rect(w, d, x, y, r), h, z)


def cone(d1, d2, h, x=0.0, y=0.0, z=0.0):
    n = max(24, segments(max(d1, d2) / 2) * 4)
    return Form(Manifold.cylinder(h, d1 / 2, d2 / 2, n).translate((x, y, z)))


def _closed(points, faces):
    solid = Form(Manifold(Mesh(points.astype(np.float32), np.vstack(faces).astype(np.uint32))))
    if solid.volume <= 0:
        raise ValueError("inside out: loops run anticlockwise seen from above, and climb")
    return solid


def loft(rings, creases=None):
    """A solid through closed loops of points, each with the same count, listed from the bottom up.
    `creases`, a height for every point, folds each square along its lower diagonal, so a crease that
    crosses the grid stays a clean line."""
    rings = [np.asarray(r, float) for r in rings]
    n, k = len(rings[0]), len(rings)
    points = np.vstack(rings)
    i = np.arange(n)
    j = (i + 1) % n
    faces = []
    for level in range(k - 1):
        a, b = level * n, (level + 1) * n
        other = np.zeros(n, bool)
        if creases is not None:
            now, then = np.asarray(creases[level]), np.asarray(creases[level + 1])
            other = now[j] + then[i] < now[i] + then[j]
        c, d = np.where(other, b + i, b + j), np.where(other, a + j, a + i)
        faces += [np.column_stack([a + i, a + j, c]), np.column_stack([d, b + j, b + i])]
    low = np.asarray(triangulate([rings[0][:, :2]], 1e-7), int)
    high = np.asarray(triangulate([rings[-1][:, :2]], 1e-7), int)
    faces += [low[:, ::-1], high + (k - 1) * n]
    return _closed(points, faces)


def wreath(loops):
    """A closed hoop: each loop goes once round it, and the last loop joins the first."""
    loops = [np.asarray(r, float) for r in loops]
    n, k = len(loops[0]), len(loops)
    i = np.arange(n)
    j = (i + 1) % n
    faces = []
    for level in range(k):
        a, b = level * n, (level + 1) % k * n
        faces += [np.column_stack([a + i, a + j, b + j]), np.column_stack([a + i, b + j, b + i])]
    return _closed(np.vstack(loops), faces)


def _inset(points, by):
    """A loop's points moved in by `by` along its corners' bisectors."""
    before, after = np.roll(points, 1, 0), np.roll(points, -1, 0)
    a, b = points - before, after - points
    a, b = a / np.linalg.norm(a, axis=1)[:, None], b / np.linalg.norm(b, axis=1)[:, None]
    na, nb = np.column_stack([-a[:, 1], a[:, 0]]), np.column_stack([-b[:, 1], b[:, 0]])
    both = na + nb
    return points + both / np.maximum((both * na).sum(1), 0.25)[:, None] * by


def _stepped(face, h, foot, top, layer=0.1):
    """`bevel` for an outline with corners tighter than its edge: the slope in steps finer than a layer."""
    cuts = [(k * layer, foot - (k + 0.5) * layer) for k in range(int(round(foot / layer)))]
    cuts += [(h - (k + 1) * layer, top - (k + 0.5) * layer) for k in range(int(round(top / layer)))]
    middle = [prism(face, h - foot - top, foot)] if h - foot - top > 1e-6 else []
    return union(middle + [prism(q, min(layer + 0.004, h - z), z) for z, by in cuts if not (q := face.buffer(-by, join_style="mitre")).is_empty])


def bevel(face, h, foot=0.4, top=0.0, z=0.0):
    """An outline pulled up with its edges cut at 45 degrees, holes included: `foot` at the bed, `top` above."""
    whole = None
    for loop in _rings(face):
        polygon = shapely.Polygon(loop)
        hole = not polygon.exterior.is_ccw
        loop = np.array(shapely.simplify(polygon, 0.003).exterior.coords)[:-1]
        if hole:  # opens out towards both faces
            loop, extra = loop[::-1], 0.5
            levels = [(-extra, -(foot + extra) if foot else 0.0)] + ([(foot, 0.0)] if foot else [])
            levels += ([(h - top, 0.0)] if top else []) + [(h + extra, -(top + extra) if top else 0.0)]
        else:
            levels = [(0.0, foot)] + ([(foot, 0.0)] if foot else []) + ([(h - top, 0.0)] if top else []) + [(h, top)]
        loops = [_inset(loop, by) if by else loop for _, by in levels]
        if not all(shapely.Polygon(q).is_valid for q in loops):
            return _stepped(face, h, foot, top).at(z=z)
        solid = loft([np.column_stack([q, np.full(len(q), level)]) for q, (level, _) in zip(loops, levels)])
        whole = solid if whole is None else (whole - solid if hole else whole + solid)
    return whole.at(z=z)


def pocket(face, h, z=0.0, floor=0.8):
    """A cutter for a pocket from z up, the edge of its floor cut at 45 degrees."""
    return bevel(face, h, foot=floor, z=z)


# ---------------------------------------------------------------- skins


def around(face, count):
    """Points at even steps round an outline, their outward directions, and its length. Starts at its right."""
    ring_ = shapely.geometry.polygon.orient(face).exterior
    length = ring_.length
    xs = np.array(ring_.coords)
    start = ring_.project(shapely.Point(xs[:, 0].max(), 0))
    s = (np.arange(count) / count * length + start) % length
    spots = np.array([q.coords[0] for q in shapely.line_interpolate_point(ring_, s)])
    reach = min(0.25, length / count / 2)
    ahead = shapely.get_coordinates(shapely.line_interpolate_point(ring_, (s + reach) % length))
    behind = shapely.get_coordinates(shapely.line_interpolate_point(ring_, (s - reach) % length))
    way = ahead - behind
    way /= np.linalg.norm(way, axis=1)[:, None]
    return spots, np.column_stack([way[:, 1], -way[:, 0]]), length


def skin(face, levels, out, count):
    """A solid whose wall stands `out(u, z)` mm outside an outline, u running 0 to 1 round it.
    `face` may be a function of z, for a body that also swells or leans."""
    u = np.arange(count) / count
    fixed = None if callable(face) else around(face, count)
    loops = []
    for z in levels:
        spots, way, _ = fixed or around(face(z), count)
        loops.append(np.column_stack([spots + way * np.broadcast_to(out(u, z), (count,))[:, None], np.full(count, float(z))]))
    return loft(loops)


def reed(u, n, depth, sharp=0.5):
    """Half-round ribs side by side: 0 in the valleys, `depth` on the crowns."""
    return depth * np.abs(np.sin(np.pi * u * n)) ** sharp


def slat(u, n, depth, share=0.62, ease=0.14):
    """Flat-faced slats with a gap between them; `share` of each step is slat."""
    phase = np.abs((u * n) % 1 - 0.5) * 2  # 0 at the slat's middle, 1 in the gap
    return depth * np.clip((share + ease - phase) / ease, 0, 1)


def ease(z, low, high, over):
    """1 between two heights, falling to 0 over `over` mm at each end: 45 degrees when that equals the depth."""
    return np.clip(min((z - low) / over, (high - z) / over), 0, 1)


def steps(*spans):
    """Levels for a skin: (from, to, step) spans joined, ends included once."""
    levels = []
    for low, high, step in spans:
        n = max(1, int(round((high - low) / step)))
        levels += [low + (high - low) * k / n for k in range(n + 1)]
    levels = sorted(levels)
    return [z for k, z in enumerate(levels) if k == 0 or z - levels[k - 1] > 1e-6]
