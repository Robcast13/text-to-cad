"""Printer care, 101 to 120: cut corners, panel lines, hazard stripes."""

import math

import numpy as np
import shapely

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Printer care", "Workshop", "rajdhani-700"
GROUND = "#D3D6DA"


def words(text, cap, x=0.0, y=0.0, **more):
    return letters(text, FONT, cap, x, y, **{"track": 0.4, **more})


# ---------------------------------------------------------------- 101


@item(101, "Style sampler", ROOM, PETG,
      "Print this one first. It shows six of the textures in your own PETG and proves that the white PLA letters stay put.",
      "Tug at the letters and the white disc with a fingernail: they widen inside the plate, so they should hold. The smallest line is the smallest "
      "lettering used anywhere in the set.", fits="132 x 104 x 5 mm", colour=GREY, look=LOOK)
def style_sampler():
    base, t = bevel(cut_rect(132, 104, (6, 6, 6, 6)), 3.0, 0.5, 0.6), 3.0
    size, gap = 38.0, 41.5
    r = lambda x, y: np.hypot(x, y)
    looks = [lambda x, y: 1.9 * np.abs(np.sin(np.pi * (x + size / 2) / 4.75)) ** 0.6,
             lambda x, y: 1.9 * np.sqrt(np.abs(np.sin(np.pi * (x + y) / 13.4) * np.sin(np.pi * (x - y) / 13.4))),
             lambda x, y: 1.7 * np.clip((np.abs(((x + size / 2) / 6.33) % 1 - 0.5) * 6.33 - 0.8) / 0.8 * -1 + 1.6, 0, 1),
             lambda x, y: 1.0 + 0.8 * np.cos(r(x + 8, y + 5) * 1.35),
             lambda x, y: 1.6 * np.clip(2.6 - np.hypot((x + 3.17) % 6.33 - 3.17, (y + 3.17) % 6.33 - 3.17), 0, 1),
             lambda x, y: 1.6 * np.clip(np.abs(((x + y) / 9.5) % 1 - 0.5) * 9.5 - 1.6, 0, 1)]
    body = base
    for look, (x, y) in zip(looks, grid(3, 2, gap, gap - 0.5, 0, 12.6)):
        edge = lambda a, b, f=look: f(a, b) * np.clip((size / 2 - np.maximum(np.abs(a), np.abs(b))) / 1.2, 0, 1) + 0.3
        body = body + relief(size, size, edge, 0.4, x, y, t - 0.3, rect(size, size, r=2))
    face = merge([circle(11, -54, -40), words("8 MM", 8, -45, -40, align="left"), words("6 MM", 6, -8, -40, align="left"), words("5 MM", 5, 21, -40, align="left"), hazard(rect(16, 8, 53, -40), 5)])
    body, ink = inlay(body, face, t)
    return Plate([Part("sampler", body, ink=ink)], [(body, GREY), (ink, WHITE)], view=(-14, 50), ground=GROUND)


# ---------------------------------------------------------------- 103


@item(103, "Oil and grease dock", ROOM, PETG,
      "Oil goes on the rods and grease on the lead screws, never the other way round. A round bay for one, a square bay for the other.",
      "Keep each bottle or tube with its own swabs. The blue cups lift out to wash.", fits="Bottles to 33 mm, 12 mm tubes, swabs", colour=GREY, look=LOOK)
def oil_and_grease_dock():
    w, d, h = 148, 62, 44
    body = bevel(cut_rect(w, d, (9, 9, 5, 5)), h, 0.6, 1.2)
    body = body - prism(rect(1.6, d + 2), h, h - 14) - prism(cut_rect(w + 2, d + 2, (9, 9, 5, 5)).difference(cut_rect(w - 1.6, d - 1.6, (8.6, 8.6, 4.6, 4.6))), 1.4, 9)
    parts, scene = [], []
    for k, (side_, shape, cup_shape, name, job) in enumerate(((-1, circle(38.6), circle(38), "OIL", "RODS"), (1, rounded(rect(38.6, 38.6), 3), rounded(rect(38, 38), 2.7), "GREASE", "SCREWS"))):
        cx = side_ * 47
        body = body - pocket(move(shape, cx, 7), 80, 4, 0.6)
        for j, y in enumerate((22, 7, -8)):
            body = body - pocket(circle(13.2 if j < 2 else 8.0, side_ * 15.5, y), 80, 4, 0.6)
        cup = bevel(cup_shape, 45, 0.5, 0.6) - pocket(cup_shape.buffer(-1.6), 60, 1.6, 0.6)
        cup = cup - side(poly((-9, 47), (9, 47), (5, 38), (-5, 38)), 60)
        parts.append(Part("cup_" + name.lower(), cup, colour=BLUE))
        scene.append((cup.at(cx, 7, 4.2), BLUE))
    top = merge([words(big, 6.6, side_ * 40, -17.4) for side_, big in ((-1, "OIL"), (1, "GREASE"))] + [words("FOR " + job, 5, side_ * 37, -25.6, wide=50) for side_, job in ((-1, "RODS"), (1, "LEAD SCREWS"))])
    body, ink = inlay(body, top, h)
    contents = [(rod(31, 46, -47, 7, 6), "#E9EDF0"), (cone(31, 12, 8, -47, 7, 52), "#E9EDF0"), (rod(11, 14, -47, 7, 60), "#C9A44A"), (block(33, 33, 40, 47, 7, 6, 4), "#C9CED4"), (rod(18, 13, 47, 7, 46), "#2B2D31"),
                (rod(12, 62, -15.5, 22, 4.5), "#E9EDF0"), (rod(12, 62, 15.5, 22, 4.5), "#C9CED4")]
    contents += [(rod(2.4, 66, s * 15.5 + dx, -8 + dy, 4.5), "#F1EBDD") for s in (-1, 1) for dx, dy in ((-1.6, 0), (1.4, 1))]
    return Plate([Part("dock", body, ink=ink)] + parts, [(body, GREY), (ink, WHITE)] + scene + contents, view=(-20, 36), ground=GROUND)


# ---------------------------------------------------------------- 104


@item(104, "Rod and screw care wands", ROOM, PETG_STRONG,
      "Two bent wands that reach the rods and lead screws without your hand in the way. One pinches a cotton swab, one a small brush.",
      "Push the stick in between the jaws and slide the blue ring down until it bites. Move the bed and the toolhead by hand, with the printer off.",
      fits="Swab sticks 2 to 3 mm, brush handles 5 to 8 mm; 168 mm long", colour=BLACK, look=LOOK)
