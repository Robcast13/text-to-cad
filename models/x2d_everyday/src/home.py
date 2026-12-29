"""Models 70-83: around the house, plants and pets. `cad run src/home.py` opens them."""

import math

import build123d as bd

from lib.catalog import AUX, PETG, PETG_STRONG, PLA, PLA_FAST, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Home & plants"


def along_x(face, length):
    return bd.extrude(bd.Plane.YZ * face, length / 2, both=True)


def upright(shape):
    """Something printed on its back, hung on a wall facing the viewer."""
    return bd.Rot(90, 0, 0) * shape


@item(70, "Key and leash rail", GROUP, PLA_STRONG,
      "A wall rail with five hooks that slide in wherever you want them. Add more hooks any time.",
      "Screw the rail to the wall, open side up, and drop the hooks in from the end.",
      needs="2 wood screws, #8 or 4 mm, with wall plugs or into a stud", fits="Rail 220 mm; each hook holds about 2 kg")
def key_rail():
    # A dovetail groove along the rail; the hook's back is the same dovetail, printed on its side.
    long, tall, t = 220, 34, 12
    rail = slab(long, tall, t, 5, top=1.0)
    groove = outline([(-6.2, t - 7.2), (6.2, t - 7.2), (6.2, t - 6.4), (3.4 - 0.001, t - 3.6), (3.4 - 0.001, t + 1), (-3.4, t + 1), (-3.4, t - 3.6), (-6.2, t - 6.4)])
    cut = bd.Pos(8, 0, 0) * along_x(groove, long)
    rail = rail - cut
    for x in (-62, 62):
        rail = rail - rod(4.6, 40, x, 0, -1) - cone(4.6, 9.4, 2.4, x, 0, t - 7.2 - 2.39)
        rail = rail - rod(9.6, 20, x, 0, t - 7.21)
    g = SLIDE
    key = [(-6.2 + g, 0.2), (6.2 - g, 0.2), (6.2 - g, 0.8 + 0.1), (3.4 - g, 3.6 + 0.1), (3.4 - g, 7.2 + 0.5)]
    # Outline in (up the wall, out of the wall).
    hook = outline(key + [(8, 7.7), (8, 12), (-9, 12), (-15, 16), (-15, 25), (-9, 29), (-2, 29), (-2, 34), (-12, 34), (-20.5, 27), (-20.5, 14), (-11, 7.7), (-3.4 + g, 7.7), (-3.4 + g, 3.7), (-6.2 + g, 0.9)],
                   corners={7: 3, 8: 3, 9: 3, 10: 3, 11: 1.8, 12: 1.8, 13: 5, 14: 5})
    hook = one(finish(bd.extrude(hook, 13), 0.4, 0.4))
    wall = bd.Pos(0, 3, -8) * bd.Box(280, 6, 120)
    # outline x -> up, outline y -> out toward the viewer, extrusion -> along the rail
    pose = lambda x: bd.Pos(x - 6.5, -(t - 7.2), 0) * bd.Rot(0, 0, 0) * bd.Location(bd.Plane((0, 0, 0), x_dir=(0, 0, 1), z_dir=(1, 0, 0))) * hook
    scene = [(upright(rail), "body"), (wall, "ghost")] + [(pose(x), "alt") for x in (-88, -38, 0, 38, 88)]
    return Plate([Part("rail", rail), Part("hook", hook, 5)], scene, view=(-30, 22))


@item(71, "Strong wall hooks, pair", GROUP, PETG_STRONG,
      "For a backpack, a coat, a helmet or a bike light. Printed on their side, so the load bends the layers and cannot split them.",
      needs="2 wood screws each, #8 or 4 mm, into a stud or good wall plugs", fits="75 mm reach, 24 mm wide")
