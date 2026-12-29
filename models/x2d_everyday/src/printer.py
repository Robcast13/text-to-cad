"""Models 1-18: the printer's corner. `cad run src/printer.py` opens them."""

import math

import build123d as bd

from lib.catalog import AUX, PETG, PETG_STRONG, PLA, PLA_FAST, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Printer & filament"


@item(1, "Purge catch bin", GROUP, PLA_FAST,
      "Stands behind the printer and catches the purged filament that falls out of the back.",
      "Push it under the rear chute with the tall side away from the printer. Lift it out by the slot to empty it.",
      fits="170 x 110 mm of shelf behind the printer")
def purge_bin():
    w, d, tall, low = 170, 110, 105, 70
    body = bin_box(w, d, tall, wall=1.8, base=1.8, r=12, lip=0)
    slope = bd.extrude(bd.Plane.YZ * bd.make_face(bd.Polyline((-d, low), (-d / 2 + 25, low), (d / 2 - 25, tall), (d, tall), (d, tall + 50), (-d, tall + 50), close=True)), w, both=True)
    body = body - slope
    grip = bd.Pos(0, d / 2, tall - 20) * bd.Rot(90, 0, 0) * bd.extrude(bd.SlotOverall(46, 22), 10, both=True)
    body = one(body - grip)
    return Plate([Part("bin", body)], view=(-40, 32))


@item(2, "Build plate rack", GROUP, PLA,
      "Keeps five spare build plates upright, so they stay flat, clean and easy to grab.",
      "Stand plates on their long edge, handle up.", fits="Any 256 mm class plate up to 3 mm thick")
def plate_rack():
    span, deep, high, pitch = 150, 122, 46, 23
    body = slab(span, deep, 5, 8) - pocket(span - 56, deep - 40, 20, 6, z=-1)
    for x in (-span / 2 + 11, span / 2 - 11):
        body = body + at(x) * slab(22, deep, high, 6, foot=0, round_top=2)
    for k in range(5):
        y = (k - 2) * pitch
        cut = bd.extrude(bd.Plane.YZ * bd.make_face(bd.Polyline((y - 1.9, 6), (y + 1.9, 6), (y + 1.9, 34), (y + 5.5, high + 1), (y - 5.5, high + 1), (y - 1.9, 34), close=True)), span, both=True)
        body = body - cut
    body = one(body)
    plates = [(block(256, 0.8, 256, 0, (k - 2) * pitch, 6), "metal") for k in range(0, 5, 2)]
    return Plate([Part("rack", body)], [(body, "body")] + plates, view=(-55, 24))


@item(3, "Print-side tool caddy", GROUP, PLA,
      "One place for flush cutters, tweezers, a scraper, a glue stick, a brush and a deburring tool.",
      "Pockets are open at the top and 48 mm deep.", fits="Glue sticks up to 31 mm, cutters up to 66 mm across the handles")
def tool_caddy():
    w, d, h = 178, 62, 56
    body = slab(w, d, h, 8, round_top=1.5)
    deep = 6
    cuts = [
        pocket(68, 24, 90, 4, -49, 14, deep), pocket(68, 18, 90, 4, -49, -15, deep),
        rod(31.5, 90, 7, 11, deep), pocket(31, 11, 90, 3, 7, -20, deep),
        pocket(48, 9, 90, 2, 55, 21, deep),
        rod(15, 90, 39.5, 1, deep), rod(15, 90, 57.5, 1, deep), rod(12, 90, 75, 1, deep),
    ]
    cuts += [rod(q, 90, 36 + 11.5 * k, -19, deep + 14) for k, q in enumerate((3.2, 4.2, 5.4, 7.0))]
    for c in cuts:
        body = body - c
    return Plate([Part("caddy", one(body))], view=(-30, 42))


@item(4, "Hex key stand", GROUP, PLA,
      "Holds the eight common hex keys upright, each hole marked with its size.",
      fits="1.5, 2, 2.5, 3, 4, 5, 6 and 8 mm keys")