def rod_and_screw_care_wands():
    parts, scene, t = [], [], 8.0

    def ring_(wide):
        outer, inner = cut_rect(wide + 7, t + 6.4, (2.5,) * 4), rect(wide + 0.7, t + 0.7)
        return bevel(outer, 11, 0.4, 0.6) - prism(inner, 30, -1) - prism(outer.difference(outer.buffer(-0.7)), 1.2, 3) - prism(outer.difference(outer.buffer(-0.7)), 1.2, 6)

    for k, (name, grip) in enumerate((("swab", 1.7), ("brush", 4.6))):
        turn = math.radians(32)
        way, up = np.array([math.cos(turn), math.sin(turn)]), np.array([-math.sin(turn), math.cos(turn)])
        bend = np.array([54.0, 0.0])
        tip = lambda s, o: tuple(bend + way * s + up * o)
        half0, half1 = 6.0, 7.6 + grip * 0.35  # the jaws spread, and the ring closes them
        handle = poly((-84, -5), (-80, -9), (34, -9), tip(0, -half0), tip(20, -half0), tip(52, -half1), tip(54, -half1 + 2), tip(54, half1 - 2), tip(52, half1), tip(20, half0), tip(0, half0), (30, 9), (-80, 9), (-84, 5))
        slit = poly(tip(16, -0.6), tip(56, -0.9), tip(56, 0.9), tip(16, 0.6))
        seat = poly(tip(30, 0), tip(32, -grip / 2), tip(58, -grip / 2), tip(58, grip / 2), tip(32, grip / 2))
        face = rounded(handle, 1.5, 6).difference(merge([slit, seat, circle(3, *tip(16, 0))]))
        body = bevel(face, t, 0.5, 0.5) - bevel(circle(6, -76, 0), t, 0.5, 0.5)
        for x in np.arange(-62, 26, 8.0):
            groove = poly((x - 3, -20), (x - 1.4, -20), (x + 10, 20), (x + 8.4, 20))
            body = body - prism(groove, 2, t - 0.8) - prism(groove, 1.6, -0.8)
        ring_part = ring_(12)
        parts += [Part(f"{name}_wand", body), Part(f"{name}_ring", ring_part, colour=BLUE)]
        y = -26 if k else 22
        spot = lambda f: f.at(0, y, 0)
        a = math.degrees(turn)
        scene += [(spot(body), BLACK), (spot(ring_part.at(rz=90).at(ry=90).at(z=t / 2, x=8).at(rz=a).at(*bend)), BLUE)]
        stick = [(rod(2.4, 40), "#F1EBDD"), (rod(5, 12, z=36), "#FFFFFF")] if k == 0 else [(rod(6, 34), "#C99E5E"), (rod(8, 9, z=32), "metal"), (cone(7.6, 10, 15, z=41), "#2B2D31")]
        scene += [(spot(f.at(ry=90).at(34, 0, t / 2).at(rz=a).at(*bend)), role) for f, role in stick]
    return Plate(parts, scene, view=(-18, 52), ground=GROUND)


# ---------------------------------------------------------------- 105


@item(105, "Square-cut tube jig", ROOM, PETG_STRONG,
      "Cuts 4 mm PTFE tube dead square. A crooked end leaks and jams; a square one seats against the hotend.",
      "Press a single-edge razor blade, spine first, into the blue handle. Lay the tube in the groove, read the length off the scale, push straight down. "
      "The blade is sharp: keep your fingers behind the block and take it out when you are done.",
      needs="A single-edge razor blade", fits="4 mm tube, lengths to 80 mm; blades about 39 x 19 mm", colour=GREY, look=LOOK)
def square_cut_tube_jig():
    block_ = bevel(cut_rect(44, 60, (6, 1, 1, 6), -26, 0), 26, 0.6, 1.0)
    rail = bevel(cut_rect(96, 30, (1, 6, 6, 1), 40, 0), 13, 0.6, 0.8)
    body = block_ + rail
    axis = 13.0
    channel = lambda x0, x1, d: pin_hole(d, x1 - x0, (x0 + x1) / 2, 0, axis)
    body = body - channel(-60, 10, 4.4) - (channel(-10, 100, 4.4) + block(100, 4.4, 20, 46, 0, axis) - block(40, 9, 60, -26, 0))
    body = body - block(0.8, 41, 40, -14, 0, axis - 4.2) - side(poly((-17, 27), (-11, 27), (-13.6, 23.5), (-14.4, 23.5)), 41)  # the blade
    body = body - prism(hazard(rect(17, 48, -32, 0), 8), 2, 25.2)
    zero = -14.0
    ticks = [rect(0.8, 7 if k % 10 == 0 else 3.6, zero + k, -2.9 - (7 if k % 10 == 0 else 3.6) / 2) for k in range(20, 100, 2) if zero + k < 84]
    marks = [words(str(k), 5, zero + k, 8.2, track=0.2) for k in range(20, 100, 10) if zero + k < 83]
    body, ink = inlay(body, merge(ticks + marks), 13)
    handle = bevel(cut_rect(50, 13, (3,) * 4), 20, 0.5, 0.0) - prism(rect(39.6, 1.25), 30, 13)
    handle = handle - union([prism(rect(60, 20).difference(rect(60, 11.4)), 1.6, z) for z in (3, 6.4, 9.8)])
    up = handle.flip(20).at(rz=90).at(-14, 0, 33)
    blade = [(block(0.4, 38.6, 19, -14, 0, 20.5), "metal"), (block(1.0, 38.6, 5.5, -14, 0, 34), "#8C949C")]
    tube = [(ring_rod(4.0, 2.4, 150).at(ry=90).at(-62, 0, axis), "#F2F4F6")]
    return Plate([Part("jig", body, ink=ink), Part("handle", handle, colour=BLUE)], [(body, GREY), (ink, WHITE), (up, BLUE)] + blade + tube, view=(-24, 36), ground=GROUND)


def ring_rod(outer, inner, h):
    return prism(ring(outer, inner), h)


# ---------------------------------------------------------------- 106


@item(106, "Tube-end finishing handle", ROOM, PETG_STRONG,
      "Holds a 2.5 mm centre drill so a freshly cut tube end can be opened up by hand, which stops filament catching on the lip.",
      "Push the drill in and nip it with the screw. Two or three light turns in the tube's mouth, then blow the crumbs out.",
      needs="A 2.5 mm centre drill, an M3 x 8 screw", fits="100 mm long, 15 mm across", colour=BLACK, look=LOOK)
