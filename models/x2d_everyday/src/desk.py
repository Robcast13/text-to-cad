"""Models 19-36: the desk. `cad run src/desk.py` opens them."""

import math

import build123d as bd

from lib.catalog import AUX, PETG, PETG_STRONG, PLA, PLA_FAST, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Desk & tech"

IPHONE = (83.0, 12.7, 169.0)  # an iPhone 18 Pro Max in its case
IPAD = (205.0, 14.0, 154.0)  # an iPad mini 6 in its case, landscape


def dock(width, slot, lean, start, lip, rest, front, rear, ribs, cable=None, back=9.0):
    """A low dock: a slot leaning back on a wide foot. Returns the body and the slot's frame."""
    a = math.radians(lean)
    up, away = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    go = lambda p, u, n: (p[0] + u * up[0] + n * away[0], p[1] + u * up[1] + n * away[1])
    f0 = start
    b0 = go(f0, 0, slot)
    top, top_back = go(b0, rest, 0), go(b0, rest - 1.5, back)
    lip_top, lip_front = go(f0, lip, 0), go(f0, lip - 1, -6)
    points = [(front, 0), (rear, 0), (rear, 6), top_back, top, b0, f0, lip_top, lip_front, (front, 9)]
    face = outline(points, corners={2: 4, 3: 3, 4: 3, 5: 1.2, 6: 1.2, 7: 2.2, 8: 2.2, 9: 6})
    body = bd.extrude(bd.Plane.YZ * face, width / 2, both=True)
    ends = body.faces().filter_by(bd.Axis.X).sort_by(bd.Axis.X)
    body = bd.chamfer(ends[0].edges() + ends[-1].edges(), 1.0)
    # Open the back between the ribs.
    low = go(b0, 0, back + 1)
    bottom = (low[0] - (low[1] - 5) * math.tan(a), 5)
    high = go(low, 200, 0)
    room = bd.make_face(bd.Polyline(bottom, (rear + 20, 5), (rear + 20, high[1]), high, close=True))
    rib, count = ribs
    bay = (width - rib * count) / (count - 1)
    for k in range(count - 1):
        x = -width / 2 + rib + bay / 2 + k * (bay + rib)
        body = body - bd.Pos(x, 0, 0) * bd.extrude(bd.Plane.YZ * room, bay / 2, both=True)
    if cable:
        tunnel = bd.make_face(bd.Polyline((f0[0] + 1.6, 5), (bottom[0] + 8, 5), (bottom[0] + 8, b0[1] - 1), (b0[0] - 0.4, b0[1] + 4), (f0[0] + 1.6, f0[1] + 4), close=True))
        body = body - bd.extrude(bd.Plane.YZ * tunnel, cable / 2, both=True)
        body = body - bd.Pos(0, f0[0], f0[1] + 6 + 25) * bd.Box(34, 30, 50) if lip > 8 else body
    frame = bd.Pos(0, f0[0], f0[1]) * bd.Rot(-lean, 0, 0)
    return one(body), frame


def device(size, frame, gap):
    w, t, h = size
    body = bd.Pos(0, gap + t / 2, h / 2) * bd.Box(w, t, h)
    return frame * bd.fillet(body.edges().filter_by(bd.Axis.Y), 9)


@item(19, "Phone dock with cable tunnel", GROUP, PLA,
      "Holds a big cased phone upright at the desk while it charges. The cable comes up from below and leaves at the back.",
      "Feed the USB-C plug up through the slot from the back, then set the phone down on it.",
      fits="Cased phones up to 14.5 mm thick, sized for a cased iPhone 18 Pro Max")
def phone_dock():
    body, frame = dock(90, 14.5, 18, (-16, 32), 12, 60, -42, 60, (13, 2), cable=14.5)
    return Plate([Part("dock", body)], [(body, "body"), (device(IPHONE, frame, 0.9), "ghost")], view=(-32, 18))


