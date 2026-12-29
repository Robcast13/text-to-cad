"""Models 61-69: bathroom and laundry. `cad run src/bath.py` opens them."""

import math

import build123d as bd

from lib.catalog import AUX, PETG, PETG_STRONG, PLA, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Bath & laundry"


def along_x(face, length):
    return bd.extrude(bd.Plane.YZ * face, length / 2, both=True)


@item(61, "Toothbrush and paste caddy", GROUP, PETG,
      "Six brushes, the paste and a razor in one low, wide box that does not tip. Every cell drains.",
      fits="Six brush cells 23 x 23 mm, two cups 47 x 47 mm, one 66 x 47 mm")
def brush_caddy():
    w, d, h, wall = 168, 76, 50, 1.8
    body = slab(w, d, h, 12)
    small, big = (w - 7 * wall) / 6, (w - 4 * wall - 66) / 2
    back, front = 23.0, d - 23.0 - 3 * wall
    for k in range(6):
        x, y = -w / 2 + wall + small / 2 + k * (small + wall), d / 2 - wall - back / 2
        body = body - pocket(small, back, 90, 6, x, y, 2.6, floor=1.0) - rod(7, 9, x, y, -1)
    y = -d / 2 + wall + front / 2
    for x, wide in ((-w / 2 + wall + big / 2, big), (-w / 2 + 2 * wall + 1.5 * big, big), (w / 2 - wall - 33, 66)):
        body = body - pocket(wide, front, 90, 9, x, y, 2.6, floor=1.0) - rod(9, 9, x, y, -1)
        # Channels under it carry the water away.
        body = body - pocket(6, d + 10, 1.4, 0, x, 0, -0.01)
    body = one(body)
    brushes = [(bd.Pos(-70.5 + 27.4 * k, 25, 3) * bd.Rot(0, 4, 0) * (rod(11, 150) + block(12, 12, 28, 0, 0, 150)), "ghost") for k in (0, 1, 3)]
    tube = bd.Pos(49, -13, 3) * slab(52, 26, 130, 11, foot=0)
    return Plate([Part("caddy", body)], [(body, "body"), (tube, "ghost")] + brushes, view=(-28, 32))


@item(62, "Tube squeezers, pair", GROUP, PETG_STRONG,
      "Gets the last week out of toothpaste, ointment and hand cream tubes.",
      "Slide the tube's flat end into the slot, turn the key and roll toward the cap.", fits="Tubes up to 62 mm wide")
def tube_squeezers():
    # Printed lying down, on a flat, so the slot runs along the layers and the key does not snap.
    core = along_x(bd.Pos(0, 4.8) * bd.RegularPolygon(4.8, 8, major_radius=False, rotation=22.5), 84)
    slot = block(66, 1.5, 30, 4, 0, -1)
    wing = at(-42 - 16) * slab(34, 26, 9.6, 6, foot=0.6, top=0.8)
    key = one(core - slot + wing)
    return Plate([Part("key", key, 2)], [(key, "body"), (at(10, 34) * key, "alt"), (bd.Pos(4, -46, 4.8) * bd.Box(56, 92, 0.7), "ghost")], view=(-35, 34))


@item(63, "Draining soap dish", GROUP, AUX,
      "One piece on feet: soap stands on ribs, water falls straight through, and air dries it from below.",
      "Lift it off the plate, turn it over and pull the support away: PLA lets go of PETG by hand.",
      needs="PETG in the main nozzle, PLA in the auxiliary one", fits="Bars up to 100 x 66 mm")
def soap_dish():
    w, d = 122, 86
    dish = bd.Pos(0, 0, 9) * slab(w, d, 17, 16, foot=2.4, top=0.6)
    dish = dish - pocket(w - 6, d - 6, 40, 13, z=12, floor=2.0)
    for x in range(-4, 5):
        dish = dish - pocket(6.4, d - 26, 40, 3, x * 11.4, 0, -1)
    for x in range(-4, 4):
        dish = dish + bd.Pos((x + 0.5) * 11.4, 0, 12) * along_y(3.0, 3.4, d - 24)
    for x, y in grid(2, 2, w - 34, d - 32):
        dish = dish + cone(13, 17, 9.4, x, y, 0)
    dish = one(dish)
    soap = bd.Pos(0, 0, 15.6) * slab(88, 56, 24, 18, foot=5, round_top=7)
    return Plate([Part("dish", dish)], [(dish, "body"), (soap, "ghost")], view=(-32, 24))


