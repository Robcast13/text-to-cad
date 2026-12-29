"""Models 49-60: the kitchen. `cad run src/kitchen.py` opens them.

Printed plastic keeps food residue between its layers: nothing here holds bare food for long.
"""

import math

import build123d as bd

from lib.catalog import PETG, PETG_STRONG, PLA, PLA_FAST, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Kitchen"


def octagon(flats):
    return bd.RegularPolygon(flats / 2, 8, major_radius=False, rotation=22.5)


def along_x(face, length):
    return bd.extrude(bd.Plane.YZ * face, length / 2, both=True)


@item(49, "Slide-on bag clips, set of 3", GROUP, PETG,
      "Close chip, coffee, rice and freezer bags along the whole width. No spring to break.",
      "Fold the bag once round the rod, then slide the sleeve on from the side.", fits="Two bags to 110 mm wide at the fold, one to 165 mm")
def bag_clips():
    def pair(length):
        sleeve = along_x(outline([(-7, 0), (7, 0), (7, 8.4), (4.4, 11), (-4.4, 11), (-7, 8.4)]), length)
        sleeve = finish(sleeve, 0.4)
        sleeve = sleeve - bd.Pos(0, 0, 1.6 + 4.1) * along_x(octagon(8.2), length + 2) - block(length + 2, 4.0, 10, 0, 0, 6)
        # A flared mouth finds the rod.
        for s in (-1, 1):
            sleeve = sleeve - bd.Pos(s * (length / 2 + 0.01), 0, 5.7) * bd.Rot(0, -90 * s, 0) * bd.extrude(bd.Rot(0, 0, 0) * octagon(10.6), 3, taper=22)
        stick = bd.Pos(0, 0, 3.4) * along_x(octagon(6.8), length + 4)
        grip = at(length / 2 + 6) * slab(12, 16, 6.8, 3, foot=0.5, top=0.5)
        return one(sleeve), one(stick + grip)

    small, rod_small = pair(112)
    big, rod_big = pair(168)
    scene = [(small, "body"), (at(28, 0, 2.3) * rod_small, "alt"), (at(20, 34) * big, "body"), (at(48, 34, 2.3) * rod_big, "alt")]
    return Plate([Part("sleeve_small", small, 2), Part("rod_small", rod_small, 2), Part("sleeve_big", big), Part("rod_big", rod_big)], scene, view=(-30, 34))


@item(50, "Grocery bag handles, pair", GROUP, PETG_STRONG,
      "Carry four or five bags in one hand without the straps cutting your fingers.",
      "Drop the straps over the tip onto the lower bar.", fits="About 10 kg (22 lb) per handle")
def bag_handles():
    points = [(-60, -14), (60, -14), (60, 18), (46, 18), (46, 4), (-42, 4), (-42, 40), (60, 40), (60, 64), (-60, 64)]
    body = profile(points, 18, corners={0: 14, 1: 10, 2: 6.5, 3: 6.5, 4: 6, 5: 8, 6: 8, 7: 11, 8: 11, 9: 16}, edge=2.4)
    stand = bd.Rot(90, 0, 0) * body
    return Plate([Part("handle", body, 2)], [(stand, "body"), (at(18, 46) * stand, "alt")], view=(-32, 16))


def grip_hole(wide, narrow, h, teeth, bite):
    """A tapered, toothed hole that bites on a ribbed cap: wide at the bed."""
    points = []
    for k in range(2 * teeth):
        a = math.pi * k / teeth
        r = wide / 2 if k % 2 == 0 else wide / 2 - bite
        points.append((r * math.cos(a), r * math.sin(a)))
    slope = math.degrees(math.atan((wide - narrow) / 2 / h))
    return bd.Pos(0, 0, -0.01) * bd.extrude(outline(points), h + 0.02, taper=slope)


@item(51, "Bottle and jug opener", GROUP, PETG_STRONG,
      "Two toothed cones that grip any water, soda, milk or juice cap, with a long handle that does the work.",
      "Press it down over the cap and turn. The thin tongue lifts drink-can tabs.", fits="Caps 27-33 mm and 36-43 mm")
