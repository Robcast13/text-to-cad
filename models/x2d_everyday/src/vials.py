"""Vials and syringes, 121 to 126: reeds all the way round, stepped rings, sunbursts and framed labels.

Storage only. The syringe cases are for unused syringes with their caps on; used ones go in a sharps bin."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, DECO, PLAIN = "Vials and syringes", "Apothecary", "limelight-400", "josefin-sans-700"
GROUND = "#D5D0C4"
W3, W10, W30 = 17.6, 23.4, 28.0  # pockets: the common vials and a little over
CAPS = ("#C8CDD2", "#3F6FB5", "#B5483F", "#E0B13E")


def deco(text, cap, x=0.0, y=0.0, **more):
    return letters(text, DECO, cap, x, y, **{"track": 0.5, **more})


def plain(text, cap, x=0.0, y=0.0, **more):
    return letters(text, PLAIN, cap, x, y, **{"track": 0.4, **more})


def fan(reach, bands=(12.4, 27.0), step=12, half=0.047, r0=4.2):
    """A half sunburst opening towards +x, crossed by thin arcs."""
    a = np.radians(np.arange(-90 + step / 2, 90, step))
    wedges = merge([poly((r0 * math.cos(q - 0.035), r0 * math.sin(q - 0.035)), (r0 * math.cos(q + 0.035), r0 * math.sin(q + 0.035)),
                         (reach * math.cos(q + half), reach * math.sin(q + half)), (reach * math.cos(q - half), reach * math.sin(q - half))) for q in a])
    for r in bands:
        wedges = wedges.difference(sector(r, r + 0.8, -90, 90))
    return merge([wedges, circle(2 * r0 + 0.2)])


def scales(face, r=7.0, width=0.8):
    """Fish-scale arcs, row over row."""
    x0, y0, x1, y1 = face.bounds
    out = shapely.Polygon()
    rows = int((y1 - y0) / (r * 0.5)) + 3
    for j in range(rows, -1, -1):
        for i in range(-1, int((x1 - x0) / (2 * r)) + 2):
            x, y = x0 + (2 * i + (j % 2)) * r, y0 - r + j * r * 0.5
            whole = circle(2 * r, x, y)
            arcs = merge([ring(2 * r, 2 * r - 2 * width, x, y), ring(r * 1.1, r * 1.1 - 2 * width, x, y)])
            out = out.difference(whole).union(arcs)
    return out.intersection(face)


# ---------------------------------------------------------------- 121 and 122


def slide_case(bed, axis_ribs, words, art, right=146.0, wide=30.0, room=14.4, axis=7.2, reeds_=None, upper=None):
    """A slim case that lies flat: a reeded tray, and a lid that slides in a dovetail and clicks. x runs along what it holds.
    `bed` is the outline cut out for it; `axis_ribs` are (x0, x1, groove width) saddles. `upper` is a wider
    outline cut from a height up, for a tray that lies on top."""
    left, floor, lid_t = -7.0, 2.0, 2.8
    ledge, tall, middle, half = floor + room, floor + room + lid_t, (left + right) / 2, wide / 2
    outline = rect(right - left, wide, middle, 0, 10)
    reeds_ = reeds_ or int(outline.length / 4.5)
    count, low, high = reeds_ * 20, 3.2, tall - 4.6

    def dress(u, z):
        fade = np.clip(min(z - low, high - z) / 1.2, 0, 1)
        return -(0.55 - z if z < 0.55 else 0) - (1.2 - reed(u, reeds_, 1.2)) * fade - (0.5 - (tall - z) if z > tall - 0.5 else 0)

    body = skin(outline, steps((0, 0.55, 0.55), (0.55, low, 3), (low, low + 1.2, 0.4), (low + 1.2, high - 1.2, 40), (high - 1.2, high, 0.4), (high, tall - 0.5, 3), (tall - 0.5, tall, 0.5)), dress, count)
    body = body - pocket(bed, 60, floor, 0.8)
    if upper:
        body = body - prism(upper[0], 60, upper[1])
    for x0, x1, d in axis_ribs:
        groove = merge([circle(d), rect(d, 60, 0, 30)])
        y0, y1 = bed.intersection(rect(x1 - x0, 90, (x0 + x1) / 2, 0)).bounds[1::2]
        body = body + (block(x1 - x0, y1 - y0 + 1, room, (x0 + x1) / 2, 0, floor - 0.01) - prism(groove, 90).at(rx=90, rz=90).at(x0 - 10, 0, floor + axis))
    wedge = lambda lo, hi, x0, x1, z0, h: prism(poly((-lo, 0), (lo, 0), (hi, h), (-hi, h)), x1 - x0).at(rx=90, rz=90).at(x0, 0, z0)
    lo, hi, slack = half - 2.5, half - 3.9, 0.2
    body = body - wedge(lo + slack, hi + slack, -3.4 - slack, right + 60, ledge, lid_t + 0.01)
    lid = wedge(lo, hi, -3.4, right + 60, ledge + 0.25, lid_t - 0.25) & skin(outline, [ledge, tall - 0.5, tall], lambda u, z: np.zeros(1) - (0.5 if z == tall else 0), count)
    click = right - 16

    def bump(low_, high_, way, long=3.0):
        def lens(q):
            x = np.linspace(-long, long, 25)
            edge = np.column_stack([click + x, q - 0.45 + 0.45 * np.cos(np.pi / 2 * x / long)])
            return (np.vstack([edge, [[click + long, q - 1.4], [click - long, q - 1.4]]]) * (1, way))[::-way]
        return loft([np.column_stack([lens(q), np.full(27, z)]) for q, z in ((low_, ledge + 0.25), (high_, tall))])

    for way in (-1, 1):
        lid = lid - block(30, 0.85, 20, click - 3, way * (hi - 1.3), ledge) + bump(lo + 0.45, hi + 0.45, way)
        body = body - bump(lo + 0.7, hi + 0.7, way, 3.3)
    strip = shapely.box(-3.4, -hi, right - 0.5, hi).intersection(outline.buffer(-0.5))
    border, inner = frame(strip, 2.3, 0.8), strip.buffer(-4.1)
    name = deco(words, 7.2, middle + 1.5, 0, track=0.6)
    plate = rect(max(39, name.bounds[2] - name.bounds[0] + 10), 13.4, middle + 1.5, 0)
    face = merge([art(inner).difference(plate.buffer(1.2, join_style="mitre")), border, frame(plate, 0, 0.8), name]).buffer(-0.02)
    turned = lambda f: f.flip(tall)
    ink = turned(prism(face, 0.6, tall - 0.6))
    lid = turned(lid) - ink
    return body, lid, ink, tall, middle, floor + axis


def art_scales(inner):
    return scales(inner, 6.8)


WINGS, PITCH, END = 101.5, 15.5, 139.0  # one capped 1 ml, 100 unit syringe, measured from the tip of its cap


def one_syringe(units=0, colour="#E8772E"):
    """A capped 1 ml insulin syringe lying along x, its plunger drawn to `units`."""
    out = 16.75 + 0.575 * units
    bits = [(rod(6.8, 42), colour), (rod(8.7, 4, z=40), colour), (rod(6.6, 59, z=43), "glass"), (rod(4.4, 40, z=46), "#F4F4F2"),
            (prism(rect(8, 19.2, r=3.5), 1.6, WINGS), "#F2F4F5"), (rod(4.6, out, z=103), "#F4F4F2"), (rod(11.5, 1.6, z=103 + out - 1.6), "#F4F4F2")]
    return [(f.at(ry=90), role) for f, role in bits]


def syringe_beds(rows):
    """Channels for syringes lying head to tail, so the wings of one pass the slim cap of the next.
    Returns the outline, the saddles that hold each barrel, and where each one lies: (y, turned round)."""
    one = merge([shapely.box(-2.2, -4.3, 40, 4.3), shapely.box(36, -5.1, 98, 5.1), shapely.box(97, -4.6, 142, 4.6), shapely.box(100.4, -10.2, 104.8, 10.2), shapely.box(104, -6.7, 141.4, 6.7)])
    lie_ = [((k - (rows - 1) / 2) * PITCH, bool(k % 2)) for k in range(rows)]
    beds = [move(aff.scale(one, -1, 1, origin=(END / 2, 0)) if back else one, 0, y) for y, back in lie_]
    reach = (rows - 1) / 2 * PITCH + 5.1
    trench = rect(28, 2 * reach, END / 2, 0, 4)  # room for fingertips round every barrel
    return rounded(merge(beds + [trench]), 1.4, 0.8), lie_


def saddles(lie_, floor, room, axis):
    """Low ridges across each channel that carry the barrel and the cap."""
    out = None
    for y, back in lie_:
        for x0, x1, d in ((10, 16, 7.6), (90, 97, 7.4)):
            x0, x1 = (END - x1, END - x0) if back else (x0, x1)
            rib = block(x1 - x0, 11.2, axis, (x0 + x1) / 2, y, floor - 0.01) - prism(merge([circle(d), rect(d, 30, 0, 15)]), 40).at(rx=90, rz=90).at(x0 - 10, y, floor + axis)
            out = rib if out is None else out + rib
    return out


def art_sunrise(inner):
    """A sun in the middle, its rays running out to the edges."""
    x, y = (inner.bounds[0] + inner.bounds[2]) / 2, (inner.bounds[1] + inner.bounds[3]) / 2
    beams = move(rays(27, 110, 36, 0.46), x, y)
    for r in (40, 58):
        beams = beams.difference(ring(2 * r + 1.0, 2 * r - 1.0, x, y))
    return beams.intersection(inner)


@item(121, "Flat case for six 1 ml syringes", ROOM, PETG,
      "Six capped 1 ml, 100 unit syringes side by side in one slim layer. They lie head to tail, so the case is narrower than six in a row.",
      "Lay each syringe in with its wings in the cross slot, then slide the lid home until it clicks. Nothing touches a plunger. For unused, capped syringes.",
      fits="Syringes empty or drawn back as far as 30 units; 153 x 108 x 19 mm", colour=BLUE, look=LOOK)
def flat_case_for_six_1_ml_syringes():
    bed, lie_ = syringe_beds(6)
    body, lid, ink, tall, middle, axis = slide_case(bed, [], "1 ML", art_sunrise, wide=108.0)
    body = body + saddles(lie_, 2.0, 14.4, 7.2)
    lid_up, ink_up = lid.flip(tall), ink.flip(tall)
    load = [q for k, (y, back) in enumerate(lie_) for q in pose(pose(one_syringe(10 if k % 3 else 0), END if back else 0, 0, 0, 180 if back else 0), 0, y, axis)]
    scene = pose([(body, BLUE), (lid_up, BLUE), (ink_up, WHITE)], -middle, -66) + pose([(body, BLUE), (lid_up.at(104), BLUE), (ink_up.at(104), WHITE)] + load, -middle - 26, 58)
    return Plate([Part("case", body), Part("lid", lid, ink=ink, plate=2)], scene, view=(-16, 48), ground=GROUND)


@item(122, "Two-deck case for six 1 ml syringes", ROOM, PETG,
      "Three capped 1 ml, 100 unit syringes below and three in a lift-out tray above, in a case that slips into a bag like a pencil box.",
      "Fill the bottom, drop the tray in, fill that and slide the lid home until it clicks. For unused, capped syringes.",
      fits="Syringes empty or drawn back as far as 30 units; 153 x 62 x 32 mm", colour=BLACK, look=LOOK)
def two_deck_case_for_six_1_ml_syringes():
    bed, lie_ = syringe_beds(3)
    deck, room = 13.4, 27.4
    shelf = rounded(bed.buffer(2.0).union(rect(146.4, 53.6, END / 2, 0, 5)).intersection(rect(146.4, 53.6, END / 2, 0, 5)), 1)
    body, lid, ink, tall, middle, axis = slide_case(bed, [], "1 ML", art_scales, wide=62.0, room=room, upper=(shelf, 2.0 + deck))
    body = body + saddles(lie_, 2.0, deck, 7.2)
    face = shelf.buffer(-0.35)
    tray = bevel(face, 13.6, 0.5, 0.4) - pocket(bed, 40, 1.6, 0.8) - union([bevel(circle(17, x, 0), 40, z=1.6) for x in (face.bounds[0] - 2, face.bounds[2] + 2)])
    tray = tray + saddles(lie_, 1.6, 12.0, 6.4)
    lid_up, ink_up = lid.flip(tall), ink.flip(tall)
    load = lambda z: [q for k, (y, back) in enumerate(lie_) for q in pose(pose(one_syringe(10 * (k % 2)), END if back else 0, 0, 0, 180 if back else 0), 0, y, z)]
    scene = pose([(body, BLACK), (lid_up, BLACK), (ink_up, WHITE)], -middle, -74) + pose([(body, BLACK)] + load(axis), -middle - 10, 72)
    scene += pose([(tray, BLUE)] + load(1.6 + 6.4), -middle - 10, 0, 0, 0)
    return Plate([Part("case", body), Part("lid", lid, ink=ink, plate=2), Part("tray", tray, colour=BLUE)], scene, view=(-16, 46), ground=GROUND)


# ---------------------------------------------------------------- 123


@item(123, "Dark fridge box", ROOM, PETG,
      "Keeps light off light-sensitive vials: solid black walls, a lipped lid, a bay for a desiccant sachet and three labels to write dates on.",
      "Write on the white panels in pencil and rub it out for the next batch.", fits="15 of 3 ml, 3 of 10 ml, a sachet and a small tray; 134 x 106 x 66 mm", colour=BLACK, look=LOOK)
def dark_fridge_box():
    w, d, low = 134.0, 106.0, 44.0
    face = rect(w, d, 0, 0, 12)
    body = reeds(face, low, 100, 1.4, foot=0.8, top=0.4, low=3.6, high=low - 3.4)
    body = body + prism(rect(w - 6.0, d - 6.0, 0, 0, 9.4), 7, low - 0.05)
    body = body - prism(rect(w - 9.6, d - 9.6, 0, 0, 7.6), 60, 26)
    three, ten = grid(5, 3, 19.4, 20.2, -13.8, 18.6), grid(3, 1, 26.0, 1, -23.6, -35)
    body = body - union([pocket(circle(W3, x, y), 90, 11.6, 0.6) for x, y in three]) - union([pocket(circle(W10, x, y), 90, 2.4, 0.6) for x, y in ten])
    body = body - pocket(rect(26, 58, 48.6, 18.6, 4), 90, 2.4, 0.8) - pocket(rect(44, 23.4, 39.4, -35, 4), 90, 2.4, 0.8)
    lid_h = 21.0
    lid = reeds(face, lid_h, 100, 1.4, foot=1.2, top=0.4, low=4.0, high=lid_h - 3) - prism(rect(w - 5.5, d - 5.5, 0, 0, 9.6), 60, lid_h - 7.6) - prism(rect(w - 9.6, d - 9.6, 0, 0, 7.6), 60, 2.4)
    panels = merge([rect(34, 26, x, -17, 2) for x in (-38, 0, 38)])
    borders = merge([frame(rect(37.6, 29.6, x, -17, 3.4), 0, 0.8).buffer(0) for x in (-38, 0, 38)])
    title = merge([move(fan(21, (8, 14), 15, 0.06, 3), 0, 7, 90), plain("OPENED", 5, -40, 8.6), plain("MIXED", 5, 40, 8.6)])
    ink = prism(aff.scale(merge([panels, borders, title, frame(face.buffer(-1.2), 2.4, 0.8)]), -1, 1, origin=(0, 0)), 0.6)
    lid = lid - ink
    up = lambda f: f.flip(lid_h)
    things = [f for k, (x, y) in enumerate(three) for f in vial(3, x, y, 11.7, CAPS[k % 4])] + [f for k, (x, y) in enumerate(ten) for f in vial(10, x, y, 2.5, CAPS[(k + 1) % 4])]
    things += [(block(4, 50, 30, 48, 18, 3, 1.5), "#F3F5F7")]
    scene = pose([(body, BLACK)] + things, -10, 40) + pose([(up(lid), BLACK), (up(ink), WHITE)], 20, -84)
    return Plate([Part("box", body), Part("lid", lid, ink=ink)], scene, view=(-16, 44), ground="#E3E8EB")


# ---------------------------------------------------------------- 124


@item(124, "Date dial stands", ROOM, PETG,
      "Stand a vial in the cup and turn two rings to the day and month you opened it. No tiny writing on a wet label.",
      "Stack the day ring, the month ring and the cup; the cup's stem clicks through both. Cups for all three vial sizes, in three colours for three kinds.",
      fits="3, 10 and 30 ml vials; 78 mm across", colour=GREY, look=LOOK)
def date_dial_stands():
    base_d, month_d, t = 78.0, 54.0, 4.0
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    knurl = lambda face, h, n: dressed(face, h, lambda u: reed(u, n, 1.0), n * 14, 0.8, foot=0.5, top=0.5, low=0.6, high=h - 0.6)
    days = merge([aff.rotate(letters(str(k + 1), "barlow-condensed-700", 5.0, 0, 33.4, track=0.1), -360 / 31 * k, origin=(0, 0)) for k in range(31)])
    base = knurl(circle(base_d), t, 62) - rod(12.6, 20, z=-1) - cone(18.4, 15.6, 1.4, z=-0.01) - cone(15.6, 12.6, 1.5, z=1.35)
    base, base_ink = inlay(base, days, t)
    names = merge([aff.rotate(letters(m, "barlow-condensed-700", 5.0, 0, 20.4, track=0.1), -30 * k, origin=(0, 0)) for k, m in enumerate(months)])
    tab = poly((-3.2, 25), (3.2, 25), (0, 30.4))  # points at the day
    month = bevel(merge([circle(month_d), tab]), t, 0.4, 0.5) - rod(12.6, 20, z=-1)
    month, month_ink = inlay(month, names, t)
    parts, scene = [Part("day_ring", base, n=3, ink=base_ink), Part("month_ring", month, n=3, ink=month_ink, colour=BLACK)], []
    for k, (ml, bore, colour) in enumerate(((3, W3, BLUE), (10, W10, BLACK), (30, W30, GREY))):
        od = bore + 4.4
        cup = reeds(circle(od), 14, int(od * math.pi / 4.4), 0.9, foot=0.4, top=0.6, low=2.2, high=11.8) - pocket(circle(bore), 60, 2.4, 0.6) - rod(9.0, 9, z=-1)
        pointer = bevel(poly((-2.6, od / 2 - 1.4), (2.6, od / 2 - 1.4), (0, 17.4)), 2.4, 0.3, 0.3) if od / 2 < 15.4 else None
        cup = cup + pointer if pointer is not None else cup + bevel(poly((-2.2, od / 2 - 1.4), (2.2, od / 2 - 1.4), (0, od / 2 + 1.6)), 2.4, 0.3, 0.3)
        pin = cone(17.4, 14.8, 1.3) + rod(11.9, 2 * t - 1.4, z=1.25) + rod(8.8, 2.4, z=2 * t - 0.2)
        parts.append(Part(f"cup_{ml}_ml", cup, colour=colour))
        x = (k - 1) * 88
        a, b = -360 / 31 * (4, 17, 26)[k], -30 * (10, 0, 6)[k]
        stack = [(base.at(rz=0), GREY), (base_ink, WHITE)] + pose([(month, BLACK), (month_ink, WHITE)], z=t + 0.05, rz=a)
        stack += pose([(cup, colour)], z=2 * t + 0.2, rz=a + b) + vial(ml, 0, 0, 2 * t + 2.7, CAPS[k])
        scene += pose(stack, x, -abs(k - 1) * 10 + 10 * (k == 1)) + pose([(pin.at(z=0.25), BLACK)], x, -abs(k - 1) * 10 + 10 * (k == 1))
    parts.append(Part("pin", pin, n=3, colour=BLACK))
    return Plate(parts, scene, view=(-8, 46), ground=GROUND)


# ---------------------------------------------------------------- 125


def feeder(w, h, d, slot, art, n_reeds):
    """A magazine lying on its back: what it holds drops to a slot at the bottom of the front. Its clear front slides in from the top.
    Drawn as printed: x across, y from the bottom (-) to the top, z from the back to the front."""
    wall = 3.4
    outline = rect(w, h, 0, 0, 6)
    body = reeds(outline, d, n_reeds, 1.2, foot=0.8, top=0.8, low=3.4, high=d - 6.4)
    bay = shapely.box(-w / 2 + wall, -h / 2 + wall, w / 2 - wall, h / 2 + 20)
    body = body - prism(bay, 99, 2.4)
    t = 2.2
    groove = lambda grow: prism(poly((-(w / 2 - wall + 1.5 + grow), 0), (w / 2 - wall + 1.5 + grow, 0), (w / 2 - wall - 0.5 + grow, t + grow), (-(w / 2 - wall - 0.5 + grow), t + grow)), h, 0).at(rx=90)
    cut = groove(0.22).at(0, h + (-h / 2 + slot), d - t - 0.95)
    body = body - cut - prism(shapely.box(-(w / 2 - wall - 0.5), -h / 2 + wall, w / 2 - wall - 0.5, h), 9, d - t - 1.2)
    body = body - prism(circle(27, 0, -h / 2 + 1), 99, 8)
    panel_h = h - slot - 0.4
    panel = prism(poly((-(w / 2 - wall + 1.5), 0), (w / 2 - wall + 1.5, 0), (w / 2 - wall - 0.5, t), (-(w / 2 - wall - 0.5), t)), panel_h, -panel_h / 2).at(rx=90)
    panel = panel - prism(art(rect(w - 2 * wall - 6, panel_h - 6)), 5, t - 0.7)
    return body, panel, panel_h, t


@item(125, "Alcohol pad dispenser", ROOM, PETG,
      "Drop a box of pads in the top and pull them out one at a time at the bottom. The clear front shows how many are left.",
      "Slide the front in from the top. Stick it to a cabinet wall with foam tape or stand it up.", fits="About 70 pads, 55 x 47 mm; 66 x 128 x 56 mm", colour=BLUE, look=LOOK)
def alcohol_pad_dispenser():
    w, h, d, slot = 66.0, 128.0, 57.0, 9.0
    sun = lambda f: merge([move(rays(10, 150, 26, 0.42, 0, 180), 0, f.bounds[1] - 3).intersection(f).difference(merge([sector(r, r + 2, 0, 180, 0, f.bounds[1] - 3) for r in (30, 54, 78)]))])
    body, panel, panel_h, t = feeder(w, h, d, slot, sun, 88)
    up = lambda f: f.at(rx=90).at(z=h / 2)
    front = up(panel.at(0, h / 2 - panel_h / 2 - 0.2, d - t - 0.95))
    pads = [(block(55, 47, 1.0, 0, -26.4, 3.8 + 1.35 * k), "#F3F5F7" if k % 2 else "#DDE6EE") for k in range(56)]
    scene = [(up(body), BLUE), (front, CLEAR)] + pads
    scene += [(block(55, 47, 1.0, 0, 0, 0).at(12, -98, 0.2, 14), "#F3F5F7")]
    return Plate([Part("tower", body), Part("front", panel, colour=CLEAR)], scene, view=(-28, 24), ground=GROUND)