def hexkey_stand():
    sizes = ["1.5", "2", "2.5", "3", "4", "5", "6", "8"]
    pitch, h = 17, 30
    w = pitch * len(sizes) + 6
    body = slab(w, 38, h, 5)
    front = bd.extrude(bd.Plane.YZ * bd.make_face(bd.Polyline((-19.1, 14), (-19.1, h + 1), (-3, h + 1), (-3, h), close=True)), w, both=True)
    body = body - front
    slope = math.degrees(math.atan2(h - 14, 16.1))
    for k, name in enumerate(sizes):
        x = (k - 3.5) * pitch
        across = float(name) * 1.155 + 0.5
        body = body - rod(across, 40, x, 7, 4) - cone(across, across + 3, 1.5, x, 7, h - 1.45)
        mark = capitals(name, 8.0, 1.2, wide=14)
        body = body - bd.Pos(x, -11, h - 16 * 0.5 - 0.6) * bd.Rot(slope, 0, 0) * bd.Pos(0, 0, 0) * mark
    return Plate([Part("stand", one(body))], view=(-25, 38))


def screw_cap(d, h, pitch, extra=0.35, roof=2.4, grip=24):
    """A cap with a thread inside, printed roof down. `d` is the jar's thread."""
    outer = d + 2 * extra + 5
    body = disc(outer, h, 0.8)
    for k in range(grip):
        a = 2 * math.pi * k / grip
        body = body - rod(2.6, h + 2, (outer / 2 + 0.5) * math.cos(a), (outer / 2 + 0.5) * math.sin(a), -1)
    return tapped(body, d, h - roof, pitch, extra, z=roof)


@item(5, "In-spool desiccant can", GROUP, PETG,
      "Fills the empty middle of a spool with drying beads, so filament stays dry in the box or the AMS.",
      "Fill two thirds with 2-5 mm silica beads, screw the cap on and drop it in the spool's hub. Take the beads out to dry them.",
      needs="Silica gel beads, 2 mm or bigger", fits="Spool hubs 52 mm and wider, such as Bambu's 55 mm", brim=True)
def hub_dryer():
    d, h = 47, 56
    body = disc(d, h - 11, 0.6) + bd.Pos(0, 0, h - 11.01) * thread_rod(43, 11, 3)
    room = bd.chamfer(rod(43.6, 42).faces().sort_by(Z)[-1].edges(), 3.7)
    body = body - rod(36.2, h, 0, 0, 1.8) - bd.Pos(0, 0, 1.8) * room
    for k in range(20):
        body = body - bd.Rot(0, 0, 18 * k) * block(12, 1.5, 34, d / 2, 0, 5)
        body = body - bd.Rot(0, 0, 18 * k) * block(7, 1.5, 6, 12.5, 0, -1)
    cap = screw_cap(43, 12, 3)
    for k in range(12):
        cap = cap - bd.Rot(0, 0, 30 * k) * block(9, 1.5, 6, 11.5, 0, -1)
    body, cap = one(body), one(cap)
    scene = [(body, "body"), (bd.Pos(0, 0, h + 14) * bd.Rot(180, 0, 0) * cap, "alt")]
    return Plate([Part("can", body), Part("cap", cap)], scene)


@item(6, "Desiccant pods", GROUP, PETG,
      "Two flat vented boxes of drying beads for a dry box, a drawer or a cereal container of filament.",
      "Fill, then press the lid in until it clicks.", needs="Silica gel beads, 2 mm or bigger", fits="About 35 g of beads each")