@item(20, "Tablet dock", GROUP, PLA,
      "A heavy, low stand for a cased iPad mini or any tablet in landscape. It does not rock when you tap the screen.",
      fits="Tablets up to 17 mm thick in their case, sized for a cased iPad mini 6")
def tablet_dock():
    body, frame = dock(170, 17, 17, (-20, 14), 13, 62, -46, 62, (14, 3))
    return Plate([Part("dock", body)], [(body, "body"), (device(IPAD, frame, 1.5), "ghost")], view=(-32, 18))


@item(21, "Flat-pack tablet and cookbook stand", GROUP, PLA_STRONG,
      "Four flat pieces that slot into a wide stand and come apart for a bag or a drawer.",
      "Press both crossbars into the notches of the two sides.", fits="Tablets, books and recipe binders up to 24 mm thick")
def flat_stand():
    t, lean, slot = 8.0, 18, 24
    a = math.radians(lean)
    up, away = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    go = lambda p, u, n: (p[0] + u * up[0] + n * away[0], p[1] + u * up[1] + n * away[1])
    f0 = (-32, 17)
    b0 = go(f0, 0, slot)
    top, top_back = go(b0, 122, 0), go(b0, 120, 12)
    points = [(-42, 0), (66, 0), (66, 14), top_back, top, b0, f0, go(f0, 18, 0), go(f0, 17, -8), (-42, 12)]
    side = outline(points, corners={1: 3, 2: 4, 3: 4, 4: 4, 5: 2, 6: 2, 7: 3, 8: 3, 9: 4})
    side = side - outline([(8, 26), (42, 26), (31.5, 62), (19.5, 62)], r=4)
    wide = t + 2 * SNUG
    side = side - bd.Pos(54, 4.4) * bd.Rectangle(wide, 9.2)
    rear = (top_back[0] - 66, top_back[1] - 14)
    along = math.hypot(*rear)
    rear = (rear[0] / along, rear[1] / along)
    spot = (66 + rear[0] * 82, 14 + rear[1] * 82)
    angle = math.degrees(math.atan2(rear[1], rear[0]))
    side = side - bd.Pos(*spot) * bd.Rot(0, 0, angle) * bd.Rectangle(wide, 18)
    side = finish(bd.extrude(side, t), FOOT, FOOT)
    bar = outline([(-85, 0), (85, 0), (85, 18), (-85, 18)], r=4)
    for x in (-60, 60):
        bar = bar - bd.Pos(x, 13.7) * bd.Rectangle(wide, 9.4)
    bar = finish(bd.extrude(bar, t), FOOT, FOOT)
    side, bar = one(side), one(bar)
    stand = bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0)
    scene = [(bd.Pos(x - t / 2, 0, 0) * stand * side, "body") for x in (-60, 60)]
    scene.append((bd.Pos(0, 54 + t / 2, 0) * bd.Rot(90, 0, 0) * bar, "alt"))
    # The upper bar lies square to the sloping rear edge.
    lay = bd.Pos(0, spot[0], spot[1]) * bd.Rot(angle - 90, 0, 0) * bd.Pos(0, 9, 0) * bd.Rot(0, 0, 180) * bd.Pos(0, 0, -t / 2)
    scene.append((lay * bar, "alt"))
    frame = bd.Pos(0, f0[0], f0[1]) * bd.Rot(-lean, 0, 0)
    scene.append((device((240, 12, 185), frame, 11), "ghost"))
    return Plate([Part("side", side, 2), Part("crossbar", bar, 2)], scene, view=(-38, 18))


@item(22, "Vertical laptop dock", GROUP, PLA,
      "Stands one or two closed laptops on edge and frees half the desk.",
      "Slim laptop in the 13 mm slot, thicker one in the 19.5 mm slot.",
      fits="Laptops up to 12.5 mm and up to 19 mm thick")