def cap_opener():
    h = 15
    a, b = bd.Pos(-40, 0) * bd.Circle(31), bd.Pos(42, 0) * bd.Circle(25)
    face = bd.make_hull(a.edges() + b.edges())
    body = finish(bd.extrude(face, h), 1.0, 1.0)
    body = body - bd.Pos(-40, 0, 0) * grip_hole(44.5, 36.5, h, 26, 1.1) - bd.Pos(42, 0, 0) * grip_hole(34.5, 27, h, 22, 1.0)
    tongue = bd.extrude(bd.Plane.XZ * outline([(60, 0), (84, 0), (84, 1.2), (72, 4.5), (60, 9)]), 7.5, both=True)
    body = body + tongue
    body = body - bd.Pos(42, 0, 0) * grip_hole(34.5, 27, h, 22, 1.0)
    return Plate([Part("opener", one(body))], view=(-30, 40))


@item(52, "Draining sponge holder", GROUP, PETG,
      "The sponge stands on ribs above a sloping floor, so it dries and the water runs out at the front. Room for a brush behind it.",
      "Set it at the sink with the slots over the edge.", fits="Sponges up to 118 x 40 mm and one dish brush")
def sponge_holder():
    w, d, h, wall = 126, 92, 50, 2.4
    body = slab(w, d, h, 8)
    room = pocket(w - 2 * wall, d - 2 * wall, 100, 5.6, z=2)
    floor = along_x(outline([(-60, 2.4), (60, 9.4), (60, 120), (-60, 120)]), 200)
    body = body - (room & floor)
    # The front half comes down, so a hand gets in.
    body = body - along_x(outline([(-60, 22), (-14, 22), (14, h), (14, 90), (-60, 90)]), 200)
    # Ribs carry the sponge level at z=12.
    for x in range(-2, 3):
        body = body + block(3, d - 2, 10, x * 22, 0, 2)
    body = body + block(w - 2, 2.4, 32, 0, 12, 2)
    for x in range(-2, 2):
        body = body - block(7, 30, 9, 11 + x * 22, 12, 9)
    for x in range(-2, 2):
        slot = 11 + x * 22
        body = body - pocket(9, 20, 40, 0.0, slot, -d / 2, 3.2)
    body = one(body)
    sponge = bd.Pos(0, -17, 12.2 + 35) * bd.Box(110, 24, 70)
    return Plate([Part("holder", body)], [(body, "body"), (sponge, "ghost")], view=(-32, 26))


@item(53, "Clean or dirty dishwasher sign", GROUP, TWO,
      "Ends the question for good. Flip it when the machine is done.",
      "Glue a magnet in each hole, level with both faces: it then holds either way round.",
      needs="Two colours of PLA, two 10 x 3 mm disc magnets, a drop of superglue", fits="Any steel door")
def dishwasher_sign():
    w, d, t = 124, 44, 3.0
    base = slab(w, d, t, 9, foot=0) - rod(10.2, 10, -w / 2 + 11, 0, -1) - rod(10.2, 10, w / 2 - 11, 0, -1)
    body, ink = two_faces(base, t, "CLEAN", "DIRTY", 26, 78)
    magnets = lambda pose: [(pose * rod(10, t, s * (w / 2 - 11), 0, 0), "metal") for s in (-1, 1)]
    up, back = bd.Rot(90, 0, 0), bd.Pos(0, 20, 52) * bd.Rot(90, 0, 0) * bd.Pos(0, 0, t) * bd.Rot(0, 180, 0)
    scene = [(up * body, "body"), (up * ink, "ink")] + magnets(up) + [(back * body, "body"), (back * ink, "ink")] + magnets(back)
    return Plate([Part("sign", body, 1, ink)], scene, view=(-14, 8))


@item(54, "Kitchen conversion card", GROUP, TWO,
      "Cups to tablespoons, ounces and millilitres, oven heat in both scales, and what a cup of flour weighs.",
      "Hang it by the hole or stick it inside a cabinet door with a magnet.", needs="Two colours of PLA", fits="104 x 150 mm")