def desiccant_pods():
    w, d, h = 78, 50, 22
    lid_w, lid_d = w - 4 - 2 * SNUG, d - 4 - 2 * SNUG
    # A ledge under the lid slopes out of the wall, so it prints unsupported.
    slope = bd.loft([bd.Pos(0, 0, h - 7.5) * bd.RectangleRounded(w - 4, d - 4, 4), bd.Pos(0, 0, h - 5.5) * bd.RectangleRounded(w - 7, d - 7, 2.5)])
    body = slab(w, d, h, 6) - pocket(w - 4, d - 4, h - 7.5 - 1.6, 4, z=1.6, floor=0.8) - slope
    body = body - pocket(w - 7, d - 7, 9, 2.5, z=h - 5.51) - pocket(w - 4, d - 4, 9, 4, z=h - 4)
    bump = 0.35
    for s in (-1, 1):
        body = body - bd.Pos(0, s * (d / 2 - 2), h - 1.8) * bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(bump + 0.45), 15, both=True)
    for x, y in grid(9, 2, 7.4, 21):
        body = body - pocket(1.5, 17, 5, 0.7, x, y, -1)
    lid = slab(lid_w, lid_d, 3.6, 4, 0.3)
    for s in (-1, 1):
        lid = lid + bd.Pos(0, s * (lid_d / 2 - 0.35), 1.8) * bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(0.75), 13, both=True)
    for x, y in grid(9, 2, 7.0, 20):
        lid = lid - pocket(1.5, 16, 8, 0.7, x, y, -1)
    lid = lid - pocket(14, 1.8, 3, 0.8, 0, -lid_d / 2, 2.2)
    body, lid = one(body), one(lid)
    scene = [(body, "body"), (at(0, 0, h + 8) * lid, "alt"), (at(95) * body, "body"), (at(95, 0, h - 3.7) * lid, "alt")]
    return Plate([Part("box", body, 2), Part("lid", lid, 2)], scene)


@item(7, "Filament end clips, set of 12", GROUP, PETG,
      "Snaps the loose end of a spool to the strand beside it, so it never slips under and tangles.",
      "Push one side over the loose end, the other over the next strand.", fits="1.75 mm filament", brim=True)
def filament_clips():
    r, wall, gap, pitch = 0.95, 1.5, 1.35, 5.4
    outer = r + wall
    shape = None
    for s in (-1, 1):
        ring = bd.Pos(s * pitch / 2, 0) * bd.Circle(outer)
        shape = ring if shape is None else shape + ring
    shape = shape + bd.Rectangle(pitch, 2 * outer * 0.8) + bd.Pos(0, -outer - 1.0) * bd.RectangleRounded(pitch + 2 * outer, 3.4, 1.2)
    for s in (-1, 1):
        mouth = bd.make_face(bd.Polyline((s * pitch / 2 - gap / 2, 0), (s * pitch / 2 + gap / 2, 0), (s * pitch / 2 + gap / 2, 1.5), (s * pitch / 2 + 1.7, outer + 0.1), (s * pitch / 2 - 1.7, outer + 0.1), (s * pitch / 2 - gap / 2, 1.5), close=True))
        shape = shape - bd.Pos(s * pitch / 2, 0) * bd.Circle(r) - mouth
    body = one(bd.extrude(shape, 9))
    return Plate([Part("clip", body, 12)], [(at(14 * i, 0, 0, 20 * i) * body, "body") for i in range(3)])


@item(8, "Filament swatch cards", GROUP, PLA,
      "One card per filament: see its colour at five thicknesses, feel the finish and write the name on it.",
      "Print the plate once per spool. The window steps are 0.4, 0.8, 1.2, 1.6 and 2 mm.", fits="6 cards a plate, 6 mm ring hole")
def swatch_cards():
    w, d, t = 86, 38, 2.4
    body = slab(w, d, t, 4, 0) - rod(6, 9, -w / 2 + 7, d / 2 - 7, -1)
    for k in range(5):
        x, step = -17.6 + 13.2 * k, 0.4 * (k + 1)
        body = body - pocket(12, 14, 9, 1, x + 1, -8.5, step)
    body = body - pocket(60, 12, 9, 1.5, 9, 10, t - 0.4)
    return Plate([Part("card", one(body), 6)], [(at(0, 44 * i) * one(body), "body") for i in range(2)], view=(-20, 50))


@item(9, "Spool material tags", GROUP, TWO,
      "Two-colour tags that say what is on each spool, readable from both sides.",
      "Hang one on the spool's rim hole with a zip tie, or stick it on the dry box.", needs="Two colours of PLA", fits="PLA x3, PETG x3, TPU, ABS, ASA and DRY ME")