def laptop_dock():
    body = slab(124, 112, 7, 10, round_top=1.5)
    x = -46.5
    for wall, gap in ((16, 13.4), (18, 19.6), (16, 0)):
        body = body + at(x + wall / 2) * slab(wall, 112, 56, 5, foot=0, round_top=3)
        x += wall + gap
    body = one(body)
    laptops = [(block(12, 220, 300, -46.5 + 16 + 6.7, 0, 7), "ghost"), (block(16, 240, 330, -46.5 + 16 + 13.4 + 18 + 9.8, 0, 7), "ghost")]
    return Plate([Part("dock", body)], [(body, "body")] + laptops, view=(-35, 22))


NUT, NUT_H = 24.0, 12.0


def clamp_nut():
    nut = hexagon(NUT, NUT_H)
    nut = bd.chamfer(nut.faces().sort_by(Z)[0].edges() + nut.faces().sort_by(Z)[-1].edges(), 0.5)
    return one(tapped(nut, 16, NUT_H, 3.0, 0.35, through=True))


def clamp_screw(shank):
    body = knob(38, 11, 8, 5)
    return one(body + bd.Pos(0, 0, 10.99) * thread_rod(16, shank, 3.0, 2.0))


def clamp_arm(face, width, axis, seat):
    """Cuts the nut's pocket and the screw's hole into a clamp's lower arm. `seat` is the arm's upper face."""
    body = profile(face, width, corners=None) if isinstance(face, list) else finish(bd.extrude(face, width), FOOT, FOOT)
    flats = NUT + 2 * SLIDE
    pocket_ = sideways(bd.Rot(0, 0, 30) * bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False), 40), axis, seat - NUT_H - 0.3, width / 2)
    hole = bd.Pos(axis, seat, width / 2) * bd.Rot(0, 0, 90) * teardrop(17.2, 90)
    return one(body - pocket_ - hole)


@item(23, "Clamp-on headphone hook", GROUP, PLA_STRONG,
      "Clamps to the desk edge with a printed screw and holds a headset out of the way. No holes, no tape.",
      "Drop the nut into its pocket, run the screw up through it and tighten by hand.",
      fits="Desk tops 12 to 38 mm thick, headbands up to 45 mm wide")
def clamp_hook():
    width, seat = 34, -50
    face = outline(
        [(-14, 12), (58, 12), (58, 0), (0, 0), (0, seat), (46, seat), (46, seat - 19), (-20, seat - 19), (-62, seat - 19), (-74, seat - 5), (-74, seat + 12), (-65, seat + 12), (-60, seat - 6), (-26, seat - 6), (-14, seat + 10)],
        corners={0: 6, 1: 4, 2: 2, 3: 2, 4: 3, 5: 4, 6: 4, 8: 9, 9: 9, 10: 3, 11: 3, 12: 6, 13: 9, 14: 6},
    )
    arm = clamp_arm(face, width, 26, seat)
    nut, screw = clamp_nut(), clamp_screw(54)
    turn = bd.Pos(width / 2, 0, 0) * bd.Rot(0, 0, -90) * bd.Rot(90, 0, 0)
    stand = bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0) * bd.Pos(0, 0, -width / 2)
    scene = [(stand * arm, "body"), (bd.Pos(0, 26, seat - NUT_H) * nut, "alt"), (bd.Pos(0, 26, -25.5 - 54 - 11) * screw, "alt")]
    scene.append((bd.Pos(0, 112, -12.5) * bd.Box(190, 224, 25), "ghost"))
    return Plate([Part("clamp", arm), Part("nut", nut), Part("screw", screw)], scene, view=(-58, 12))


@item(24, "Under-desk headphone hook", GROUP, PLA_STRONG,
      "Screws or tapes under the desk and keeps a headset hidden but reachable.",
      "Two wood screws, or foam tape for a light headset.", needs="2 wood screws, #8 or 4 mm, 16 mm long", fits="Headbands up to 50 mm wide")