def conversion_card():
    w, d, t = 104, 150, 2.4
    lines, rules = [("MEASURES", 9.5, -46, 65, "left")], [(0, 57.5, 92, 1.0)]
    columns = ((-46, "left"), (-3, "right"), (21, "right"), (46, "right"))
    rows = [("CUP", "TBSP", "FL OZ", "ML"), ("1", "16", "8", "237"), ("3/4", "12", "6", "177"), ("2/3", "10.7", "5.3", "158"),
            ("1/2", "8", "4", "118"), ("1/3", "5.3", "2.7", "79"), ("1/4", "4", "2", "59"), ("1/8", "2", "1", "30")]
    y = 51.5
    for k, row in enumerate(rows):
        for word, (x, align) in zip(row, columns):
            lines.append((word, 5.4 if k == 0 else 7.0, x, y, align))
        y -= 7.9
    lines.append(("1 TBSP = 3 TSP = 15 ML", 6.0, -46, y, "left"))
    rules.append((0, y - 6.2, 92, 1.0))
    y -= 13
    lines.append(("OVEN", 5.4, -46, y, "left"))
    lines.append(("ONE CUP", 5.4, 14, y, "left"))
    y -= 8
    heat = [("300 F", "150 C"), ("325 F", "165 C"), ("350 F", "175 C"), ("375 F", "190 C"), ("400 F", "205 C"), ("425 F", "220 C")]
    for f, c in heat:
        lines += [(f, 6.0, -46, y, "left"), (c, 6.0, 1, y, "right")]
        y -= 6.8
    y = y + 6.8 * len(heat)
    for name, grams in (("FLOUR", "120"), ("SUGAR", "200"), ("BUTTER", "227"), ("MILK", "240")):
        lines += [(name, 5.2, 14, y, "left"), (grams, 5.2, 46, y, "right")]
        y -= 6.8
    lines.append(("GRAMS", 4.6, 46, y, "right"))
    body, ink = card(w, d, t, lines, rules, hole=(44, 66, 5))
    return Plate([Part("card", body, 1, ink)], [(read(body, t), "body"), (read(ink, t), "ink")], view=(-12, 6))


@item(55, "Safe cooking temperatures card", GROUP, TWO,
      "The USDA's safe inside temperatures for meat, poultry, fish, eggs and leftovers, next to the stove.",
      "Hang it by the hole or stick it up with a magnet.", needs="Two colours of PLA", fits="104 x 134 mm; figures from the USDA's safe minimum temperature chart")
def temperature_card():
    w, d, t = 104, 134, 2.4
    lines, rules = [("COOKED?", 11, -46, 56, "left")], [(0, 47.5, 92, 1.0)]
    lines += [("F", 5.6, 27, 42, "right"), ("C", 5.6, 46, 42, "right")]
    rows = [("CHICKEN, TURKEY", "165", "74"), ("GROUND MEAT", "160", "71"), ("STEAK, CHOPS *", "145", "63"), ("ROASTS *", "145", "63"),
            ("RAW HAM *", "145", "63"), ("FISH", "145", "63"), ("EGG DISHES", "160", "71"), ("LEFTOVERS", "165", "74")]
    y = 33
    for name, f, c in rows:
        lines += [(name, 5.6, -46, y, "left"), (f, 7.4, 29, y, "right"), (c, 7.4, 46, y, "right")]
        y -= 10.2
    rules.append((0, y + 4, 92, 1.0))
    lines.append(("* THEN REST IT 3 MINUTES", 5.0, -46, y - 3.2, "left"))
    body, ink = card(w, d, t, lines, rules, hole=(44, 58, 5))
    return Plate([Part("card", body, 1, ink)], [(read(body, t), "body"), (read(ink, t), "ink")], view=(-12, 6))


@item(56, "Tray and cutting board rack", GROUP, PLA_STRONG,
      "Stands baking trays, boards, lids and pans on edge in a cabinet. Four dividers go in any of five slots.",
      "Press the dividers into the base at the spacing you need.", fits="Base 224 x 122 mm, dividers 108 mm tall", infill=15)