def along_y(w, h, length):
    """A rib with a rounded back along y."""
    face = outline([(-w / 2, -1), (w / 2, -1), (w / 2, h), (-w / 2, h)], corners={2: w * 0.4, 3: w * 0.4})
    return bd.extrude(bd.Plane.XZ * face, length / 2, both=True)


@item(64, "Stick-on razor and loofah hooks, pair", GROUP, PETG_STRONG,
      "Hooks for a wet wall without drilling. The cradle fits a razor's neck; the tip holds a loofah or a cloth.",
      "Clean the tile with alcohol, stick, press for a minute, and leave it a day before loading it.",
      needs="A strip of waterproof double-sided tape, 25 x 60 mm, for each", fits="Razor necks up to 13 mm")
def razor_hooks():
    # Printed with its back on the bed: the arms rise and lean, so nothing hangs.
    body = slab(44, 62, 4, 7, top=0.8)
    arm = outline([(-24, 2), (3, 2), (14, 30), (20, 37), (15, 42), (7, 40), (-4, 26)], corners={2: 6, 3: 1.6, 4: 2, 5: 6, 6: 20})
    for x in (-11, 11):
        body = body + bd.chamfer((bd.Pos(x, 0, 0) * along_x(arm, 9)).faces().filter_by(bd.Axis.X).edges(), 0.9)
    body = one(body)
    pose = bd.Rot(90, 0, 0)
    tile = bd.Pos(28, 3, 0) * bd.Box(150, 6, 110)
    return Plate([Part("hook", body, 2)], [(pose * body, "body"), (at(58) * pose * body, "body"), (tile, "ghost")], view=(-40, 18))


@item(65, "Twist-lid travel jars, set of 3", GROUP, PETG,
      "Screw-lid pots for pills, balm, earplugs, spices or hair ties. Coarse threads that turn on the first try.",
      fits="34 mm across and 22 mm deep inside", brim=False)
def jars():
    d, pitch = 41, 3.0
    jar = disc(51, 17, 0.8, 0.8)
    for k in range(20):
        a = 2 * math.pi * k / 20
        jar = jar - rod(3.4, 40, 26.3 * math.cos(a), 26.3 * math.sin(a), -1)
    jar = jar + bd.Pos(0, 0, 16.99) * thread_rod(d, 9.0, pitch, 1.0)
    jar = one(jar - bd.Pos(0, 0, 1.8) * bd.chamfer(rod(34, 60).faces().sort_by(Z)[0].edges(), 1.0))
    lid = disc(51, 12, 0.8, 0.8)
    for k in range(20):
        a = 2 * math.pi * k / 20
        lid = lid - rod(3.4, 40, 26.3 * math.cos(a), 26.3 * math.sin(a), -1)
    lid = one(tapped(lid, d, 12 - 2.2, pitch, 0.35, z=2.2))
    scene = [(jar, "body"), (bd.Pos(0, 0, 38) * bd.Rot(180, 0, 0) * bd.Pos(0, 0, -12) * lid, "alt"), (at(62, 8) * jar, "body"),
             (bd.Pos(62, 8, 29.2) * bd.Rot(180, 0, 0) * lid, "alt")]
    return Plate([Part("jar", jar, 3), Part("lid", lid, 3)], scene, view=(-30, 24))


@item(66, "Weekly pill box", GROUP, TWO,
      "Seven days, each under its own sliding lid with the day laid into it in the second colour.",
      "Slide the lids in from the front, letters up. A bump at the end clicks them shut.",
      needs="Two colours of PLA", fits="Cells 27 x 33 x 15 mm; 224 mm long")
