"""Pieces the second hundred share: threads, ribbed walls, textures, patterns, inlays, and what goes in the cases."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import BLACK, BLUE, CLEAR, GREY, WHITE  # noqa: F401
from lib.form import (Form, _closed, around, bevel, block, circle, cone, cut_rect, ease, letters, line, loft, merge,  # noqa: F401
                      move, pocket, prism, rect, reed, ring, rod, rounded, sector, skin, slat, squircle, steps, union, wreath)


def polar(r, degrees):
    a = np.radians(degrees)
    return np.array([r * math.cos(a), r * math.sin(a)]) if np.ndim(a) == 0 else np.column_stack([r * np.cos(a), r * np.sin(a)])


def poly(*points):
    return shapely.Polygon(points)


def spun(face, n, turn=0.0):
    """An outline n times round the centre."""
    return merge([move(face, 0, 0, turn + 360 * k / n) for k in range(n)])


def grid(nx, ny, dx, dy, x=0.0, y=0.0):
    """Middles of a grid, row by row from the front left."""
    return [(x + (i - (nx - 1) / 2) * dx, y + (j - (ny - 1) / 2) * dy) for j in range(ny) for i in range(nx)]


# ---------------------------------------------------------------- patterns


def rays(r0, r1, n, share=0.5, a0=0.0, a1=360.0):
    """Wedges that widen outwards, like a drawn sun."""
    step = (a1 - a0) / n
    half = math.radians(step * share / 2)
    out = []
    for k in range(n):
        a = math.radians(a0 + step * (k + 0.5))
        out.append(poly(*[(r * math.cos(a + s), r * math.sin(a + s)) for r, s in ((r0, -half), (r1, -half), (r1, half), (r0, half))]))
    return merge(out)


def hazard(face, pitch=9.0, share=0.5, lean=45.0):
    """Slanted stripes inside an outline."""
    x0, y0, x1, y1 = face.bounds
    shift = (y1 - y0) / math.tan(math.radians(lean))
    bars = [poly((x, y0), (x + pitch * share, y0), (x + pitch * share + shift, y1), (x + shift, y1)) for x in np.arange(x0 - shift - pitch, x1 + pitch, pitch)]
    return merge(bars).intersection(face)


def dots(face, pitch=6.0, size=3.0, stagger=True):
    """A grid of dots, only those that fit whole."""
    x0, y0, x1, y1 = face.bounds
    out = []
    rise = pitch * (0.866 if stagger else 1)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for j in range(-int((y1 - y0) / rise / 2) - 1, int((y1 - y0) / rise / 2) + 2):
        for i in range(-int((x1 - x0) / pitch / 2) - 1, int((x1 - x0) / pitch / 2) + 2):
            x, y = mx + (i + (0.5 if stagger and j % 2 else 0)) * pitch, my + j * rise
            if face.buffer(-size / 2).contains(shapely.Point(x, y)):
                out.append(circle(size, x, y))
    return merge(out)


def frame(face, inside, width):
    """A line that follows an outline, `inside` in from its edge."""
    outer = face.buffer(-inside, join_style="mitre") if inside else face
    return outer.difference(outer.buffer(-width, join_style="mitre"))


def slots(face, pitch=6.0, wide=2.4, turn=0.0, gap=0.0):
    """Round-ended slots clipped to an outline, for vents and drains."""
    x0, y0, x1, y1 = face.bounds
    m = ((x0 + x1) / 2, (y0 + y1) / 2)
    reach = math.hypot(x1 - x0, y1 - y0)
    n = int(reach / pitch) + 2
    bars = aff.rotate(merge([shapely.box(m[0] + k * pitch - wide / 2, m[1] - reach, m[0] + k * pitch + wide / 2, m[1] + reach) for k in range(-n, n + 1)]), turn, origin=m)
    cut = face.intersection(bars)
    if gap:
        cut = cut.difference(aff.rotate(shapely.box(m[0] - reach, m[1] - gap / 2, m[0] + reach, m[1] + gap / 2), turn, origin=m))
    keep = [rounded(p, wide / 2 - 0.02, 0) for p in shapely.get_parts(cut) if p.area > wide * wide]
    return merge([p for p in keep if not p.is_empty])


def gear(module, teeth, slack=0.12, pressure=20.0):
    """An involute spur gear's outline, a gap between two teeth at angle 0."""
    r = module * teeth / 2
    base, tip, root = r * math.cos(math.radians(pressure)), r + module, r - 1.25 * module
    roll = np.linspace(0, math.sqrt(max((tip / base) ** 2 - 1, 0)), 14)
    x, y = base * (np.cos(roll) + roll * np.sin(roll)), base * (np.sin(roll) - roll * np.cos(roll))
    a, q = np.arctan2(y, x), np.hypot(x, y)
    half = math.pi / 2 / teeth - slack / 2 / r + math.tan(math.radians(pressure)) - math.radians(pressure)
    flank = [(root, half - a[0])] + [(qq, half - aa) for qq, aa in zip(q, a) if qq > root]
    points = []
    for k in range(teeth):
        middle = 2 * math.pi * (k + 0.5) / teeth
        points += [(qq * math.cos(middle - aa), qq * math.sin(middle - aa)) for qq, aa in flank] + [(qq * math.cos(middle + aa), qq * math.sin(middle + aa)) for qq, aa in flank[::-1]]
    return shapely.Polygon(points).buffer(0)


# ---------------------------------------------------------------- solids