def board_rack():
    w, d, t, base_h = 224, 122, 6.0, 12
    base = slab(w, d, base_h, 8, top=1.0)
    slots = [-92, -46, 0, 46, 92]
    for x in slots:
        base = base - pocket(t + 2 * SNUG, 98 + 2 * SNUG, 20, 0.6, x, 0, 2.4)
    for x in (-69, -23, 23, 69):
        base = base - pocket(26, 88, 40, 6, x, 0, -1)
    outer = outline([(-49, 0), (49, 0), (49, 9.6), (56, 9.6), (56, 118), (-56, 118), (-56, 9.6), (-49, 9.6)], corners={4: 30, 5: 30, 3: 2, 6: 2})
    inner = outline([(-42, 24), (42, 24), (42, 104), (-42, 104)], corners={0: 8, 1: 8, 2: 18, 3: 18})
    divider = finish(bd.extrude(outer - inner, t), FOOT, FOOT)
    base, divider = one(base), one(divider)
    pose = lambda x: bd.Pos(x - t / 2, 0, 2.4) * bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0) * divider
    scene = [(base, "body")] + [(pose(x), "alt") for x in (-92, -46, 0, 92)]
    scene.append((bd.Pos(46, 0, 12 + 85) * bd.Box(12, 240, 170), "ghost"))
    return Plate([Part("base", base), Part("divider", divider, 4, plate=2)], scene, view=(-50, 24))


@item(57, "Flat-pack spice steps", GROUP, PLA_STRONG,
      "Two raised steps so you can read the jars at the back. Comes apart flat.",
      "Set both sides over the crossbar, then press the boards onto their tabs.", fits="228 mm wide, 104 mm deep; jars up to 50 mm across", infill=15)
def spice_steps():
    t, board = 7.0, 5.0
    side = outline([(0, 0), (104, 0), (104, 75), (90, 75), (90, 75 + board), (66, 75 + board), (66, 75), (52, 75), (52, 35), (38, 35), (38, 35 + board), (14, 35 + board), (14, 35), (0, 35)],
                   corners={0: 2, 1: 2})
    side = side - outline([(12, 8), (54, 8), (54, 26), (12, 26)], r=5) - outline([(64, 26), (92, 26), (92, 64), (64, 64)], r=6)
    side = side - bd.Pos(72, 6) * bd.Rectangle(t + 2 * SNUG, 12.6)
    side = one(finish(bd.extrude(side, t), FOOT, FOOT))
    top = slab(228, 52, board, 4, foot=0.6, top=0.4)
    for x in (-80, 80):
        top = top - pocket(t + 2 * SNUG, 24 + 2 * SNUG, 20, 0.3, x, 0, -1)
    bar = outline([(-104, 0), (104, 0), (104, 24), (-104, 24)], r=3)
    for x in (-80, 80):
        bar = bar - bd.Pos(x, 18.2) * bd.Rectangle(t + 2 * SNUG, 12.6)
    bar = one(finish(bd.extrude(bar, t), FOOT, FOOT))
    stand = bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0)
    scene = [(bd.Pos(x - t / 2, 0, 0) * stand * side, "alt") for x in (-80, 80)]
    scene += [(bd.Pos(0, 72 + t / 2, 0) * bd.Rot(90, 0, 0) * bar, "alt"), (at(0, 26, 35) * top, "body"), (at(0, 78, 75) * top, "body")]
    jar = lambda x, y, z: (rod(44, 70, x, y, z) + rod(40, 14, x, y, z + 70), "ghost")
    scene += [jar(x, 26, 40) for x in (-84, -36, 12)] + [jar(x, 78, 80) for x in (-84, -36, 12, 60)]
    return Plate([Part("board", top, 2), Part("bar", bar), Part("side", side, 2)], scene, view=(-28, 22))


@item(58, "Tea and packet organizer", GROUP, PLA_FAST,
      "Six open cells for tea bags, sauce packets, sweetener, bouillon and yeast.", fits="Cells 72 x 78 x 46 mm")