def tube_end_finishing_handle():
    hexagon = lambda s: shapely.Polygon(polar(s / math.cos(math.pi / 6), np.arange(6) * 60))
    body = loft([np.column_stack([np.array(hexagon(s).exterior.coords)[:6], np.full(6, z)]) for z, s in ((0, 4.2), (14, 7.5), (97, 7.5), (100, 6.0))])
    for z in np.arange(26, 82, 5.0):
        body = body - (rod(40, 1.8, z=z) - prism(hexagon(6.6), 3, z - 0.5))
    body = body - rod(2.7, 26, z=-1) - rod(5, 12, z=90)
    body = body - rod(2.7, 20).at(ry=90).at(z=19)
    laid = body.at(ry=90).at(z=7.5)
    laid = laid - block(200, 60, 10, 50, 0, -10)
    drill = [(rod(2.5, 34, z=-12), "metal"), (cone(0.4, 1.2, 4, z=-16), "metal")]
    turn = lambda f: f.at(ry=90).at(z=7.5)
    tube = (prism(ring(4, 2.5), 60).at(ry=90).at(-88, 0, 7.5), "#F2F4F6")
    a = [(laid, BLACK)] + [(turn(f), r) for f, r in drill] + [tube, (rod(5.5, 2.4, z=0).at(19, 0, 14.8), "metal")]
    return Plate([Part("handle", laid)], pose(a, 0, 0, 0, 18), view=(-20, 46), ground=GROUND)


# ---------------------------------------------------------------- 107


@item(107, "Two-plate drying rack", ROOM, PETG,
      "Holds two washed build plates on edge so they drip dry without anyone touching the print side.",
      "Stand it by the sink. Water falls straight through between the fins.", fits="Two plates to 260 mm wide; 124 x 186 mm", colour=GREY, look=LOOK)
def two_plate_drying_rack():
    lean = math.tan(math.radians(9))
    hump = lambda x, wide, tall: poly((x, 0), (x + wide, 0), (x + wide + (tall - 3) * lean, tall - 3), (x + wide + (tall) * lean - 3, tall), (x + 3 + tall * lean, tall), (x + (tall - 3) * lean, tall - 3))
    slot_ = lambda x: poly((x + 9 * lean, 9), (x + 3.4 + 9 * lean, 9), (x + 3.6 + 40 * lean, 40), (x + 8 + 60 * lean, 60), (x - 4 + 60 * lean, 60), (x + 40 * lean, 40))
    profile = merge([rect(124, 9, 6, 4.5), hump(-44, 30, 40), hump(-12, 26, 52), hump(18, 30, 40)])
    profile = merge([profile, poly((-20, 5), (30, 5), (30 + 30 * lean, 34), (-20 + 30 * lean, 34))]).difference(merge([slot_(-14.6), slot_(16.6)]))
    holes = merge([rect(16, 15, -22, 18.5, 3), rect(15, 24, 7.5, 21, 3), rect(16, 15, 37, 18.5, 3)])
    fin = rounded(profile, 0.8, 1.0).difference(holes)
    ys = np.linspace(-90, 90, 13)
    body = union([side(fin, 5.0).at(y=y) for y in ys])
    for x in (-50, 7, 62):
        body = body + bevel(rect(10, 186, x, 0, 1), 7, 0.6, 0.6)
    plates = [(block(1.0, 257, 250, r=0).at(z=9.4).at(ry=9).at(x + 1.3, 0, 0), c) for x, c in ((-14.6, "#3A3D42"), (16.6, "#B79A54"))]
    plates = [(p & block(400, 400, 105, 0, 0, 0), c) for p, c in plates]
    return Plate([Part("rack", body)], [(body, GREY)] + plates, view=(-34, 26), ground=GROUND)


# ---------------------------------------------------------------- 108


@item(108, "Wet-plate handle", ROOM, PETG_STRONG,
      "Grips the edge of a build plate so you can wash it under the tap, or lift it out warm, without a fingerprint on the print side.",
      "Push the plate's edge into the jaw as far as it goes. The jaw's ripple holds it; pull straight off to let go.", fits="Spring-steel plates 0.5 to 1.2 mm; 70 mm grip",
      colour=BLUE, look=LOOK)
def wet_plate_handle():
    tall = 70.0
    outer = merge([poly((-34, -8), (0, -8), (6, -11), (34, -13), (42, -8), (44, 0), (42, 8), (34, 13), (6, 11), (0, 8), (-34, 8), (-38, 4), (-38, -4))])
    x = np.linspace(-40, -9, 80)
    wave = 0.9 * np.sin((x + 9) / 5.2 * np.pi / 1.0) * np.clip((-9 - x) / 3, 0, 1) * np.clip((x + 39) / 4, 0, 1)
    flare = 0.62 + np.clip((-33 - x) / 5, 0, 1) * 2.2
    jaw = shapely.Polygon(np.vstack([np.column_stack([x, wave - flare]), np.column_stack([x, wave + flare])[::-1]]))
    grip = rounded(poly((10, -7.4), (33, -9), (38, -5), (39, 0), (38, 5), (33, 9), (10, 7.4)), 3)
    # Slits behind the jaw let it open a little.
    slit = merge([line([(-30, s * 4.6), (-10, s * 4.6)], 1.2) for s in (-1, 1)])
    face = rounded(outer, 2.0).difference(merge([jaw, grip, circle(3.4, -9, 0), slit]))
    body = bevel(face, tall, 0.4, 0.4)
    skinned = rounded(outer, 2.0)
    for z in (9, 14, 19, 51, 56, 61):
        body = body - (prism(skinned.buffer(2).difference(skinned.buffer(-0.7)), 1.8, z) & block(34, 60, 100, 26, 0))
    lay_ = lambda f: f.at(rx=90).at(0, 35, 13)
    plate = [(block(150, 190, 0.8, -84, 0, 12.6, 6), "#B79A54")]
    return Plate([Part("handle", body)], [(lay_(body), BLUE)] + plate, view=(28, 34), ground=GROUND)


# ---------------------------------------------------------------- 109


@item(109, "Hotend dock", ROOM, PETG,
      "Four numbered bays with their own flip covers, so spare hotends stay clean, dry and told apart.",
      "Measure your spare first: each bay is 32 x 58 mm and 26 mm deep. Push a 156 mm length of filament through the back as the hinge.",
      needs="156 mm of 1.75 mm filament for the hinge", fits="Bays 32 x 58 x 26 mm", colour=GREY, look=LOOK)
