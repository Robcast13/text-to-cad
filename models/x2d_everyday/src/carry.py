"""On the go, 193 to 200: chunky ribs, cut corners, stencil letters."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.form import _shape
from lib.kit import *  # noqa: F403

ROOM, LOOK, STENCIL, PLAIN = "On the go", "Field", "stardos-stencil-700", "barlow-condensed-700"
GROUND = "#CFCBBE"


def stencil(text, cap, x=0.0, y=0.0, **more):
    return letters(text, STENCIL, cap, x, y, **{"track": 0.8, **more})


def plain(text, cap, x=0.0, y=0.0, **more):
    return letters(text, PLAIN, cap, x, y, **{"track": 0.5, **more})


def chop(w, d, c, x=0.0, y=0.0):
    """A rectangle with its four corners cut off."""
    return cut_rect(w, d, (c,) * 4, x, y)


def run(face, x0, x1):
    """An outline drawn in y and z, pulled along x."""
    return prism(face, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)


def contours(face, seed, step=5.2, width=1.0, scale=26.0):
    """The lines of a map: heights of a few soft hills, cut at even steps."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = face.bounds
    hills = [(rng.uniform(x0, x1), rng.uniform(y0, y1), scale * rng.uniform(0.6, 1.3), rng.uniform(12, 34)) for _ in range(9)]
    high = lambda x, y: sum(up * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s)) for cx, cy, s, up in hills)
    land, out = relief(x1 - x0 + 12, y1 - y0 + 12, lambda x, y: high(x + (x0 + x1) / 2, y + (y0 + y1) / 2), 0.8, (x0 + x1) / 2, (y0 + y1) / 2), []
    for level in np.arange(4, land.bounding_box().max.Z, step):
        out.append(_shape(land.m.slice(float(level))).simplify(0.05).boundary.buffer(width / 2))
    lines = merge(out).intersection(face)
    return merge([p for p in shapely.get_parts(lines) if p.area > 3])


# ---------------------------------------------------------------- 193


@item(193, "Two-card phone stand", ROOM, PETG_STRONG,
      "Two flat cards in a pocket. Cross them and they hold a phone upright or on its side.",
      "Push one slot down into the other. It pulls apart just as easily.", fits="Phones to 13 mm thick with their case; each card 98 x 58 x 4 mm", colour=BLUE, look=LOOK)
def two_card_phone_stand():
    t = 4.0
    # From the side: a foot, a hook at the front for the phone, and a back that leans.
    plan = poly((-50, 0), (48, 0), (48, 8), (37, 30), (29, 58), (20, 58), (-8, 13), (-32, 13), (-36, 22), (-44, 22), (-50, 12))
    plan = rounded(plan.difference(poly((-34, -1), (28, -1), (24, 4), (-30, 4))), 1.6, 1.2)
    window = rounded(poly((10, 10), (40, 10), (31.5, 29), (26, 47), (20.5, 47), (8, 26)), 2.2, 0)
    x = 2.0
    middle = 16.0
    a = plan.difference(window.difference(shapely.box(x - 5, -9, x + 5, 99))).difference(shapely.box(x - t / 2 - 0.15, middle, x + t / 2 + 0.15, 99))
    b = plan.difference(window.difference(shapely.box(x - 5, -9, x + 5, 99))).difference(shapely.box(x - t / 2 - 0.15, -9, x + t / 2 + 0.15, middle + 0.2))
    marks = hazard(shapely.box(-22, 6.2, -4, 10.4), 4.6, 0.5, 60)
    cards = [bevel(f, t, 0.4, 0.4) - prism(marks, 9, t - 0.6) for f in (a, b)]
    stand = lambda f, turn: f.at(-x, 0, -t / 2).at(rx=90).at(0, 0, 0.05, turn)
    lean = math.degrees(math.atan2(28 * math.sqrt(0.5), 45))  # the cards cross at a right angle
    phone = lambda f: f.at(rx=90, rz=-90)
    body = phone(prism(rect(74, 152, 0, 76, 10), 8.4)).at(ry=lean)
    glass = phone(prism(rect(69, 147, 0, 76, 8), 0.3, 8.42)).at(ry=lean)
    put = lambda f: f.at(-8.9, 0, 13.1)
    flat = [(cards[0].at(48, -74, 0.05, 12), BLUE), (cards[1].at(66, -8, 0.05, 34), BLACK)]
    scene = pose([(stand(cards[0], 45), BLUE), (stand(cards[1], -45), BLACK), (put(body), "#3A3D42"), (put(glass), "#14213D")], -34, 16, 0, 60)
    return Plate([Part("card_a", cards[0]), Part("card_b", cards[1], colour=BLACK)], scene + flat, view=(-24, 20), ground=GROUND)


