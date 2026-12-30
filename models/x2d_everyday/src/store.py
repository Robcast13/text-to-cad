"""Shelves and storage, 127 to 135: reeds, sunbursts and framed labels, like an old pharmacy's fittings."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403
from vials import deco, fan, plain

ROOM, LOOK = "Shelves and storage", "Apothecary"
GROUND = "#D5D0C4"


# ---------------------------------------------------------------- 127


@item(127, "Hollow book", ROOM, PETG,
      "Stands on a shelf like a clothbound book, with a compartment for cash, cards or spare keys inside. The pages are white PLA from the auxiliary nozzle.",
      "Press the pages onto the four pegs of the back cover with a little glue. The front cover swings on a length of filament.", needs="150 mm of 1.75 mm filament, a drop of glue",
      fits="Inside 134 x 88 x 23 mm; 158 x 118 x 34 mm closed", colour=BLUE, look=LOOK)
def hollow_book():
    tall, wide, thick, t = 158.0, 118.0, 34.0, 3.2
    page_h = thick - 2 * t - 0.4
    # Lying on its back cover: x is the book's height, y runs from the spine (front) to the page edges.
    back = bevel(rect(tall, wide, 0, 0, 2.5), t, 0.6, 0.5)
    spine_y = -wide / 2
    hinge = (spine_y + 3.4, thick - 3.4)
    spine = merge([rect(3.2, thick - 7.4, spine_y + 1.6, (thick - 7.4) / 2), circle(6.8, *hinge), poly((spine_y, thick - 12), (spine_y + 3.2, thick - 12), (spine_y + 6.8, thick - 3.4), (spine_y, thick - 3.4))])
    along = lambda f, x0, x1: prism(f, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)
    spans = [(-79, -52), (-25, 25), (52, 79)]
    gaps = [(-52, -25), (25, 52)]
    back = back + along(rect(3.2, thick - 11, spine_y + 1.6, (thick - 11) / 2), -79, 79) + union([along(spine, a, b) for a, b in spans]) - union([along(circle(7.8, *hinge), a - 0.35, b + 0.35) for a, b in gaps])
    back = back - pin_hole(2.05, 200, 0, *hinge)
    bands = union([along(rect(1.6, 100, spine_y, 0), x - 1.4, x + 1.4) for x in (-56, -50, 50, 56)])
    back = back - bands
    pegs = [(x, y) for x in (-71.6, 71.6) for y in (-45.6, 54.6)]
    back = back + union([bevel(circle(5.0, x, y), 4.4, 0, 0.8, z=t - 0.05) for x, y in pegs])
    cover = bevel(rect(tall, wide - 0.4, 0, 0.2, 2.5), t, 0.6, 0.5)
    # Printed face down; its hinge barrels stand on the inside.
    barrel_z = 3.4
    cover = cover - block(200, 7.4, 20, 0, spine_y + 3.5, -5) + union([along(merge([circle(6.8, hinge[0], barrel_z), poly((hinge[0], 0.0), (hinge[0] + 8, 0), (hinge[0] + 8, t), (hinge[0], 6.8 - 0.2)), rect(3.4, 3.4, hinge[0] + 1.7, 1.7)]), a, b) for a, b in gaps])
    cover = cover - pin_hole(2.2, 200, 0, hinge[0], barrel_z)
    flat = rect(tall - 12, wide - 21, 0, 4.5)
    art = merge([frame(flat, 0, 1.6), frame(flat, 3.0, 0.8), move(fan(60, (18, 34, 48), 12, 0.055, 7), -tall / 2 + 11, 4.5).intersection(flat.buffer(-5)),
                 move(fan(60, (18, 34, 48), 12, 0.055, 7), tall / 2 - 11, 4.5, 180).intersection(flat.buffer(-5))])
    title = aff.rotate(deco("SHORT STORIES", 9, 0, 0, wide=88), 90, origin=(0, 0))
    art = art.difference(rect(25, wide - 27, 0, 4.5)).union(frame(rect(22, wide - 31, 0, 4.5), 0, 0.8)).union(move(title, 0, 4.5))
    ink = prism(aff.scale(art, -1, 1, origin=(0, 0)), 0.6)
    cover = cover - ink
    # The pages: lines all round, and a compartment.
    leaf = rect(tall - 6, wide - 14.5, 0, 4.4, 1.5)
    pages = skin(leaf, [z for k in range(int(page_h / 1.6)) for z in (1.6 * k, 1.6 * k + 0.75, 1.6 * k + 0.8, 1.6 * k + 1.55)] + [page_h], lambda u, z: np.full(1, 0.0 if (z % 1.6) < 0.78 else -0.4), 400)
    pages = pages - pocket(rect(134, 88, 0, 3.2, 5), 40, 2.4, 0.8) - union([rod(5.4, 6, x, y, -1) for x, y in pegs])
    flip_ = lambda f: f.flip(0).at(z=barrel_z).at(0, -hinge[0], 0)
    swing = lambda f, a: flip_(f).at(rx=-a).at(0, *hinge)
    z = t + 2.5
    lying = [(block(85.6, 54, 0.9, 10, 17.5, z, 3), "#2B2D31"), (block(85.6, 54, 0.9, 18, 12, z + 0.95, 3), "#C9A44A"), (block(120, 26, 5, 0, -24, z, 1), "#8FAE8B"), (block(16, 26.4, 5.1, 0, -24, z), "#F3F5F7")]
    book = lambda a: [(back, BLUE), (pages.at(z=t + 0.1), WHITE), (swing(cover, -a), BLUE), (swing(ink, -a), WHITE)]
    opened = pose(book(112) + lying, -20, 60, 0, 180)
    closed = pose([(f.at(rz=180).at(ry=-90).at(z=tall / 2), r) for f, r in book(0)], 10, -70, 0, 14)
    return Plate([Part("back", back), Part("cover", cover, ink=ink, plate=2), Part("pages", pages, colour=WHITE)], opened + closed, view=(-24, 32), ground=GROUND)


# ---------------------------------------------------------------- 128


@item(128, "Reeded jar", ROOM, PETG,
      "Clear reeds below, a sunburst lid above. For cotton pads, hair ties, tea lights or loose change.",
      "Half a turn opens it.", fits="Inside 72 mm across and 66 mm deep; 88 mm across, 86 mm tall", colour=CLEAR, look=LOOK)
def reeded_jar():
    d, split, bore = 88.0, 62.0, 72.0
    body = reeds(circle(d), split, 48, 1.8, foot=1.0, top=0.4, low=4.0, high=split - 3)
    body = body + rod(78.4, 8.4, z=split - 0.1) + screw(80.6, 8.4, 3.6, 1.1, z=split - 0.05) - pocket(circle(bore), 99, 2.4, 1.2)
    lid_h = 18.0
    lid = reeds(circle(d), lid_h, 48, 1.8, foot=1.4, top=0.4, low=4.2, high=lid_h - 2)
    lid = lid - rod(74, 60, z=2.6) - screw(80.6, 9.6, 3.6, 1.1, grow=0.26, z=lid_h - 9.2) - cone(78.4, 82.0, 1.8, z=lid_h - 1.75) - cone(74, 78.4, 2.2, z=lid_h - 11.4)
    face = merge([rays(10, 36, 24, 0.5).difference(ring(46, 44)), circle(15), ring(79, 76)])
    ink = prism(face, 0.6)
    lid = lid - ink
    up = lambda f: f.flip(lid_h)
    pads = [(rod(56, 5.6, (k % 3) - 1, (k % 2) * 1.6, 2.6 + 5.8 * k), "#F6F4EF") for k in range(8)]
    lean = [(up(f).at(rx=62).at(0, 0, 41), r) for f, r in ((lid, BLACK), (ink, WHITE))]
    return Plate([Part("jar", body), Part("lid", lid, ink=ink, colour=BLACK)], pose([(body, CLEAR)] + pads, -44, 16) + pose(lean, 50, -34, 0, 12), view=(-16, 30), ground=GROUND)


# ---------------------------------------------------------------- 129


@item(129, "Stacking drawers", ROOM, PETG,
      "A deep drawer and a shallow one with six compartments, in shells that lock on top of each other. The pulls are white PLA from the auxiliary nozzle.",
      "Print the plate again for more. The shells stand on their backs to print, so they need no support.", fits="108 x 92 mm, 48 and 66 mm tall. Three or four high is steady", colour=BLUE, look=LOOK)
def stacking_drawers():
    w, d, wall = 108.0, 92.0, 2.4
    parts, scene, z = [], [], 0.0
    pull = bevel(circle(17), 4.4, 0.8, 0.8) + rod(8.0, 3, z=4.3) + rod(5.8, 4.2, z=7.2)
    for name, h, cells in (("deep", 66.0, 1), ("shallow", 48.0, 6)):
        # Drawn standing on its back: y up the bed is its height.
        outline = rect(w, h, 0, 0, 7)
        shell = reeds(outline, d, 66 if h > 60 else 60, 1.0, foot=0.6, top=0.6, low=9, high=d - 9) - prism(rect(w - 2 * wall - 1.6, h - 2 * wall - 1.6, 0, 0, 1.4), 200, wall)
        rail = lambda grow: merge([poly((x - 5 - grow, 0), (x + 5 + grow, 0), (x + 6.4 + grow, 1.8 + grow), (x - 6.4 - grow, 1.8 + grow)) for x in (-34, 34)])
        shell = shell + prism(move(rail(0), 0, h / 2 - 0.3), d - 6) - prism(move(rail(0.5), 0, -h / 2 - 0.01), 200, -1)
        iw, ih = w - 2 * wall - 2.4, h - 2 * wall - 2.4
        deep = d - wall - 6.8
        cell = lambda wide, long, x, y: pocket(rect(wide, long, x, y, 3), 90, 1.8, 1.2)
        holes = union([cell(30.4, deep / 2 - 0.7, x, 1.8 + s * (deep / 4 + 0.35)) for x in (-31.8, 0, 31.8) for s in (-1, 1)]) if cells == 6 else cell(iw - 3.2, deep, 0, 1.8)
        drawer = bevel(rect(iw, d - wall - 3.6, 0, 1.8, 3.4), ih - 4.0, 0.8, 0.4) - holes
        front = side(rounded(rect(w - 2 * wall - 2.4, ih, 0, ih / 2), 3.2), 3.2).at(y=-(d - wall - 3.6) / 2 + 1.8 + 1.6)
        sun_ = move(rays(13, 60, 22, 0.42, 8, 172), 0, ih * 0.30).intersection(rect(iw - 9, ih - 9, 0, ih / 2, 2)).difference(merge([sector(r, r + 1.8, 0, 180, 0, ih * 0.30) for r in (24, 36)]))
        front = front - side(sun_, 1.4).at(y=-(d - wall - 3.6) / 2 + 1.8)
        drawer = drawer + front - prism(circle(6.1), 20, -10).at(rx=90).at(0, -(d - wall - 3.6) / 2 + 1.8, ih * 0.30)
        parts += [Part(f"shell_{name}", shell), Part(f"drawer_{name}", drawer, colour=GREY)]
        up = lambda f: f.at(rx=90).at(0, d / 2, z + h / 2)
        out = 46.0 if cells == 6 else 0.0
        y0 = d / 2 - wall - 0.4 - ((d - wall - 3.6) / 2 + 1.8)
        there = [(drawer, GREY), (pull.at(rx=-90).at(0, -(d - wall - 3.6) / 2 + 1.8 - 7.3, ih * 0.30), WHITE)]
        if out:
            there += [(rod(16, 1.6).at(rx=70 - 9 * k, rz=30 * k).at(-37 + 5 * (k % 3), -20 + 6 * (k // 3), 13), "metal") for k in range(6)]
            there += [(block(22, 7, 8).at(rz=6 * k - 6).at(0, -27 + 9 * k, 2.2), ("#E0B13E", "#D9DDE1", "#B5483F")[k]) for k in range(3)]
            there += [(prism(ring(22, 17), 2.5).at(rx=12 * k).at(32, -21 + 4 * k, 4 + 4 * k), ("#C8372D", "#F3F5F7", "#3A3D42")[k]) for k in range(3)]
        scene += [(up(shell), BLUE)] + pose(there, 0, y0 - out, z + wall + 1.2)
        z += h
    parts.append(Part("pull", pull, n=2, colour=WHITE))
    return Plate(parts, scene, view=(-28, 24), ground=GROUND)


# ---------------------------------------------------------------- 130


@item(130, "Small bottle carousel", ROOM, PETG,
      "Two storeys of small bottles that turn at a touch: essential oils, hobby paints or nail polish.",
      "Set the wheel on its base. A ring under it runs in a groove, so nothing needs gluing.", fits="22 bottles to 25.5 mm wide; 172 mm across, 42 mm tall", colour=BLUE, look=LOOK)
def small_bottle_carousel():
    d, h, bore = 172.0, 24.0, 26.2
    outer, inner = [tuple(polar(69.0, 360 / 14 * k)) for k in range(14)], [tuple(polar(36.5, 360 / 7 * k + 12.86)) for k in range(7)]
    body = reeds(circle(d), h, 108, 1.4, foot=1.0, top=1.0, low=4.4, high=h - 3)
    storey = reeds(circle(108), 12, 72, 1.2, foot=0.0, top=0.8, low=1.0, high=9.6).at(z=h - 0.05)
    body, top = body + storey, h + 11.95
    for spots, low in ((outer, 4.6), (inner, 8.0), ([(0, 0)], 8.0)):
        body = body - union([pocket(circle(bore, x, y), 90, low, 0.8) for x, y in spots])
    body = body - prism(ring(2 * 58.0, 2 * 52.8), 2.0, -0.01)
    around_ = merge([circle(bore + 2.4, x, y) for x, y in inner + [(0, 0)]])
    body, ink = inlay(body, merge([rays(15.0, 50.6, 42, 0.42), ring(106, 103.4)]).difference(around_).intersection(circle(106)), top)
    base = bevel(circle(144), 5, 0.6, 0.6) - bevel(circle(92), 5, 0.6, 0.6) + prism(ring(2 * 57.5, 2 * 53.3), 2.0, 4.9) + bevel(ring(2 * 57.5, 2 * 53.3), 0.7, 0, 0.5, z=6.7)
    base = base - prism(rays(48, 51.4, 60, 0.5), 9, 4.2)

    def bottle(x, y, z, glass, cap):
        return [(rod(24.6, 38, x, y, z), glass), (cone(24.6, 15, 6, x, y, z + 38), glass), (rod(17, 15, x, y, z + 44), cap), (prism(ring(24.9, 24.5, x, y), 22, z + 8), "#F1EDE2")]
    glass, caps = ("#6B3F1D", "#24415E", "#6B3F1D", "#7A2E3A", "#2E5B46"), ("#1E1F22", "#F3F5F7", "#1E1F22", "#C9A44A")
    things = [f for k, (x, y) in enumerate(outer) if k % 6 != 4 for f in bottle(x, y, 4.7, glass[k % 5], caps[k % 4])]
    things += [f for k, (x, y) in enumerate(inner + [(0, 0)]) if k != 5 for f in bottle(x, y, 8.1, glass[(k + 2) % 5], caps[(k + 1) % 4])]
    return Plate([Part("carousel", body, ink=ink), Part("base", base, colour=BLACK)], [(base, BLACK)] + pose([(body, BLUE), (ink, WHITE)] + things, z=5.65), view=(-20, 34), ground=GROUND)


# ---------------------------------------------------------------- 131


@item(131, "Locking keepsake box", ROOM, PETG_STRONG,
      "A sturdy box with a hasp for a small padlock you already own. It keeps honest people out and lids shut in a bag.",
      "It is not child-proof: keep medicine and anything sharp out of children's reach as well.", needs="150 mm of 1.75 mm filament, a padlock with a shackle to 6 mm",
      fits="Inside 142 x 86 x 62 mm, with a lift-out tray", colour=BLACK, look=LOOK)
def locking_keepsake_box():
    w, d, low, high, wall = 152.0, 96.0, 46.0, 21.0, 4.0
    face = rect(w, d, 0, 0, 10)
    base = reeds(face, low, 100, 1.4, foot=1.0, top=0.0, low=4.4, high=low - 4) - pocket(rect(w - 2 * wall, d - 2 * wall, 0, 0, 6.5), 90, 3.0, 1.0)
    hinge = (d / 2 + 2.2, low)
    along = lambda f, x0, x1: prism(f, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)
    edges = np.linspace(-66, 66, 8)
    spans = [(a + 0.2, b - 0.2) for a, b in zip(edges[:-1], edges[1:])]
    lower = merge([circle(8.4, *hinge), poly((d / 2 - 3, low), (d / 2 - 3, low - 16), (d / 2 - 0.8, low - 16), (hinge[0] + 4.2, low - 1), (hinge[0], low))])
    upper = merge([circle(8.4, *hinge), poly((d / 2 - 3, low), (hinge[0], low), (hinge[0] + 4.2, low + 1), (d / 2 - 0.8, low + 16), (d / 2 - 3, low + 16))])
    room_ = circle(9.4, *hinge)
    base = base + union([along(lower, a, b) for a, b in spans[::2]]) - union([along(room_, a - 0.3, b + 0.3) for a, b in spans[1::2]]) - pin_hole(2.05, 200, 0, *hinge)
    lid = reeds(face, high, 100, 1.4, foot=1.4, top=0.0, low=4.4, high=high - 4)
    lid = lid.at(rx=180).at(z=low + high) - prism(rect(w - 2 * wall, d - 2 * wall, 0, 0, 6.5), high - 3.0, low - 0.01)
    lid = lid + union([along(upper, a, b) for a, b in spans[1::2]]) - union([along(room_, a - 0.3, b + 0.3) for a, b in spans[::2]]) - pin_hole(2.2, 200, 0, *hinge)
    # A lip inside the rim keeps a blade out of the gap.
    slim = rect(w - 2 * wall - 0.5, d - 2 * wall - 0.5, 0, 0, 6.3)
    lid = lid + (prism(slim.difference(slim.buffer(-1.8)), 5.6, low - 2.6) & prism(rect(300, 62, 0, -20), 100)) + (union([prism(slim.buffer(0.3).difference(slim.buffer(-q)), 5.8 - q, low + 0.4) for q in (0.3, 0.8, 1.3, 1.8)]) & prism(rect(300, 62, 0, -20), 100))
    # The hasp: two ears with a hole through both.
    ear = rounded(rect(30, 13, 0, -d / 2 - 5.0), 5)
    ear = merge([ear, rect(30, 6, 0, -d / 2)])
    hole = circle(7.2, 0, -d / 2 - 5.6)
    slope = loft([np.column_stack([np.array(q.exterior.coords)[:-1], np.full(len(q.exterior.coords) - 1, z)]) for q, z in ((rect(30, 4, 0, -d / 2 + 1.6), low - 17), (rect(30, 15, 0, -d / 2 - 3.9), low - 6), (rect(30, 15, 0, -d / 2 - 3.9), low))])
    base = base + slope - prism(hole, 40, low - 20)
    base = base - pocket(rect(w - 2 * wall, d - 2 * wall, 0, 0, 6.5), 90, 3.0, 1.0)
    # On the lid the ear hangs from the rim and prints from the bed up, since the lid prints face down.
    slope_lid = loft([np.column_stack([np.array(q.exterior.coords)[:-1], np.full(len(q.exterior.coords) - 1, z)]) for q, z in ((rect(30, 15, 0, -d / 2 - 3.9), low), (rect(30, 15, 0, -d / 2 - 3.9), low + 5), (rect(30, 4, 0, -d / 2 + 1.6), low + 16))])
    lid = lid + (slope_lid - prism(rect(w - 2 * wall, d - 2 * wall, 0, 0, 6.5), 60, low - 1)) - prism(hole, 40, low - 1)
    art = merge([frame(face, 5, 1.6), frame(face, 8.4, 0.8), move(fan(44, (14, 27), 12, 0.06, 5), 0, -26, 90).intersection(rect(w - 24, d - 24)), frame(rect(60, 13, 0, -d / 2 + 0), 0, 0)])
    art = art.difference(shapely.box(-90, -90, 90, -26.0).intersection(rect(58, 200)))
    lid, ink = inlay(lid, merge([art, plain("PRIVATE", 6, 0, -33.4)]), low + high)
    flat = lambda f: f.flip(low + high)
    swing = lambda f, a: f.at(0, -hinge[0], -hinge[1]).at(rx=-a).at(0, *hinge)
    tw, td = w - 2 * wall - 1.4, d - 2 * wall - 1.4
    cells = [rect(66, 82, -36, 0, 5), rect(67, 39.8, 34.5, -21.1, 5), rect(67, 39.8, 34.5, 21.1, 5)]
    tray = bevel(rect(tw, td, 0, 0, 6), 22, 0.8, 0.6) - union([pocket(c, 60, 1.8, 1.2) for c in cells]) - union([bevel(circle(17, s * tw / 2, 0), 40, z=12) for s in (-1, 1)])
    z = 5.0
    things = [(rod(38, 9, -40, 14, z), "metal"), (rod(34, 0.6, -40, 14, z + 9), "#14213D"), (prism(ring(58, 52), 9).at(-38, -10, z), "#8A5A3B")]
    things += [(prism(ring(22, 18), 3).at(rx=20 * k).at(20 + 13 * k, 21, z + 1 + 4.2 * k), ("#D9A62E", "#C9CED4", "#D9A62E")[k]) for k in range(3)] + [(block(56, 28, 9, 34, -21, z, 2), "#7A2E3A")]
    shut = [(base, BLACK), (lid, BLACK), (ink, WHITE)]
    opened = [(base, BLACK), (swing(lid, 104), BLACK), (swing(ink, 104), WHITE), (tray.at(z=3.1), BLUE)] + things
    return Plate([Part("base", base), Part("lid", flat(lid), ink=flat(ink), plate=2), Part("tray", tray, colour=BLUE)], pose(opened, 40, 74) + pose(shut, -46, -66), view=(-20, 38), ground=GROUND)


# ---------------------------------------------------------------- 132


@item(132, "Stock board", ROOM, PETG,
      "Shows how many you have left: coffee filters, batteries, razor blades. Write the name on the white strip and slide the window to the number.",
      "Pencil on the white strips rubs off. Hang it on a screw or lean it on the shelf.", needs="A screw, if you hang it", fits="Six rows, 0 to 10; 206 x 132 mm", colour=BLUE, look=LOOK)
def stock_board():
    w, d, t, floor = 206.0, 136.0, 7.0, 2.8
    body = bevel(rect(w, d, 0, 0, 10), t, 0.6, 1.0)
    y_of, x_of = lambda r: 33 - 17.6 * r, lambda c: -26 + 12.0 * c
    track_ = lambda low, high, z0, h, x0, x1: prism(poly((-low, 0), (low, 0), (high, h), (-high, h)), x1 - x0).at(rx=90, rz=90).at(x0, 0, z0)
    for r in range(6):
        body = body - track_(6.8, 4.9, floor, t - floor + 0.02, -35.4, 120).at(y=y_of(r))
    strips = merge([rect(56, 11, -68, y_of(r), 1.5) for r in range(6)] + [frame(rect(59.2, 14.2, -68, y_of(r), 3), 0, 0.8) for r in range(6)])
    head = merge([deco("STOCK", 9, -40, 54.6, align="right"), move(fan(30, (10, 19), 12, 0.055, 4), 62, 47.4, 90), rect(60, 0.8, 0, 54.6)]).intersection(rect(w - 8, d - 8))
    body, ink = inlay(body, merge([strips, head]).difference(circle(8, 0, 54.6)), t)
    numbers = merge([letters(str(c), "barlow-condensed-700", 5.6, x_of(c), y_of(r), track=0.1) for r in range(6) for c in range(11)])
    body, ink2 = inlay(body, numbers, floor)
    body = body - rod(4.4, 20, 0, 54.6, -1)
    ht = t - floor - 0.3
    slide = track_(6.5, 4.6, 0, ht, -7.6, 7.6) + bevel(merge([rect(2.6, 9.2, s * 6.3, 0, 1) for s in (-1, 1)]), 2.4, 0, 0.4, z=ht - 0.01) - prism(rect(9.6, 9.8), 20, -1)
    slide = slide - prism(rect(9.6, 30), 20, 1.0)
    picks = [7, 4, 10, 2, 0, 5]
    scene = [(body, BLUE), (ink, WHITE), (ink2, WHITE)] + [(slide.at(x_of(c), y_of(r), floor + 0.1), BLACK) for r, c in enumerate(picks)]
    return Plate([Part("board", body, ink=ink + ink2), Part("window", slide, n=6, colour=BLACK)], scene, view=(-10, 58), ground=GROUND)


# ---------------------------------------------------------------- 133


@item(133, "Battery chute", ROOM, PETG,
      "Full batteries go in at the top and roll down to you. AA on one side, AAA on the other.",
      "Drop them in lying across. Take from the front, refill from the back.", fits="Ten AA and fourteen AAA; 158 x 107 x 52 mm", colour=BLUE, look=LOOK)
def battery_chute():
    long, wall = 158.0, 2.4
    lanes = [(-24.2, 52.0, 14.5, 50.5), (27.2, 46.0, 10.5, 44.5)]  # middle, room, and the battery
    wide = 52.0 + 46.0 + 3 * wall + 0.6
    slope = math.tan(math.radians(9))
    floor = lambda x: 5.0 + (x + long / 2) * slope
    profile = poly((-79, 0), (79, 0), (79, floor(79) + 17), (70, floor(70) + 20), (-40, floor(-40) + 20), (-58, floor(-58) + 8), (-79, floor(-79) + 12))
    trough = poly((-75.5, 90), (-75.5, floor(-75.5) + 2.0), (-73, floor(-73)), (76, floor(76)), (76, 90))
    body = side(rounded(profile, 3.0, 6), wide)
    for y, room, _, _ in lanes:
        body = body - side(trough, room).at(y=y) - side(poly((-90, floor(-79) + 5), (-70, floor(-79) + 5), (-60, 60), (-90, 60)), 26).at(y=y)
    cheek = rounded(profile, 3.0, 6).buffer(-3.0)
    art = move(rays(10, 190, 40, 0.42, 0, 90), -79, 2).intersection(cheek).difference(merge([sector(r, r + 2.2, 0, 90, -79, 2) for r in (40, 72, 104, 136)]))
    art = merge([p for p in shapely.get_parts(art) if p.buffer(-0.4).area > 1])
    for y in (-wide / 2, wide / 2):
        body = body - side(art, 1.4).at(y=y)

    def cell(x, y, d, l, c):
        lying = lambda f: f.at(rx=90).at(x, y + l / 2, floor(x) + d / 2 / math.cos(math.radians(9)) + 0.05)
        return [(lying(rod(d, l * 0.72)), c), (lying(rod(d, l * 0.24, z=l * 0.72)), "#C9A44A"), (lying(rod(d * 0.38, l * 0.04, z=l * 0.96)), "metal")]
    things = []
    for y, room, dia, l in lanes:
        n = 8 if dia > 12 else 9
        things += [f for k in range(n) for f in cell(-75.5 + dia / 2 + 0.6 + (dia + 0.2) * k, y, dia, l, "#1E1F22" if dia > 12 else "#50555B")]
    return Plate([Part("chute", body)], [(body, BLUE)] + things, view=(-52, 36), ground=GROUND)


# ---------------------------------------------------------------- 134


@item(134, "Coin roll towers", ROOM, PETG,
      "Four towers for quarters, dimes, nickels and pennies. Each one is as tall as a bank roll, so full to the brim means ready to wrap.",
      "Drop coins in from the top. Tip a full tower into its paper wrapper.", fits="US coins: 40 quarters, 50 dimes, 40 nickels, 50 pennies; 128 x 56 x 85 mm", colour=GREY, look=LOOK)
def coin_roll_towers():
    kinds = (("25", 25.3, 40 * 1.75, 24.26, 1.75), ("10", 18.9, 50 * 1.35, 17.91, 1.35), ("5", 22.2, 40 * 1.95, 21.21, 1.95), ("1", 20.1, 50 * 1.52, 19.05, 1.52))
    floor, thick = 6.0, 2.6
    w = sum(k[1] + 2 * thick + 2.0 for k in kinds) + 8
    base = bevel(rect(w, 56, 0, 0, 9), floor, 0.8, 1.0)
    body, x, marks, things = base, -w / 2 + 5, [], []
    lines = []
    for name, bore, roll, d, t in kinds:
        out = bore + 2 * thick
        x += out / 2
        y = 26 - 0.6 - out / 2
        tower = reeds(circle(out), roll + 0.6, 26, 0.9, foot=0.0, top=0.6, low=1.2, high=roll - 1.4).at(x, y, floor - 0.05)
        slot_ = merge([rect(bore * 0.46, 40, x, y - 20)])
        body = body + tower
        lines.append(prism(merge([circle(bore, x, y), slot_.intersection(shapely.box(-99, y - out / 2 - 0.4, 99, y))]), 99, floor - 0.6))
        marks += [plain(name, 7.4, x, -19.2)]
        full = {"25": 26, "10": 41, "5": 17, "1": 33}[name]
        hue = "#B87333" if name == "1" else "metal"
        things += [(rod(d, t - 0.12, x + 0.25 * math.sin(k * 2.1), y + 0.25 * math.cos(k * 1.7), floor - 0.5 + t * k), hue) for k in range(full)]
        x += out / 2 + 2
    body = body - union(lines)
    body, ink = inlay(body, merge(marks + [rect(w - 14, 0.9, 0, -25.0), rect(w - 14, 0.9, 0, -13.4)]), floor)
    return Plate([Part("towers", body, ink=ink)], [(body, GREY), (ink, WHITE)] + things, view=(-22, 28), ground=GROUND)


# ---------------------------------------------------------------- 135


@item(135, "Slim card wallet", ROOM, PETG_STRONG,
      "Six cards behind a sunburst. Push the notch with your thumb and they fan out.",
      "Slide the face on until it clicks. A springy tongue in the back keeps two cards as tight as six.", fits="Two to six cards; 62 x 95 x 10 mm", colour=BLACK, look=LOOK)
def slim_card_wallet():
    # x runs along the card; the mouth is at +x. The case prints on its back, the face on its face.
    long, wide, tall, floor, wall = 94.6, 62.0, 9.8, 1.6, 2.9
    room_w = 55.0
    outline = rect(long, wide, 0, 0, 5)
    x_in = -long / 2 + wall
    face_t = 2.0
    body = bevel(outline, tall, 0.6, 0.6)
    body = body - prism(shapely.box(x_in, -room_w / 2, 99, room_w / 2), 99, floor)
    groove = lambda g: poly((-(room_w / 2 + 1.7 + g), 0), (room_w / 2 + 1.7 + g, 0), (room_w / 2 - 0.1 + g, face_t + g * 0.4), (-(room_w / 2 - 0.1 + g), face_t + g * 0.4))
    run = lambda f, x0, x1: prism(f, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)
    body = body - run(groove(0.2), x_in - 1.7, 99).at(z=tall - face_t) - prism(shapely.box(x_in - 1.0, -room_w / 2, 99, room_w / 2), 9, tall - face_t)
    # The tongue: cut free on three sides, its tip raised.
    body = body - prism(merge([rect(47.2, 1.2, -8, s * 8.6) for s in (-1, 1)] + [rect(1.2, 18.4, 15.6, 0)]), 9, -1)
    body = body + loft([np.column_stack([np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1], np.full(4, z)]) for q, z in ((shapely.box(4, -7.4, 14.6, 7.4), floor - 0.3), (shapely.box(4, -7.4, 14.6, 7.4), floor), (shapely.box(8.6, -7.0, 13.4, 7.0), floor + 1.5))])
    notch = circle(25, long / 2 + 3, 0)
    body = body - prism(notch, 9, -1)
    # Drawn face down: wide at the inside, narrow at the outside.
    face = run(poly((-(room_w / 2 - 0.1), 0), (room_w / 2 - 0.1, 0), (room_w / 2 + 1.7, face_t), (-(room_w / 2 + 1.7), face_t)), x_in - 1.5, long / 2)
    push = circle(21, long / 2 - 12, 0)
    plan = shapely.box(x_in, -room_w / 2, long / 2, room_w / 2)
    art = move(rays(16, 90, 30, 0.44), long / 2 - 12, 0).intersection(plan.buffer(-3.4)).difference(merge([ring(2 * r + 1.4, 2 * r, long / 2 - 12, 0) for r in (34, 54)]))
    art = merge([art, ring(28, 25, long / 2 - 12, 0).intersection(plan.buffer(-3.4)), frame(plan.buffer(-1.2), 0, 1.0)])
    art = merge([p for p in shapely.get_parts(art) if p.buffer(-0.25).area > 0.4])
    slot_ = rounded(merge([push, shapely.box(long / 2 - 12, -7, long / 2 + 20, 7)]), 1.2, 1.2)
    art = art.difference(slot_.buffer(1.4))
    ink = prism(aff.scale(art, 1, -1, origin=(0, 0)), 0.6)
    face = face - prism(slot_, 9, -1) - ink
    # Two bumps on the face's far end snap into the case's side walls.
    dent = lambda g: union([cone(0.4 + 2 * g, 2.6 + 2 * g, 1.1, long / 2 - 6, s * (room_w / 2 + 1.3), 0) for s in (-1, 1)])
    face = face + dent(0).at(z=face_t - 1.1)
    body = body - dent(0.15).at(rx=180).at(z=tall - 0.85)
    shut = lambda f: f.at(rx=180).at(z=tall + 0.02)
    cards = [(block(85.6, 54, 0.76, x_in + 43.3 + out, 0, floor + 1.6 + 0.8 * k, 3.2), c) for k, (c, out) in enumerate((("#C9A44A", 0), ("#F3F5F7", 0), ("#7A2E3A", 22), ("#2E5B46", 11), ("#24415E", 0)))]
    whole = [(body, BLACK), (shut(face), BLACK), (shut(ink), WHITE)]
    turned = [(body, BLACK), (shut(face), BLACK), (shut(ink), WHITE)]
    return Plate([Part("case", body), Part("face", face, ink=ink, plate=2)], pose(whole + cards, -30, 40, 0, 20) + pose(turned, 18, -44, 0, 8), view=(-14, 46), ground=GROUND)
