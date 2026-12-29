"""Models 94-100: car, travel and pets. `cad run src/travel.py` opens them.

A parked car in the sun goes past 60 C, where PLA sags: what stays in the car is PETG.
"""

import math

import build123d as bd

from lib.catalog import PETG, PETG_STRONG, PLA, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Car, travel & pets"


@item(94, "Headrest hooks, pair", GROUP, PETG_STRONG,
      "Snap onto a headrest post and carry a purse, groceries or a jacket off the floor.",
      "Press the open side onto the post. The bag's weight locks the ring against it.", fits="Posts 12 to 14 mm thick; about 5 kg each")
def headrest_hooks():
    # The ring's axis stands upright on the bed as it does in the car, so the load bends whole layers.
    h = 30
    ring = rod(27, h) - rod(14.8, h + 2, 0, 0, -1)
    mouth = bd.extrude(outline([(0, -5.9), (-20, -8.8), (-20, 8.8), (0, 5.9)]), h + 2)
    arm = bd.extrude(bd.Plane.XZ * outline([(9, 0), (70, 0), (74, 4), (74, 27), (69, 30), (62, 27), (60, 15), (28, 15), (13, h), (9, h)], corners={2: 4, 4: 3, 6: 5, 7: 12}), 7, both=True)
    arm = bd.chamfer(arm.faces().filter_by(bd.Axis.Y).edges(), 1.4)
    body = ring + (arm - rod(20, h + 2, 0, 0, -1)) - bd.Pos(0, 0, -1) * mouth
    body = one(body)
    body = bd.chamfer([e for e in body.faces().sort_by(Z)[0].edges() if e.center().X < 8], 0.4)
    posts = [(rod(13, 150, 0, y, -70), "metal") for y in (0, 130)]
    return Plate([Part("hook", body, 2)], [(body, "body"), (at(0, 130) * body, "body")] + posts, view=(40, 18))


@item(95, "Sun visor clip", GROUP, PETG,
      "Keeps sunglasses, parking tickets, a garage remote or toll cards on the visor. Prints on its side, so the springs last.",
      "Push the wide jaw onto the visor's edge. Slide a temple of the glasses into the narrow one.", fits="Visors 10 to 20 mm thick", walls=4)
def visor_clip():
    t = 2.6
    # One bent strip: the visor's jaw opens to the right, the glasses' jaw above it to the left.
    line = bd.FilletPolyline((78, 9), (66, 4.4), (0, 0), (0, 19), (64, 13.4), (66, 22), (10, 24.6), (-2, 30), radius=3.2)
    strip = bd.offset(line, amount=t / 2, kind=bd.Kind.ARC, side=bd.Side.BOTH)
    body = one(finish(bd.extrude(bd.make_face(strip.edges()), 26), 0.3, 0.3))
    pose = bd.Pos(0, 13, 0) * bd.Rot(90, 0, 0)
    visor = bd.Pos(72, 0, 9.2) * bd.Box(130, 90, 13)
    return Plate([Part("clip", body, 2)], [(pose * body, "body"), (visor, "ghost")], view=(-60, 16))


@item(96, "Cup holder organizer", GROUP, PETG,
      "Turns a cup holder into a home for keys, coins, a pen, a cable and lip balm.", fits="Cup holders 72 to 90 mm across; 96 mm across at the top")
def cup_organizer():
    wall = 2.0

    def turned(points):
        """Cones end to end through (radius, height)."""
        body = None
        for (r1, z1), (r2, z2) in zip(points, points[1:]):
            part = cone(2 * r1, 2 * r2, z2 - z1, 0, 0, z1)
            body = part if body is None else body + part
        return body

    outer = turned([(32, 0), (33, 1), (35, 62), (48, 75), (48, 100)])
    inner = turned([(31, wall), (33, 62.8), (46, 75.8), (46, 101)])
    ribs = block(120, 1.8, 92, 0, 6, 1) + block(1.8, 60, 92, 0, 36.0, 1)
    body = one(outer - (inner - ribs))
    assert volume(body) > volume(outer) - volume(inner) + 14000
    pen = bd.Pos(18, 22, 3) * bd.Rot(0, 6, 0) * rod(8, 135)
    key = bd.Pos(-14, 24, 3) * bd.Rot(0, -5, 0) * slab(12, 6, 120, 2, foot=0)
    return Plate([Part("organizer", body)], [(body, "body"), (pen, "ghost"), (key, "ghost")], view=(-30, 32))


@item(97, "Screw-lid AirTag fobs, pair", GROUP, PETG,
      "Holds an AirTag so it cannot pop out in a bag or on a dog's collar. A coin opens it for the battery.",
      "Drop the tag in, white side down, and turn the lid down with a coin.", needs="A split ring for each", fits="Apple AirTag, 31.9 x 8 mm", brim=False)
def tag_fobs():
    d, pitch = 37.0, 2.5
    body = disc(46, 15.0, 0.6, 0.6)
    lug = at(27, 0) * slab(20, 17, 6, 8, foot=0.6, top=0.6) - rod(6.4, 20, 30, 0, -1)
    body = body + (lug - rod(40, 20, 0, 0, -1))
    body = body - bd.Pos(0, 0, 1.5) * bd.chamfer(rod(32.5, 30).faces().sort_by(Z)[0].edges(), 0.8) - rod(18, 9, 0, 0, -1)
    # The tag's seat, then the thread.
    body = one(tapped(body, d, 5.4, pitch, 0.3, z=9.6))
    lid = thread_rod(d, 5.0, pitch, 0.6)
    lid = one(lid - block(26, 2.6, 9, 0, 0, 3.0))
    scene = [(body, "body"), (bd.Pos(0, 0, 30) * lid, "alt"), (rod(31.9, 7, 0, 0, 16), "metal"), (bd.Pos(64, 14, 0) * body, "body"), (bd.Pos(64, 14, 9.8) * lid, "alt")]
    return Plate([Part("fob", body, 2), Part("lid", lid, 2)], scene, view=(-28, 32))