# ---------------------------------------------------------------- 194


@item(194, "Gimbal cup holder", ROOM, PETG_STRONG,
      "Two rings swing on crossed pins, so the cup stays level on a boat, a van wall or a tilting desk.",
      "Screw the bracket to a wall or a panel. Push the short pins through the ring into the cup, then the long ones through the bracket into the ring.", needs="Two screws to 5 mm", fits="Cups and cans to 76 mm wide; 128 x 122 x 60 mm", colour=GREY, look=LOOK)
def gimbal_cup_holder():
    t, inner, outer = 14.0, 78.0, 100.0
    # Everything prints flat. Pins cross each ring's wall into a blind hole of the next.
    cup = bevel(circle(inner + 7), 46, 0.8, 1.0) - rod(inner, 99, z=2.6)
    drill = prism(rounded(poly((-9, 9), (9, 9), (9, 27), (0, 36), (-9, 27)), 1.2, 0), 30).at(rx=90).at(0, -inner / 2 + 12, 0)
    cup = cup - union([drill.at(rz=60 * k + 30) for k in range(6)]) - rod(40, 9, z=-1)
    hole = lambda d, x0, x1, z: pin_hole(d, x1 - x0, (x0 + x1) / 2, 0, z)
    axis = 38.0  # above the cup's middle, so it hangs
    for s in (0, 180):
        cup = cup - hole(6.6, inner / 2 - 2, inner / 2 + 9, axis).at(rz=s)
    ring_ = bevel(circle(outer + 5).difference(circle(outer - 11)), t, 0.8, 0.8)
    for s in (0, 180):
        ring_ = ring_ - hole(6.6, 30, 70, t / 2).at(rz=s) - hole(6.3, 30, 70, t / 2).at(rz=s + 90) - hole(10.6, outer / 2, 70, t / 2).at(rz=s + 90)
    ribs_ = union([block(3.2, 1.6, 30, 0, -(outer + 5) / 2, -1).at(rz=a) for a in range(0, 360, 15) if min(a % 90, 90 - a % 90) > 10])
    ring_ = ring_ - ribs_
    # The yoke: a half hoop with a plate for the wall.
    yo, yi = outer + 27, outer + 9
    yoke = merge([circle(yo).difference(shapely.box(-99, -99, 99, 0)), rect(yo, 9, 0, 4.5), rect(9, 14, -(yo - 9) / 2, -5), rect(9, 14, (yo - 9) / 2, -5), chop(74, 15, 5, 0, yo / 2 + 0.5)])
    yoke = rounded(yoke.difference(circle(yi)), 1.0, 1.2)
    body = bevel(yoke, 22, 0.8, 1.0)
    for s in (0, 180):
        body = body - hole(6.3, 40, 80, 11).at(rz=s)
    for x in (-26, 26):
        body = body - pin_hole(5.4, 60, 0, 0, 0).at(rz=90).at(x, yo / 2 - 8, 11) - pin_hole(10.4, 40, 0, 0, 0).at(rz=90).at(x, yo / 2 - 22.6, 11)

    def pin(long):
        """Its fat ring grips the outer hole; the rest turns freely in the inner one."""
        return bevel(circle(10), 2.4, 0.5, 0) + rod(6.44, 1.8, z=2.3) + rod(6.0, long - 2.1, z=2.3) + cone(6.0, 5.0, 0.8, z=long + 0.15)

    far, near = pin(16.8), pin(12.4)  # through the bracket into the ring, and through the ring into the cup
    z_axis = 86.0
    leaning = lambda f: f.at(z=-z_axis).at(rx=-13).at(z=z_axis)
    ring_at = lambda f: f.at(z=-t / 2).at(0, 0, z_axis)
    cup_at = lambda f: f.at(rz=90).at(z=-axis).at(0, 0, z_axis)
    pins = [far.at(z=-(yo / 2 + 2.45)).at(ry=90, rz=s).at(0, 0, z_axis) for s in (0, 180)]
    pins += [near.at(z=-(outer / 2 + 2.45)).at(ry=90, rz=s).at(0, 0, z_axis) for s in (90, 270)]
    wall = [(leaning(block(210, 3, 190, 0, yo / 2 + 9.6, 14)), "#E4DDD0")]
    mug = [(cone(56, 72, 104, z=z_axis - axis + 3.0), "#F3F5F7"), (rod(74, 7, z=z_axis - axis + 107), "#2B2D31"), (cone(74, 66, 5, z=z_axis - axis + 114), "#2B2D31")]
    scene = wall + [(leaning(body.at(z=-11).at(0, 0, z_axis)), GREY), (ring_at(ring_), BLACK), (cup_at(cup), BLUE)] + [(p, BLACK) for p in pins] + mug
    return Plate([Part("bracket", body), Part("ring", ring_, colour=BLACK), Part("cup", cup, colour=BLUE), Part("long_pin", far, n=2, colour=BLACK), Part("short_pin", near, n=2, colour=BLACK)], scene, view=(-28, 22), ground=GROUND)