def under_desk_hook():
    width = 30
    body = profile(
        [(-34, 0), (58, 0), (58, -7), (16, -7), (9, -14), (9, -46), (14, -52), (56, -52), (61, -47), (61, -33), (69, -33), (69, -52), (60, -61), (10, -61), (0, -51), (0, -14), (-7, -7), (-34, -7)],
        width, corners={0: 2, 1: 2, 2: 3, 3: 6, 4: 6, 5: 5, 6: 5, 7: 4, 8: 4, 9: 3, 10: 3, 11: 8, 12: 8, 13: 9, 14: 9, 15: 6, 16: 6, 17: 3})
    # The driver reaches the second screw through a hole in the hook.
    for x in (-22, 36):
        body = body - sideways(wood_screw(0, 0, 7), x, 0, width / 2, up=-1)
    body = body - bd.Pos(36, -50, width / 2) * bd.Rot(90, 0, 0) * bd.extrude(bd.Circle(4.6), 20, both=True)
    body = one(body)
    desk = bd.Pos(20, 0, 9) * bd.Box(190, 120, 18)
    pose = bd.Pos(0, width / 2, 0) * bd.Rot(90, 0, 0)
    return Plate([Part("hook", body)], [(pose * body, "body"), (desk, "ghost")], view=(-28, 6))


@item(25, "Stick-on cable clips, set of 10", GROUP, PETG,
      "Holds charging cords at the desk edge so they stop sliding to the floor.",
      "Stick down with foam tape and press the cord in from above.", needs="Double-sided foam tape",
      fits="3, 5 and 7 mm cords", brim=True)
def cable_clips():
    sizes = [("clip_3mm", 3.3, 4, 12), ("clip_5mm", 5.3, 4, 14), ("clip_7mm", 7.4, 2, 16)]
    parts, scene = [], []
    for k, (name, bore, n, long) in enumerate(sizes):
        clip = clip_strip(bore, 1, 0, long)
        parts.append(Part(name, clip, n))
        up = at(k * 34) * bd.Rot(90, 0, 0)
        scene.append((up * clip, "body"))
        cord = bd.Pos(k * 34, 0, 2.4 + bore / 2 + 1.2) * bd.Rot(90, 0, 0) * bd.extrude(bd.Circle(bore / 2 - 0.15), 36, both=True)
        scene.append((cord, "ghost"))
    return Plate(parts, scene)


def clip_strip(*args, **kwargs):
    from printer import clip_strip as make

    return make(*args, **kwargs)


@item(26, "Five-cord desk bar", GROUP, PLA,
      "Parks five charging cords at the back of the desk, plugs up, ready to grab.",
      "Press each cord into its slot; the plug stops it from falling.", needs="Foam tape or its own weight", fits="Cords 3 to 5 mm")
def cord_bar():
    w, d, h = 118, 30, 19
    body = slab(w, d, h, 6, round_top=3)
    for k in range(5):
        x = (k - 2) * 21.5
        hole = bd.Pos(x, 0, 9) * bd.Rot(0, 0, 90) * teardrop(5.4, 60)
        mouth = bd.extrude(bd.Plane.XZ * bd.make_face(bd.Polyline((x - 1.6, 9), (x + 1.6, 9), (x + 1.6, 15), (x + 5, h + 1), (x - 5, h + 1), (x - 1.6, 15), close=True)), 60, both=True)
        body = body - hole - mouth
    return Plate([Part("bar", one(body))], view=(-28, 32))


@item(27, "Under-desk cable tray", GROUP, PLA_STRONG,
      "A basket for the power strip and the cord nest. Screws under the desk; print two for a long run.",
      "Hold it up, mark the four holes, drive four screws.", needs="4 wood screws, #8 or 4 mm, 16 mm long", fits="Power strips up to 72 mm wide",
      walls=4, infill=15)