def pill_box():
    cell, wall, deep, tall, lid_t = 27.4, 4.0, 38, 20.4, 2.6
    pitch = cell + wall
    long = 7 * pitch + wall
    body = slab(long, deep, tall, 4)
    parts, lids = [], []
    for k in range(7):
        x = (k - 3) * pitch
        body = body - pocket(cell, deep - 2 * 2.4, 40, 4, x, 0, 1.8, floor=1.2)
        # The lid's channel: a dovetail at 45 degrees, open at the front.
        half = cell / 2 + 1.0
        groove = outline([(-half, 0), (half, 0), (half - lid_t - 0.1, lid_t + 0.1), (-half + lid_t + 0.1, lid_t + 0.1)])
        body = body - bd.Pos(x, deep / 2 - 2.4, tall - lid_t) * bd.extrude(bd.Plane.XZ * groove, deep + 5)
        body = body - bd.Pos(x, -deep / 2 + 2.0, tall - lid_t) * bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(0.55), 7, both=True)
    body = one(body)
    names = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    half, long_lid = cell / 2 + 1.0 - 0.28, deep - 2.4 - 0.3
    # Lids print upside down, letters on the bed.
    face = outline([(-(half - lid_t), 0), (half - lid_t, 0), (half, lid_t), (-half, lid_t)])
    blank = bd.Pos(0, long_lid / 2, 0) * bd.extrude(bd.Plane.XZ * face, long_lid)
    blank = blank + bd.Pos(0, 1.9 - long_lid / 2, lid_t) * bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(0.4), 6, both=True)
    for k in range(3):
        blank = blank - block(12, 0.8, 0.4, 0, 2.6 + 1.8 * k - long_lid / 2, -0.01)
    for name in names:
        ink = capitals(name, 11, 0.6, 0, 3, 0, mirror=True, wide=20)
        parts.append(Part("lid_" + name.lower(), one(blank - ink), 1, ink))
        lids.append((one(blank - ink), ink))
    scene = [(body, "body")]
    for k, (lid, ink) in enumerate(lids):
        out = -24 if k == 2 else 0
        pose = bd.Pos((k - 3) * pitch, out - 1.2, tall) * bd.Rot(0, 180, 0)
        scene += [(pose * lid, "alt"), (pose * ink, "body")]
    return Plate([Part("box", body)] + parts, scene, view=(-20, 38))


@item(67, "Over-the-door hooks, pair", GROUP, PETG_STRONG,
      "Hang towels, robes, bags and coats on a door without a screw.",
      "Set the flat top over the door. It adds 3 mm there: check that the door still closes.",
      fits="Interior doors 35 mm (1-3/8 in) thick")
def door_hooks():
    gap, t = 36.5, 5.0
    # A thin strap over the door, thicker down the sides; the hook sweeps up at the front.
    points = [(0, 0), (0, -52), (-t, -52), (-t, 3), (gap + 6.5, 3), (gap + 6.5, -66), (gap + 38, -66), (gap + 44, -44), (gap + 52, -46), (gap + 45, -78), (gap, -78), (gap, 0)]
    body = profile(points, 26, corners={1: 2, 2: 2, 3: 3, 4: 4, 5: 8, 6: 7, 7: 2.6, 8: 2.6, 9: 15, 10: 7}, edge=0.8)
    pose = bd.Rot(90, 0, 0)
    door = bd.Pos(gap / 2, 0, -90) * bd.Box(35, 150, 179)
    scene = [(bd.Pos(0, 13 + 30, 0) * pose * body, "body"), (bd.Pos(0, 13 - 30, 0) * pose * body, "body"), (door, "ghost")]
    return Plate([Part("hook", body, 2)], scene, view=(48, 20))


@item(68, "Hanger cascade links, set of 6", GROUP, PLA_STRONG,
      "Hang one hanger below another and fit twice the clothes on a rail.",
      "Drop the ring over a hanger's hook, then hang the next one from the lower hole.", fits="Any wire, plastic or wood hanger")
def hanger_links():
    face = bd.make_hull((bd.Pos(0, 0) * bd.Circle(13)).edges() + (bd.Pos(0, -52) * bd.Circle(15)).edges())
    top = bd.Pos(0, 1) * bd.Circle(6.5)
    face = face - top - bd.Pos(0, -52) * bd.RectangleRounded(16, 15, 6) - bd.Pos(0, -26) * bd.RectangleRounded(9, 18, 4.4)
    body = one(finish(bd.extrude(face, 4.0), FOOT, 0.6))
    stand = bd.Rot(90, 0, 0) * body
    scene = [(at(0, 0, 0) * stand, "body"), (at(40, 14) * stand, "body"), (at(80, 28) * stand, "body")]
    return Plate([Part("link", body, 6)], scene, view=(-25, 14))


@item(69, "Footed catch-all bowl", GROUP, AUX,
      "A floating dish for rings, keys, cotton pads or soap. The whole underside comes out smooth, off a PLA cushion.",
      "Lift it off the plate, turn it over and pull the support away: PLA lets go of PETG by hand.",
      needs="PETG in the main nozzle, PLA in the auxiliary one", fits="150 mm across, 37 mm tall")
def bowl():
    wall = outline([(0, 8), (46, 8), (75, 37), (72, 37), (44.8, 11), (0, 11)], corners={1: 30, 2: 1, 3: 1, 4: 27})
    dish = bd.revolve(bd.Plane.XZ * wall, bd.Axis.Z)
    foot = bd.revolve(bd.Plane.XZ * outline([(27, 0), (32, 0), (34, 9), (29, 9)]), bd.Axis.Z)
    dish = one(dish + foot)
    return Plate([Part("bowl", dish)], view=(-30, 22))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