# ---------------------------------------------------------------- 195


@item(195, "Gym bench caddy", ROOM, PETG,
      "Phone, keys, cards and earbuds in one box that straps to a bench, a rack or a bike frame.",
      "Thread a 25 mm strap through the two loops at the back.", needs="A 25 mm hook-and-loop strap", fits="Phones to 86 mm wide; 168 x 72 x 78 mm", colour=BLACK, look=LOOK)
def gym_bench_caddy():
    w, d, h = 168.0, 62.0, 76.0
    shell = ribs(chop(w, d, 9), h, 38, 2.0, 0.6, foot=1.2, top=1.2, low=6.0, high=h - 16)
    phone = rect(92, 17, -30, -18.5, 3)
    keys = rect(92, 30, -30, 9, 5)
    cards = rect(58, 8, 49.5, -23, 2)
    buds = rect(58, 42.5, 49.5, 5.6, 5)
    body = shell - pocket(phone, 99, 14, 1.0) - pocket(keys, 99, 22, 1.4) - pocket(cards, 99, 34, 0.6) - pocket(buds, 99, 34, 1.4)
    # Hollows underneath, with roofs like a tent's, save half the filament.
    for x, y, wide, deep, up in ((49.5, 2, 52, 44, 5), (-30, 9, 86, 24, 3)):
        tent = [(0 if z < 0 else max(0, z - up), z) for z in (-1, up, up + deep / 2 - 0.6)]
        body = body - loft([np.column_stack([np.array(rect(wide - 2 * by, deep - 2 * by, x, y).exterior.coords)[:-1], np.full(4, z)]) for by, z in tent])
    # A dip in the front, so the phone is easy to take, and drains.
    dip = side(rounded(poly((-56, 99), (-46, 52), (-14, 52), (-4, 99)), 5), 16).at(y=-d / 2)
    body = body - dip - side(rounded(poly((32, 99), (39, 60), (60, 60), (67, 99)), 5), 14).at(y=-d / 2)
    body = body - union([rod(5, 99, x, y, -1) for x, y in ((-60, 9), (-30, 9), (0, 9), (-60, -18.5), (0, -18.5))])
    # Loops for the strap stand on 45 degree shoulders along the back.
    for x in (-50, 50):
        block_ = run(poly((d / 2 - 1.5, 16), (d / 2 + 9, 26.5), (d / 2 + 9, 66), (d / 2 - 1.5, 66)), x - 9, x + 9)
        body = body + block_ - run(poly((d / 2 + 0.6, 24), (d / 2 + 5.0, 28.4), (d / 2 + 5.0, 56), (d / 2 + 0.6, 60.4)), x - 20, x + 20)
    slab = [(block(78, 9.5, 158, -30, -18.5, 14.3, 2), "#3A3D42"), (block(73, 0.4, 152, -30, -23.5, 17.3), "#14213D")]
    card = [(block(54, 0.8, 85.6, 49.5, -24.4 + 1.4 * k, 34.3), c) for k, c in enumerate(("#C9A44A", "#F3F5F7"))]
    bud = [(rounded_box(48, 26, 54, 49.5, 5, 35.6), "#F3F5F7")]
    ring_ = [(prism(ring(30, 26), 1.8).at(rx=80).at(-40, 8, 84), "metal"), (prism(merge([ring(24, 8, 0, -22), rect(9, 32, 0, -46)]), 2.2).at(rx=100).at(-34, 9, 98), "#C9A44A"), (prism(merge([ring(24, 8, 0, -22), rect(9, 32, 0, -46)]), 2.2).at(rx=76, rz=12).at(-48, 14, 96), "metal")]
    return Plate([Part("caddy", body)], [(body, BLACK)] + slab + card + bud + ring_, view=(-28, 30), ground=GROUND)


def rounded_box(w, d, h, x, y, z):
    levels = [(0, 5), (1.5, 2), (4, 0), (h - 4, 0), (h - 1.5, 2), (h, 5)]
    return loft([np.column_stack([np.array(squircle(w - 2 * by, d - 2 * by, 3.4, 160).exterior.coords)[:-1] + (x, y), np.full(160, z + q)]) for q, by in levels])