def hotend_dock():
    w, d, h, n, step = 156.0, 74.0, 29.0, 4, 37.0
    body = bevel(cut_rect(w, d, (7, 7, 3, 3)), h, 0.6, 0.0)
    xs = [(k - 1.5) * step for k in range(n)]
    for x in xs:
        body = body - pocket(rect(32, 58, x, -1, 3), 60, 3, 1.0) - side(poly((x - 9, h + 1), (x + 9, h + 1), (x + 6, h - 5), (x - 6, h - 5)), 20).at(y=-d / 2)
    hinge = (d / 2 - 4, h + 3.8)
    ear = merge([circle(7, *hinge), rect(7, 5, hinge[0], h + 0.5)])
    knuckle = lambda x0, x1, face: prism(face, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)
    for x in [-w / 2 + 3.2] + [(k - 1) * step for k in range(n - 1)] + [w / 2 - 3.2]:
        body = body + knuckle(x - 2.2, x + 2.2, ear)
    body = body - pin_hole(2.1, 300, 0, *hinge) - prism(cut_rect(w + 2, d + 2, (7, 7, 3, 3)).difference(cut_rect(w - 1.6, d - 1.6, (6.6, 6.6, 2.6, 2.6))), 1.4, 7)
    t = 3.4
    lid = bevel(cut_rect(31.4, 70.5, (4, 4, 0.5, 0.5), 0, -2.0), t, 0.6, 0.0)
    roll = merge([circle(7, hinge[0], 3.5), rect(3.5, 3.4, hinge[0] - 1.75, 1.7)])  # printed face down
    lid = lid - block(60, 9, 9, 0, hinge[0], -1) + prism(roll, 31.4, -15.7).at(rx=90, rz=90) - pin_hole(2.25, 60, 0, hinge[0], 3.5)
    parts, scene = [Part("dock", body)], [(body, GREY)]
    for k, x in enumerate(xs):
        face = merge([words(str(k + 1), 15, 0, 4), hazard(rect(23, 5, 0, -26), 5)])
        mirrored = shapely.affinity.scale(face, -1, 1, origin=(0, 0))
        cover, ink = lid - prism(mirrored, 0.6), prism(mirrored, 0.6)
        parts.append(Part(f"cover_{k + 1}", cover, ink=ink, colour=BLUE))
        shut = lambda f, a: f.flip(0).at(z=3.5).at(y=-hinge[0]).at(rx=-a).at(x, hinge[0], hinge[1])
        a = 112 if k == 1 else 0
        scene += [(shut(cover, a), BLUE), (shut(ink, a), WHITE)]
    scene += [(rod(1.75, 156).at(ry=90).at(-78, *hinge), "#E9EDF0")]
    x = xs[1]
    scene += [(block(20, 24, 12, x, 8, 5, 1), "metal"), (rod(7, 22).at(rx=90).at(x, -2, 11), "#C9A44A"), (cone(7, 1.5, 5).at(rx=90).at(x, -24, 11), "#C9A44A"), (block(24, 10, 16, x, 21, 5, 1), "#2B2D31")]
    return Plate(parts, scene, view=(-22, 36), ground=GROUND)


# ---------------------------------------------------------------- 110


SPOOL_CUP = 44.6  # the bore of the core weight, which the press makes pucks for


@item(110, "Spool core weight", ROOM, PETG,
      "Sits in a spool's hub and brings a nearly empty roll back up to weight, so the AMS rollers can still turn it.",
      "Fill it with coins, nuts or shot, screw the lid down so nothing rattles and push it into the hub. The three springs hold it.",
      needs="About 200 g of coins, nuts or steel shot", fits="Hubs 54 to 57 mm, spools at least 58 mm wide", colour=BLACK, look=LOOK)
def spool_core_weight():
    d, h = 49.4, 54.0
    fan = spun(poly((13, -2.2), (28.6, -6.5), (30.2, -1.0), (14, 2.0)), 12)
    body = bevel(circle(64), 2.6, 0.6, 0.4) + rod(d, h - 2, z=2)
    body = body - prism(fan, 0.8) - prism(ring(24, 20), 0.8) - rod(SPOOL_CUP, h, z=2.6)
    # Leaf springs stand all the way up the wall: each leaves it slowly and presses on the hub with its tip.
    t = np.linspace(0, 1, 40)
    leaf = shapely.LineString((d / 2 - 0.4 + 4.0 * t ** 0.8)[:, None] * polar(1.0, 66 * t)).buffer(0.6, cap_style="round")
    body = body + bevel(spun(leaf, 3), 40, 0, 0.5, z=2.5)
    thread = screw(SPOOL_CUP + 2.4, 9, 3.0, 1.0, grow=0.25, z=h - 8)
    body = body - thread - cone(SPOOL_CUP + 0.8, SPOOL_CUP + 3.4, 1.4, z=h - 1.35)
    lid = bevel(circle(d), 2.4, 0.6, 0.0) + screw(SPOOL_CUP + 2.4, 7, 3.0, 1.0, z=2.3) - rod(SPOOL_CUP - 5, 20, z=2.4)
    lid = lid - prism(spun(rect(4, 9, 0, 17, 1.5), 2), 2.0, -0.4) - prism(rays(6, 12, 9, 0.5), 0.6)
    scene = pose([(body, BLACK)], 34, 26, 0, 0) + pose([(lid.flip(2.4).at(z=h + 14), BLUE)], 34, 26) + pose([(body.flip(h), BLACK)], -38, -6, 0, 20)
    coins = [(rod(24.2, 1.7, 34 + dx, 26 + dy, 4 + k * 5), "metal") for k in range(9) for dx, dy in ((0, 9.6), (8.3, -4.8), (-8.3, -4.8))]
    return Plate([Part("cup", body), Part("lid", lid, colour=BLUE)], scene + coins, view=(-20, 34), ground=GROUND)


# ---------------------------------------------------------------- 111


@item(111, "Purge scrap press", ROOM, PETG_STRONG,
      "Packs purge scraps down so the waste bin fills more slowly. A T-handle drives a ram down a screw.",
      "Fill the cup loosely, screw the head on and wind the ram down by hand. Cold pressing only: do not heat scraps in it.", fits="Cup 58 mm wide and 62 mm deep", colour=GREY, look=LOOK)