def cable_tray():
    w, d, h, wall = 216, 82, 52, 3
    body = slab(w, d, h, 5) - pocket(w + 20, d - 2 * wall, h, 0.0, z=3)
    for x in (-w / 2 + wall / 2, w / 2 - wall / 2):
        body = body + block(wall, d - 4, 16, x, 0, 0.5)
    for x, y in grid(8, 2, 25, 34):
        body = body - pocket(13, 24, 20, 4, x, y, -1)
    for x in range(-2, 3):
        for s in (-1, 1):
            hole = bd.Pos(x * 28, s * d / 2, 27) * bd.Rot(90, 0, 0) * bd.extrude(bd.SlotOverall(24, 14, rotation=90), 8, both=True)
            body = body - hole
    for x in (-84, 84):
        for s in (-1, 1):
            tab = bd.make_face(bd.Polyline((0, h), (19, h), (19, h - 4.5), (0, h - 23.5), close=True))
            solid = bd.extrude(bd.Plane.YZ * tab, 11, both=True)
            if s < 0:
                solid = bd.mirror(solid, bd.Plane.XZ)
            body = body + bd.Pos(x, s * (d / 2 - 0.5), 0) * solid - rod(4.6, 80, x, s * (d / 2 + 10), 10) - rod(10, 40, x, s * (d / 2 + 10), h - 46) - cone(10, 4.6, 2.7, x, s * (d / 2 + 10), h - 6.001)
    return Plate([Part("tray", one(body))], view=(-35, 38))


@item(28, "Cord name tags", GROUP, TWO,
      "Ten two-colour tags, so you never pull the wrong plug again. They read from both sides.",
      "Loop a zip tie or Velcro strap through the two slots and round the cord.", needs="Two colours of PLA, zip ties or Velcro strips",
      fits="PC, MONITOR, ROUTER, MODEM, TV, CONSOLE, LAMP, PRINTER, CHARGER, SPEAKER")
def cord_tags():
    words = ["PC", "MONITOR", "ROUTER", "MODEM", "TV", "CONSOLE", "LAMP", "PRINTER", "CHARGER", "SPEAKER"]
    parts, scene = [], []
    for k, word in enumerate(words):
        body, ink = tag(68, 17, 1.8, word, 11.5, r=4, slots=((-29, 0, 3, 11), (-21.5, 0, 3, 11)), x=8, wide=46)
        parts.append(Part(word.lower(), body, 1, ink))
        pose = at((k % 2) * 74, -(k // 2) * 22)
        scene += [(pose * body, "body"), (pose * ink, "ink")]
    return Plate(parts, scene, view=(-15, 58))


@item(29, "Cord winders, set of 4", GROUP, PLA,
      "Two small ones for earbuds and phone cords, two big ones for laptop cords.",
      "Tuck one plug in a slit, wind round the waist, tuck the other end.", fits="Cords up to 3.5 and 5 mm")
def cord_winders():
    def winder(w, d, waist, slit, t):
        face = bd.RectangleRounded(w, d, d * 0.24)
        for s in (-1, 1):
            face = face - bd.Pos(0, s * (d / 2)) * bd.RectangleRounded(w * 0.56, d - waist, min(6, (d - waist) / 2 - 0.1))
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * w * 0.40, sy * d / 2
                face = face - bd.Pos(x, y) * bd.Rectangle(slit * 0.72, d * 0.42) - bd.Pos(x, y - sy * d * 0.21) * bd.Circle(slit / 2)
        return one(finish(bd.extrude(face, t), FOOT, FOOT))

    small, big = winder(78, 40, 18, 3.6, 5), winder(118, 62, 30, 5.2, 6)
    return Plate([Part("small", small, 2), Part("big", big, 2)], [(small, "alt"), (at(0, 62) * big, "body")])


@item(30, "Honeycomb pen cup", GROUP, PLA,
      "Three joined cups at three heights: long pens at the back, scissors in the middle, short things in front.",
      fits="Pens, brushes, scissors", brim=False)
def pen_cup():
    flats, wall = 50, 2.4
    step = flats - wall
    cups = [((0, 0), 100), ((step, 0), 76), ((step / 2, -step * math.sqrt(3) / 2), 54)]
    body = None
    for (x, y), h in cups:
        cup = bd.Pos(x, y, 0) * finish(bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False, rotation=30), h), 0.4)
        body = cup if body is None else body + cup
    for (x, y), h in cups:
        hollow = bd.extrude(bd.RegularPolygon(flats / 2 - wall, 6, major_radius=False, rotation=30), 120)
        body = body - bd.Pos(x, y, 2.2) * bd.chamfer(hollow.faces().sort_by(Z)[0].edges(), 1.5)
    return Plate([Part("cup", one(body))], view=(-18, 30))


