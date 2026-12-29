"""Shapes the models share. Every one stands on z=0 and prints there without support.

Fits, measured on a 0.4 mm nozzle: SLIDE for parts that move, SNUG for parts pushed together by hand.
"""

import math
from pathlib import Path

import build123d as bd

SLIDE = 0.3  # gap on each side
SNUG = 0.15
FOOT = 0.4  # bevel at the bed, so a squashed first layer never widens a part

FONTS = [
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
FONT = next((f for f in FONTS if Path(f).exists()), None)

Z = bd.Axis.Z


def at(x=0.0, y=0.0, z=0.0, rz=0.0):
    return bd.Pos(x, y, z) * bd.Rot(0, 0, rz)


def one(shape):
    """The single solid of a boolean's result."""
    solids = shape.solids()
    assert len(solids) == 1, f"{len(solids)} solids"
    return solids[0]


def slab(w, d, h, r=3.0, foot=FOOT, top=0.0, round_top=0.0):
    """A plate with rounded corners, centred, bevelled at the bed."""
    r = min(r, w / 2 - 0.01, d / 2 - 0.01)
    face = bd.RectangleRounded(w, d, r) if r > 0.01 else bd.Rectangle(w, d)
    return finish(bd.extrude(face, h), foot, top, round_top)


def finish(body, foot=FOOT, top=0.0, round_top=0.0):
    if foot:
        body = bd.chamfer(body.faces().sort_by(Z)[0].edges(), foot)
    if top:
        body = bd.chamfer(body.faces().sort_by(Z)[-1].edges(), top)
    if round_top:
        body = bd.fillet(body.faces().sort_by(Z)[-1].edges(), round_top)
    return body


def disc(d, h, foot=FOOT, top=0.0, round_top=0.0):
    return finish(bd.extrude(bd.Circle(d / 2), h), foot, top, round_top)


def rod(d, h, x=0.0, y=0.0, z=0.0):
    """A plain cylinder from z up, for cutting and joining."""
    return bd.Pos(x, y, z) * bd.extrude(bd.Circle(d / 2), h)


def block(w, d, h, x=0.0, y=0.0, z=0.0):
    """A plain box, centred in x and y, from z up."""
    return bd.Pos(x, y, z + h / 2) * bd.Box(w, d, h)


def cone(d1, d2, h, x=0.0, y=0.0, z=0.0):
    if abs(d1 - d2) < 1e-6:
        return rod(d1, h, x, y, z)
    return bd.Pos(x, y, z + h / 2) * bd.Cone(d1 / 2, d2 / 2, h)


def pocket(w, d, h, r=2.0, x=0.0, y=0.0, z=0.0, floor=0.0):
    """A cutter: a rounded pocket from z up, its floor's edge bevelled by `floor`."""
    r = min(r, w / 2 - 0.01, d / 2 - 0.01)
    body = bd.extrude(bd.RectangleRounded(w, d, r) if r > 0.01 else bd.Rectangle(w, d), h)
    if floor:
        body = bd.chamfer(body.faces().sort_by(Z)[0].edges(), floor)
    return bd.Pos(x, y, z) * body


def bin_box(w, d, h, wall=2.0, base=2.0, r=5.0, floor=1.0, lip=0.6):
    """An open box."""
    inner = max(r - wall, 0.8)
    body = slab(w, d, h, r) - pocket(w - 2 * wall, d - 2 * wall, h, inner, z=base, floor=floor)
    if lip:
        rim = body.faces().sort_by(Z)[-1].edges()
        body = bd.chamfer(rim, min(lip, wall * 0.3))
    return body


def outline(points, r=0.0, corners=None):
    """A closed 2D shape from points; `r` rounds every corner, or `corners` ({index: radius}) some."""
    face = bd.make_face(bd.Polyline(*[(p[0], p[1]) for p in points], close=True))
    if r or corners:
        for index in range(len(points)):
            radius = (corners or {}).get(index, r)
            if radius:
                spot = points[index]
                near = min(face.vertices(), key=lambda v: math.hypot(v.X - spot[0], v.Y - spot[1]))
                assert math.hypot(near.X - spot[0], near.Y - spot[1]) < 1e-3, (index, spot)
                face = bd.fillet(near, radius)
    return face


def profile(points, h, r=0.0, corners=None, edge=FOOT):
    """A 2D outline printed lying down: every layer is the whole shape, so a load bends layers and
    does not peel them."""
    body = bd.extrude(outline(points, r, corners), h)
    if edge:
        body = bd.chamfer(body.faces().sort_by(Z)[0].edges() + body.faces().sort_by(Z)[-1].edges(), edge)
    return body


def bar_path(points, width, h, r=0.0, edge=FOOT):
    """A bent bar of one width along a line, round-ended, printed lying down."""
    line = bd.Polyline(*points) if len(points) > 1 else None
    if r:
        line = bd.FilletPolyline(*points, radius=r)
    face = bd.offset(line, amount=width / 2, kind=bd.Kind.ARC, side=bd.Side.BOTH)
    face = bd.make_face(face.edges()) if not face.faces() else face
    return finish(bd.extrude(face, h), edge, edge)


def wood_screw(x, y, h, shank=4.6, head=9.2, z=0.0):
    """A cutter for a countersunk #8 or M4 screw through a plate of thickness h, head at the top."""
    drop = (head - shank) / 2
    return rod(shank, h + 2, x, y, z - 1) + cone(shank, head, drop, x, y, z + h - drop) + rod(head, 40, x, y, z + h - 0.001)


def text(words, size, depth, x=0.0, y=0.0, z=0.0, align="center", turn=0.0, mirror=False):
    """Raised letters `depth` tall from z up. `size` is the font size; capitals are about 0.73 of it."""
    along = {"center": bd.Align.CENTER, "left": bd.Align.MIN, "right": bd.Align.MAX}[align]
    face = bd.Text(words, font_size=size, font_path=FONT, align=(along, bd.Align.CENTER))
    solid = bd.extrude(face, depth)
    if mirror:
        solid = bd.mirror(solid, bd.Plane.YZ)
    return bd.Pos(x, y, z) * bd.Rot(0, 0, turn) * solid


def capitals(words, size, depth, x=0.0, y=0.0, z=0.0, align="center", turn=0.0, mirror=False, wide=None):
    """Letters centred on their capitals' height, shrunk to `wide` if longer."""
    face = bd.Text(words, font_size=size, font_path=FONT, align=(bd.Align.MIN, bd.Align.NONE))
    ruler = bd.Text("H", font_size=size, font_path=FONT, align=(bd.Align.MIN, bd.Align.NONE)).bounding_box()
    width = face.bounding_box().size.X
    if wide and width > wide:
        return capitals(words, size * wide / width * 0.999, depth, x, y, z, align, turn, mirror)
    shift = {"center": -width / 2, "left": 0.0, "right": -width}[align]
    solid = bd.extrude(bd.Pos(shift - face.bounding_box().min.X, -(ruler.min.Y + ruler.max.Y) / 2) * face, depth)
    if mirror:
        solid = bd.mirror(solid, bd.Plane.YZ)
    return bd.Pos(x, y, z) * bd.Rot(0, 0, turn) * solid


def teardrop(d, length, flat=0.35):
    """A cutter for a hole lying along x: round below, its roof pointed so it prints unsupported."""
    r = d / 2
    tip = r * math.sqrt(2)
    cut = r + flat
    half = tip - cut
    circle = bd.Circle(r)
    roof = bd.make_face(bd.Polyline((-r * math.sqrt(0.5), r * math.sqrt(0.5)), (-half, cut), (half, cut), (r * math.sqrt(0.5), r * math.sqrt(0.5)), (0, 0), close=True))
    return bd.extrude(bd.Plane.YZ * (circle + roof), length / 2, both=True)


# Printed threads: a 45 degree trapezoid, coarse enough for 0.2 mm layers. The rod is a core with a
# ridge added, the hole a bore with a ridge added, so neither needs a helical cut.
DEPTH, CREST = 0.36, 0.10  # of the pitch


def volume(shape):
    return sum(s.volume for s in shape.solids())


def _least(d, length, pitch):
    """A volume every real thread exceeds: a boolean can fail in silence and leave a plain rod."""
    return 0.4 * (DEPTH * pitch) ** 2 * math.pi * d * length / pitch


def _ridge(radius, section, length, pitch):
    helix = bd.Pos(0, 0, -1.5 * pitch) * bd.Helix(pitch, length + 3 * pitch, radius)
    start = bd.Plane(origin=helix @ 0, x_dir=(1, 0, 0), z_dir=helix % 0)
    return bd.sweep(start * bd.make_face(bd.Polyline(*section, close=True)), path=helix, is_frenet=True)


# How far a ridge reaches into its core and where round it starts: off the cylinder's own seam. A
# boolean that fails with one pair works with the next.
TRIES = ((0.3, 37.0), (0.42, 71.0), (0.25, 113.0), (0.55, 151.0), (0.37, 0.0), (0.5, 200.0))


def thread_rod(d, length, pitch=3.0, point=1.0):
    """A threaded rod from z=0 up."""
    depth, crest = DEPTH * pitch, CREST * pitch
    foot, root = crest + depth, d / 2 - depth
    core = rod(2 * root, length)
    for sink, turn in TRIES:
        ridge = bd.Rot(0, 0, turn) * _ridge(root, [(-sink, -foot), (0, -foot), (depth, -crest), (depth, crest), (0, foot), (-sink, foot)], length, pitch)
        body = core + (ridge & rod(d + 4, length))
        if point:
            # A hair wider than the crests: a cutter that only touches them finds nothing to cut.
            body = body & bd.chamfer(rod(d + 0.02, length).faces().sort_by(Z)[-1].edges(), point)
        if volume(body) > volume(core) + _least(d, length, pitch) and len(body.solids()) == 1:
            return body
    raise ValueError(f"no thread {d} x {length} pitch {pitch}")


def tapped(body, d, length, pitch=3.0, extra=0.35, z=0.0, x=0.0, y=0.0, gap=0.22, through=False):
    """Cuts a threaded hole for `thread_rod(d, ..., pitch)` from z up, `extra` larger in radius."""
    depth = DEPTH * pitch
    crest = max((0.5 - DEPTH - CREST) * pitch + extra - gap, 0.15)
    foot, bore = crest + depth, d / 2 + extra
    start, end = (1.0, length - 1.0) if through else (0.0, length - 1.0)
    here = bd.Pos(x, y, z)
    body = body - here * (rod(2 * bore, length + 1) if not through else rod(2 * bore, length + 2, 0, 0, -1))
    for sink, turn in TRIES:
        ridge = bd.Rot(0, 0, turn) * _ridge(bore, [(sink, -foot), (0, -foot), (-depth, -crest), (-depth, crest), (0, foot), (sink, foot)], length, pitch)
        threaded = body + here * (ridge & rod(2 * bore + 2, end - start, 0, 0, start))
        if volume(threaded) > volume(body) + _least(d, end - start, pitch) and len(threaded.solids()) == 1:
            return threaded
    raise ValueError(f"no threaded hole {d} x {length} pitch {pitch}")


def hexagon(flats, h, x=0.0, y=0.0, z=0.0, turn=0.0):
    return bd.Pos(x, y, z) * bd.Rot(0, 0, turn) * bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False), h)