def wall_hooks():
    # (out of the wall, up the wall)
    points = [(0, -62), (0, 48), (7, 48), (7, 2), (34, -8), (52, -4), (62, 18), (71, 15), (66, -14), (48, -30), (24, -36), (7, -62)]
    body = profile(points, 24, corners={1: 2, 2: 3, 3: 12, 4: 16, 5: 12, 6: 4, 7: 4, 8: 12, 9: 14, 10: 20, 11: 3, 0: 2}, edge=1.2)
    for y in (32, -46):
        reach = 7 if y > 0 else 11
        cutter = rod(4.6, 60, 0, 0, -5) + cone(4.6, 9.4, 2.4, 0, 0, 7 - 2.4) + rod(9.6, 80, 0, 0, 7 - 0.001)
        body = body - bd.Pos(0, y, 12) * bd.Rot(0, 90, 0) * cutter
    body = one(body)
    pose = bd.Location(bd.Plane((0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
    wall = bd.Pos(34, 3, -10) * bd.Box(190, 6, 170)
    return Plate([Part("hook", body, 2)], [(pose * body, "body"), (at(60) * pose * body, "body"), (wall, "ghost")], view=(-48, 20))


@item(72, "Remote and glasses holder", GROUP, PLA,
      "Three remotes, a phone and a pair of glasses in one low block, leaning back so you can read the buttons.",
      fits="Remotes to 52 x 26 mm; one cell 68 x 40 mm for glasses")
def remote_holder():
    w, d, h, wall = 190, 92, 62, 2.0
    body = slab(w, d, h, 12)
    body = body - along_x(outline([(-60, 40), (60, 66), (60, 90), (-60, 90)]), 300)
    front = 40
    cell = (w - 2 * wall - 2 * wall) / 3
    for k in range(3):
        body = body - pocket(cell, d - 3 * wall - front, 90, 6, -w / 2 + wall + cell / 2 + k * (cell + wall), d / 2 - wall - (d - 3 * wall - front) / 2, 2.0, floor=1.0)
    for x, wide in ((-w / 2 + wall + 34, 68), (w / 2 - wall - (w - 3 * wall - 68) / 2, w - 3 * wall - 68)):
        body = body - pocket(wide, front, 90, 10, x, -d / 2 + wall + front / 2, 2.0, floor=1.0)
    body = one(body)
    remotes = [(bd.Pos(x, 23, 3) * bd.Rot(-6, 0, 0) * slab(46, 18, 150 - 14 * k, 6, foot=0), "ghost") for k, x in enumerate((-62, 0, 62))]
    return Plate([Part("holder", body)], [(body, "body")] + remotes, view=(-28, 28))


@item(73, "Door wedges, pair", GROUP, PETG_STRONG,
      "Hold a door open anywhere, with ridges that bite the door and a hole to hang them by.",
      "Stick a scrap of rubber or non-slip mat under it on a very smooth floor.", fits="Gaps from 4 to 26 mm", infill=15)
def wedges():
    face = outline([(0, 0), (120, 0), (120, 26), (104, 26), (0, 3)], corners={2: 4, 3: 8, 4: 1.2})
    slope = math.degrees(math.atan2(23, 104))
    for k in range(10):
        x = 14 + 8.5 * k
        face = face - bd.Pos(x, 3 + 23 * x / 104) * bd.Rot(0, 0, 45 + slope) * bd.Rectangle(1.9, 1.9)
    for k in range(13):
        face = face - bd.Pos(8 + 8.5 * k, 0) * bd.Rot(0, 0, 45) * bd.Rectangle(1.7, 1.7)
    face = face - bd.Pos(108, 13) * bd.Circle(4.6)
    body = one(finish(bd.extrude(face, 34), FOOT, FOOT))
    pose = bd.Pos(0, 17, 0) * bd.Rot(90, 0, 0)
    return Plate([Part("wedge", body, 2)], [(pose * body, "body"), (at(26, 62) * pose * body, "alt")], view=(-125, 24))


@item(74, "Small bottle and vial tray", GROUP, PLA,
      "Keeps droppers, sample bottles, nail polish and small vials upright in a fridge or a cabinet, sorted by size.",
      fits="Holes 17.5, 24.5 and 32 mm: twelve small, eight medium, six large")
def bottle_tray():
    w, d, h = 216, 120, 20
    body = slab(w, d, h, 8, round_top=1.4)
    rows = [(17.4, 12, 17.6, 44), (24.5, 8, 26.2, 17), (32.0, 6, 35.0, -19)]
    for dia, count, step, y in rows:
        for k in range(count):
            x = (k - (count - 1) / 2) * step
            body = body - rod(dia, 90, x, y, 2.4) - cone(dia, dia + 1.6, 0.8, x, y, h - 0.79)
    body = body - pocket(w - 16, 15, 90, 4, 0, -d / 2 + 14.5, 2.4, floor=1)
    body = one(body)
    vials = [(rod(16.4, 30, (k - 5.5) * 17.6, 44, 2.5) + rod(12, 9, (k - 5.5) * 17.6, 44, 32), "ghost") for k in range(0, 9)]
    vials += [(rod(23.4, 42, (k - 3.5) * 26.2, 17, 2.5) + rod(17, 10, (k - 3.5) * 26.2, 17, 44), "ghost") for k in range(0, 5)]
    return Plate([Part("tray", body)], [(body, "body")] + vials, view=(-28, 38))


@item(75, "Self-watering planter", GROUP, PETG,
      "Fill the outer pot and the soil drinks from below for days. For herbs and small house plants.",
      "Run a cotton cord or a strip of old T-shirt through the hole into the water, fill with soil, set the inner pot in.",
      needs="A 20 cm cotton cord as a wick", fits="Soil 95 mm across, 60 mm deep; about 150 ml of water")
def planter():
    outer = bd.revolve(bd.Plane.XZ * outline([(0, 0), (45, 0), (56, 74), (56, 92), (53.6, 92), (53.6, 74), (42.8, 2.6), (0, 2.6)], corners={2: 30, 5: 30, 6: 3, 1: 0.6}), bd.Axis.Z)
    # The filling notch at the rim.
    outer = outer - bd.Pos(0, -54, 92) * bd.Rot(90, 0, 0) * bd.extrude(bd.Circle(12), 8, both=True)
    # The inner pot's rim flares at 45 degrees and rests in the outer one's.
    inner = bd.revolve(bd.Plane.XZ * outline([(0, 0), (37, 0), (46.5, 52), (56, 61.5), (56, 64.5), (50.6, 64.5), (44.4, 53), (35, 2.4), (0, 2.4)], corners={1: 0.6}), bd.Axis.Z)
    inner = inner - rod(7, 9, 0, 0, -1)
    for k in range(8):
        a = math.pi * k / 4 + 0.2
        inner = inner - rod(3.6, 9, 24 * math.cos(a), 24 * math.sin(a), -1)
    inner = inner - bd.Pos(0, -56, 44) * bd.extrude(bd.Rot(0, 0, 45) * bd.Rectangle(15, 15), 40)
    outer, inner = one(outer), one(inner)
    scene = [(outer, "body"), (bd.Pos(0, 0, 58) * inner, "alt")]
    return Plate([Part("outer", outer), Part("inner", inner)], scene, view=(-30, 20))


@item(76, "Herb markers, set of 8", GROUP, TWO,
      "Stakes that name what you planted. The letters are laid into both faces in the second colour, so rain does not wash them off.",
      needs="Two colours of PLA", fits="Basil, mint, tomato, pepper, rosemary, cilantro, parsley, thyme")
def markers():
    parts, scene = [], []
    for k, name in enumerate(["BASIL", "MINT", "TOMATO", "PEPPER", "ROSEMARY", "CILANTRO", "PARSLEY", "THYME"]):
        # The label runs along the stake; the stake's tip points away.
        plate = bd.extrude(bd.RectangleRounded(66, 19, 5), 2.4)
        stake = bd.extrude(outline([(30, -5), (92, -4), (104, 0), (92, 4), (30, 5)], corners={2: 1}), 2.4)
        body = one(plate + stake)
        ink = capitals(name, 12, 0.6, 0, 0, 0, mirror=True, wide=56) + capitals(name, 12, 0.6, 0, 0, 1.8, wide=56)
        body = body - ink
        parts.append(Part(name.lower(), body, 1, ink))
        pose = at((k // 4) * 150, -(k % 4) * 25)
        scene += [(pose * body, "body"), (pose * ink, "ink")]
    return Plate(parts, scene, view=(-12, 60))


@item(77, "Seed starter tray", GROUP, PETG,
      "Twelve cells that let the plug out from below with a fingertip, and a tray that catches the water.",
      "Fill, sow and water from the tray. Push the plug up through the hole when it is time to plant out.",
      fits="Cells 42 mm square, 34 mm deep", walls=2)
def seed_tray():
    cell, gap = 42.0, 1.6
    w, d, h = 4 * cell + 5 * gap, 3 * cell + 4 * gap, 36
    body = slab(w, d, h, 5)
    for x, y in grid(4, 3, cell + gap):
        cut = bd.Pos(x, y, 1.6) * bd.extrude(bd.RectangleRounded(cell - 4, cell - 4, 4), h, taper=-math.degrees(math.atan(2 / (h - 1.6))))
        body = body - cut - rod(17, 9, x, y, -1)
    tray = bin_box(w + 9, d + 9, 17, wall=1.8, base=1.6, r=8)
    for x in range(-3, 4):
        tray = tray + block(3, d - 8, 3.2, x * 24, 0, 1.5)
    body, tray = one(body), one(tray)
    scene = [(tray, "alt"), (at(0, 0, 4.8) * body, "body")]
    return Plate([Part("cells", body), Part("tray", tray, plate=2)], scene, view=(-30, 36))


@item(78, "Key tags, set of 8", GROUP, TWO,
      "Find the right key without trying them all. Read from both sides.", needs="Two colours of PLA, split rings",
      fits="Front, back, garage, car, office, mail, shed, spare")
def key_tags():
    parts, scene = [], []
    for k, name in enumerate(["FRONT", "BACK", "GARAGE", "CAR", "OFFICE", "MAIL", "SHED", "SPARE"]):
        body, ink = tag(58, 22, 2.6, name, 12, r=7, hole=(-22.5, 0, 5.2), x=5.5, wide=36)
        parts.append(Part(name.lower(), body, 1, ink))
        pose = at((k % 2) * 66, -(k // 2) * 28)
        scene += [(pose * body, "body"), (pose * ink, "ink")]
    return Plate(parts, scene, view=(-15, 56))


@item(79, "Pet fed tracker", GROUP, TWO,
      "Morning and evening switches, so nobody feeds the dog twice. Slide right for fed; reset at night.",
      "Lay the sliders in from the back, then tape the plate to the fridge: the door keeps them in.",
      needs="Two colours of PLA, double-sided tape", fits="136 x 68 mm")
def pet_tracker():
    # The plate prints face down. Each slider has a wide foot behind the slot and a button in front.
    w, d, t = 136, 68, 5.0
    lines = [("FED?", 11, -58, 21, "left"), ("AM", 11, -58, 1.5, "left"), ("PM", 11, -58, -20, "left"), ("NO", 7, 4.5, 21, "center"), ("YES", 7, 42.5, 21, "center")]
    body, ink = card(w, d, t, lines, r=9)
    slide = 38
    for y in (1.5, -20):
        body = body - pocket(slide + 12 + 0.6, 12.6, 20, 6.3, -23.5, y, -1)
        body = body - pocket(slide + 20, 19.2, 20, 3, -23.5, y, 2.2)
    body = one(body)
    button = one(slab(17.6, 18.4, 2.2, 3, foot=0.4) + at(0, 0, 2.19) * slab(12, 12, 4.4, 5.9, foot=0, top=0.8))
    face = read(body, t)
    scene = [(face, "body"), (read(ink, t), "ink")]
    for y, x in ((1.5, 42.5), (-20, 4.5)):
        scene.append((bd.Pos(x, -0.4, y) * bd.Rot(90, 0, 0) * button, "alt"))
    return Plate([Part("plate", body, 1, ink), Part("slider", button, 2)], scene, view=(-14, 10))


@item(80, "Drawer knobs, set of 4", GROUP, AUX,
      "Refresh a dresser or cabinet. The waist is held up by PLA that lets go of PETG by hand, so the underside stays clean.",
      "Drive the cabinet's own machine screw in from inside the drawer: it cuts its thread as it goes.",
      needs="PETG in the main nozzle, PLA in the auxiliary one, #8-32 or M4 screws", fits="34 mm across, 27 mm tall")
def knobs():
    shape = outline([(0, 0), (9.5, 0), (7.5, 9), (8, 14), (17, 17.5), (17, 23), (14, 27), (0, 27)], corners={1: 0.6, 2: 6, 3: 3, 4: 1.5, 5: 3, 6: 5})
    body = bd.revolve(bd.Plane.XZ * shape, bd.Axis.Z)
    body = one(body - rod(3.5, 19, 0, 0, -1) - cone(4.6, 3.5, 0.6, 0, 0, -0.001))
    face = bd.Pos(20, 6, 0) * bd.Box(170, 12, 90)
    pose = bd.Rot(90, 0, 0)
    scene = [(bd.Pos(x, 0, z) * pose * body, "body") for x, z in ((-20, 18), (60, 18), (-20, -22), (60, -22))] + [(face, "ghost")]
    return Plate([Part("knob", body, 4)], scene, view=(-38, 20))


@item(81, "Small wall shelf", GROUP, PLA_STRONG,
      "A phone, keys, a plant or a night light by the bed or the door. Prints upside down, so the top is smooth and nothing needs support.",
      needs="2 wood screws, #8 or 4 mm, with wall plugs or into a stud", fits="200 x 95 mm; about 3 kg")
def wall_shelf():
    w, d, t = 200, 95, 5.0
    # Printed on its top face: y=0 is the wall edge, z grows toward the floor.
    top = bd.Pos(0, -d / 2, 0) * slab(w, d, t, 9, foot=1.0)
    back = block(w, 6, 46, 0, -3, 0)
    back = bd.chamfer(back.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[-1], 12)
    body = top + back
    for x in (-62, 62):
        brace = outline([(0, 0), (-80, 0), (-80, t + 1), (-6, 44), (0, 44)], corners={2: 3})
        body = body + bd.Pos(x, 0, 0) * along_x(brace, 6)
    for x in (-82, 82):
        body = body - bd.Pos(x, 0, 24) * bd.Rot(90, 0, 0) * bd.Pos(0, 0, -1) * (rod(4.6, 20) + cone(4.6, 9.4, 2.4, 0, 0, 6 - 1.4) + rod(9.6, 100, 0, 0, 7 - 0.001))
    body = one(body)
    pose = bd.Rot(0, 180, 0)
    wall = bd.Pos(0, 3, -10) * bd.Box(290, 6, 150)
    return Plate([Part("shelf", body)], [(pose * body, "body"), (wall, "ghost")], view=(-38, 7))


@item(82, "Mini parts cabinet", GROUP, PLA_FAST,
      "Four small drawers for screws, sewing, fishing or craft supplies. Print several and stack them.",
      "Slide the drawers in from the front.", fits="150 x 110 x 78 mm; drawers 68 x 100 x 30 mm inside")
def cabinet():
    # The cabinet prints standing on its back, so its cells are open wells and need no bridge.
    w, h, deep, wall = 151.6, 79.6, 108, 2.0
    cell_w, cell_h = (w - 3 * wall) / 2, (h - 3 * wall) / 2
    body = slab(w, h, deep, 4)
    for x, y in grid(2, 2, cell_w + wall, cell_h + wall):
        body = body - pocket(cell_w, cell_h, 200, 1.0, x, y, 2.0)
    body = one(body)
    dw, dh, dd = cell_w - 0.9, cell_h - 0.9, deep - 2.0 - 0.8
    drawer = bin_box(dw, dd, dh, wall=1.4, base=1.4, r=3.0, lip=0)
    pull = bd.extrude(outline([(-15, 0), (15, 0), (9, -11), (-9, -11)], corners={2: 4, 3: 4}), 7)
    drawer = one(drawer + bd.Pos(0, -dd / 2 + 0.5, 0) * pull)
    stand = bd.Pos(0, deep / 2, h / 2) * bd.Rot(90, 0, 0)
    scene = [(stand * body, "body")]
    for k, (x, y) in enumerate(grid(2, 2, cell_w + wall, cell_h + wall)):
        out = -46 if k == 3 else 0
        scene.append((bd.Pos(x, deep / 2 - 2 - 0.4 - dd / 2 - 0.0 + out, h / 2 + y - cell_h / 2 + 0.4) * drawer, "alt"))
    return Plate([Part("cabinet", body), Part("drawer", drawer, 4, plate=2)], scene, view=(-32, 26))


@item(83, "Hanging bin labels, set of 8", GROUP, TWO,
      "Signs for storage bins, baskets and wire shelves, each on a clip that drops over the rim.",
      "Hang the clip over the rim, then hang the sign in it.",
      needs="Two colours of PLA", fits="Rims to 4.5 mm; cables, tools, batteries, office, first aid, misc, toys, chargers")
def bin_labels():
    parts, scene = [], []
    # (out of the bin, up): a hook over the rim, and a smaller one the sign hangs in.
    clip = profile([(0, -20), (0, 1.8), (8.1, 1.8), (8.1, -12), (10.9, -12), (10.9, -7.5), (12.7, -7.5), (12.7, -13.8), (6.3, -13.8), (6.3, 0), (1.8, 0), (1.8, -20)],
                   30, corners={1: 1.6, 2: 1.6, 7: 1.6, 8: 1.6}, edge=0.3)
    pose = bd.Location(bd.Plane((0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
    w, d, t = 96, 40, 2.2
    for k, name in enumerate(["CABLES", "TOOLS", "BATTERIES", "OFFICE", "FIRST AID", "MISC", "TOYS", "CHARGERS"]):
        blank = slab(w, d, t, 6, foot=0, top=0.4) - pocket(33, 8, 20, 2, 0, 12, -1)
        ink = capitals(name, 15, 0.6, 0, -5.5, 0, mirror=True, wide=84)
        body = one(blank - ink)
        parts.append(Part(name.lower().replace(" ", "_"), body, 1, ink))
        if k < 4:
            here = bd.Pos((k % 2) * 112, 0, -(k // 2) * 58)
            scene += [(here * bd.Pos(0, -8.4, -27.9) * read(body, t), "alt"), (here * bd.Pos(0, -8.4, -27.9) * read(ink, t), "body"), (here * bd.Pos(15, 0, 0) * pose * clip, "body")]
            scene.append((here * bd.Pos(0, -4, -26) * bd.Box(108, 3, 52), "ghost"))
    parts.append(Part("clip", clip, 8))
    return Plate(parts, scene, view=(-24, 14))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