# ---------------------------------------------------------------- 196


@item(196, "Key organiser", ROOM, PETG_STRONG,
      "Folds up to eight keys between two ribbed scales, like a pocket knife. No jingle.",
      "Stack keys on both screws with the washers between, then tighten until they turn stiffly.", needs="Two M4 x 20 screws with nuts, or Chicago screws",
      fits="Four keys on each end; 92 x 24 x 20 mm", colour=GREY, look=LOOK)
def key_organiser():
    long, wide, t = 92.0, 24.0, 5.0
    face = chop(long, wide, 6.5)
    scale_ = bevel(face, t, 1.0, 0.0)
    grips = merge([rect(3.0, 40, x, 0) for x in np.arange(-21, 22, 6)]).intersection(face.buffer(-2.6))
    scale_ = scale_ - prism(grips, 1.2, -0.001)
    front, back = scale_, scale_
    for s in (-1, 1):
        x = s * (long / 2 - 9)
        front = front - rod(4.3, 20, x, 0, -1) - rod(8.4, 2.6, x, 0, -0.001) - cone(8.4, 4.3, 2.05, x, 0, 2.55)
        nut = move(hexagon(7.3), x, 0)
        back = back - rod(4.3, 20, x, 0, -1) - prism(nut, 2.9, -0.001) - cone(7.3, 4.3, 1.5, x, 0, 2.89)
    washer = bevel(ring(11, 4.6), 1.2, 0.2, 0.2)
    gap = 9.0
    x = long / 2 - 9

    def key(s, level, turn, c, short=0.0):
        blade = merge([circle(20).difference(circle(4.6)), rect(34 - short, 7.4, -19 + short / 2, 0), *[poly((-14 - 4 * k, -3.7), (-16 - 4 * k, -5.4), (-18 - 4 * k, -3.7)) for k in range(4)]])
        f = prism(blade, 1.9)
        return (f if s > 0 else f.at(rz=180)).at(0, 0, 0, turn).at(s * x, 0, t + level), c
    keys = [key(1, 0.1, -62, "#C9A44A"), key(1, 2.3, -24, "metal", 4), key(1, 4.5, 0, "metal"), key(-1, 0.1, 0, "metal"), key(-1, 2.3, 0, "#C9A44A", 3), key(-1, 4.5, 70, "metal")]
    screws = [(rod(4.0, 17, s * x, 0, 1.0), "metal") for s in (-1, 1)] + [(rod(7.8, 2.2, s * x, 0, 2 * t + gap - 2.5), "metal") for s in (-1, 1)]
    whole = [(back, GREY), (front.at(rx=180).at(z=2 * t + gap), GREY)] + keys + screws
    loose = [(washer.at(34, -40, 0.05), BLACK), (washer.at(48, -46, 0.05), BLACK), (washer.at(24, -50, 0.05), BLACK)]
    return Plate([Part("front", front), Part("back", back), Part("washer", washer, n=8, colour=BLACK)], pose(whole, 0, 6, 0, 10) + loose, view=(-14, 34), ground=GROUND)


def hexagon(flats):
    return shapely.Polygon([tuple(polar(flats / math.sqrt(3), 60 * k)) for k in range(6)])


# ---------------------------------------------------------------- 197


@item(197, "Pocket bit case", ROOM, PETG,
      "Ten screwdriver bits in a slim case for a pocket or a glove box. The door slides in a dovetail and clicks.",
      "Press on the tail of a bit and its tip lifts.", fits="25 mm bits with a 1/4 inch hex; 102 x 42 x 13 mm", colour=BLUE, look=LOOK)