def knob(d, h, lobes=8, bite=4.5):
    """A grip with scallops round it."""
    body = disc(d, h, 0.8, 0.8)
    for k in range(lobes):
        a = 2 * math.pi * k / lobes
        body = body - rod(bite * 2, h + 2, (d / 2 + bite * 0.55) * math.cos(a), (d / 2 + bite * 0.55) * math.sin(a), -1)
    return body


def grid(nx, ny, px, py=None):
    py = py or px
    return [((i - (nx - 1) / 2) * px, (j - (ny - 1) / 2) * py) for j in range(ny) for i in range(nx)]


def sideways(cutter, x, y, z, up=1):
    """Lays a cutter made along z into an outline's plane: its top points to +y (up=1) or -y."""
    return bd.Pos(x, y, z) * bd.Rot(-90 * up, 0, 0) * cutter


def flip(shape, t):
    """A label of thickness t turned over left to right: how one printed face down is read."""
    return bd.Pos(0, 0, t) * bd.Rot(0, 180, 0) * shape


def two_faces(body, t, under, over, size, wide, ink_t=0.6):
    """Letters into both faces of a tile of thickness t: `under` reads from below, `over` from above."""
    ink = capitals(under, size, ink_t, mirror=True, wide=wide) + capitals(over, size, ink_t, 0, 0, t - ink_t, wide=wide)
    return body - ink, ink