def packet_box():
    cw, cd, h, wall = 72, 78, 48, 1.3
    w, d = 3 * cw + 4 * wall, 2 * cd + 3 * wall
    body = slab(w, d, h, 5)
    for x, y in grid(3, 2, cw + wall, cd + wall):
        body = body - pocket(cw, cd, 80, 3.6, x, y, 1.4, floor=0.8)
    # A dip in the front of each row for a finger.
    for x, y in grid(3, 2, cw + wall, cd + wall):
        dip = outline([(-22, h + 1), (-12, 20), (12, 20), (22, h + 1)], corners={1: 7, 2: 7})
        body = body - bd.Pos(x, y - cd / 2 - wall / 2, 0) * bd.extrude(bd.Plane.XZ * dip, 1.6 if y > 0 else 3, both=True)
    body = one(body)
    tea = [(at(x, y - 20 + 9 * k, 1.6) * bd.Rot(-8, 0, 0) * block(62, 4, 58, 0, 0, 0), "ghost") for x, y in grid(3, 2, cw + wall, cd + wall)[3:5] for k in range(4)]
    return Plate([Part("box", body)], [(body, "body")] + tea, view=(-28, 38))


@item(59, "Nesting funnels, set of 3", GROUP, PETG,
      "For spices, dry goods, soap refills and bottles. They stack into one another.",
      "They print rim down, which is why they come out smooth and need no support.", fits="Rims 112, 82 and 54 mm; spouts 16, 11 and 7 mm outside")
def funnels():
    def funnel(rim, spout, tail, wall):
        r, s = rim / 2, spout / 2
        slope = (r - s) * 1.04
        band = 5.0
        tip = s - tail * 0.06
        outer = [(r, 0), (r, band), (s, band + slope), (tip, band + slope + tail)]
        inner = [(tip - wall, band + slope + tail), (s - wall, band + slope - wall * 0.4), (r - wall, band - wall * 0.4), (r - wall, 0)]
        body = bd.revolve(bd.Plane.XZ * outline(outer + inner), bd.Axis.Z)
        # The spout's end is cut at a slant, so it does not seal against a bottle's floor.
        top = band + slope + tail
        body = body - bd.Pos(0, 0, top + 6.5) * bd.Rot(28, 0, 0) * bd.Box(60, 60, 14 - 0.2)
        tab = at(r + 7) * slab(24, 18, 2.4, 8, foot=0) - rod(6, 9, r + 10, 0, -1)
        body = body + (tab - rod(2 * r - 1, 9, 0, 0, -1))
        return one(body)

    sizes = [(112, 16, 26, 1.3), (82, 11, 22, 1.3), (54, 7.4, 18, 1.0)]
    parts = [Part(name, funnel(*s)) for name, s in zip(("large", "medium", "small"), sizes)]
    scene, x = [], 0
    for part in parts:
        box = part.shape.bounding_box()
        scene.append((bd.Pos(x, 0, box.max.Z) * bd.Rot(180, 0, 0) * part.shape, "body"))
        x += box.max.X + 38
    return Plate(parts, scene, view=(-25, 20))


@item(60, "Coasters with caddy", GROUP, PETG,
      "Four coasters with grooves that hold the drips, and a holder that keeps them together. PETG, so a hot mug does not soften them.",
      fits="Mugs and glasses up to 84 mm across the base")
def coasters():
    coaster = disc(94, 4.6, 0.5, 0.6) - bd.Pos(0, 0, 3.0) * bd.extrude(bd.Circle(43), 5)
    for k in range(3):
        r = 12 + 11 * k
        coaster = coaster - bd.Pos(0, 0, 2.0) * bd.extrude(bd.Circle(r + 2.5) - bd.Circle(r - 2.5), 4)
    caddy = disc(103, 27, 0.6, 0.8) - rod(95.6, 40, 0, 0, 2.4)
    for turn in (0, 90):
        caddy = caddy - bd.Rot(0, 0, turn) * bd.extrude(bd.Plane.XZ * outline([(-17, 40), (-17, 14), (-9, 6), (9, 6), (17, 14), (17, 40)], corners={2: 3, 3: 3}), 80, both=True)
    caddy = caddy - rod(52, 9, 0, 0, -1)
    coaster, caddy = one(coaster), one(caddy)
    scene = [(caddy, "body")] + [(at(0, 0, 2.5 + 4.7 * k) * coaster, "alt") for k in range(3)] + [(at(112, -20) * coaster, "alt")]
    return Plate([Part("coaster", coaster, 4, plate=1), Part("caddy", caddy, plate=2)], scene, view=(-30, 34))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