def pocket_bit_case():
    n, pitch = 10, 8.6
    long, wide, tall = 102.0, 42.0, 13.4
    face_t, room_l, room_w = 2.2, n * pitch + 1.4, 33.0
    x_in = -room_l / 2 - 2.0
    body = bevel(chop(long, wide, 5), tall, 1.0, 0.8)
    # Each bit lies in a V, its tail over a dip.
    beds = union([prism(poly((-4.15, 99), (-4.15, 5.6), (-2.0, 2.0), (2.0, 2.0), (4.15, 5.6), (4.15, 99)), 27.0, -13.5).at(rx=90).at(x, 0, 0) for x in [(k - (n - 1) / 2) * pitch for k in range(n)]])
    body = body - beds - block(room_l - 1.6, 8.0, 40, 0, -9.0, 1.4)
    groove = lambda g: poly((-(room_w / 2 + 2.2 + g), 0), (room_w / 2 + 2.2 + g, 0), (room_w / 2 + g, face_t + g * 0.3), (-(room_w / 2 + g), face_t + g * 0.3))
    body = body - run(groove(0.22), x_in - 1.0, 99).at(z=tall - face_t) - prism(shapely.box(x_in, -room_w / 2, 99, room_w / 2), 20, 9.4)
    door = run(poly((-(room_w / 2), 0), (room_w / 2, 0), (room_w / 2 + 2.2, face_t), (-(room_w / 2 + 2.2), face_t)), x_in - 0.6, long / 2)
    plan = shapely.box(x_in, -room_w / 2 + 0.4, long / 2, room_w / 2 - 0.4)
    art = merge([stencil("BITS", 15, -16, 0), hazard(shapely.box(16, -11, 34, 11), 7.2, 0.5, 60), frame(plan.buffer(-1.8), 0, 1.2)])
    pull = merge([rect(1.6, 18, q, 0, 0.7) for q in (40, 43.4, 46.8)])
    ink = prism(aff.scale(art, 1, -1, origin=(0, 0)), 0.6)
    door = door - ink - prism(pull, 1.0, -0.001)
    bump = lambda g: union([cone(0.6 + 2 * g, 3.0 + 2 * g, 1.2, long / 2 - 7, s * (room_w / 2 + 1.5), 0) for s in (-1, 1)])
    door = door + bump(0).at(z=face_t - 1.2)
    body = body - bump(0.15).at(rx=180).at(z=tall - face_t + 1.2 + 0.05)
    shut = lambda f: f.at(rx=180).at(z=tall)
    tips = ("#C9CED4", "#B79A54", "#9FA6AD")

    def bit(x, k):
        hexa = prism(hexagon(6.35), 18.5).at(rx=90).at(x, 12.8, 5.75)
        return [(hexa, tips[k % 3]), (cone(6.2, 2.6, 6.4).at(rx=90).at(x, -5.7, 5.75), tips[k % 3])]
    bits = [q for k in range(n) for q in bit((k - (n - 1) / 2) * pitch, k)]
    opened = [(body, BLUE), (shut(door).at(62), BLUE), (shut(ink).at(62), WHITE)] + bits
    closed = [(body, BLUE), (shut(door), BLUE), (shut(ink), WHITE)]
    return Plate([Part("case", body), Part("door", door, ink=ink, plate=2)], pose(opened, -30, 32, 0, 10) + pose(closed, 6, -30, 0, 10), view=(-14, 46), ground=GROUND)


# ---------------------------------------------------------------- 198


@item(198, "Pack-away dice tower", ROOM, PETG,
      "Dice tumble down three ramps behind a clear front and roll out into the tray. For the trip home the tray caps the tower.",
      "Slide the window up from below until it stops. The tray pushes over the tower's front with your dice inside.", fits="Dice to 25 mm; 98 x 166 x 74 mm packed", colour=BLACK, look=LOOK)