@item(98, "Luggage tags, set of 4", GROUP, TWO,
      "Big numbers you can spot across a baggage hall. The back has a recess for a name label.",
      "Write your number on a label, stick it in the recess on the back, and fold tape over it.",
      needs="Two colours of PLA, straps or zip ties, a 60 x 32 mm label", fits="98 x 48 mm, strap to 24 mm wide")
def luggage_tags():
    w, d, t = 98, 48, 3.6
    parts, scene = [], []
    for k in range(4):
        body = slab(w, d, t, 9, foot=0, top=0.6) - pocket(6, 25, 20, 2.9, 40, 0, -1)
        body = body - pocket(62, 34, 20, 2, -11, 0, t - 0.8)
        ink = capitals("BAG", 12, 0.6, 18.5, 0, 0, mirror=True) + capitals(str(k + 1), 40, 0.6, -20, 0, 0, mirror=True)
        body = one(body - ink)
        parts.append(Part(f"tag_{k + 1}", body, 1, ink))
        pose = at((k % 2) * 108, -(k // 2) * 56)
        scene += [(pose * flip(body, t), "body"), (pose * flip(ink, t), "ink")]
    return Plate(parts, scene, view=(-15, 54))


@item(99, "Carabiners and S-hooks", GROUP, PETG_STRONG,
      "Three spring-gate clips for keys, bottles and bags, and four S-hooks. For light loads only: never for climbing or people.",
      fits="Clips 78 mm, S-hooks 60 mm")
def clips():
    # One piece: the gate is a thin spring rooted at the foot of the ring.
    ring = bd.SlotOverall(78, 42, rotation=90) - bd.SlotOverall(78 - 15, 42 - 15, rotation=90)
    ring = ring - bd.Pos(17.25, 2) * bd.Rectangle(9, 39)
    gate = outline([(13.5, -19), (17.6, -19), (16.2, 6), (16.2, 22.6), (13.5, 22.6), (13.0, 6)])
    stop = outline([(17.2, 27), (17.2, 17.5), (21, 17.5), (21, 27)], corners={1: 0.8, 2: 1.6})
    body = one(finish(bd.extrude(ring + gate + stop, 8.4), 0.5, 0.3))
    r = 13.5
    line = bd.Wire([bd.CenterArc((0, r), r, -90, 285), bd.CenterArc((0, -r), r, 90, 285)])
    ess = one(finish(bd.extrude(bd.make_face(bd.offset(line, amount=2.75, kind=bd.Kind.ARC, side=bd.Side.BOTH).edges()), 7), 0.5, 0.5))
    scene = [(body, "body"), (at(52, 6) * body, "alt"), (at(104, 0) * ess, "body"), (at(142, 4) * ess, "alt")]
    return Plate([Part("carabiner", body, 3), Part("s_hook", ess, 4)], scene, view=(-15, 56))


@item(100, "Dog bag dispenser", GROUP, PETG,
      "Clips to a leash and feeds one waste bag at a time through the slot. A quarter turn of the lid takes a new roll.",
      "Drop a roll in, pull the first bag's end out through the slot, and screw on the lid.",
      needs="A clip or a strap for the loop (model 99 fits)", fits="Rolls to 36 mm across and 64 mm long")
def bag_dispenser():
    d, pitch = 43, 3.0
    body = disc(48, 60, 0.8, 0)
    # The loop: a fin on the side with a pointed hole, so it needs no support.
    fin = bd.extrude(bd.Plane.XZ * outline([(0, 6), (24, 6), (37, 19), (37, 40), (24, 53), (0, 53)], corners={2: 6, 3: 6}), 4, both=True)
    fin = fin - bd.Pos(0, 0, 29.5) * bd.extrude(bd.Plane.XZ * outline([(27, -8), (32.6, -8), (32.6, 6), (29.8, 9.2), (27, 6)], corners={0: 1.5, 1: 1.5}), 10, both=True)
    body = body + fin
    body = body + bd.Pos(0, 0, 59.99) * thread_rod(d, 9.0, pitch, 1.0)
    body = body - bd.Pos(0, 0, 2.0) * bd.chamfer(rod(37.4, 90).faces().sort_by(Z)[0].edges(), 0.8)
    slit = outline([(-2.2, 12), (2.2, 12), (2.2, 46), (0, 49), (-2.2, 46)])
    body = body - bd.Pos(0, -24, 0) * bd.extrude(bd.Plane.XZ * slit, 12, both=True)
    body = one(body)
    lid = disc(50, 11.4, 0.8, 0.6)
    for k in range(16):
        a = 2 * math.pi * k / 16
        lid = lid - rod(4, 40, 26 * math.cos(a), 26 * math.sin(a), -1)
    lid = one(tapped(lid, d, 9.4, pitch, 0.35, z=2.0))
    scene = [(body, "body"), (bd.Pos(0, 0, 96) * bd.Rot(180, 0, 0) * lid, "alt"), (at(78, 10) * body, "body"), (bd.Pos(78, 10, 71.4) * bd.Rot(180, 0, 0) * lid, "alt")]
    return Plate([Part("body", body), Part("lid", lid)], scene, view=(-38, 20))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