@item(31, "Forever calendar", GROUP, TWO,
      "A desk calendar you never buy again: flip and swap 17 two-sided tiles for the day, date and month.",
      "Lean today's four tiles in front. The rest stand in the trough behind them.", needs="Two colours of PLA", fits="Two plates: tiles, then the stand")
def calendar():
    t, h, wide, slim = 2.4, 40, 50, 29
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    pairs = [(months[k], months[k + 1], wide) for k in range(0, 12, 2)]
    pairs += [("MON", "TUE", wide), ("WED", "THU", wide), ("FRI", "SAT", wide), ("SUN", "OFF", wide)]
    pairs += [("0", "1", slim), ("2", "3", slim)] + [(str(k), str(k + 1), slim) for k in range(0, 10, 2)]
    parts, faces = [], {}
    for k, (a, b, w) in enumerate(pairs):
        body, ink = two_faces(slab(w, h, t, 3, foot=0), t, a, b, 21 if w == wide else 33, w - 7)
        name = f"tile_{a}_{b}".lower() + ("_tens" if k in (10, 11) else "")
        parts.append(Part(name, body, 1, ink))
        faces[b if k not in (10, 11) else "t" + b] = (body, ink)
    long, deep = 190, 66
    base = slab(long, deep, 24, 6, round_top=2)
    lean = bd.Rot(-14, 0, 0)
    base = base - bd.Pos(0, -20, 8) * lean * bd.Pos(0, 1.7, 30) * bd.Box(long - 14, 3.4, 60)
    base = base - pocket(long - 14, 14.5, 60, 1.5, 0, 14, 6)
    front = (bd.Pos(0, -20, 8) * lean * bd.Pos(0, -29, 30) * bd.Box(long + 2, 60, 90)) & block(long + 4, 120, 40, 0, 0, 14)
    base = base - front
    base = one(base)
    parts.append(Part("stand", base, plate=2))
    scene = [(base, "body")]
    x = -86
    for key, w in (("THU", wide), ("t1", slim), ("9", slim), ("DEC", wide)):
        body, ink = faces[key]
        pose = bd.Pos(x + w / 2, -20, 8) * lean * bd.Pos(0, 0.5 + t, h / 2) * bd.Rot(90, 0, 0)
        scene += [(pose * body, "alt"), (pose * ink, "body")]
        x += w + 4.5
    for k, key in enumerate(("FEB", "JUN", "TUE")):
        body, ink = faces[key]
        for j in range(3):
            scene.append((bd.Pos(-60 + 60 * k, 10 + 3 * j, 6 + h / 2) * bd.Rot(90, 0, 0) * (body + ink), "alt"))
    return Plate(parts, scene, view=(-18, 24))


@item(32, "USB and memory card stand", GROUP, PLA,
      "Six USB sticks, eight SD cards and eight microSD cards, standing where you can see them.",
      fits="USB-A plugs, SD and microSD cards")