def spool_tags():
    parts, scene = [], []
    names = [("PLA", 3), ("PETG", 3), ("TPU", 1), ("ABS", 1), ("ASA", 1), ("DRY ME", 1)]
    for k, (name, n) in enumerate(names):
        body, ink = tag(66, 24, 1.8, name, 17, r=5, hole=(-26, 0, 6), x=5.5, wide=44)
        parts.append(Part("tag_" + name.lower().replace(" ", "_"), body, n, ink))
        pose = at((k % 2) * 72, -(k // 2) * 30)
        scene += [(pose * body, "body"), (pose * ink, "ink")]
    return Plate(parts, scene, view=(-15, 58))


@item(10, "Fit gauge", GROUP, PLA,
      "Shows which gap your printer needs for parts that slide, press or click together.",
      "Push the pin into each hole. The first it slides through is your sliding fit; the last that grips is your press fit.",
      fits="0.10 to 0.45 mm gaps on a 10 mm pin")
def fit_gauge():
    gaps = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45]
    w = 17 * len(gaps) + 6
    plate = slab(w, 34, 8, 5)
    for k, g in enumerate(gaps):
        x = (k - (len(gaps) - 1) / 2) * 17
        plate = plate - rod(10 + 2 * g, 12, x, 6, -1) - cone(10 + 2 * g, 11.4 + 2 * g, 0.7, x, 6, 7.31) - cone(11.4 + 2 * g, 10 + 2 * g, 0.7, x, 6, -0.01)
        plate = plate - capitals(f".{round(g * 100):02d}", 8.5, 2, x, -9.5, 7.2)
    pin = knob(22, 6, 6, 4) + rod(10, 16, 0, 0, 5.99)
    pin = bd.chamfer(pin.faces().sort_by(Z)[-1].edges(), 0.8)
    plate, pin = one(plate), one(pin)
    return Plate([Part("gauge", plate), Part("pin", pin)], [(plate, "body"), (at(-25.5, 6, 26) * bd.Rot(180, 0, 0) * pin, "alt")])


@item(11, "Dry box tube port, set of 4", GROUP, PETG,
      "Turns any cereal container into a dry box: filament leaves through a sealed 4 mm PTFE tube.",
      "Drill a 16.5 mm hole, put the port through and tighten the nut. Push the tube in from outside.",
      needs="4 mm PTFE tube, a 16.5 mm drill or step bit", fits="Walls up to 8 mm thick")
def drybox_port():
    body = hexagon(24, 5)
    body = bd.chamfer(body.faces().sort_by(Z)[0].edges(), 0.5)
    body = body + bd.Pos(0, 0, 4.99) * thread_rod(16, 15, 2.5)
    body = body - rod(4.25, 40, 0, 0, 7) - rod(2.6, 40, 0, 0, -1) - cone(7, 2.4, 4, 0, 0, -0.01) - cone(4.25, 5.4, 0.8, 0, 0, 19.2)
    nut = hexagon(24, 7)
    nut = bd.chamfer(nut.faces().sort_by(Z)[0].edges() + nut.faces().sort_by(Z)[-1].edges(), 0.5)
    nut = tapped(nut, 16, 7, 2.5, 0.3, through=True)
    body, nut = one(body), one(nut)
    scene = [(body, "body"), (at(0, 0, 14) * nut, "alt"), (at(34) * body, "body"), (at(34, 26) * nut, "alt"), (at(0, 26) * body, "body")]
    return Plate([Part("port", body, 4), Part("nut", nut, 4)], scene)


def clip_strip(bore, count, pitch, length, wall=1.8, base=2.4, mouth=0.72, side=5.0):
    """Snap rings on a flat foot, printed on their side."""
    outer = bore / 2 + wall
    width = pitch * (count - 1) + 2 * outer + 2 * side
    shape = bd.Pos(0, base / 2) * bd.Rectangle(width, base)
    centre = base + outer - 0.6
    for k in range(count):
        x = (k - (count - 1) / 2) * pitch
        shape = shape + bd.Pos(x, centre) * bd.Circle(outer) + bd.Pos(x, base + 0.6) * bd.Rectangle(outer * 1.5, 1.6)
    for k in range(count):
        x = (k - (count - 1) / 2) * pitch
        half, top = bore * mouth / 2, centre + outer + 0.1
        shape = shape - bd.Pos(x, centre) * bd.Circle(bore / 2)
        shape = shape - bd.make_face(bd.Polyline((x - half, centre), (x + half, centre), (x + half, centre + bore * 0.4), (x + half + wall * 0.7, top), (x - half - wall * 0.7, top), (x - half, centre + bore * 0.4), close=True))
    return one(bd.extrude(shape, length))


@item(12, "PTFE tube clips, set of 8", GROUP, PETG,
      "Stick-on clips that route the printer's feed tubes along the back or a shelf, one or two at a time.",
      "Clean the surface, stick the flat foot down with foam tape and press the tube in.",
      needs="Double-sided foam tape", fits="4 mm outside diameter tube", brim=True)
def tube_clips():
    single, double = clip_strip(4.15, 1, 0, 14), clip_strip(4.15, 2, 9.5, 14)
    up = bd.Rot(90, 0, 0)
    tubes = [(bd.Pos(x, 0, 2.4 + 3.275) * bd.Rot(90, 0, 0) * bd.extrude(bd.Circle(2), 40, both=True), "ghost") for x in (0, 30 - 4.75, 30 + 4.75)]
    scene = [(up * single, "body"), (at(30) * up * double, "body")] + tubes
    return Plate([Part("single", single, 4), Part("double", double, 4)], scene)


@item(13, "Benchtop spool stand", GROUP, PLA_STRONG,
      "Feeds a spool from the desk when it does not fit the AMS, for drying, respooling or the rear feed.",
      "Push the two crossbars into the frames, lay the axle in the top notches, flat side down.",
      fits="Spools up to 210 mm across and 85 mm wide with a 25 mm hub or bigger")
def spool_stand():
    t, axle_h = 8, 118
    frame = outline([(-65, 0), (65, 0), (65, 12), (19, 126), (-19, 126), (-65, 12)], corners={0: 4, 1: 4, 2: 8, 3: 7, 4: 7, 5: 8})
    window = outline([(-42, 16), (42, 16), (13, 90), (-13, 90)], r=6)
    frame = frame - window
    r = 11 + 0.3
    notch = bd.make_face(bd.Polyline((-r, axle_h - 8.3), (r, axle_h - 8.3), (r, axle_h + 2), (r + 3, 140), (-r - 3, 140), (-r, axle_h + 2), close=True))
    frame = frame - notch
    body = finish(bd.extrude(frame, t), FOOT, FOOT)
    for x in (-46, 46):
        body = body - pocket(10 + 2 * SNUG, 6 + 2 * SNUG, 20, 0.5, x, 8, -1)
    inner = 90
    bar = slab(inner, 14, 6, 1.5) + slab(inner + 2 * t, 10, 6, 0.8)
    axle = bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(11), (inner + 2 * t + 10) / 2, both=True)
    axle = bd.Pos(0, 0, 8) * axle & block(200, 40, 40)
    axle = bd.chamfer(axle.faces().sort_by(bd.Axis.X)[0].edges() + axle.faces().sort_by(bd.Axis.X)[-1].edges(), 0.8)
    body, bar, axle = one(body), one(bar), one(axle)
    stand = bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0)
    pose = [(bd.Pos(x, 0, 0) * stand * body, "body") for x in (inner / 2, -inner / 2 - t)]
    pose += [(bd.Pos(0, y, 8 - 3) * bar, "alt") for y in (-46, 46)] + [(bd.Pos(0, 0, axle_h - 8) * axle, "alt")]
    spool = bd.Rot(0, 90, 0) * (bd.extrude(bd.Circle(100) - bd.Circle(27), 2.5) + bd.Pos(0, 0, 64) * bd.extrude(bd.Circle(100) - bd.Circle(27), 2.5) + bd.extrude(bd.Circle(80) - bd.Circle(27), 66))
    pose.append((bd.Pos(-33, 0, axle_h + 11 - 27) * spool, "ghost"))
    return Plate([
        Part("frame", body, 2, place=((-46, -55, 0), (46, -55, 180))),
        Part("crossbar", bar, 2, place=((-56, 32, 0), (-56, 54, 0))),
        Part("axle", axle, place=((56, 43, 0),)),
    ], pose, view=(-50, 18))