def purge_scrap_press():
    bore, wall, h = 58.0, 4.0, 68.0
    outside = shapely.Polygon(polar((bore / 2 + wall + 3.4) / math.cos(math.pi / 8), np.arange(8) * 45 + 22.5))
    body = bevel(outside, 34, 0.8, 1.2) + rod(bore + 2 * wall + 0.2, h - 16)
    body = body + screw(bore + 2 * wall + 1.6, 14, 4.0, 1.4, z=h - 15) + rod(bore + 2 * wall - 1.2, h - 1)
    body = body - rod(bore, 100, z=3)
    for k in range(8):
        face = hazard(rect(16, 14, 0, 0), 7).intersection(rect(16, 14))
        body = body - side(move(face, 0, 17), 1.6).at(y=-(bore / 2 + wall + 3.4)).at(rz=45 * k)
    head_t = 19.0
    head = bevel(outside, head_t, 0.8, 1.2) - screw(bore + 2 * wall + 1.6, 14, 4.0, 1.4, grow=0.3, z=-0.02) - cone(bore + 2 * wall + 4.2, bore + 2 * wall - 1, 2.4, z=-0.02)
    head = head.at(rx=180).at(z=head_t)
    head = head - screw(24, head_t + 2, 5, 2.0, grow=0.3, starts=1, z=-1) - cone(27.5, 20, 3.4, z=-0.01)
    # The ram prints upside down, disc on the bed; the handle pins on last.
    ram = bevel(circle(bore - 1.0), 6, 0.6, 0.8) + screw(24, 78, 5, 2.0, starts=1, z=5.5) + bevel(rect(13, 13, r=1), 15, 0, 0.6, z=83)
    ram = ram - prism(spun(poly((8, -1.2), (27, -1.2), (27, 1.2), (8, 1.2)), 6), 0.8)
    handle = bevel(cut_rect(96, 22, (6,) * 4), 14, 0.6, 1.0) - prism(rect(13.4, 13.4), 30, -1) - prism(merge([hazard(rect(27, 16, s * 28, 0), 7) for s in (-1, 1)]), 2, 13.2)
    low = 26.0
    scene = [(body, GREY), (head.flip(head_t).at(z=h - 14.4), GREY), (ram.at(z=low + 3), BLACK), (handle.at(z=low + 3 + 83.6), BLUE)]
    rng = np.random.default_rng(4)
    crumbs = [(block(9, 6, 5, *rng.uniform(-50, 50, 2) * (1, 0.3) + (0, -62), 0, 2), ("#1E1F22", "#1B49C8", "#F7F7F4")[k % 3]) for k in range(9)]
    return Plate([Part("cup", body), Part("head", head), Part("ram", ram, colour=BLACK), Part("handle", handle, colour=BLUE)], scene + crumbs, view=(-24, 24), ground=GROUND)


# ---------------------------------------------------------------- 112


@item(112, "Cardboard spool rims", ROOM, PETG,
      "Snap-on edges for a cardboard spool, so it rolls instead of slipping and stops shedding paper dust into the AMS.",
      "Measure the spool first. Press a rim on each side all the way round; ease a tight one with a strip of sandpaper on the cardboard.",
      fits="Cardboard spools 198 to 199.4 mm across; adds 2.4 mm of width; 202 mm outside", colour=GREY, look=LOOK)
def cardboard_spool_rims():
    outer, inner, lip, deep = 202.0, 199.8, 182.0, 6.5
    tread = lambda u: slat(u, 120, 1.0, 0.7, 0.25)
    rim = dressed(circle(outer), deep, tread, 120 * 12, 0.5, foot=0.5, top=0.4, low=1.0, high=deep - 0.6)
    rim = rim - prism(circle(inner), 20, 1.2) - prism(circle(lip), 20, -1) + union([prism(sector(inner / 2 - 0.55, inner / 2 + 0.3, a - 5, a + 5), 1.4, deep - 1.8) for a in range(0, 360, 45)])
    rim = rim - prism(hazard(rect(300, 300), 12).intersection(ring(196, 186)), 0.5)
    card = [(ring_rod(198.8, 60, 2.6), "#B08B5B"), (ring_rod(80, 60, 52, ).at(z=2.6), "#B08B5B"), (ring_rod(198.8, 60, 2.6).at(z=54.6), "#B08B5B"), (ring_rod(150, 80, 51).at(z=3), "#1B49C8")]
    stack = [(rim, GREY), (rim.at(rx=180).at(z=59.6), GREY)] + pose(card, z=1.25)
    scene = [(f.at(ry=90).at(z=101), r) for f, r in stack]
    return Plate([Part("rim_left", rim), Part("rim_right", rim, plate=2)], pose(scene, rz=28), view=(-50, 16), ground=GROUND)


# ---------------------------------------------------------------- 113


@item(113, "Filament splice jig", ROOM, PETG_STRONG,
      "Holds two spool ends in line, tip to tip, so you can join them with both hands free.",
      "Cut both ends square, lay them in the groove so they meet in the window and swing the blue levers over. Join them in the window with a short sleeve or a filament welder. "
      "Test the joint with a tug, and keep joined filament out of the AMS.", needs="Two 32 mm lengths of filament for the hinges", fits="1.75 mm filament; window 16 mm", colour=GREY, look=LOOK)
def filament_splice_jig():
    w, d, h = 130, 40, 13
    body = bevel(cut_rect(w, d, (6,) * 4), h, 0.6, 1.0)
    body = body - side(poly((-8, 40), (-8, 6), (-6, 4), (6, 4), (8, 6), (8, 40)), 26)
    body = body - pin_hole(1.95, 200, 0, 0, h - 1.4) - prism(rect(200, 1.9), 9, h - 1.4)
    body = body - prism(hazard(merge([rect(13, 32, s * 18, 0) for s in (-1, 1)]).difference(rect(200, 7)), 6), 2, h - 0.8)
    parts, scene = [], []
    hz, hy = h + 4.4, 12.5
    ear = lambda y: merge([circle(7.6, y, hz), rect(7.6, 6, y, h + 1)])
    for s in (-1, 1):
        for x in (s * 44 - 13.2, s * 44 + 13.2):
            body = body + prism(ear(hy), 5, -2.5).at(rx=90, rz=90).at(x, 0, 0)
    body = body - pin_hole(2.1, 200, 0, hy, hz)
    # Shut, the lever's nose presses on the filament.
    arm = rounded(merge([circle(7.8), poly((0, 3.9), (-34, 3.9), (-37, 1.5), (-37, -0.5), (-30, -0.5), (-14.9, -2.0), (-14.9, -3.3), (-10.1, -3.3), (-10.1, -2.0), (0, -3.9))]), 0.5, 0.6)
    lever = bevel(arm.difference(circle(2.25)), 20.6, 0.4, 0.4)
    # In use the pin is at the origin, the arm reaches forward over the groove.
    place_ = lambda s, a: lever.at(z=-10.3).at(rx=90, rz=90).at(rx=-a).at(s * 44, hy, hz)
    parts = [Part("jig", body), Part("lever", lever, n=2, colour=BLUE)]
    scene = [(body, GREY), (place_(-1, 0), BLUE), (place_(1, 118), BLUE)]
    scene += [(rod(1.75, 32).at(ry=90).at(s * 44 - 16, hy, hz), "#E9EDF0") for s in (-1, 1)]
    scene += [(rod(1.75, 105).at(ry=90).at(-105, 0, h - 1.4), "#1B49C8"), (rod(1.75, 105).at(ry=90).at(0.3, 0, h - 1.4), "#1E1F22")]
    return Plate(parts, scene, view=(-24, 40), ground=GROUND)


# ---------------------------------------------------------------- 114