def card_stand():
    w, d, h = 128, 62, 24
    body = slab(w, d, h, 5, round_top=1.2)
    step = bd.extrude(bd.Plane.YZ * bd.make_face(bd.Polyline((-40, 17), (-13, 17), (-13, 30), (-40, 30), close=True)), w, both=True)
    body = body - step
    for k in range(6):
        body = body - pocket(12.8, 5.4, 40, 0.4, (k - 2.5) * 19.5, 21, h - 15)
    for i in range(4):
        for j in range(2):
            body = body - pocket(25, 2.9, 40, 0.3, (i - 1.5) * 30, 7.5 - 12 * j, h - 14)
    for k in range(8):
        body = body - pocket(11.6, 1.5, 40, 0.2, (k - 3.5) * 14.8, -22, 17 - 8)
    return Plate([Part("stand", one(body))], view=(-28, 40))


@item(33, "Under-desk drawer", GROUP, PLA,
      "A slim hidden drawer for keys, pens and cards. The rails screw to the underside of any desk.",
      "Screw both rails up 184 mm apart (inside face to inside face), closed ends to the back, then slide the drawer in.",
      needs="4 wood screws, #8 or 4 mm, 12-16 mm long", fits="Needs 44 mm of free height under the desk")
def desk_drawer():
    w, d, h, lip = 180, 150, 38, 8
    body = slab(w, d, h, 6)
    lips = bd.make_face(bd.Polyline((-w / 2 - lip, h), (w / 2 + lip, h), (w / 2 + lip, h - 3), (w / 2, h - 3 - lip), (-w / 2, h - 3 - lip), (-w / 2 - lip, h - 3), close=True))
    body = body + bd.extrude(bd.Plane.XZ * lips, d / 2 - 7, both=True)
    body = body - pocket(w - 5, d - 5, h, 4, z=2, floor=2)
    body = body - bd.Pos(0, -d / 2, h) * bd.Rot(90, 0, 0) * bd.extrude(bd.RectangleRounded(60, 24, 11), 6, both=True)
    # The rail, web on the bed: flange (screwed up), web, sloping lip.
    side = bd.make_face(bd.Polyline((0, 0), (19, 0), (19, 11.5), (15.7, 11.5), (8.2, 4), (4, 4), (4, 17), (0, 17), close=True))
    rail = bd.extrude(bd.Plane.XZ * side, d / 2, both=True)
    stop = bd.Pos(9.5, d / 2 - 2, 5.75) * bd.Box(19, 4, 11.5)
    rail = rail + stop
    rail = bd.chamfer(rail.faces().sort_by(Z)[0].edges(), FOOT)
    for y in (-50, 50):
        rail = rail - bd.Pos(4, y, 10.5) * bd.Rot(0, 90, 0) * bd.Pos(0, 0, -4) * wood_screw(0, 0, 4)
    left = rail
    right = bd.mirror(rail, bd.Plane.YZ)
    body, left, right = one(body), one(left), one(right)
    # In use: the flange lies under the desk at z=0, the drawer hangs below.
    a = bd.Pos(-w / 2 - lip - 4.6, 0, 0) * bd.Rot(0, 90, 0) * left
    b = bd.Pos(w / 2 + lip + 4.6, 0, 0) * bd.Rot(0, -90, 0) * right
    scene = [(a, "alt"), (b, "alt"), (bd.Pos(0, -70, -4.6 - h) * body, "body"), (bd.Pos(0, 0, 9) * bd.Box(280, 190, 18), "ghost")]
    return Plate([Part("drawer", body), Part("rail_left", left), Part("rail_right", right)], scene, view=(-30, 16))


@item(34, "MagSafe bedside dock", GROUP, PLA,
      "Turns your own MagSafe puck into a stand. The phone snaps on sideways and shows the clock overnight.",
      "Press the puck in, run its cord down the channel and out under the back. Stick the dock down so the phone pulls free.",
      needs="Apple MagSafe charger (56 mm puck), foam tape", fits="iPhones in landscape, in a MagSafe case or bare")