@item(14, "Linking spool cradles", GROUP, PLA_FAST,
      "Stands spools on their rim on a shelf without rolling. Links side by side for as many as you own.",
      "Slide the tab of one into the groove of the next. Print the plate again for more.",
      fits="1 kg spools 195 to 205 mm across, up to 72 mm wide")
def spool_cradle():
    w, long, rail = 74, 150, 12
    seat, radius = 7.0, 102
    side = bd.make_face(bd.Polyline((-long / 2, 0), (long / 2, 0), (long / 2, 36), (long / 2 - 8, 38), (-long / 2 + 8, 38), (-long / 2, 36), close=True))
    side = side - bd.Pos(0, seat + radius) * bd.Circle(radius)
    rails = None
    for x in (-w / 2, w / 2 - rail):
        one_rail = bd.Pos(x, 0, 0) * bd.extrude(bd.Plane.YZ * side, rail)
        rails = one_rail if rails is None else rails + one_rail
    body = rails
    for y in (-long / 2 + 7, long / 2 - 7):
        body = body + block(w, 14, 14, 0, y)
    body = body + block(w, 24, 5, 0, 0)
    body = bd.chamfer(body.faces().sort_by(Z)[0].edges(), FOOT)
    key = outline([(0, -4), (5, -7), (5, 7), (0, 4)])
    for y in (-58, 58):
        body = body + bd.Pos(w / 2 - 0.01, y, 0) * finish(bd.extrude(key, 12), 0, 0.6)
        body = body - bd.Pos(-w / 2 - 0.01, y, -1) * bd.extrude(bd.offset(key, 0.3), 30)
    body = one(body)
    spool = bd.Rot(0, 90, 0) * (bd.extrude(bd.Circle(100) - bd.Circle(27), 2.5) + bd.Pos(0, 0, 64) * bd.extrude(bd.Circle(100) - bd.Circle(27), 2.5) + bd.extrude(bd.Circle(80) - bd.Circle(27), 66))
    return Plate([Part("cradle", body, 2)], [(body, "body"), (at(w) * body, "body"), (bd.Pos(-33, 0, seat + 100) * spool, "ghost")], view=(-55, 25))