@item(114, "Camera lens wand", ROOM, PETG,
      "A slim bent wand that carries a corner of microfibre to the printer's camera, and parks in its own cap so the cloth stays clean.",
      "Fold a 40 mm square of lens cloth over the pad and tuck its edges in the slot. Wipe dry, gently, with the printer off.", needs="A lens cloth", fits="176 mm long, 10 mm thick", colour=GREY, look=LOOK)
def camera_lens_wand():
    t, turn = 9.0, math.radians(28)
    way, up = np.array([math.cos(turn), math.sin(turn)]), np.array([-math.sin(turn), math.cos(turn)])
    tip = lambda s, o: tuple(np.array([60.0, 0.0]) + way * s + up * o)
    shape = poly((-86, -4), (-82, -8), (20, -8), tip(-4, -4.4), tip(24, -4.4), tip(26, -7.4), tip(48, -7.4), tip(50, -5.4), tip(50, 5.4), tip(48, 7.4), tip(26, 7.4), tip(24, 4.4), tip(0, 4.4), (16, 8), (-82, 8), (-86, 4))
    face = rounded(shape, 1.2, 3).difference(merge([poly(tip(30, -0.7), tip(44, -0.7), tip(44, 0.7), tip(30, 0.7)), circle(6, -77, 0)]))
    body = bevel(face, t, 0.5, 0.5)
    grooves = merge([poly((x, -20), (x + 1.6, -20), (x + 9.6, 20), (x + 8, 20)) for x in np.arange(-66, 6, 6.0)])
    body = body - prism(grooves, 2, t - 0.7) - prism(grooves, 1.5, -0.8)
    cap_out = cut_rect(21.4, 15.4, (3,) * 4)
    cap = bevel(cap_out, 34, 0.5, 0.8) - prism(rect(15.4, t + 0.4), 60, 2)
    cap = cap - union([prism(cap_out.difference(cap_out.buffer(-0.7)), 1.4, z) for z in (5, 9, 13)])
    a = math.degrees(turn)
    second = [(body, GREY), (cap.at(ry=-90).at(rx=90).at(z=t / 2, x=52.6).at(rz=a).at(60, 0, 0), BLUE)]
    first = [(body, GREY), (move_pad(t).at(38, 0, 0).at(rz=a).at(60, 0, 0), "#BFD3EE")]
    return Plate([Part("wand", body), Part("cap", cap, colour=BLUE)], pose(first, 0, 26) + pose(second, -14, -26), view=(-16, 50), ground=GROUND)


def move_pad(t):
    return block(26, 17.4, t + 2.4, 0, 0, -1.2, 4) - block(24.4, 14.9, t + 0.04, 0, 0, -0.02)


# ---------------------------------------------------------------- 115


@item(115, "Plate scraper with sheath", ROOM, PETG_STRONG,
      "A plastic edge lifts stubborn prints without scratching the plate, then slides away in its sheath with a click.",
      "Let the plate cool first; most prints let go by themselves. Freshen a worn edge on fine sandpaper.", fits="Edge 58 mm wide; 128 mm long shut", colour=BLUE, look=LOOK)
def plate_scraper_with_sheath():
    # The sheath is a tray whose long edges lean in over the blade.
    long, wide, floor, room = 124.0, 74.0, 2.4, 4.0
    tall = floor + room
    outline = cut_rect(long, wide, (8, 2, 2, 8))
    wedge = lambda half_low, half_high, x0, x1, z0, h: prism(poly((-half_low, 0), (half_low, 0), (half_high, h), (-half_high, h)), x1 - x0).at(rx=90, rz=90).at(x0, 0, z0)
    sheath = bevel(outline, tall, 0.6, 0.6) - wedge(29.6, 27.6, -56, 99, floor, room + 0.02)
    tongue = merge([rect(1.0, 13, -9.5, 0), rect(27, 1.0, 3.5, 6), rect(27, 1.0, 3.5, -6)])
    sheath = sheath - prism(tongue, 20, -1)
    sheath = sheath + side(poly((-7, floor - 0.1), (-3, floor - 0.1), (-4.4, floor + 0.7), (-5.6, floor + 0.7)), 9)
    sheath = sheath - prism(hazard(rect(30, 50, -38, 0), 9), 1, floor - 0.6)
    blade_t = room - 0.35
    blade = wedge(29.25, 27.45, -55.6, 50, 0, blade_t)
    blade = blade - side(poly((36, blade_t + 1), (36, blade_t), (50.01, 0.5), (60, 0.5), (60, 9)), 90)
    for x in (-5, 43):  # where the bump clicks: shut and out
        blade = blade - side(poly((x - 2.4, -0.1), (x + 2.4, -0.1), (x + 0.9, 1.1), (x - 0.9, 1.1)), 10.4) if x < 40 else blade
    blade = blade - side(poly((-52.4, -0.1), (-47.6, -0.1), (-49.1, 1.1), (-50.9, 1.1)), 10.4)
    knob = bevel(cut_rect(24, 34, (4,) * 4, -40, 0), 5.4, 0, 1.0, z=blade_t - 0.01)
    knob = knob - union([side(poly((x - 1.4, 10), (x + 1.4, 10), (x, 8.0)), 60) for x in (-47, -42.4, -37.8, -33.2)])
    blade = blade + knob
    out = 45.0
    scene = pose([(sheath, GREY), (blade.at(out, 0, floor + 0.05), BLUE)], -10, 42) + pose([(sheath, GREY), (blade.at(0, 0, floor + 0.05), BLUE)], 0, -44)
    return Plate([Part("blade", blade), Part("sheath", sheath, colour=GREY)], scene, view=(-20, 44), ground=GROUND)


# ---------------------------------------------------------------- 116


@item(116, "Desiccant drum", ROOM, PETG,
      "A canister for silica beads with vents you twist open in the dry box and shut while you carry it or keep it as a spare.",
      "Fill it three quarters full, press the lid on and turn the drum until the slots line up. Dry the beads when they change colour.", needs="Silica gel beads, 2 mm or larger", fits="62 mm across, 60 mm tall; 90 ml", colour=CLEAR, look=LOOK)