def dressed(face, h, rib, count, depth=1.2, foot=0.8, top=0.8, low=None, high=None):
    """A solid whose wall is cut between a plain foot and a plain rim: `rib(u)` is 0 in a valley, 1 on a crown."""
    low = foot + 1.6 if low is None else low
    high = h - top - 1.6 if high is None else high
    fade = depth * 1.05
    face = shapely.simplify(face, 0.004)

    def out(u, z):
        edge = max(foot - z, 0) + max(z - (h - top), 0)
        return -edge - depth * (1 - rib(u)) * ease(z, low, high, fade)

    levels = steps(*([(0, foot, foot)] if foot else []), (foot, low, 5), (low, low + fade, fade / 3), (low + fade, high - fade, 400),
                   (high - fade, high, fade / 3), (high, h - top, 5), *([(h - top, h, top)] if top else []))
    return skin(face, levels, out, count)


def reeds(face, h, n, depth=1.0, per=14, **more):
    """`dressed` with half-round reeds."""
    return dressed(face, h, lambda u: reed(u, n, 1.0), n * per, depth, **more)


def ribs(face, h, n, depth=1.6, share=0.6, per=20, **more):
    """`dressed` with flat-faced ribs, flanks near 45 degrees."""
    step = face.length / n
    return dressed(face, h, lambda u: slat(u, n, 1.0, share, 2 * depth / step), n * per, depth, **more)


def screw(d, h, pitch=3.2, depth=1.1, grow=0.0, starts=2, z=0.0):
    """A thread of outside diameter d with 45 degree flanks. `grow` widens it all round, for the cutter of the other part."""
    n = 240
    core = circle(2 * (d / 2 - depth + grow))

    def out(u, q):
        away = np.abs((q / pitch - u * starts) % 1 - 0.5) * pitch
        rise = np.clip(depth + pitch / 4 - depth / 2 + 0.41 * grow - away, 0, depth)
        return rise if grow else rise * min(1, max(0, q / depth), max(0, (h - q) / depth))

    return skin(core, steps((0, h, 0.2)), out, n).at(z=z)


def relief(w, d, height, step=0.5, x=0.0, y=0.0, z=0.0, face=None):
    """A block whose top stands `height(x, y)` high, from a function of arrays."""
    nx, ny = int(round(w / step)) + 1, int(round(d / step)) + 1
    gx, gy = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny))
    top = np.column_stack([gx.ravel(), gy.ravel(), np.maximum(np.broadcast_to(height(gx, gy), gx.shape), 0.05).ravel()])
    low = top * (1, 1, 0)
    k = np.arange(nx * ny).reshape(ny, nx)
    a, b, c, e = (q.ravel() for q in (k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]))
    up = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, e])])
    rim = np.concatenate([k[0, :-1], k[:-1, -1], k[-1, :0:-1], k[:0:-1, 0]])
    after, n = np.roll(rim, -1), nx * ny
    side = np.vstack([np.column_stack([rim + n, after + n, after]), np.column_stack([rim + n, after, rim])])
    solid = _closed(np.vstack([top, low]), [up, up[:, ::-1] + n, side])
    if face is not None:
        solid = solid & prism(face, 500, -1)
    return solid.at(x, y, z)


def inlay(body, face, top, deep=0.6):
    """Letters let into a face at height `top`. Returns the body without them, and the letters."""
    ink = prism(face, deep, top - deep)
    return body - ink, ink


def pin_hole(d, length, x, y, z, turn=0.0):
    """A hole lying along x, a little peaked so its roof prints clean."""
    r = d / 2
    peak = circle(d).union(poly((-r * 0.707, r * 0.707), (r * 0.707, r * 0.707), (r * 0.32, r * 1.09), (-r * 0.32, r * 1.09)))
    return prism(peak, length, -length / 2).at(rx=90, rz=90).at(x, y, z, turn)


def side(face, length):
    """An outline drawn in x (along) and z (up), given `length` of depth centred on y."""
    return prism(face, length, -length / 2).at(rx=90)


def lie(form, x=0.0, y=0.0, z=0.0, turn=0.0):
    """Something that stands along z, laid along x."""
    return form.at(ry=90).at(x, y, z, turn)


def pose(things, x=0.0, y=0.0, z=0.0, rz=0.0, rx=0.0, ry=0.0):
    return [(f.at(x, y, z, rz, rx, ry), role) for f, role in things]


# ---------------------------------------------------------------- what goes inside, for the pictures

VIALS = {3: (16.0, 35.0, 13.0), 10: (22.2, 51.0, 20.0), 30: (26.8, 57.5, 20.0)}  # width, height without cap, cap


def vial(ml, x=0.0, y=0.0, z=0.0, cap="#C8CDD2", label="#F3F5F7"):
    d, h, c = VIALS[ml]
    bits = [(rod(d, h - 9), "glass"), (rod(d - 1.4, (h - 9) * 0.45, z=0.8), "#EEF2F3"), (cone(d, c - 2, 3.5, z=h - 9), "glass"),
            (rod(c - 2, 2, z=h - 5.5), "glass"), (rod(c, 4.5, z=h - 4), "metal"), (rod(c + 0.4, 1.8, z=h + 0.5), cap)]
    if label:
        bits.append((prism(ring(d + 0.24, d), (h - 9) * 0.55, (h - 9) * 0.22), label))
    return pose(bits, x, y, z)


def lamp(d, h, x=0.0, y=0.0, z=0.0):
    return [(rod(d, h, x, y, z), "#F3EFE6"), (rod(d - 8, 0.8, x, y, z + h), "glow")]