def tag(w, d, t, words, size, r=4.0, hole=None, slots=(), both=True, x=0.0, lines=None, wide=None, ink_t=0.6):
    """A flat two-colour label: letters laid flush into the bottom face (mirrored, so they read from
    below) and, with `both`, into the top. Returns the body and its lettering."""
    body = slab(w, d, t, r, foot=0.0, top=0.0)
    if hole:
        body = body - rod(hole[2], t + 2, hole[0], hole[1], -1)
    for sx, sy, sw, sd in slots:
        body = body - pocket(sw, sd, t + 2, 1.0, sx, sy, -1)
    lines = lines or [(words, size, x, 0.0)]
    ink = None
    for word, s, lx, ly in lines:
        # Turned over, the hole is at the other end, and so is the word: it keeps clear of it.
        down = capitals(word, s, ink_t, lx, ly, 0, mirror=True, wide=wide)
        faces = [down]
        if both:
            faces.append(capitals(word, s, ink_t, lx, ly, t - ink_t, wide=wide))
        for f in faces:
            ink = f if ink is None else ink + f
    return body - ink, ink


def card(w, d, t, lines, rules=(), r=5.0, hole=None, ink_t=0.6):
    """A printed card, letters face down: `lines` are (words, size, x, y, align) as it is read."""
    body = slab(w, d, t, r, foot=0.0, top=0.6)
    if hole:
        body = body - rod(hole[2], t + 2, -hole[0], hole[1], -1)
    ink = [capitals(words, size, ink_t, -x, y, 0, align=align, mirror=True) for words, size, x, y, align in lines]
    ink += [block(rw, rd, ink_t, -x, y) for x, y, rw, rd in rules]
    ink = bd.Compound([s for part in ink for s in part.solids()])
    return body - ink, ink


def read(shape, t):
    """A face-down card standing up, letters to the reader."""
    return bd.Rot(90, 0, 0) * flip(shape, t)