def desiccant_drum():
    n, slot_w = 12, 1.6
    vents = lambda r0, r1: spun(merge([rect(r1 - r0, slot_w, (r0 + r1) / 2, dy) for dy in (0,)]), n * 1)
    three = merge([move(vents(20, 40), 0, 0, da) for da in (-6, 0, 6)])
    h = 52.0
    outer = bevel(circle(62), h, 0.6, 0.5) - rod(56.6, 99, z=2.4) - prism(three, 34, 8) - prism(ring(80, 60.6), 1.4, 4) - prism(ring(80, 60.6), 1.4, 45.4)
    inner = bevel(circle(56.0), h, 0.6, 0.0) - rod(52.8, 99, z=1.8) - prism(three, 34, 5.8)
    lid = bevel(circle(62), 5, 0.6, 0.8) + bevel(ring(52.5, 46), 5, 0, 0.6, z=4.9)
    lid = lid + union([rod(1.6, 3, *polar(25.75, a), 5) for a in range(0, 360, 60)]) - rod(46, 20, z=3.0)
    lid = lid - prism(spun(poly((27, -2.4), (40, -4), (40, 4), (27, 2.4)), 18), 9, -0.01) + bevel(circle(58), 5, 0.6, 0.6)
    mark = merge([rect(1.6, 10, 0, 22), poly((-3.4, 18), (3.4, 18), (0, 25))])
    face = merge([shapely.affinity.scale(words("DRY", 9), -1, 1, origin=(0, 0)), shapely.affinity.scale(mark, -1, 1, origin=(0, 0)), rays(17, 21, 24, 0.4).difference(circle(50, 0, 32))])
    lid, ink = lid - prism(face, 0.6), prism(face, 0.6)
    turned = lambda f: f.flip(5)
    beads = np.random.default_rng(2)
    fill = [(union([rod(3.4, 3.4, *(polar(r, a)), z) for r, a, z in zip(24 * np.sqrt(beads.uniform(0, 1, 120)), beads.uniform(0, 360, 120), beads.uniform(4, 34, 120))]), "#E8772E")]
    drum = [(outer, CLEAR), (inner.at(z=2.6), CLEAR), (turned(lid).at(z=h + 2.8), BLUE), (turned(ink).at(z=h + 2.8), WHITE)] + pose(fill, z=2.6)
    return Plate([Part("sleeve", outer), Part("drum", inner), Part("lid", lid, ink=ink, colour=BLUE)], pose(drum, -36, 0) + pose([(outer, CLEAR), (inner.at(z=30, rz=15), CLEAR)], 40, 10), view=(-18, 26), ground=GROUND)


# ---------------------------------------------------------------- 117


@item(117, "Empty-spool drawers", ROOM, PETG,
      "Turns a finished spool into a ring of six drawers for screws, nozzles and clips.",
      "Lay the empty spool flat and slide each drawer in between its rims. Measure the spool first.", fits="200 mm spools, 55 mm or more between the rims, hub to 92 mm", colour=GREY, look=LOOK)
def empty_spool_drawers():
    h, r0, r1, half = 53.0, 48.0, 98.0, 28.6
    face = sector(r0, r1, -half, half)
    face = rounded(face, 2.5)
    body = bevel(face, h, 0.6, 0.6) - pocket(face.buffer(-2.0), 90, 2.0, 0.8)
    # A cut corner each side, a slanted panel and a finger lip on the round front.
    front = lambda z0, z1, a0, a1, deep: prism(sector(r1 - deep, r1 + 5, a0, a1), z1 - z0, z0)
    body = body - front(8, 9.2, -40, 40, 0.8) - front(h - 9.2, h - 8, -40, 40, 0.8)
    lip = loft([np.column_stack([np.array(sector(r1 - 1.6, r1 + s, -9, 9).exterior.coords)[:-1], np.full(len(sector(r1 - 1.6, r1 + s, -9, 9).exterior.coords) - 1, z)]) for z, s in ((h - 24, 0.0), (h - 15, 9), (h - 13, 9))])
    lip = lip - prism(sector(r1 + 0.6, r1 + 7, -7.6, 7.6), 20, h - 13.9)
    body = body + lip
    stripes = [sector(r1 - 0.7, r1 + 3, a, a + 2.4) for a in (-24, -19.5, 14.7, 19.2)]
    body = body - prism(merge(stripes), 20, 16)
    parts = [Part("drawer_a", body, n=3), Part("drawer_b", body, n=3, colour=BLUE)]
    scene = []
    for k in range(6):
        out = 26 if k == 5 else 0
        scene.append((body.at(out).at(rz=60 * k + 30).at(z=5), GREY if k % 2 else BLUE))
    flange = ring(200, 54).difference(spun(circle(34, 72, 0), 6, 0))
    scene += [(prism(flange, 4), "#D7DBDF"), (prism(ring(90, 54), 54, 4), "#D7DBDF"), (prism(flange, 4, 59), "#D7DBDF")]
    bits = [(rod(5, 14).at(rx=90).at(*polar(100 + dx, 330 + da), 10), "metal") for dx, da in ((0, 0), (8, 6), (-7, -7), (3, -10), (-10, 6))]
    return Plate(parts, scene + bits, view=(-56, 30), ground=GROUND)


# ---------------------------------------------------------------- 118


@item(118, "Swatch library", ROOM, PETG,
      "A hinged case for the swatch cards from the first set, so your filaments flip like a card index.",
      "Push a 96 mm length of filament through the back as the hinge. Cards stand on their long edge.", needs="96 mm of 1.75 mm filament", fits="16 cards, 86 x 38 mm", colour=BLACK, look=LOOK)
def swatch_library():
    w, d, low, high = 96.0, 56.0, 30.0, 14.0
    face = cut_rect(w, d, (6, 6, 1, 1))
    base = bevel(face, low, 0.6, 0.0) - pocket(rect(88, 46, 0, -1.6, 1), 60, 2.4, 0.6)
    base = base - side(poly((-26, 40), (26, 40), (17, 18), (-17, 18)), 12).at(y=-d / 2)
    base = base - union([prism(face.buffer(1).difference(face.buffer(-0.7)), 1.4, z) for z in (6, 10)])
    hinge = (d / 2 - 0.4, low)
    ear = merge([circle(6.4, *hinge), poly((hinge[0] - 3.2, low), (hinge[0] - 3.2, low - 7), (hinge[0] - 1, low - 7), (hinge[0] + 3.2, low))])
    knuckle = lambda x0, x1, f: prism(f, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)
    spots = [(-44, -26), (-8.5, 8.5), (26, 44)]
    gaps = [(-25.6, -8.9), (8.9, 25.6)]
    room_ = circle(7.4, *hinge)
    base = base - union([knuckle(a - 0.4, b + 0.4, room_) for a, b in gaps]) + union([knuckle(a, b, ear) for a, b in spots]) - pin_hole(2.05, 200, 0, *hinge)
    # The lid is drawn as it sits, then turned over to print face down.
    t = 2.4
    lid = bevel(face, high, 0.0, 0.6, z=low) - (block(89.6, 47.6, high - t, 0, -1.6, low - 0.01))
    ear2 = merge([circle(6.4, *hinge), poly((hinge[0] - 3.2, low), (hinge[0] + 3.2, low), (hinge[0] - 0.4, low + 7), (hinge[0] - 3.2, low + 7))])
    lid = lid - union([knuckle(a - 0.4, b + 0.4, room_) for a, b in spots]) + union([knuckle(a, b, ear2) for a, b in gaps]) - pin_hole(2.2, 200, 0, *hinge)
    lid = lid - side(poly((-8, low - 1), (8, low - 1), (6, low + 3), (-6, low + 3)), 4).at(y=-d / 2)
    label = merge([words("FILAMENT", 9, 0, 6, track=0.8), hazard(rect(74, 7, 0, -10), 7)])
    lid, ink = inlay(lid, label, low + high)
    flat = lambda f: f.flip(low + high)
    swing = lambda f, a: f.at(0, -hinge[0], -hinge[1]).at(rx=-a).at(0, *hinge)
    colours = ["#1E1F22", "#50555B", "#1B49C8", "#F7F7F4", "#DCE7EC"]
    cards = [(block(86, 38, 2.4, r=4).at(rx=90).at(0, -18 + 2.9 * k, 22), colours[k % 5]) for k in range(13)]
    scene = [(base, BLACK), (swing(lid, 108), BLACK), (swing(ink, 108), WHITE)] + cards + [(rod(1.75, 94).at(ry=90).at(-47, *hinge), "#1B49C8")]
    shut = [(base, BLACK), (lid, BLACK), (ink, WHITE)]
    return Plate([Part("base", base), Part("lid", flat(lid), ink=flat(ink))], pose(scene, 30, 44) + pose(shut, -36, -48), view=(-20, 40), ground=GROUND)