def pack_away_dice_tower():
    w, h, d, wall = 88.0, 156.0, 62.0, 3.0
    # Lying on its back: x across, y up the tower, z out to the front.
    plan = chop(w, h, 7)
    body = bevel(plan, d, 1.0, 0.0)
    bay = shapely.box(-w / 2 + wall, -h / 2 + wall, w / 2 - wall, h / 2 + 9)
    body = body - prism(bay.difference(shapely.box(-w, h / 2 - 7, w, h / 2 + 9).difference(shapely.box(-w / 2 + 7, 0, w / 2 - 7, 99))), 99, wall)
    ramps = []
    for y, s in ((58, -1), (24, 1), (-10, -1)):
        ramps.append(line([(s * (w / 2 - 1), y), (s * -9, y - 27)], 3.0))
        ramps.append(line([(s * (w / 2 - 1), y - 12), (s * (w / 2 - 14), y - 8)], 3.0))
    body = body + prism(merge(ramps).intersection(plan.buffer(-1)), d - 5.4)
    # The last slide tips forward: deep at the back, thin at the front.
    slide = run(poly((-h / 2 + 1, wall - 0.5), (-h / 2 + 31, wall - 0.5), (-h / 2 + 4.0, d - 1.0), (-h / 2 + 1, d - 1.0)), -w / 2 + 1, w / 2 - 1)
    body = body + (slide & prism(plan, 99))
    t, door = 2.4, 36.0
    groove = lambda g: poly((-(w / 2 - wall + 1.4 + g), 0), (w / 2 - wall + 1.4 + g, 0), (w / 2 - wall - 0.8 + g, t + g * 0.4), (-(w / 2 - wall - 0.8 + g), t + g * 0.4))
    body = body - (prism(groove(0.24), 400).at(rx=90).at(0, 200, d - t - 0.7) & block(300, h - 3.5, 200, 0, -1.75, 0)) - prism(shapely.box(-w / 2 + wall + 0.8, -h, w / 2 - wall - 0.8, h / 2 - 3.5), 9, d - t - 0.6)
    body = body - prism(shapely.box(-w / 2 + wall, -h / 2 - 5, w / 2 - wall, -h / 2 + 4.05), 20, d - 1.0)
    window_h = h - door - 4.0
    window = prism(poly((-(w / 2 - wall + 1.4), 0), (w / 2 - wall + 1.4, 0), (w / 2 - wall - 0.8, t), (-(w / 2 - wall - 0.8), t)), window_h, -window_h / 2).at(rx=90)
    window = window - prism(merge([stencil("ROLL", 15, 0, 14), hazard(shapely.box(-26, -6, 26, 0), 7, 0.5, 60)]), 3, t - 0.6)
    # A bump in each groove holds the window up.
    for s in (-1, 1):
        body = body + cone(2.4, 1.0, 0.8, s * (w / 2 - wall), -h / 2 + door - 1.6, d - t - 0.75)
    iw, il, deep = w + 1.0, h + 1.0, 30.0
    tray = ribs(chop(iw + 9, il + 9, 9), deep + 2.4, 60, 2.0, 0.6, foot=1.0, top=0.8, low=4.4, high=deep - 3) - prism(chop(iw, il, 7.2), 99, 2.4)
    floor_ = chop(iw - 9, il - 9, 6)
    tray = tray - prism(merge([frame(floor_, 0, 1.4), hazard(shapely.box(-32, -70, 32, -62), 8, 0.5, 60), hazard(shapely.box(-32, 62, 32, 70), 8, 0.5, 60)]), 3, 1.8)
    up = lambda f: f.at(rx=90).at(0, d / 2, h / 2)
    glass = up(window.at(0, -h / 2 + door + window_h / 2, d - t - 0.7))
    dice = lambda x, y, z, a, c: (bevel(rect(16, 16, 0, 0, 2), 16, 1.2, 1.2).at(x, y, z, a), c)
    laid = lambda f: f.at(0, -(d / 2 + il / 2 + 12), 0)
    scene = [(up(body), BLACK), (glass, CLEAR), (laid(tray), BLUE), dice(-14, -70, 2.45, 24, "#F3F5F7"), dice(16, -104, 2.45, -12, "#C8372D"), dice(-18, -128, 2.45, 50, "#E0B13E")]
    return Plate([Part("tower", body), Part("window", window, colour=CLEAR), Part("tray", tray, colour=BLUE)], pose(scene, 0, 50, 0, 24), view=(-24, 26), ground=GROUND)


# ---------------------------------------------------------------- 199


@item(199, "Card deck case", ROOM, PETG,
      "A map on the lid and a quarter-turn lock. It keeps a deck shut in the bottom of a bag.",
      "Push the bar onto the knob's square peg from inside the lid with a drop of glue. Hook the lid in at the far end and turn the knob.", needs="A drop of glue",
      fits="A poker-size deck, 64 x 89 x 20 mm; 124 x 76 x 33 mm", colour=GREY, look=LOOK)