def magsafe_dock():
    lean = 22
    a = math.radians(lean)
    rise = 84
    front = -24
    top = front + rise * math.tan(a)
    face = outline([(front, 0), (66, 0), (66, 6), (top + 15, rise), (top, rise)], corners={2: 4, 3: 6, 4: 3})
    body = bd.extrude(bd.Plane.YZ * face, 36, both=True)
    ends = body.faces().filter_by(bd.Axis.X).sort_by(bd.Axis.X)
    body = bd.chamfer(ends[0].edges() + ends[-1].edges(), 1.5)
    centre = 50
    seat = bd.Pos(0, front + centre * math.tan(a), centre) * bd.Rot(90 - lean, 0, 0)
    body = body - seat * bd.Pos(0, 0, -5.0) * rod(56.5, 40)
    channel = seat * bd.Pos(0, -40, -2.5 + 10) * bd.Box(5.2, 80, 25)
    body = body - channel - bd.Pos(0, 20, 0) * bd.Box(5.2, 140, 11)
    room = bd.extrude(bd.Plane.YZ * outline([(30, 6), (80, 6), (80, 90), (36.6, 60)], r=0), 24, both=True)
    body = one(body - room)
    puck = seat * bd.Pos(0, 0, -4.9) * rod(55.9, 5.4)
    phone = seat * bd.Pos(0, 0, 0.6) * bd.extrude(bd.RectangleRounded(169, 83, 12), 12)
    return Plate([Part("dock", body)], [(body, "body"), (puck, "metal"), (phone, "ghost")], view=(-38, 20))


@item(35, "On a call / Come on in sign", GROUP, TWO,
      "A flip sign for the desk or the door shelf: one side asks for quiet, the other says hello.",
      "Slide the sign into the foot and turn it round to change it.", needs="Two colours of PLA", fits="178 x 60 mm")
def door_sign():
    t = 3.0
    body, ink = two_faces(slab(178, 60, t, 8, foot=0), t, "COME ON IN", "ON A CALL", 24, 156)
    foot = slab(120, 46, 16, 8, round_top=2) - pocket(130, t + 2 * 0.2, 40, 0, z=5)
    foot = one(foot)
    up = bd.Pos(0, -t / 2 + t, 5 + 30) * bd.Rot(90, 0, 0)
    return Plate([Part("sign", body, 1, ink), Part("foot", foot)], [(up * body, "body"), (up * ink, "ink"), (foot, "alt")], view=(-22, 16))


@item(36, "Two-colour desk ruler", GROUP, TWO,
      "150 mm on one edge, 6 inches on the other, with marks laid in flush so they never rub off.",
      "It prints face down. Flip it over when it is cool.", needs="Two colours of PLA", fits="164 x 34 mm, steps of 2 mm and 1/8 inch")
def ruler():
    w, d, t, deep = 164, 34, 2.0, 0.6
    body = slab(w, d, t, 3, foot=0) - rod(6, 9, -75.5, 0, -1)
    marks = None

    def add(shape):
        nonlocal marks
        marks = shape if marks is None else marks + shape

    # Drawn as read, then mirrored into the bottom face.
    for k in range(0, 76):
        long = 8.5 if k % 5 == 0 else 4.5
        add(block(0.62, long, deep, -75 + 2 * k, d / 2 - 0.6 - long / 2))
    for k in range(0, 16):
        add(capitals(str(k), 6.2, deep, min(-75 + 10 * k, 74), d / 2 - 11.8))
    for k in range(0, 49):
        long = 8.5 if k % 8 == 0 else (6.0 if k % 4 == 0 else 4.0)
        add(block(0.62, long, deep, -76.2 + 3.175 * k, -d / 2 + 0.6 + long / 2))
    for k in range(0, 7):
        add(capitals(str(k), 6.2, deep, max(-73, min(-76.2 + 25.4 * k, 74)), -d / 2 + 11.8))
    ink = bd.mirror(marks, bd.Plane.YZ) & slab(w, d, deep, 3, foot=0)
    body = body - ink
    return Plate([Part("ruler", body, 1, ink)], [(flip(body, t), "body"), (flip(ink, t), "ink")], view=(-12, 60))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