# ---------------------------------------------------------------- 119


@item(119, "Service tray", ROOM, PETG,
      "Twelve numbered wells keep the screws in the order they came out, and a magnet bay holds the ones that would roll away.",
      "Put screws from step one in well one, and so on. Glue a bar magnet into the slot underneath, or leave the bay as a tool rest.", needs="An 80 x 17 x 5 mm bar magnet, if you like", fits="196 x 132 x 16 mm", colour=GREY, look=LOOK)
def service_tray():
    w, d, h = 196.0, 132.0, 16.0
    body = bevel(cut_rect(w, d, (10,) * 4), h, 0.6, 1.2)
    marks = []
    for k, (x, y) in enumerate(grid(4, 3, 34, 35, -27, 6)):
        y = 12 - (k // 4) * 35 + 29
        well = cut_rect(31, 24, (3,) * 4, x, y)
        body = body - bevel(well, 40, foot=5.0, z=4)
        marks.append(words(str(k + 1), 5.4, x - 15, y - 16.6, align="left"))
    body = body - bevel(cut_rect(45, 96, (4,) * 4, 67, 5), 40, foot=2, z=7.4) - block(18, 81, 5.6, 67, 5, -0.01)
    body = body - bevel(rect(174, 9, 0, -56, 4.4), 40, foot=3, z=8)
    body, ink = inlay(body, merge(marks + [words("MAGNET", 5.4, 67, 58.2)]).intersection(rect(w - 4, d - 4)), h)
    screws = [(rod(3, 9).at(ry=90).at(x + dx, y + dy, 7.4, a), "metal") for x, y, dx, dy, a in ((-78, 41, -4, 1, 20), (-78, 41, 3, -2, 70), (-44, 41, -3, -2, 140), (-44, 41, 2, 3, 10), (-10, 41, -4, 0, 60), (-78, 6, -4, 1, 100))]
    pick = [(rod(5, 120).at(ry=90).at(-70, -56, 11), "metal"), (rod(8, 44).at(ry=90).at(-82, -56, 13.5), "#1B49C8")]
    steel = [(rod(3, 12).at(ry=90).at(60 + 7 * (k % 3), -20 + 11 * k, 9, 35 * k), "metal") for k in range(6)]
    return Plate([Part("tray", body, ink=ink)], [(body, GREY), (ink, WHITE)] + screws + pick + steel, view=(-18, 48), ground=GROUND)


# ---------------------------------------------------------------- 120


@item(120, "What's-loaded board", ROOM, PETG,
      "Shows at a glance what is in each nozzle and AMS slot. Slide the blue window to the material.",
      "Hang it on a screw by the printer, or lean it on the shelf.", needs="A screw, if you hang it", fits="190 x 128 mm", colour=GREY, look=LOOK)
def whats_loaded_board():
    w, d, t = 190.0, 132.0, 7.0
    rows, cols = ["MAIN", "AUX", "1", "2", "3", "4"], ["PLA", "PETG", "TPU", "ABS", "NONE"]
    body = bevel(cut_rect(w, d, (9,) * 4), t, 0.6, 1.0)
    x_of = lambda c: -44 + 29.0 * c
    y_of = lambda r: 36 - 17.6 * r
    marks = [words("WHAT'S LOADED", 7.4, -84, 56, align="left", track=0.8), hazard(rect(56, 7, 56, 56), 7)]
    floor = 2.8
    track_ = lambda low, high, z0, h, x0, x1: prism(poly((-low, 0), (low, 0), (high, h), (-high, h)), x1 - x0).at(rx=90, rz=90).at(x0, 0, z0)
    for r, name in enumerate(rows):
        body = body - track_(6.8, 4.9, floor, t - floor + 0.02, -62, 100).at(y=y_of(r))
        marks.append(words(name, 6, -84, y_of(r), align="left", wide=19))
    body, ink = inlay(body, merge(marks), t)
    low_marks = [words(name, 5.4, x_of(c), y_of(r), wide=17) for r in range(6) for c, name in enumerate(cols)]
    body, ink2 = inlay(body, merge(low_marks), floor)
    dents = merge([circle(1.6, x_of(c) + s * 11.2, y_of(r)) for r in range(6) for c in range(5) for s in (-1, 1)])
    body = body - prism(dents, 0.7, floor - 0.6)
    body = body - rod(4.4, 20, 18, 56, -1)
    ht = t - floor - 0.3
    slide = (track_(6.5, 4.6, 0, ht, -14, 14) + bevel(merge([rect(4.6, 9.0, s * 11.7, 0, 1.5) for s in (-1, 1)]), 2.6, 0, 0.5, z=ht - 0.01)) - prism(rect(18.4, 30), 20, -1)
    slide = slide + track_(6.5, 5.9, 0, 1.0, -14, 14) - prism(rect(18.4, 9.8), 20, -1)
    picks = [1, 0, 1, 1, 1, 4]
    scene = [(body, GREY), (ink, WHITE), (ink2, WHITE)] + [(slide.at(x_of(c), y_of(r), floor + 0.1), BLUE) for r, c in enumerate(picks)]
    return Plate([Part("board", body, ink=ink + ink2), Part("window", slide, n=6, colour=BLUE)], scene, view=(-10, 58), ground=GROUND)