def card_deck_case():
    long, wide, deep, floor = 124.0, 76.0, 20.0, 2.6
    lid_t, wall = 5.4, 4.0
    plan = chop(long, wide, 7)
    tall = floor + deep + 0.8
    deck_x = -long / 2 + wall + 46.2
    lock_x = 46.8
    body = ribs(plan, tall, 36, 1.8, 0.6, foot=1.2, top=0.8, low=5.0, high=tall - 4)
    room = rect(92.4, 67.0, deck_x, 0, 2.4)
    body = body - pocket(room, 99, floor, 0.6) - prism(circle(24, deck_x, -wide / 2 + 1), 99, floor + 9) - prism(circle(24, deck_x, wide / 2 - 1), 99, floor + 9)
    bay = rect(20.4, 46, lock_x, 0, 3)
    body = body - pocket(bay, 99, floor, 0.6)
    # A ledge on each side reaches over the bar once it has turned; 45 degrees beneath.
    ledge = prism(poly((10.3, tall - 5.2), (6.7, tall - 1.6), (6.7, tall), (10.3, tall)), 18.0, -9.0).at(rx=90)
    body = body + ledge.at(x=lock_x) + ledge.at(rz=180).at(x=lock_x)
    # The far end hooks under the rim.
    hook_y, x_w = 40.0, -long / 2 + wall
    body = body - prism(poly((x_w + 0.2, tall - 6.6), (x_w - 1.5, tall - 6.6), (x_w - 1.5, tall - 5.15), (x_w + 0.2, tall - 3.45)), hook_y + 1, -(hook_y + 1) / 2).at(rx=90)
    lid = bevel(plan, lid_t, 0.6, 0.0)
    rimmed = rect(91.6, 66.2, deck_x, 0, 2)
    flipx = lambda f: aff.scale(f, -1, 1, origin=(0, 0))
    lip = rimmed.difference(rimmed.buffer(-2.0))
    lid = lid + prism(flipx(lip.difference(circle(27, deck_x, -wide / 2 + 1)).difference(circle(27, deck_x, wide / 2 - 1))), 2.0, lid_t - 0.01)
    # A tongue on the lid's end, bent outwards under the rim: it prints as a small hook.
    x_end = -long / 2 + wall + 0.5
    claw = poly((x_end + 3.0, 0), (x_end, 0), (x_end, 3.6), (x_end - 1.6, 5.2), (x_end - 1.6, 6.0), (x_end + 1.0, 6.0), (x_end + 3.0, 4.0))
    claw_ = prism(claw, hook_y - 1, -(hook_y - 1) / 2).at(rx=90)
    lid = lid + (claw_.at(z=lid_t - 0.01).mirror(1, 0, 0))
    bore = lambda q: rod(q, 40, -lock_x, 0, -1)
    lid = lid - bore(8.5)
    field = plan.buffer(-3.4, join_style="mitre").difference(circle(30, lock_x, 0))
    art = contours(field.buffer(-2.6, join_style="mitre"), 7)
    art = merge([art, frame(plan.buffer(-3.4, join_style="mitre"), 0, 1.3).difference(circle(30, lock_x, 0)), ring(28.4, 26.2, lock_x, 0)])
    ink = prism(flipx(art), 0.6)
    lid = lid - ink
    # The knob stands on the lid; its stem ends in a square peg that the bar presses onto.
    grip = rounded(merge([circle(15), rect(24.0, 8.4, 0, 0, 3)]), 1.0, 2.0)
    knob = bevel(grip, 5.0, 0.8, 0.0) + rod(8.0, lid_t + 0.35, z=4.95) + prism(rect(5.0, 5.0, 0, 0, 0.6), 5.4, 5.0 + lid_t + 0.25)
    bar = prism(rect(30, 8.4), 9, -1) & (rod(19.6, 1.21) + cone(19.6, 13.8, 2.9, z=1.2))  # round slopes, so it turns under the ledges
    bar = bar + bevel(circle(11.0), 1.75, 0, 0.3, z=4.05) - prism(rect(5.16, 5.16), 9, -1)
    up = lambda f: f.flip(lid_t).at(z=tall)
    sit = lambda f, a: f.at(z=-5.05).at(rz=a).flip(lid_t).at(lock_x, 0, tall)
    bar_at = lambda a: bar.at(rz=a).at(lock_x, 0, tall - 6.1)
    shut = [(body, GREY), (up(lid), GREY), (up(ink), WHITE), (sit(knob, 0), BLUE), (bar_at(0), BLUE)]
    # Open: the lid leans beside the case, the deck lies in it.
    lean = lambda f: f.at(rx=62).at(0, 62, 36.4)
    whole = lambda f: f.flip(lid_t)
    opened = [(body, GREY)] + [(lean(whole(f)), c) for f, c in ((lid, GREY), (ink, WHITE))] + [(lean(knob.at(z=-5.05).at(rz=90).flip(lid_t).at(lock_x, 0, 0)), BLUE), (lean(bar.at(rz=90).at(lock_x, 0, -6.1)), BLUE)]
    opened += [(rect_block(88.9, 63.5, 16.4, deck_x, 0, floor + 0.05), "#F4F1EA"), (rect_block(88.9, 63.5, 0.6, deck_x, 0, floor + 16.5), "#7A2E3A"), (prism(frame(rect(80, 55, deck_x, 0, 2), 0, 1.4), 0.3, floor + 17.1), "#F4F1EA")]
    return Plate([Part("case", body), Part("lid", lid, ink=ink, plate=2), Part("knob", knob, colour=BLUE), Part("bar", bar, colour=BLUE)], pose(shut, -34, -66, 0, 12) + pose(opened, 26, 34, 0, 12), view=(-14, 40), ground=GROUND)


def rect_block(w, d, h, x, y, z):
    return prism(rect(w, d, x, y, 3), h, z)


# ---------------------------------------------------------------- 200