@item(15, "Sorting tray with spout", GROUP, PLA,
      "Holds the screws and bits of one job, then pours them back into the bag or box.",
      fits="165 x 105 mm")
def sort_tray():
    pts = [(-70, -52), (45, -52), (95, -11), (95, 11), (45, 52), (-70, 52)]
    corners = {0: 14, 1: 14, 4: 14, 5: 14}
    face = outline(pts, corners=corners)
    body = finish(bd.extrude(face, 22), 0.6)
    inner = bd.offset(face, -2)
    cut = bd.chamfer(bd.extrude(inner, 40).faces().sort_by(Z)[0].edges(), 2)
    body = body - bd.Pos(0, 0, 1.6) * cut - block(12, 18, 40, 94, 0, 1.6)
    return Plate([Part("tray", one(body))], view=(35, 45))


def sliding_box(w, d, h, nx, ny, wall=2.4, rib=1.6, lid_t=2.6):
    """A divided box whose lid slides in from +x, held by 45 degree edges."""
    body = slab(w, d, h, 3)
    cw, cd = (w - 2 * wall - (nx - 1) * rib) / nx, (d - 2 * wall - (ny - 1) * rib) / ny
    top = h - lid_t
    for i in range(nx):
        for j in range(ny):
            x = -w / 2 + wall + cw / 2 + i * (cw + rib)
            y = -d / 2 + wall + cd / 2 + j * (cd + rib)
            body = body - pocket(cw, cd, h, 2.5, x, y, 1.6, floor=1.0)
    half = d / 2 - wall + 1.0
    slot = bd.make_face(bd.Polyline((-half, 0), (half, 0), (half - lid_t, lid_t + 0.01), (-half + lid_t, lid_t + 0.01), close=True))
    run = w - wall
    body = body - bd.Pos(-w / 2 + wall, 0, top) * bd.extrude(bd.Plane.YZ * slot, w)
    g = 0.22
    lid_face = bd.make_face(bd.Polyline((-half + g, 0), (half - g, 0), (half - g - lid_t + 0.2, lid_t - 0.2), (-half + g + lid_t - 0.2, lid_t - 0.2), close=True))
    lid = bd.extrude(bd.Plane.YZ * lid_face, run - 0.3)
    lid = bd.Pos(-(run - 0.3) / 2, 0, 0) * lid
    return one(body), lid, run


