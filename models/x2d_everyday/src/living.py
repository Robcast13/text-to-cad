"""Home, light and plants, 184 to 192: slats, arches and crescents."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403
from decor import arch, ring_line, tube

ROOM, LOOK, FONT = "Home, light and plants", "Slat", "josefin-sans-700"
GROUND = "#D3CDC2"


def rounds(radius, levels, count):
    """Loops for `loft`: `radius(turn, z)` with turn from 0 to 1."""
    u = np.arange(count) / count
    return [np.column_stack([polar(1, u * 360) * np.broadcast_to(radius(u, z), (count,))[:, None], np.full(count, z)]) for z in levels]


def tri(u):
    """A zigzag from -1 to 1, once per whole number, its tips cut a little."""
    return np.clip(4 * np.abs((u % 1) - 0.5) - 1, -0.86, 0.86) / 0.86


def leaves(x, y, z, n, tall, seed, tint=("#6FA35A", "#4E7D45", "#83B06B")):
    """A tuft of long leaves, for the pictures."""
    rng, out = np.random.default_rng(seed), []
    for k in range(n):
        a, lean, h = 360 / n * k + rng.uniform(-20, 20), rng.uniform(6, 34), tall * rng.uniform(0.65, 1.0)
        qs = np.linspace(0, 1, 9)
        loops = []
        for q in qs:
            w = max(0.5, 7.5 * math.sin(math.pi * (0.12 + 0.86 * q)))
            away = math.tan(math.radians(lean)) * h * q ** 1.7
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            flat = np.array([(-0.6, -w), (0.6, -w), (0.9, 0), (0.6, w), (-0.6, w), (-0.3, 0)])
            loops.append(np.column_stack([x + c * (away + 4 + flat[:, 0]) - s * flat[:, 1], y + s * (away + 4 + flat[:, 0]) + c * flat[:, 1], np.full(6, z + h * q)]))
        out.append((loft(loops), tint[k % len(tint)]))
    return out


# ---------------------------------------------------------------- 184


@item(184, "Pleated night light", ROOM, PETG,
      "A clear shade folded like paper turns a cheap puck light into a soft lamp.",
      "Drop the puck in the base, set the shade over the collar and the cap on top. The cap lifts for the switch.",
      needs="A battery puck light up to 87 mm across and 26 mm tall. LED only, never a flame", fits="124 mm across, 137 mm tall", colour=BLACK, look=LOOK)
def pleated_night_light():
    n, tall, wall = 24, 118.0, 1.2
    mid = lambda z: 51.8 + 5.0 * math.sin(math.pi * z / tall)
    fold = lambda z: 4.6 * min(1, (z + 1.2) / 7, (tall - z + 1.2) / 7)
    outer = lambda u, z: mid(z) + fold(z) * tri(u * n + 0.9 * math.sin(math.pi * (z / tall - 0.5)))
    levels = np.concatenate([np.linspace(0, 6, 9), np.linspace(7.5, tall - 7.5, 60), np.linspace(tall - 6, tall, 9)])
    count = n * 20
    shade = loft(rounds(outer, levels, count)) - loft(rounds(lambda u, z: outer(u, min(max(z, 0), tall)) - wall, np.concatenate([[-1], levels, [tall + 1]]), count))
    collar = 2 * min(mid(z) - fold(z) - wall for z in np.arange(0, 11, 0.5)) - 0.8
    base = bevel(circle(118), 8, 0.8, 1.2) + bevel(circle(110), 6.4, 0.0, 1.2, z=7.9) + rod(collar, 6.0, z=14.2) + cone(collar, collar - 2, 1.0, z=20.2)
    base = base - rod(87.6, 30, z=2.4) - block(8, 70, 30, 0, 45, 2.4)
    cap = bevel(circle(114), 4.4, 0.8, 0.8) - union([prism(ring(d + 1.4, d), 0.8, -0.001) for d in (98, 86, 76, 68)])
    cap = cap + (rod(collar, 9.0, z=4.3) - rod(collar - 5, 30, z=3)) - union([block(200, 13, 30, 0, 0, 5.4).at(rz=36 * k) for k in range(5)])
    vents = union([rod(4.4, 20, *polar(26, 30 * k), -1) for k in range(12)])
    cap = cap - vents
    z = 14.4
    scene = [(base, BLACK), (shade.at(z=z), "lit"), (cap.flip(tall + z + 4.5), BLACK), (rod(80, 20, z=2.6), "glow")]
    return Plate([Part("base", base), Part("cap", cap), Part("shade", shade, colour=CLEAR, plate=2)], scene, view=(-20, 14), ground="#8E857A")


# ---------------------------------------------------------------- 185


@item(185, "Lantern trio", ROOM, PETG,
      "Slats, pointed arches and crescents: three little lanterns that throw three patterns.",
      "Drop a battery tealight in each and slide the clear sleeve down inside. Never a real flame: this plastic burns.",
      needs="Three battery tealights", fits="66 mm across; 84, 104 and 124 mm tall", colour=BLACK, look=LOOK)
def lantern_trio():
    d, wall = 66.0, 3.6

    def cage(h):
        return bevel(circle(d), h, 0.8, 0.8) - rod(d - 2 * wall, 300, z=2.4)

    def pierce(body, face, n, turn=0.0):
        drill = side(face, 20).at(y=-d / 2)
        return body - union([drill.at(rz=360 / n * k + turn) for k in range(n)])
    gothic = lambda w, h, z: poly((-w / 2, z), (w / 2, z), (w / 2, z + h - w * 0.62), (0, z + h), (-w / 2, z + h - w * 0.62))
    slats_ = pierce(cage(84), gothic(3.8, 64, 10), 24)
    arches = cage(104)
    for z, turn in ((9, 0), (39, 15), (69, 0)):
        arches = pierce(arches, rounded(gothic(9.4, 26, z), 0.4, 0), 12, turn)
    moons = cage(124)
    # The hollow of each moon opens sideways, so what fills it grows out of the wall below at 45 degrees.
    crescent = rounded(circle(18).difference(circle(18 * 1.414, 9.0, 0)), 0.5, 0)
    star = poly((4.6, -3.2), (7.6, 0), (4.6, 3.2), (1.6, 0))
    for j, z in enumerate((21, 41.5, 62, 82.5, 103)):
        moons = pierce(moons, move(aff.scale(merge([crescent, star]), 1 - 2 * (j % 2), 1, origin=(0, 0)), 0, z), 9, 20 * (j % 2))
    sleeves = [bevel(ring(d - 2 * wall - 0.6, d - 2 * wall - 2.6), h - 8, 0.3, 0.3) for h in (84, 104, 124)]
    candle = lambda x, y: [(rod(38, 18, x, y, 2.5), "#F4EFE2"), (cone(9, 1.5, 15, x, y, 20.5), "glow")]
    scene = []
    for (x, y), f, s, c in zip(((-64, -20), (20, -42), (0, 44)), (slats_, arches, moons), sleeves, (BLUE, BLACK, GREY)):
        scene += [(f.at(x, y), c), (s.at(x, y, 2.45), "lit")] + candle(x, y)
    parts = [Part("slats", slats_, colour=BLUE), Part("arches", arches), Part("moons", moons, colour=GREY)] + [Part(f"sleeve_{k + 1}", s, colour=CLEAR) for k, s in enumerate(sleeves)]
    return Plate(parts, scene, view=(-20, 16), ground="#8E857A")


# ---------------------------------------------------------------- 186


@item(186, "Crescent vase", ROOM, PETG,
      "A slim moon on a dark foot, with five sockets for dried stems.",
      "The moon prints lying down and rests in the foot's groove. For dried or silk stems: it does not hold water.", fits="180 mm tall, stems to 7 mm", colour=BLUE, look=LOOK)
def crescent_vase():
    r, thick = 88.0, 38.0
    moon = circle(2 * r).difference(circle(124, 6, 31))
    moon = rounded(moon, 2.2, 0)
    body = bevel(moon, thick, 1.0, 1.6)
    # Fine arcs follow the outer edge on both faces.
    for by in (5, 9, 13, 17):
        line_ = ring_line(circle(2 * r), by, 1.2).intersection(moon.buffer(-4.0))
        body = body - prism(line_, 0.8, thick - 0.8) - prism(line_, 0.8, -0.001)
    sockets = []
    for x, lean in ((-27, 3), (-13, 2), (1, 0), (15, -3), (30, -6)):
        y = 31 - math.sqrt(62 ** 2 - (x - 6) ** 2)
        hole = pin_hole(7.4, 74, 0, 0, 0).at(rz=90 + lean).at(x, y, thick / 2)
        sockets.append((x, y, lean, hole))
        body = body - (hole & prism(moon.buffer(-3.4).union(circle(26, x, y)), thick))
    foot = bevel(rect(128, 64, 0, 0, 31.9), 22, 0.8, 1.4)
    foot = foot - side(circle(2 * r + 0.8, 0, r + 7.0), thick + 0.6) - union([prism(rect(128, 64, 0, 0, 31.9).difference(rect(128 - 2 * q, 64 - 2 * q, 0, 0, 31.9 - q)), 1.0, z) for q, z in ((0.8, 6), (0.8, 11))])
    up = lambda f: f.at(rx=90).at(0, thick / 2, r + 7.3)
    stems = []
    rng = np.random.default_rng(4)
    for k, (x, y, lean, _) in enumerate(sockets):
        a, long = math.radians(lean), 150 + 26 * math.sin(2.2 * k)
        path = [(x - math.sin(a) * q + (-0.0015 * lean * max(0, q - 70) ** 2), 0.6 * math.sin(q / 30 + k), y + r + 7.3 + math.cos(a) * q) for q in np.linspace(-20, long, 14)]
        stems.append((tube(path, 1.4), "#B79A6B"))
        for j, (px, py, pz) in enumerate(path[7:]):
            size = 5.0 + 3.6 * math.sin(math.pi * (j + 1) / 8)
            if moon.distance(shapely.Point(px, pz - r - 7.3)) < size * 2.2:
                continue
            for s in (-1, 1):
                pod = loft([np.column_stack([polar(max(0.5, size * 0.42 * math.sin(math.pi * q)), np.arange(12) * 30), np.full(12, size * 2.4 * q)]) for q in np.linspace(0.04, 0.98, 9)])
                stems.append((pod.at(ry=s * 48 - lean, rz=rng.uniform(-50, 50)).at(px, py, pz), ("#D9C08A", "#C9A66B", "#E6D3A8")[(j + k) % 3]))
    return Plate([Part("moon", body), Part("foot", foot, colour=BLACK)], [(foot, BLACK), (up(body), BLUE)] + stems, view=(-24, 12), ground=GROUND)


# ---------------------------------------------------------------- 187


@item(187, "Twisted planter", ROOM, PETG,
      "Twelve lobes turn as they climb, and the saucer carries the twist on to the table.",
      "Plant straight into it or drop a nursery pot in. Extra water runs into the saucer.", fits="A 4 inch nursery pot; 132 mm across, 122 mm tall", colour=BLUE, look=LOOK)
def twisted_planter():
    n, tall, count = 12, 114.0, 12 * 30
    lobe = lambda u: np.abs(np.sin(np.pi * u)) ** 0.75
    wide = lambda z: 47.0 + 14.0 * math.sin(math.pi / 2 * min(1, z / 104))
    outer = lambda u, z: wide(z) + 4.6 * lobe(u * n - z / tall * 1.9)
    pot = loft(rounds(lambda u, z: outer(u, z) - max(0, 0.8 - z), steps((0, 0.8, 0.4), (0.8, tall, 1.6)), count))
    pot = pot - loft(rounds(lambda u, z: np.full(count, wide(min(z, tall)) - 2.2), [3.0, *np.linspace(4, tall, 50), tall + 1], count)) - union([rod(7, 20, *polar(q, 72 * k + q), -1) for q in (0.01, 28) for k in range(1 if q < 1 else 5)])
    swell = lambda z: 53.0 + 7.6 * z / 16
    dish = loft(rounds(lambda u, z: swell(z) + 4.6 * lobe(u * n + (16 - z) / tall * 1.9) - max(0, 0.8 - z), steps((0, 0.8, 0.4), (0.8, 16, 0.8)), count))
    dish = dish - loft(rounds(lambda u, z: np.full(count, swell(min(z, 16)) - 2.0), [2.4, 16, 17], count)) + prism(rays(20, 44, 6, 0.12), 1.6, 2.35)
    soil = rod(108, 3, z=108)
    scene = [(dish, BLACK), (pot.at(z=4.0), BLUE), (soil, "#4A3B2E")] + leaves(0, 0, 108, 13, 150, 3)
    return Plate([Part("pot", pot), Part("saucer", dish, colour=BLACK)], scene, view=(-20, 18), ground=GROUND)


# ---------------------------------------------------------------- 188


@item(188, "Half-moon wall planter", ROOM, PETG_STRONG,
      "A fluted half bowl hangs in front of a dark moon. The liner lifts out, so you water it over the sink.",
      "Screw the moon to the wall and slide the bowl down over its two studs. Plant in the clear liner.", needs="Two screws to 4 mm, wall plugs if the wall needs them",
      fits="A 200 mm moon; the liner holds 0.4 litre", colour=GREY, look=LOOK)
def half_moon_wall_planter():
    tall, back = 104.0, 9.0
    # From above it is half a disc, its flat side on the wall at y = 0.
    span = lambda z: 40.0 + 25.0 * math.sin(math.pi / 2 * min(1, z / tall))
    a = np.linspace(180, 360, 241)

    def loop(z, extra, base_y=0.0):
        r = span(min(max(z, 0), tall)) + extra
        flute = 0.0 if base_y else 1.5 * np.abs(np.sin(np.pi * (a - 180) / 180 * 18)) ** 0.7 * np.clip(min((z - 3) / 3, (tall - 4 - z) / 3), 0, 1)
        points = polar(1, a) * np.broadcast_to(r + flute, a.shape)[:, None]
        points[:, 1] = np.minimum(points[:, 1], -base_y)
        return np.column_stack([points, np.full(len(a), z)])
    solid = loft([loop(z, -max(0, 0.8 - z)) for z in steps((0, 0.8, 0.4), (0.8, 9, 0.8), (9, tall - 9, 4), (tall - 9, tall, 0.8))])
    bowl = solid - loft([loop(z, -2.6, back) for z in np.concatenate([np.linspace(3.0, tall, 30), [tall + 1]])])
    # Two T-shaped channels, open below, end in a peak that carries the bowl on the studs.
    studs, stop = (-22.0, 22.0), 78.0
    slot_ = lambda w: merge([rect(w, stop + 5, 0, (stop + 5) / 2 - 5), poly((-w / 2, stop), (w / 2, stop), (0.6, stop + w / 2), (-0.6, stop + w / 2))])
    for x in studs:
        bowl = bowl - side(slot_(8.8), 4.2).at(x, -1.9, 0) - side(slot_(14.4), 3.4).at(x, -5.2, 0) - loft([np.array([(x - w_, -6.9, z), (x + w_, -6.9, z), (x + w_, 1, z), (x - w_, 1, z)]) for w_, z in ((10.4, -1.0), (10.0, 0.0), (4.4, 7.0))])
    liner_shell = lambda extra, z0: loft([loop(z, -3.4 - extra, back + 0.9 + extra) for z in np.concatenate([[z0], np.linspace(max(z0, 4.0) + 1, tall - 3, 26)])])
    liner = liner_shell(0, 4.0) - (liner_shell(1.8, 5.8) + liner_shell(1.8, 5.8).at(z=0.5))
    liner = liner.at(z=-4.0) - union([rod(5, 20, x, y, -2) for x, y in ((-20, -18), (0, -18), (20, -18), (-10, -28), (10, -28))])
    moon = bevel(circle(200), 6.0, 0.8, 1.2)
    disc = circle(200)
    grooves = merge([ring(2 * q + 1.4, 2 * q, 0, 100 - q) for q in (92, 82, 71, 59)]).intersection(disc.buffer(-3)).intersection(shapely.box(-200, 6, 200, 200))
    moon = moon - prism(grooves, 3, 5.2)
    level = 22.0  # how high the studs sit on the moon
    for x in studs:
        moon = moon + rod(8.0, 3.4, x, level, 5.95) + cone(8.0, 13.2, 2.6, x, level, 9.3) + rod(13.2, 0.4, x, level, 11.85)
        moon = moon - rod(4.6, 40, x * 2.6, 48, -1) - cone(4.6, 9.4, 2.5, x * 2.6, 48, 3.55)
    wall_ = lambda f: f.at(rx=90).at(0, 0, 150)
    seat = 150 + level - (stop - 2.6)
    hung = lambda f: f.at(0, -6.2, seat)
    soil = prism(shapely.Polygon(loop(90, -6.6, back + 4)[:, :2]), 3, 86)
    wall = [(block(300, 3, 320, 0, 1.6, 0), "#E4DDD0")]
    scene = wall + [(wall_(moon), GREY), (hung(bowl), BLACK), (hung(liner.at(z=4.0)), CLEAR), (hung(soil), "#4A3B2E")] + leaves(0, -36, seat + 88, 11, 96, 8)
    return Plate([Part("moon", moon), Part("bowl", bowl, colour=BLACK), Part("liner", liner, colour=CLEAR)], scene, view=(-26, 12), ground=GROUND)


# ---------------------------------------------------------------- 189


@item(189, "Mountain key rail", ROOM, PETG_STRONG,
      "Three ridges, one in front of the other, with snow on the peaks and five pegs for keys and leads.",
      "Fix it with two screws, or with strong tape on a clean, painted door.", needs="Two screws to 4 mm", fits="226 x 92 x 34 mm; up to 2 kg in all", colour=BLACK, look=LOOK)
def mountain_key_rail():
    w = 226.0
    ridges = [
        ([(-113, 30), (-96, 44), (-78, 66), (-70, 60), (-44, 88), (-30, 74), (-20, 79), (4, 52), (26, 72), (36, 66), (58, 92), (78, 66), (88, 71), (113, 40)], 5.0),
        ([(-113, 44), (-100, 52), (-84, 38), (-62, 54), (-40, 36), (-14, 60), (2, 48), (12, 53), (34, 34), (56, 50), (74, 38), (96, 58), (113, 46)], 7.6),
        ([(-113, 26), (-90, 32), (-66, 25), (-36, 34), (-8, 26), (20, 34), (52, 25), (84, 33), (113, 27)], 10.4)]
    body, ink = None, None
    land = lambda points: poly((-113, 0), *points, (113, 0)).intersection(rect(w, 240, 0, 120, 6))
    shapes = [land(p) for p, _ in ridges]
    for shape, (points, t) in zip(shapes, ridges):
        slab = bevel(rounded(shape, 1.2, 0), t, 0.5, 0.8)
        body = slab if body is None else body + slab
    snow = []
    for k, line_ in enumerate((63.0, 47.0)):  # above this height a ridge is white, down to a ragged edge
        x = np.linspace(-120, 120, 97)
        ragged = line_ + 3.0 * np.sin(x / 21 + k) + 2.4 * np.where(np.arange(97) % 2 == 0, 1, -1) * (1 + 0.4 * np.sin(1.7 * np.arange(97)))
        above = shapely.Polygon(np.vstack([np.column_stack([x, ragged]), [[120, 200], [-120, 200]]]))
        front = merge(shapes[k + 1:]).buffer(1.6)
        snow.append((rounded(above.intersection(shapes[k].buffer(-2.0)).difference(front), 0.35, 0), ridges[k][1]))
    for face, t in snow:
        face = merge([p for p in shapely.get_parts(face) if p.area > 6])
        if not face.is_empty:
            piece = prism(face, 0.6, t - 0.6)
            body, ink = body - piece, piece if ink is None else ink + piece
    pegs = [-88 + 44.0 * k for k in range(5)]
    for cx in pegs:
        loops = []
        for z, wide, high, up in ((9.4, 21, 20, 0), (12, 17, 16.5, 0.6), (17, 12.6, 13, 2.6), (24, 11.6, 12, 6.6), (29, 13, 13, 9.8), (32.5, 11, 11, 11.8), (34, 6.5, 6.5, 12.4)):
            loops.append(np.column_stack([np.array(squircle(wide, high, 2.4, 96).exterior.coords)[:-1] + (cx, 11.6 + up * 0.62), np.full(96, z)]))
        body = body + loft(loops)
    for x in (-66, 66):
        body = body - rod(4.6, 40, x, 14, -1) - cone(4.6, 9.4, 2.5, x, 14, 7.95)
    up = lambda f: f.at(rx=90).at(0, 0, 60)
    key = lambda x, z, c: [(prism(ring(22, 18.6), 1.6).at(rx=90, rz=10).at(x, -21, z), "metal"), (prism(merge([ring(21, 7, 0, -20), rect(8, 26, 0, -41), rect(4, 3, 5, -46), rect(4, 3, 5, -51)]), 2).at(rx=90, rz=10).at(x, -20, z), c)]
    scene = [(block(300, 3, 210, 0, 1.6, 0), "#D9CDBB"), (up(body), BLACK), (up(ink), WHITE)] + key(-44, 72.1, "#C9A44A") + key(44, 72.1, "metal")
    return Plate([Part("rail", body, ink=ink)], scene, view=(-20, 12), ground=GROUND)


# ---------------------------------------------------------------- 190


@item(190, "Arch bookends, pair", ROOM, PETG,
      "Two solid arches, filled with sand through the back, hold a shelf of heavy books upright.",
      "Fill each one to the top with dry sand, coins or gravel, then press the back in with a line of glue.", needs="About 1.3 kg of dry sand for the pair, glue", fits="108 x 56 x 132 mm each", colour=BLACK, look=LOOK)
def arch_bookends():
    w, h, d, wall = 108.0, 132.0, 56.0, 2.6
    outer = arch(w, h)
    body = bevel(outer, d, 1.2, 0.6) - prism(outer.buffer(-wall), 99, 3.2)
    # The face lies on the bed: three arches cut into it, each inside the last, and a sun.
    lines = merge([ring_line(outer, q, t) for q, t in ((8, 2.4), (15, 1.8), (21.4, 1.2))])
    lines = lines.intersection(shapely.box(-99, 6, 99, 200))
    door = arch(w - 58, h - 40, 0, 0).intersection(shapely.box(-99, 6, 99, 200))
    sun = move(rays(9, 24, 12, 0.5, 0, 180), 0, 62)
    body = body - prism(lines, 1.0, -0.001) - prism(ring_line(door, 0, 1.2), 1.0, -0.001) - prism(merge([sun.intersection(door.buffer(-2.6)), circle(13, 0, 62)]), 1.0, -0.001)
    body = body + union([prism(outer.buffer(-wall + 0.02).difference(outer.buffer(-wall - 0.2 * (k + 1))), 0.21, d - 3.4 - 1.8 + 0.2 * k) for k in range(9)])
    back = bevel(outer.buffer(-wall - 0.15), 3.2, 0.3, 0.6)
    up = lambda f, x, turn: f.at(rx=90, rz=turn).at(x, 0, 0)
    out = [(up(body.at(z=-d / 2), -118, 90), BLACK), (up(back.at(z=d / 2 - 3.3), -118, 90), GREY), (up(body.at(z=-d / 2), 118, -90), BLACK), (up(back.at(z=d / 2 - 3.3), 118, -90), GREY)]
    books, x = [], -89.0
    for t, tall, c in ((26, 190, "#7A2E3A"), (18, 176, "#E9DFC9"), (32, 204, "#24415E"), (15, 170, "#C9A44A"), (24, 186, "#2E5B46"), (20, 180, "#E9DFC9"), (28, 196, "#8A5A3B"), (13.5, 172, "#3A3D42")):
        books += [(block(t - 0.4, 130, tall, x + t / 2, 14, 0), c), (block(t - 5, 128, 0.6, x + t / 2, 14, tall), "#F3ECDD"), (block(t - 6, 0.6, 12, x + t / 2, -51.2, tall - 40), "#E0B13E" if c != "#C9A44A" else "#7A2E3A")]
        x += t
    # One more, turned to show its face.
    face = [(body.at(z=-d / 2).at(rx=90, rz=200).at(24, -150, 0), BLACK)]
    return Plate([Part("bookend", body, n=2), Part("back", back, n=2, colour=GREY)], out + books + face, view=(-14, 18), ground=GROUND)


# ---------------------------------------------------------------- 191


@item(191, "Slatted wall shelf", ROOM, PETG_STRONG,
      "Seven slats on two quarter-arch brackets. The screws hide under the deck.",
      "Screw both brackets to the wall 150 mm apart, then press the deck onto their pegs.", needs="Four 4 mm screws and wall plugs", fits="222 x 118 mm deck. Meant for up to 5 kg: worked out, not load tested", colour=BLACK, look=LOOK)
def slatted_wall_shelf():
    long, deep, t, thick = 222.0, 118.0, 10.0, 14.0
    n, pitch = 7, 17.75
    ys = [pitch * (k - 3) for k in range(n)]
    rails = [-75.0, 0.0, 75.0]
    # A bracket, drawn from the side: the wall at the right, its top along y = 0.
    reach, drop = 108.0, 104.0
    a = np.radians(np.linspace(0, 90, 60))
    sweep = shapely.Polygon(np.vstack([[(0, 0), (-reach, 0)], np.column_stack([-reach + (reach - 9) * (1 - np.cos(a)), -9 - (drop - 9) * np.sin(a)]), [(0, -drop)]]))
    window = sweep.buffer(-8.0)
    fans = merge([line([(-7, -6), tuple(np.array([-7, -6]) + 160 * np.array([-math.cos(q), -math.sin(q)]))], 5.6, "flat") for q in np.radians((19, 36, 54, 72))])
    window = rounded(window.difference(fans), 1.6, 0)
    window = merge([p for p in shapely.get_parts(window) if p.area > 60])
    plan = rounded(sweep.difference(window), 0.8, 1.2)
    bracket = bevel(plan, thick, 0.8, 0.8) + bevel(merge([rect(5.9, 7.4, -deep / 2 + ys[k], 2.2) for k in (1, 5)]), 5.9, 0.0, 0.4)
    peak = circle(8.6).union(poly((-3.04, 3.04), (3.04, 3.04), (0.3, 5.78), (-0.3, 5.78)))  # a drop, so its roof needs no bridge
    for y in (-26.0, -84.0):  # screw holes run level into the wall
        bracket = bracket - pin_hole(4.8, 60, -20, y, thick / 2) - prism(peak, 200, -206.5).at(rx=90, rz=90).at(0, y, thick / 2)
    peg_z = 5.9 / 2
    # The deck prints face down: slats full height, cross rails 3 mm short of the top. The pegs sit at a bracket's flat side.
    deck = union([bevel(rect(long, 11.4, 0, y, 2.5), t, 1.0, 0.5) for y in ys]) + union([prism(rect(18, ys[-1] - ys[0], x, 0), t - 3.0, 3.0) for x in rails])
    holes = [(x, ys[k]) for x in (rails[0], rails[2]) for k in (1, 5)]
    deck = deck - union([prism(rect(6.3, 6.5, x, y, 0.5), 9, t - 6.4) for x, y in holes])
    z = 130.0
    place = lambda x: bracket.at(z=-peg_z).at(rx=90, rz=90).at(x, 0, z)
    on = lambda f: f.at(rx=180).at(0, -deep / 2, z + t + 0.05)
    mug = [(cone(66, 74, 78, -62, -62, z + t + 0.2) - cone(58, 66, 76, -62, -62, z + t + 4), "#F3F5F7"), (prism(ring(44, 32), 9, -4.5).at(rx=90).at(-22, -62, z + t + 42) - cone(66, 74, 78, -62, -62, z + t + 0.2), "#F3F5F7")]
    pot = [(cone(54, 70, 58, 60, -60, z + t + 0.2), "#C9A27E"), (rod(64, 2, 60, -60, z + t + 57), "#4A3B2E")] + leaves(60, -60, z + t + 58, 11, 84, 5)
    scene = [(block(330, 3, 300, 0, 1.6, 0), "#E4DDD0"), (place(rails[0]), BLACK), (place(rails[2]), BLACK), (on(deck), BLUE)] + mug + pot
    return Plate([Part("deck", deck, colour=BLUE), Part("bracket", bracket, n=2)], scene, view=(-28, 8), ground=GROUND)


# ---------------------------------------------------------------- 192


@item(192, "Roll-top box", ROOM, PETG,
      "Push the slatted front up and it slides away behind the back, like an old writing desk.",
      "Slide the door into its curved track, then press the end cap on with a drop of glue. Body and door print standing on their ends.",
      needs="A drop of glue", fits="Inside 118 x 112 x 56 mm; 134 x 130 x 76 mm", colour=BLACK, look=LOOK)
def roll_top_box():
    inner, cheek, r, cz = 118.0, 7.0, 61.0, 12.0
    # The section, drawn in y (front to back) and z: floor, back arc, front lip.
    arc = lambda r0, r1, a0, a1: move(sector(r0, r1, a0, a1), 0, cz)
    shell = rounded(merge([shapely.box(-r - 3, 0, r + 3, 3.2), shapely.box(r, 0, r + 3, cz + 0.1), arc(r, r + 3, -0.1, 90), shapely.box(-r - 3, 0, -r, cz)]), 0.6, 1.0)
    whole = rounded(merge([shapely.box(-r - 3, 0, r + 3, cz), move(sector(0, r + 3, 0, 180), 0, cz)]), 0.8, 0)
    door_in, door_out = r - 4.4, r - 1.0
    track = merge([arc(door_in - 0.3, door_out + 0.3, 0, 180), shapely.box(-door_out - 0.3, cz - 3, -door_in + 0.3, cz + 0.1), shapely.box(door_in - 0.3, cz - 7.4, door_out + 0.3, cz + 0.1)])
    # Printed on the left cheek: z of the print runs along the box.
    body = bevel(whole, cheek, 1.2, 0.0) + prism(shell, cheek + inner + 3.0) - prism(track, 40, cheek - 3.4)
    cap = bevel(aff.scale(whole, -1, 1, origin=(0, 0)), cheek, 1.2, 0.0)
    flip_ = lambda f: aff.scale(f, -1, 1, origin=(0, 0))
    cap = cap - prism(flip_(shell.buffer(0.14)), 40, cheek - 3.0) - prism(flip_(track), 40, cheek - 3.4)
    # Fan lines on both cheeks.
    art = move(rays(16, r - 8, 9, 0.12, 0, 180), 0, cz).intersection(whole.buffer(-6))
    body, cap = body - prism(art, 0.8, -0.001), cap - prism(flip_(art), 0.8, -0.001)
    # The door: slats outside, a grip along its front edge.
    span_ = (90.6, 180.0)
    door = arc(door_in, door_out - 1.2, *span_)
    slats_ = merge([arc(door_in + 1, door_out, a, a + 5.0) for a in np.arange(92, 172, 7.8)])
    door_long = inner + 6.2
    leaf = bevel(rounded(merge([door, slats_]), 0.4, 0.2), door_long, 0.3, 0.3)
    grip = rounded(merge([arc(door_in, door_out + 4.4, 172.6, 178.2)]), 1.2, 0)
    # The grip grows out of the door at 45 degrees, clear of the track at both ends.
    leaf = leaf + union([prism(grip.intersection(arc(0, door_out + 0.2 * k, 170, 181)), door_long - 8.0 - 0.2 * k, 4.0 + 0.2 * k) for k in range(24)])
    lay = lambda f: f.at(rx=90, rz=90).at(-(cheek + inner / 2), 0, 0)
    turn = lambda f, a: f.at(0, -cz, 0).at(rz=a).at(0, cz, 0)
    capped = lambda f: lay(f.at(ry=180).at(z=2 * cheek + inner))
    in_place = lambda a: lay(turn(leaf, a).at(z=cheek - 3.1))
    shut = [(lay(body), BLACK), (capped(cap), BLACK), (in_place(-0.6), BLUE)]
    opened = [(lay(body), BLACK), (capped(cap), BLACK), (in_place(-82), BLUE), (block(60, 40, 14, -14, -8, 3.4, 3), "#C9A44A"), (rod(26, 20, 38, -20, 3.4), "#F3F5F7")]
    return Plate([Part("body", body), Part("cap", cap), Part("door", leaf, colour=BLUE)], pose(shut, -88, 58, 0, 8) + pose(opened, 72, -56, 0, 8), view=(-22, 26), ground=GROUND)