@item(200, "Secret box", ROOM, PETG,
      "It will not twist open however hard you try. Turn it upside down first, and the lock lets go.",
      "Drop the three pins in the holes in the body's rim, fill the box, set the foot on, twist to line up the ribs and stand it upright.",
      fits="Inside 58 mm wide, 50 mm deep; 88 mm across, 74 mm tall", colour=BLACK, look=LOOK)
def secret_box():
    d, bore, r_pin = 88.0, 62.0, 37.6
    body_h, foot_h, neck = 60.0, 13.0, 9.0
    # The body prints with its closed end down. In its wall: three deep holes for loose pins, and a turning channel.
    outer = lambda h, **more: ribs(circle(d), h, 24, 1.8, 0.62, **more)
    body = outer(body_h, foot=1.6, top=0.6, low=6, high=body_h - 5) - pocket(circle(bore), 99, 3.0, 1.0)
    pins_at = [90 + 120 * k for k in range(3)]
    for a in pins_at:
        x, y = polar(r_pin, -a)  # it goes on upside down, which mirrors it
        body = body - rod(5.7, 40, x, y, body_h - 14.4)
    lug0, travel, half = 30.0, 34.0, 9.0  # where a lug sits when shut, how far it turns, half its width

    def shelf(grow, z0, a0, a1):
        """The lug's solid, seen from the foot: its lower face slopes at 45 degrees."""
        rows = []
        for k in range(24):
            z = 0.2 * k
            reach = min(2.2, max(0, z + 0.1)) if z < 4.6 else 0
            rows.append(prism(sector(bore / 2 - 2.4, bore / 2 - 0.35 + reach + grow, a0, a1), 0.205, z0 + z))
        return union(rows)
    lugs = [lug0 + 120 * k for k in range(3)]
    # The foot, foot down: a neck with three lugs, and a dimple under each pin.
    foot = outer(foot_h, foot=1.6, top=0.6, low=4.2, high=foot_h - 3.4) + rod(bore - 0.7, neck, z=foot_h - 0.05)
    foot = foot + union([shelf(0, foot_h + 2.6, a - half, a + half) for a in lugs]) - (rod(bore - 6, 40, z=3.0))
    for a in pins_at:
        x, y = polar(r_pin, a)
        foot = foot - rod(5.9, 40, x, y, foot_h - 6.4) - cone(5.9, 7.2, 0.7, x, y, foot_h - 0.65)
    # The channel, cut in the body as it stands upside down on the foot.
    seat = lambda f: f.at(rx=180).at(z=body_h + foot_h + 0.15)  # body as used, its open end down on the foot
    unseat = lambda f: f.at(z=-(body_h + foot_h + 0.15)).at(rx=-180)
    wide = 2.0
    cut = union([shelf(0.45, foot_h + 2.6 - 0.35, a - half - wide, a + half + travel) + shelf(0.45, foot_h + 2.6 + 0.35, a - half - wide, a + half + travel) for a in lugs])
    way_in = union([prism(sector(bore / 2 - 2.4, bore / 2 + 2.35, a + travel - half - wide, a + half + travel), 12.0, foot_h - 1) for a in lugs])
    body = body - unseat(cut + way_in)
    # Its closed end: a target of rings and a word that gives nothing away.
    face = circle(d - 12)
    art = merge([ring(76, 73.4), ring(70, 68.8), stencil("NOPE", 12.6, 0, 0), rays(29.0, 32.4, 48, 0.4)])
    ink = prism(aff.scale(art.intersection(face), -1, 1, origin=(0, 0)), 0.6)
    body = body - ink
    pin = bevel(circle(5.0), 12.0, 0.6, 0.6)
    stand = lambda turn: [(foot, BLUE), (seat(body).at(rz=turn), BLACK), (seat(ink).at(rz=turn), WHITE)]
    held = [(pin.at(*polar(r_pin, a), foot_h - 6.35), GREY) for a in pins_at]
    # Beside it, turned over and open: the pins have dropped back into the wall.
    loose = [(body, BLACK), (foot.at(rx=180).at(z=foot_h + neck).at(rx=68).at(0, 92, 41), BLUE)]
    loose += [(pin.at(*polar(r_pin, -a), body_h - 14.35), GREY) for a in pins_at]
    loose += [(rod(24.3, 1.8).at(rx=14 * k - 20, rz=60 * k).at(9 * math.cos(2 * k), 9 * math.sin(2 * k), 8 + 5 * k), "#C9A44A") for k in range(6)]
    return Plate([Part("body", body, ink=ink), Part("foot", foot, colour=BLUE), Part("pin", pin, n=3, colour=GREY)], pose(stand(0) + held, -50, -40, 0, 172) + pose(loose, 46, 18), view=(-16, 38), ground=GROUND)