@item(16, "Spare parts case", GROUP, PLA,
      "Eight compartments under one sliding lid, for spare nozzles, screws, tubes and hotend bits.",
      "The lid slides in from the open end. A small dimple keeps it shut.", fits="136 x 86 x 28 mm")
def spares_case():
    w, d, h = 136, 86, 28
    body, lid, run = sliding_box(w, d, h, 4, 2)
    lid = lid - pocket(20, 7, 5, 3, run / 2 - 14, 0, 1.2)
    # A bump on the lid's underside drops into a hollow at the closed end.
    lid = one(lid)
    scene = [(body, "body"), (bd.Pos(w / 2 - run / 2 + 48, 0, h - 2.6) * lid, "alt")]
    return Plate([Part("case", body), Part("lid", lid)], scene, view=(-40, 40))


@item(17, "Print lifter wedges", GROUP, PLA_STRONG,
      "Two thin wedges that slide under a finished print and lift it without scratching the plate.",
      "Let the plate cool and flex it first. Print another when the edge wears.", fits="35 and 60 mm wide", brim=False)
def lifter():
    def wedge(width, long):
        side = bd.make_face(bd.Polyline((0, 0), (long, 0), (long, 0.45), (long * 0.55, 6), (0, 6), close=True))
        body = bd.Pos(-long / 2, 0, 0) * bd.extrude(bd.Plane.XZ * side, width / 2, both=True)
        mask = bd.extrude(bd.RectangleRounded(long, width, 7), 20)
        body = body & mask
        body = body - rod(7, 20, -long / 2 + 10, 0, -1)
        for k in range(5):
            body = body - bd.Pos(-long / 2 + 22 + 5 * k, 0, 6.4) * bd.Rot(90, 0, 0) * bd.extrude(bd.Circle(1.2), width, both=True)
        return one(body)
    a, b = wedge(35, 105), wedge(60, 105)
    return Plate([Part("narrow", a), Part("wide", b)], [(a, "body"), (at(0, 58) * b, "alt")])


@item(18, "Stick-on tool holster", GROUP, PLA,
      "Hangs the scraper, cutters and tweezers on the printer's flat side, where your hand already is.",
      "Stick it to a clean, flat side panel below the glass with foam tape. Do not cover a vent.",
      needs="Double-sided foam tape", fits="Tools up to 44 x 16 mm at the neck")
def side_holster():
    w, d, h = 150, 26, 48
    body = slab(w, d, h, 5, round_top=1.2)
    cuts = [(-48, 46, 17), (4, 46, 17), (45, 24, 9), (66.5, 9, 9)]
    for x, cw, cd in cuts:
        body = body - pocket(cw, cd, 90, 2.5, x, 1.0 if cd > 10 else 0, -1)
    body = body - pocket(3.4, 3.4, 90, 1.6, 45, -9.0, -1) - pocket(3.4, 3.4, 90, 1.6, 66.5, -9.0, -1)
    for x in (-48, 4):
        body = body - block(18, 30, 26, x, -12, h - 16)
    return Plate([Part("holster", one(body))], view=(-25, 35))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
