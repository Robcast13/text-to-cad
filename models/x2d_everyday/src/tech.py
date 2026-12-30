"""Desk and tech, 149 to 162: soft-cornered boxes, one dial, stripes."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Desk and tech", "Retro", "righteous-400"
GROUND = "#D8D2C6"


def words(text, cap, x=0.0, y=0.0, **more):
    return letters(text, FONT, cap, x, y, **{"track": 0.3, **more})


# ---------------------------------------------------------------- 149


@item(149, "Weighted tape dispenser", ROOM, PETG,
      "Heavy enough to tear tape with one hand: fill the hollow base with coins or dry sand.",
      "Fill the base, press the floor on and set the roll on its hub. The teeth are printed. For a cleaner cut, glue on the metal strip from an old dispenser.",
      needs="About 300 g of coins or dry sand", fits="Tape to 20 mm wide and 62 mm across on a 25 mm core; 148 x 52 x 72 mm", colour=BLUE, look=LOOK)
def weighted_tape_dispenser():
    wide, wall = 52.0, 3.0
    axle = (-30.0, 45.0)
    # From the side: a big round shoulder over the roll, sloping down to the teeth.
    outline = rounded(merge([circle(76, axle[0], 34), rect(76, 34, axle[0], 17), poly((-60, 0), (74, 0), (74, 36), (62, 36), (axle[0] + 20, 66), (axle[0], 60))]), 5, 24)
    outline = outline.intersection(shapely.box(-90, 0, 90, 90))
    body = bevel(outline, wide, 1.6, 1.6).at(z=-wide / 2).at(rx=90)
    # Three stripes follow the outline on both sides, each thinner than the last.
    lines = merge([outline.buffer(-q).difference(outline.buffer(-q - w)) for q, w in ((5.0, 4.0), (11.6, 2.6), (16.8, 1.4))])
    body = body - side(lines, 1.6).at(y=-wide / 2) - side(lines, 1.6).at(y=wide / 2)
    well = merge([circle(66, *axle), shapely.box(axle[0] - 33, axle[1], axle[0] + 33, 99), poly((axle[0], axle[1]), (axle[0] + 33, axle[1]), (56, 41), (56, 99), (axle[0], 99))])
    body = body - side(well, 21.4)
    body = body - side(merge([circle(8.6, *axle), shapely.box(axle[0] - 4.3, axle[1], axle[0] + 4.3, 99)]), 32)
    # The hollow: straight walls, then a roof at 45 degrees. A floor plate closes it.
    room = poly((-(wide / 2 - wall), -1), (wide / 2 - wall, -1), (wide / 2 - wall, 8), (3.0, 8 + wide / 2 - wall - 3.0), (-3.0, 8 + wide / 2 - wall - 3.0), (-(wide / 2 - wall), 8))
    hollow = prism(room, 126).at(rx=90, rz=90).at(-60, 0, 0) & side(merge([shapely.box(-90, -2, 90, 9.6), poly((-90, 9), (90, 9), (54, 45), (-90, 45))]), 90)
    hollow = hollow & (union([block(400, 200, 8.8), side(poly((-61.5, 0), (90, 0), (90, 60), (-20, 60), (-61.5, 18)), 200)]))
    body = body - hollow
    floor_ = shapely.box(-60, -(wide / 2 - wall), 66, wide / 2 - wall)
    plate_ = prism(floor_.buffer(-0.12), 2.6)
    body = body - prism(floor_, 2.62, -0.001)
    # The teeth, on a lip at the front.
    teeth = merge([poly((74 - 0.6, y - 1.25), (74 + 2.6, y), (74 - 0.6, y + 1.25)) for y in np.arange(-11.25, 11.3, 2.5)] + [shapely.box(72, -12.5, 73.8, 12.5)])
    body = body + prism(teeth, 2.4, 33.6) + loft([np.column_stack([np.array([(70, -12.6), (x, -12.6), (x, 12.6), (70, 12.6)]), np.full(4, z)]) for x, z in ((73.9, 30.0), (74.0, 30.6), (75.6, 33.65))])
    axle_ = bevel(circle(8.0), 31.0, 0.4, 0.4)
    hub = bevel(circle(24.6), 19.4, 0.5, 0.5) - rod(8.2, 40, z=-1)
    lie_ = lambda f: f.at(rx=90).at(axle[0], 0, axle[1])
    tape = [(lie_(prism(ring(56, 25.6), 19, -9.5)), "glass"), (lie_(prism(ring(27.6, 25.4), 19.2, -9.6)), "#E9E2D2")]
    return Plate([Part("body", body), Part("floor", plate_), Part("hub", hub, colour=BLACK), Part("axle", axle_, colour=BLACK)],
                 [(body, BLUE), (plate_, BLUE), (lie_(hub.at(z=-9.7)), BLACK), (lie_(axle_.at(z=-15.5)), BLACK)] + tape, view=(-34, 24), ground=GROUND)


# ---------------------------------------------------------------- 150


@item(150, "Flat-pack laptop riser", ROOM, PETG_STRONG,
      "Lifts a laptop to a better height and lets air under it. Four flat pieces slot together, no screws.",
      "Push the two cross bars down into the sides. It pulls apart to travel.", fits="Laptops to 17 inches; 228 x 236 x 116 mm", colour=BLACK, look=LOOK)
def flat_pack_laptop_riser():
    t = 8.0
    # A side, drawn as it stands: front at the left, the laptop leaning on the slope with a lip at its foot.
    front, back = 52.0, 112.0
    plan = poly((-112, 0), (112, 0), (112, back - 6), (104, back), (-98, front), (-98, front + 13), (-112, front + 13))
    plan = rounded(plan, 7, 3)
    holes = merge([rounded(poly((-92 + 12, 14), (-28, 14), (-28, 57), (-80, 42)), 6, 0), circle(52, 14, 41), rounded(poly((56, 14), (96, 14), (96, 92), (56, 80)), 6, 0)])
    rings_ = ring(70, 64, 14, 41)
    body_face = rounded(plan.difference(holes).difference(rounded(shapely.box(-62, -30, 62, 5.0), 3)), 1.0, 1.0)
    # Slots for the bars open at the top edge of the front and the rear post.
    slots_ = (-20.5, 48.0)
    line_y = lambda x: front + (x + 98) * (back - front) / 202
    cuts = merge([rect(t + 0.4, 44, x, line_y(x)) for x in slots_])
    side_ = bevel(body_face.difference(cuts), t, 0.8, 0.8) - prism(rings_.intersection(body_face.buffer(-1)), 5, t - 0.8)
    bar_h = 40.0
    bar = rect(222, bar_h, 0, 0, 6)
    # Bars drop in from above: their notches open downwards and take the lower half.
    bar = bar.difference(merge([rect(t + 0.4, bar_h, s * 88, -bar_h / 2) for s in (-1, 1)]))
    windows = merge([rect(30, 16, x, 9, 7.9) for x in (-57, -19, 19, 57)])
    bar_ = bevel(rounded(bar.difference(windows), 0.8, 0.8), t, 0.7, 0.7)
    stand = lambda f, s: f.at(z=-t / 2).at(rx=90, rz=90).at(s * 88, 0, 0)

    def across_(x):
        low = line_y(x) - 42.0  # the bars drop until their notches meet the slots
        return bar_.at(z=-t / 2).at(rx=90).at(0, x, low + bar_h / 2 + 0.05)
    tilt = math.degrees(math.atan2(back - front, 202))
    machine = [(prism(rect(320, 222, 0, 0, 12), 9), "#C9CED4"), (prism(rect(270, 104, 0, 38, 3), 0.4, 9), "#2B2D31"), (prism(rect(110, 66, 0, -62, 4), 0.3, 9), "#BCC2C8")]
    screen = [(prism(rect(320, 214, 0, 107, 12), 5), "#C9CED4"), (prism(rect(306, 198, 0, 107, 4), 0.4, 5), "#14213D")]
    on = lambda f: f.at(rx=tilt).at(0, 5.6, line_y(5.6) + 0.4)
    laptop = [(on(f.at(0, 14.5, 0)), c) for f, c in machine] + [(on(f.at(rx=104).at(0, 121.5, 9.5)), c) for f, c in screen]
    scene = [(stand(side_, -1), BLACK), (stand(side_, 1), BLACK)] + [(across_(x), BLUE) for x in slots_] + laptop
    return Plate([Part("side", side_, n=2), Part("bar", bar_, n=2, colour=BLUE)], scene, view=(-30, 7), ground=GROUND)


# ---------------------------------------------------------------- 152 and 201: cable winders


def mainspring(wall, arbor, thick, length, gap=0.65, strain=0.013):
    """The middle line of a flat spring as it prints, arbor end first: coils close together against the wall,
    then easing in to the arbor. It is drawn backwards from the wound spring, every coil lying on the next, so
    that winding bends no part of it past `strain`."""
    s = np.linspace(0, length, 6000)
    ds, inner = s[1], arbor + thick / 2
    wound = 1 / np.sqrt(inner**2 + s * (thick + 0.06) / np.pi)
    packed = np.sqrt(np.maximum((wall - thick / 2) ** 2 - (length - s) * (thick + gap) / np.pi, inner**2))
    r = np.maximum.accumulate(np.minimum(1 / np.maximum(wound - 2 * strain / thick, 1e-6), packed))
    r[0] = inner
    for k in range(1, len(r)):
        r[k] = min(r[k], r[k - 1] + 0.35 * ds)
    a = -np.concatenate([[0], np.cumsum(np.sqrt(ds**2 - np.diff(r) ** 2) * 2 / (r[1:] + r[:-1]))])
    return np.column_stack([r * np.cos(a - a[-1]), r * np.sin(a - a[-1])])  # its outer end lies at angle 0


def winder(case, inner, cord, tip, hub, spring, tall, square, teeth, tooth, pivot, pawl, notch, window, pegs, ports, tab):
    """The parts of a push-button winder and the heights they sit at. `cord` is the thickest cable, `tip` the spool's radius.
    Pulling the cable turns the spool anticlockwise and winds the spring; the pawl holds each tooth until the button lifts it."""
    floor, disc_t, channel, lid_t = 2.4, 4.0, cord + 1.6, 2.4  # the cable lies in the channel, on the disc
    disc_z = floor + tall + 1.8
    top, lever_z, wall = disc_z + disc_t + channel, disc_z - 1.0, tip + 0.9  # the lever clears the spring
    line_, arbor_r, thick = spring
    post = square - 4.5

    def run(x, y):
        """Where the cable crosses the ring on its straight run to a port: from a full spool to an empty one."""
        far, at, full, cos = math.hypot(x, y), math.degrees(math.atan2(y, x)), tip - 2.5, lambda q: math.degrees(math.acos(q))
        graze = math.degrees((cord / 2 + 1) / wall / math.sqrt(1 - (full / (wall + 0.8)) ** 2))
        return at - cos(full / far) + cos(full / wall) - graze, at - cos(hub / far) + cos(hub / (wall + 1.6)) + math.degrees((cord / 2 + 1) / wall)

    # The base. A ring round the spool keeps the cable on its disc.
    body = bevel(case, top, 1.0) - pocket(inner, 60, floor, 0.8)
    body = body + rod(post, disc_z + 2.4 - floor, z=floor - 0.6) + cone(post + 2.2, post, 1.1, z=floor)
    body = body + rod(9.4, lever_z - 0.3 - floor + 0.6, *pivot, z=floor - 0.6) + rod(5.8, top - floor, *pivot, z=floor)
    guide = ring(2 * wall + 3.2, 2 * wall).difference(move(rect(12, 3.5, wall), turn=tab))
    body = body + prism(guide, top - floor + 0.6, floor - 0.6) - prism(sector(wall - 1, wall + 1.7, *window), 60, lever_z - 0.4)
    body = body + union([rod(9.5, top - floor, x, y, floor) for x, y in pegs])
    for x, y, turn in ports:  # each end leaves between two round shoulders
        shoulder = move(shapely.box(-9, -15, 20, 15), turn=turn)
        neck = cord / 2 + 7
        gap = move(rect(34, 2 * neck, -3, 0).difference(merge([circle(12, 0, neck), circle(12, 0, -neck)])), turn=turn)
        solid = move(shoulder, x, y).intersection(case.buffer(-0.5)).difference(circle(2 * wall))
        body = body + prism(solid, top - floor, floor) - prism(merge([move(gap, x, y), sector(wall - 1, wall + 1.7, *run(x, y))]), 20, disc_z + disc_t - 0.4)
    body = body - prism(notch, 60, lever_z - 0.4)
    body = body - union([rod(4.3, 9, x, y, top - 7) for x, y in pegs]) - rod(3.3, 9, *pivot, z=top - 5)

    # The spring: its outer end is a tab that drops into a slot in the ring.
    root = merge([circle(2 * arbor_r + 0.4), line(line_[: len(line_) // 60], thick, "flat")])
    end = merge([shapely.box(wall - 0.5 - thick, -1.5, wall + 4.6, 1.5), rect(2.4, 8, wall + 3.4, 0, 0.8)])
    heel = rounded(merge([end, line(line_[-len(line_) // 60:], thick, "flat")]), 0.0, 1.0).intersection(circle(2 * wall - 0.4))
    seat = rounded(rect(square, square), 1.0)
    coil = merge([move(line(line_, thick, "flat"), turn=tab), move(merge([rounded(root, 0.0, 0.8), end, heel]), turn=tab)])
    coil = coil.difference(seat.buffer(0.2)).simplify(0.01)
    coil = prism(coil.buffer(-0.12), 0.21) + prism(coil, tall - 0.2, 0.2)  # a hair slimmer at the bed: the coils must not fuse there

    # What turns: a square arbor under a disc with a ratchet rim and a hub the cable runs through.
    arbor = bevel(seat, disc_z - floor + 2.8, 0.4, 0.4) - rod(post + 0.5, 60, z=-1) - cone(post + 3.2, post + 0.5, 1.4, z=-0.01)
    step = 360 / teeth
    rim = shapely.Polygon(np.vstack([polar(tip - 2 * t, step * (k + t * 0.999) + tooth) for k in range(teeth) for t in (0, 0.33, 0.66, 1)]))
    lobes = rounded(circle(2 * hub).difference(cable_way(hub).buffer(cord * 0.5625, quad_segs=12)), 4.0, 0.1)
    spool = prism(rim, disc_t) + bevel(lobes, channel - 0.5, 0, 0.5, z=disc_t)
    mid = (hub + tip - 2) / 2
    arrow = sector(mid - 1.5, mid + 1.5, 100, 150).union(shapely.Polygon([polar(mid - 4, 149), polar(mid + 4, 149), polar(mid, 149 + 520 / mid)]))
    spool = spool - prism(seat.buffer(0.15), 3.0) - prism(arrow, 1, disc_t - 0.6)
    spool = spool - union([cone(11, 14.2, 1.7, *polar(mid, a), disc_t - 1.6) for a in (0, 200, 270)])

    # The button is one end of the pawl, tall enough to fill its notch; a thin leaf keeps the other end in the ratchet.
    def button(pressed=0.0):
        hook, arm, head, leaf = pawl(pressed)
        flat = rounded(merge([hook, arm, head, circle(9.0, *pivot)]), 0.3, 0.8).union(leaf).difference(circle(6.3, *pivot))
        clear = run(*ports[0][:2])[0]
        fence = merge([hook.difference(sector(0, 99, clear, clear + 60)), arm, head, circle(9.0, *pivot)]).difference(circle(2 * wall))
        fence = rounded(fence, 0.3).difference(circle(6.3, *pivot))  # stands in for the ring where that is cut away
        return prism(flat, 6.0) + prism(fence, top - lever_z - 0.4)

    lid = bevel(case, lid_t, 1.0) + union([bevel(circle(4.25, -x, y), 6.4, 0, 0.6, z=lid_t - 0.01) for x, y in pegs])  # printed face down
    lid = lid + bevel(circle(3.2, -pivot[0], pivot[1]), 4.4, 0, 0.5, z=lid_t - 0.01)
    return body, coil, arbor, spool, button, lid, {"floor": floor, "disc": disc_z, "lever": lever_z, "cable": disc_z + disc_t + 0.8, "top": top, "lid": lid_t, "cord": cord}


def cable_way(hub):
    """An easy S through the hub that comes out leaning the way the cable winds."""
    t = np.linspace(-1, 1, 121)
    r, a = (hub + 4) * np.abs(t), 1.5 * np.abs(t) ** 1.5
    return shapely.LineString(np.column_stack([np.sign(t) * r * np.cos(a), np.sign(t) * r * np.sin(a)]))


def soft(points):
    """A run of points with its corners eased."""
    p = np.asarray(points, float)
    for _ in range(3):
        cut = np.stack([0.75 * p[:-1] + 0.25 * p[1:], 0.25 * p[:-1] + 0.75 * p[1:]], 1).reshape(-1, 2)
        p = np.vstack([p[:1], cut, p[-1:]])
    return p


def winder_scene(made, hub, turns, ends, plugs):
    """The winder with a pale cable half out, seen through its lid. `ends` starts at the two ports."""
    body, coil, arbor, spool, button, lid, z = made
    pale, level, cord = "#E9ECEF", z["cable"], z["cord"] * 0.85
    start = math.degrees(1.5 * (hub / (hub + 4)) ** 1.5)
    x, y = ends[0][0]
    leaves = lambda out: math.degrees(math.atan2(y, x) - math.acos(out / math.hypot(x, y)))  # the straight run to the port starts here
    out = hub + 0.55 * z["cord"] + 1.9 * z["cord"] * turns
    for _ in range(9):  # that angle hangs on how far the coil has grown, and that on the angle
        sweep = 360 * turns + (leaves(out) - start) % 360
        out = hub + 0.55 * z["cord"] + 1.9 * z["cord"] * sweep / 360
    wrap = [line([polar(r, a) for r, a in zip(np.linspace(hub + 0.55 * z["cord"], out, 240), np.linspace(q, q + sweep, 240))], cord) for q in (start, start + 180)]
    ends = [np.vstack([polar(out, start + sweep + 180 * k), e]) for k, e in enumerate(ends)]
    middle = cable_way(hub).intersection(circle(2 * hub + 2)).buffer(cord / 2)
    scene = [(body, BLACK), (coil.at(z=z["floor"] + 0.2), BLACK), (arbor.at(z=z["floor"] + 0.2), BLACK), (spool.at(z=z["disc"]), BLUE),
             (button(1.0).at(z=z["lever"]), BLUE), (lid.flip(z["lid"]).at(z=z["top"]), CLEAR)]
    scene += [(prism(merge(wrap).difference(circle(2 * hub + 0.4)).union(middle), cord, level), pale)]
    scene += [(prism(line(soft(e), cord - 0.4), cord, level), pale) for e in ends]
    for x, y, side in plugs:
        scene += [(block(20, 11, 5, x, y, level - 1, 2), pale), (block(9, 8, 2.6, x + 13 * side, y, level + 0.2, 1.2), "metal")]
    return scene


def winder_parts(made):
    body, coil, arbor, spool, button, lid, _ = made
    return [Part("base", body), Part("spring", coil, plate=2), Part("arbor", arbor, plate=2), Part("spool", spool, colour=BLUE),
            Part("button", button(), colour=BLUE), Part("lid", lid, colour=CLEAR)]


HOW_WINDER = ("Drop the spring in with its tab in the slot, then the square peg, the spool and the button. Turn the spool {} turns along its arrow and no "
              "further: it clicks and holds. Lay the middle of the cable in the slot, bring one end out at each side, press the lid on, press the "
              "button. Leave it wound in when idle, so the spring keeps its pull.")


@item(152, "Push-button cable winder", ROOM, PETG_STRONG,
      "Pull both ends of a charging cable out and it stays where you stop. Press the button and a printed spring winds it back in.",
      HOW_WINDER.format("4 and a half"), fits="116 x 120 x 34 mm; a soft cable up to 1.2 m (4 ft) long and 4 mm thick", colour=BLACK, look=LOOK)
def push_button_cable_winder():
    half, tip, hub = 58.0, 45.5, 22.0
    case = rect(2 * half, 2 * half, r=30)
    pivot = np.array([16.0, -50.2])

    def pawl(pressed):
        hook = shapely.Polygon(np.vstack([polar(43.9, -45.7), polar(50.6, -45.0), polar(50.9, np.linspace(-47, -72, 14)), polar(46.6, np.linspace(-72, -52, 12))]))
        leaf = line([pivot + (2, -2.4), pivot + (9, -3.0), (40.5, -53.6 + 1.4 * pressed)], 1.0)
        return hook, shapely.box(-9, -55.0, 16, -51.4), rect(19.4, 7.2, 0, -58.1, 1.2), leaf

    made = winder(case, rect(2 * half - 4.8, 2 * half - 4.8, r=27.6), 4.0, tip, hub, (mainspring(46.2, 9.0, 1.2, 2200), 9.0, 1.2), 18.0, 12.0, 30, -45.3,
                  pivot, pawl, rect(21.2, 14, -0.4, -half), (-86, -43.4), [(39, 39), (-39, 39), (-39.5, -39.5)], [(53.5, -26.0, 0), (-53.5, 26.0, 180)], 90)
    ends = [[(53.5, -26.4), (75, -26), (110, -34), (147.9, -30)], [(-53.5, 26.4), (-75, 26), (-104, 30), (-126.9, 22)]]
    scene = winder_scene(made, hub, 1, ends, [(158, -30, 1), (-137, 21, -1)])
    return Plate(winder_parts(made), scene, view=(-14, 44), ground=GROUND)


@item(201, "Round cable winder, 6 ft", ROOM, PETG_STRONG,
      "The push-button winder as a plain round puck, with room and spring enough for a braided 6 ft USB-C cable. Pull both ends out, press the button and it winds back in.",
      "Print plate 1 first, the small test block: if your cable drops into its slot and sits below the top, it fits. " + HOW_WINDER.format("5 and a half"),
      fits="155 mm across, 39 mm tall; a braided or plain cable of 6 ft (1.8 m) up to 5 mm thick, or 2 m up to 4.5 mm", colour=BLACK, look=LOOK)
def round_cable_winder():
    out, tip, hub, cord = 77.5, 65.0, 32.0, 5.0
    case, wall = circle(2 * out), out - 2.4
    pivot = polar(70.4, -77.6)

    def pawl(pressed):
        hook = shapely.Polygon(np.vstack([polar(63.4, -58.9), polar(69.1, -58.3), polar(69.4, np.linspace(-60, -77, 12)), polar(66.2, np.linspace(-77, -63, 12))]))
        leaf = line(np.vstack([pivot + (1.5, -1.5), polar(np.linspace(72.9, 75.8 - 1.4 * pressed, 14), np.linspace(-73, -50, 14))]), 1.2)
        return hook, sector(69.3, 72.9, -97.5, -77), sector(71.3, out + 3.6, -97.1, -82.9), leaf

    made = list(winder(case, circle(2 * wall), cord, tip, hub, (mainspring(65.7, 10.5, 1.6, 3200), 10.5, 1.6), 22.0, 13.0, 42, -58.6,
                       pivot, pawl, sector(wall - 2, out + 5, -98.5, -82.4), (-100.2, -56.7), [polar(71.3, a) for a in (45, 135, 215, -27)],
                       [(72.0, 0, 30), (-72.0, 0, 210)], 90))
    edge = circle(2 * out + 9).difference(case.buffer(-0.7))
    made[0] = made[0] - prism(edge, 1.2, 10.0) - prism(edge, 0.8, 12.6)
    made[5] = made[5] - prism(merge([ring(2 * r + w, 2 * r - w) for r, w in ((71.0, 2.4), (67.1, 1.6), (64.1, 0.8))]), 0.6, -0.001)
    # The hub's slot and the channel's depth, in a block that prints in minutes.
    test = bevel(rect(46, 26, r=5), 2.0 + cord + 1.1, 0.6, 0.6) - prism(rect(60, cord * 1.125), 20, 2.0)
    test = test - prism(merge([words("CABLE", 5.0, 0, 5.4), words("TEST", 5.0, 0, -10.4)]), 2, 1.5 + cord + 1.0)
    ends = [[(71.5, 0.3), (81, 5.6), (95, 12), (111, 4), (129, -3)], [(-71.5, -0.3), (-81, -5.6), (-93, -11), (-105, -4), (-117, 0)]]
    scene = winder_scene(made, hub, 2, ends, [(139, -3, 1), (-127, 0, -1)])
    return Plate([Part("cable_test", test, plate=0)] + winder_parts(made), scene, view=(-14, 50), ground=GROUND)


# ---------------------------------------------------------------- 151


@item(151, "Arch headphone stand", ROOM, PETG,
      "Three nested arches like a drawn rainbow. Headphones hang over the big one, a watch or cable over the small one.",
      "Push the legs into the foot. The arches print lying down, so the layers run along them.", fits="250 mm tall, 160 x 112 mm foot", colour=BLACK, look=LOOK)
def arch_headphone_stand():
    parts, scene, foot_h, sink = [], [], 20.0, 14.0
    arches = [("outer", 130.0, 234.0, 13.0, 46.0, BLACK), ("middle", 96.0, 217.0, 11.0, 36.0, BLUE), ("inner", 66.0, 202.0, 11.0, 26.0, GREY)]
    foot = bevel(rect(160, 112, 0, 0, 30), foot_h, 0.8, 2.0)
    for name, w, tall, wall, deep, colour in arches:
        outer = merge([circle(w, 0, tall - w / 2), rect(w, tall - w / 2, 0, (tall - w / 2) / 2)])
        inner = merge([circle(w - 2 * wall, 0, tall - w / 2), rect(w - 2 * wall, tall - w / 2 + 1, 0, (tall - w / 2) / 2 - 0.5)])
        arch = bevel(outer.difference(inner), deep, 1.2, 1.2)
        # A groove along the middle of each face, and dots on the big one.
        mid = merge([circle(w - wall + 2, 0, tall - w / 2), rect(w - wall + 2, tall - w / 2, 0, (tall - w / 2) / 2)]).difference(merge([circle(w - wall - 2, 0, tall - w / 2), rect(w - wall - 2, tall - w / 2 + 1, 0, (tall - w / 2) / 2 - 0.5)]))
        mid = mid.intersection(rect(300, 400, 0, 200 + 22))
        arch = arch - prism(mid, 2, deep - 0.8) - prism(mid, 1.8, -1)
        parts.append(Part(f"{name}_arch", arch, colour=colour))
        up = arch.at(rx=90).at(0, deep / 2, foot_h - sink)
        scene.append((up, colour))
        for s in (-1, 1):
            foot = foot - block(wall + 0.5, deep + 0.5, 40, s * (w - wall) / 2, 0, foot_h - sink - 0.2)
    parts.append(Part("foot", foot, plate=2))
    scene.append((foot, BLACK))
    head = []
    band = merge([circle(152, 0, 178)]).difference(circle(134, 0, 178)).intersection(rect(300, 200, 0, 278))
    head += [(side(band, 24).at(z=2), "#3A3D42")]
    for s in (-1, 1):
        head += [(rod(66, 24).at(ry=90 * s).at(s * 62, 0, 160), "#2B2D31"), (rod(58, 12).at(ry=90 * s).at(s * 56, 0, 160), "#8C949C")]
    return Plate(parts, scene, view=(-24, 16), ground=GROUND)


# ---------------------------------------------------------------- 153


@item(153, "Geared phone stand", ROOM, PETG_STRONG,
      "Roll the thumb wheel and a worm gear tips the phone to exactly the angle you want. It holds there by itself.",
      "Drop the worm in its trough, pin the toothed quadrant between the cheeks, push the cradle on. Charge through the gap in the lip.",
      fits="Phones to 13 mm thick with a case; tilts from about 45 to 85 degrees", colour=BLACK, look=LOOK)
def geared_phone_stand():
    pitch, teeth = 6.0, 42
    r = pitch * teeth / 2 / math.pi
    worm_z, worm_r, quad_t = 17.4, 8.0, 19.2
    pivot = worm_z + worm_r + r
    base_h = 19.4
    along = lambda f, x: f.at(rx=90, rz=90).at(x, 0, 0)  # an outline in y and z, pulled along x
    body = bevel(rect(88, 128, 0, 2, 22), base_h, 0.8, 1.6)
    cheek = rounded(poly((-26, 0), (26, 0), (10, pivot), (-10, pivot)).union(circle(20, 0, pivot)), 2)
    body = body + along(prism(cheek, 6), 9.9) + along(prism(cheek, 6), -15.9)
    for s in (-1, 1):  # three stripes run over the deck beside the gears
        body = body - prism(merge([rect(2.6, 200, s * (24 + 5.2 * k), 0) for k in range(3)]), 2, base_h - 0.8)
    # A trough for the worm, two open bearings and a well for the thumb wheel, all open to the top.
    body = body - rod(19.6, 62.5, z=-29).at(rx=90).at(0, 0, worm_z) - block(19.6, 62.5, 40, 0, -2.25, worm_z)
    body = body - rod(9.6, 88, z=-48).at(rx=90).at(0, 0, worm_z) - block(9.6, 88, 40, 0, 4, worm_z)
    body = body - block(38, 11.4, 60, 0, -44.6, 1.6) - pin_hole(8.3, 60, 0, 0, pivot)
    # The worm prints standing on its wheel.
    knurl = dressed(circle(29.6), 10, lambda u: reed(u, 30, 1.0), 30 * 14, 1.0, foot=0.6, top=0.6, low=0.7, high=9.3)
    worm = knurl - prism(ring(20, 16.8), 0.6) + rod(9.0, 87, z=9.9) + cone(9.0, 14.0, 2.6, z=20.3) + screw(18.8, 54, pitch, 2.4, starts=1, z=22.8)
    laid = lambda f: f.at(rx=-90).at(0, -49.6, worm_z)
    # The quadrant's teeth are cut by the worm itself, one small turn at a time.
    q = r + 0.7
    arc = lambda q, half: [(q * math.cos(a), q * math.sin(a)) for a in np.radians(np.linspace(-90 - half, -90 + half, 60))]
    quad = rounded(merge([shapely.Polygon(arc(q, 40) + [(9, 0), (-9, 0)]), circle(22)]), 0.6, 3)
    quad = quad.difference(merge([circle(8.3)] + [circle(9, *polar(24, a)) for a in (-68, -112)]))
    lean = 25.0  # the middle of its travel
    tab = aff.rotate(rect(26, 15.6, 0, 13.4), 90 - lean, origin=(0, 0)).difference(circle(8.3))
    wheel = bevel(merge([quad, tab]), quad_t, 0.4, 0.4)
    in_place = lambda f, a=0.0: f.at(z=-quad_t / 2).at(rz=a).at(rx=90, rz=90).at(z=pivot)
    home = lambda f: f.at(z=-pivot).at(rz=-90).at(rx=-90).at(z=quad_t / 2)
    hob, tooth = laid(screw(18.8, 54, pitch, 2.4, starts=1, grow=0.16, z=22.8)), 360 / teeth
    passes = union([home(hob.at(0, pitch * k / 12, 0)).at(rz=-tooth * k / 12) for k in range(12)])
    for k in range(-5, 6):
        wheel = wheel - passes.at(rz=tooth * k)
    # The cradle prints on its side: a leaning back with a lip, and a pocket for the quadrant.
    wide = 76.0
    back = rounded(poly((-34, 0), (96, 0), (96, 6), (-28, 6), (-28, 24), (-34, 24)), 1.6, 1.6)
    cradle = bevel(merge([back, poly((-24, 0.2), (-19, -8.6), (19, -8.6), (24, 0.2))]), wide, 0.6, 0.6)
    ink = prism(line([(-31, 20), (-31, 3), (92, 3)], 2.0), 0.6)
    cradle = cradle - block(26.3, 9.0, quad_t + 0.4, 0, -4.4, (wide - quad_t - 0.4) / 2) - ink
    middle = wide / 2
    cradle = cradle - along(prism(poly((5, middle - 5.6), (6.4, middle - 7), (26, middle - 28), (26, middle + 28), (6.4, middle + 7), (5, middle + 5.6)), 12), -40)
    hang = lambda f: f.at(z=-wide / 2).at(0, 21.4, 0).at(rz=90 - lean).at(rx=90, rz=90).at(z=pivot)
    pin = bevel(circle(13), 2.4, 0.5, 0.0) + rod(8.0, 32.0, z=2.3) + cone(8.0, 7, 0.6, z=34.25)
    scene = [(body, BLACK), (laid(worm), BLUE), (in_place(wheel), GREY), (pin.at(ry=90).at(-18.4, 0, pivot), BLUE), (hang(cradle), BLACK), (hang(ink), WHITE)]
    phone = block(150, 9.5, 74).at(75 - 27.4, 6 + 5.1, wide / 2 - 37)
    scene += [(hang(phone), "#2B2D31"), (hang(block(142, 0.4, 68, 47.6, 16.2, wide / 2 - 34)), "#5C86C9")]
    return Plate([Part("base", body), Part("worm", worm, colour=BLUE), Part("quadrant", wheel, colour=GREY), Part("pin", pin, colour=BLUE), Part("cradle", cradle, ink=ink)], scene, view=(-38, 24), ground=GROUND)


# ---------------------------------------------------------------- 154


@item(154, "Watch and earbud stand", ROOM, PETG,
      "A dial for a base, one dot for a hand. The watch wraps round the drum and the earbuds sit in front.",
      "Push the drum's stem into the base.", fits="Watches with a closed or open strap; buds cases to 66 x 52 mm", colour=BLACK, look=LOOK)
def watch_and_earbud_stand():
    d, h, rear = 146.0, 17.0, 56.0
    ticks = merge([aff.rotate(rect(1.8 if k % 5 else 3.4, 5.4 if k % 5 else 9, 0, d / 2 - (6.4 if k % 5 else 8.2)), -6 * k, origin=(0, 0)) for k in range(60)])
    base = bevel(circle(d), h, 0.8, 1.8) - pocket(rect(68, 54, 0, -20, 15), 40, 6, 1.4)
    base, ink = inlay(base, ticks, h)
    base = base - prism(rect(26.5, 16.5, 0, rear - 8), 40, 4)
    # The drum prints on its back. It stands clear of its neck, so a closed strap slips over it.
    head = squircle(52, 40, 2.6)
    drum = bevel(rounded(merge([move(head, 0, 96), rect(26, 100, 0, 50)]), 1.0, 9), 16, 0.8, 0.8) + bevel(move(head, 0, 96), 48, 0.8, 1.8)
    drum, dot = inlay(drum, circle(9, 13, 101), 48)
    stand = lambda f: f.at(rx=90).at(0, rear, 4.1)
    buds = [(block(60, 46, 24, 0, -20, 6.2, 14), "#F3F5F7"), (block(60.4, 46.4, 0.6, 0, -20, 22, 14), "#C9CED4")]
    y = rear - 32
    watch = [(prism(squircle(56, 44, 2.6).difference(squircle(53, 41, 2.6)), 22, -11).at(rx=90).at(0, y, 100.1), "#3A3D42"), (rod(40, 10).at(0, y, 122.5), "metal"), (rod(35, 0.6, 0, y, 132.5), "#1B2A4A")]
    scene = [(base, BLACK), (ink, WHITE), (stand(drum), BLUE), (stand(dot), WHITE)] + buds + watch
    return Plate([Part("base", base, ink=ink), Part("drum", drum, ink=dot, colour=BLUE)], scene, view=(-20, 30), ground=GROUND)


# ---------------------------------------------------------------- 155


@item(155, "Radio catch-all", ROOM, PETG,
      "A tray for keys, coins and dongles with a lid that looks like an old pocket radio. Lift it by the tuning knob.",
      "Press the knob into the lid.", fits="Inside 168 x 98 x 34 mm", colour=BLACK, look=LOOK)
def radio_catch_all():
    w, d, h = 176.0, 106.0, 40.0
    face = rect(w, d, 0, 0, 18)
    box = bevel(face, h, 0.8, 0.0) - pocket(rect(w - 7, d - 7, 0, 0, 14.6), 90, 2.4, 2.0)
    box = box - union([prism(face.buffer(1).difference(face.buffer(-0.9)), 2.4, z) for z in (8, 13.2, 18.4)])
    t = 3.0
    lid = bevel(face, t, 1.2, 0.0) + prism(rect(w - 7.6, d - 7.6, 0, 0, 14.3).difference(rect(w - 11, d - 11, 0, 0, 12.8)), 4, t - 0.01)
    speaker = dots(circle(82, -38, 0), 7.2, 3.8)
    lid = lid - prism(speaker, 9, -1)
    scale_ = merge([rect(0.9 if k % 4 else 1.4, 4.4 if k % 4 else 7.4, 14 + 3.4 * k, 26) for k in range(18)] + [words(n, 6, 16 + 25.5 * k, 37, track=0.1) for k, n in enumerate(("88", "98", "108"))])
    brand = merge([rect(62, 2.6, 42, 10 - 5.0 * k, 1.2) for k in range(3)])
    ink_face = merge([scale_, brand, ring(91, 88.4, -38, 0)])
    ink = prism(aff.scale(ink_face, -1, 1, origin=(0, 0)), 0.6)
    lid = lid.at(0) - ink - rod(8.2, 20, -42, -28, -1)
    lid = bevel(face, t, 1.2, 0.0) + prism(rect(w - 7.6, d - 7.6, 0, 0, 14.3).difference(rect(w - 11, d - 11, 0, 0, 12.8)), 4, t - 0.01)
    lid = lid - prism(aff.scale(speaker, -1, 1, origin=(0, 0)), 9, -1) - ink - rod(8.2, 20, -42, -28, -1)
    knob = dressed(circle(34), 15, lambda u: reed(u, 28, 1.0), 28 * 16, 1.2, foot=1.0, top=0.6, low=2.4, high=13)
    pointer = rect(2.8, 11, 0, 9.4, 1.2)
    knob = knob + rod(7.95, 4.4, z=14.9)
    knob, knob_ink = knob - prism(pointer, 0.6), prism(pointer, 0.6)
    up = lambda f: f.flip(t).at(z=h)
    turn_ = lambda f: f.flip(15).at(42, -28, h + t + 0.05)
    lid_there = [(up(lid), BLACK), (up(ink), WHITE), (turn_(knob), BLUE), (turn_(knob_ink), WHITE)]
    shut = [(box, BLACK)] + lid_there
    inside = [(box, BLACK), (rod(24, 2, -40, 12, 3), "metal"), (rod(24, 2, -28, 0, 5.2), "metal"), (rod(19, 2, -50, -8, 3), "#C9A44A"), (block(44, 17, 8, 24, 14, 3, 3).at(rz=0), "#2B2D31"), (block(56, 34, 9, 36, -18, 3, 6), "#E9EDF0")]
    return Plate([Part("box", box), Part("lid", lid, ink=ink), Part("knob", knob, ink=knob_ink, colour=BLUE)], pose(shut, 0, -66) + pose(inside, 20, 74), view=(-18, 44), ground=GROUND)


# ---------------------------------------------------------------- 156


@item(156, "Power strip cover", ROOM, PETG,
      "Hides a power strip and its plugs. Slots over the whole top let the warmth out, and cables leave at both ends.",
      "Stand it over the strip with the cables through the two arches. Leave out chargers that run hot, and keep it off carpet.", fits="Strips to 216 mm long, 92 mm wide with the plugs, 66 mm tall", colour=BLACK, look=LOOK)
def power_strip_cover():
    w, d, h, t = 226.0, 102.0, 70.0, 2.4
    face = rect(w, d, 0, 0, 24)
    body = bevel(face, h, 2.0, 0.6) - prism(rect(w - 2 * t, d - 2 * t, 0, 0, 24 - t), 99, 3.0) # top down on the bed
    grille = slots(rect(w - 34, d - 28, 0, 0, 14), 7.0, 3.0, 0, 6.0)
    body = body - prism(grille, 20, -1)
    arch = lambda r: merge([circle(2 * r, 0, h - r + 6), rect(2 * r, 20, 0, h - r + 16), poly((-r * 0.707, h - r + 6 - r * 0.707), (r * 0.707, h - r + 6 - r * 0.707), (0, h + 6 - r - r * 1.414))])
    body = body - prism(arch(13), 300, -150).at(rx=90, rz=90)
    body = body - union([prism(face.buffer(1).difference(face.buffer(-0.8)), 2.4, z) for z in (44, 49.2, 54.4)])
    vents = merge([rect(3, 22, x, 23, 1.4) for x in np.arange(-84, 85, 7.0)])
    vents = merge([merge([rect(3, 20, x, 22), poly((x - 1.5, 32), (x + 1.5, 32), (x, 33.5))]) for x in np.arange(-84, 85, 7.0)])
    body = body - side(vents, 300)
    up = body.flip(h)
    lead = [(line_3d([(-190, 0, 4), (-118, 0, 4), (-100, 0, 14)], 7), "#E9ECEF"), (line_3d([(100, 0, 14), (120, 6, 4), (186, 30, 4)], 5), "#E9ECEF")]
    return Plate([Part("cover", body)], [(up, BLACK)] + lead, view=(-24, 32), ground=GROUND)


def line_3d(points, d):
    """A round cable through points."""
    from lib.form import Manifold

    ball = Manifold.sphere(d / 2, 20)
    out = None
    for a, b in zip(points[:-1], points[1:]):
        piece = Manifold.batch_hull([ball.translate(a), ball.translate(b)])
        out = piece if out is None else out + piece
    return Form(out)


# ---------------------------------------------------------------- 157


@item(157, "Controller stand", ROOM, PETG,
      "Two game controllers, one above the other, on a spine with a 70s stripe.",
      "Slide the hooks down into their keyholes and stand the spine in the foot.", fits="Most console controllers; 216 mm tall", colour=BLACK, look=LOOK)
def controller_stand():
    w, tall, t, foot_h = 84.0, 212.0, 9.0, 20.0
    spine = bevel(merge([circle(w, 0, tall - w / 2), rect(w, tall - w / 2, 0, (tall - w / 2) / 2)]), t, 0.8, 0.8)
    loop = lambda q: merge([circle(2 * q, 0, tall - w / 2), rect(2 * q, tall, 0, -w / 2)])
    bands = merge([loop(a).difference(loop(b)) for a, b in ((36, 29), (25.6, 21.6), (18.4, 16.4))]).intersection(rect(w, tall, 0, 24 + tall / 2))
    levels = (74.0, 152.0)
    bands = bands.difference(merge([circle(12, x, y) for x in (-9, 9) for y in levels]))
    spine, ink = inlay(spine, bands, t)
    button = lambda x, y: rod(8.0, 3.4, x, y, t - 0.05) + cone(8.0, 13.0, 2.5, x, y, t + 3.3) + rod(13.0, 1.2, x, y, t + 5.75)
    spine = spine + union([button(x, y) for x in (-9, 9) for y in levels])
    # A cradle prints on its back: two fingers rise from a plate with a keyhole for each button.
    plate_ = bevel(rect(76, 42, 0, 0, 10), 12, 0.8, 1.0)
    finger = rounded(poly((-20, 0), (-20, 13), (-10, 48), (8, 66), (15, 66), (16.5, 61), (0, 44), (0, 0)), 1.6, 6)
    cradle = plate_ + union([prism(finger, 20, x).at(rx=90, rz=90) for x in (-37, 17)])
    for x in (-9, 9):
        cradle = cradle - prism(merge([circle(14, x, -9), rect(8.6, 17, x, 0), circle(8.6, x, 8.3)]), 4.05, -1) - prism(merge([circle(14, x, -9), rect(14, 17, x, 0), circle(14, x, 8.3)]), 4.6, 3.0)
    foot = bevel(rect(140, 120, 0, 0, 30), foot_h, 0.8, 2.0) - block(t + 0.5, w + 0.5, 60, -26, 0, 5)
    foot = foot - prism(merge([rect(3, 96, 20 + 8 * k, 0, 1.4) for k in range(3)]), 3, foot_h - 0.8)
    up = lambda f: f.at(rx=90, rz=90).at(-26 - t / 2, 0, 5.1)
    scene = [(foot, BLACK), (up(spine), BLACK), (up(ink), WHITE)]
    pad = rounded(merge([move(squircle(118, 58, 3), 0, 12), move(circle(42), -52, -14), move(circle(42), 52, -14)]), 6, 16)
    loops = lambda f, z: np.column_stack([np.array([f.exterior.interpolate(q, normalized=True).coords[0] for q in np.linspace(1, 0, 200, endpoint=False)]), np.full(200, z)])
    solid = loft([loops(pad.buffer(-q), z) for z, q in ((0, 17), (4, 11), (12, 4), (20, 1), (26, 0), (32, 2), (36, 7))])
    for z, c, hue in zip(levels, ("#F3F5F7", "#3A3D42"), ("#2B2D31", "#C9CED4")):
        scene += [(up(cradle.at(0, z - 8, t + 0.05)), BLUE)]
        rest = lambda f: f.at(rz=90).at(ry=8).at(33, 0, 5.1 + z - 8 + 16)
        scene += [(rest(solid), c), (rest(rod(13, 5, -30, 18, 34)), hue), (rest(rod(13, 5, 18, -2, 34)), hue), (rest(rod(6, 3, 40, 18, 34.6)), hue), (rest(rod(6, 3, 32, 25, 34.6)), hue)]
    return Plate([Part("spine", spine, ink=ink), Part("foot", foot, plate=2), Part("cradle", cradle, n=2, colour=BLUE)], pose(scene, rz=-90), view=(-30, 22), ground=GROUND)


# ---------------------------------------------------------------- 158


@item(158, "Stepped pen block", ROOM, PETG,
      "Three steps of pens, scissors and notes with a white stripe that climbs over all of them.",
      "", fits="22 pens to 11 mm, a slot for scissors and a ruler; 96 x 92 x 96 mm", colour=BLUE, look=LOOK)
def stepped_pen_block():
    w, heights, depth = 96.0, (36.0, 66.0, 96.0), (32.0, 30.0, 30.0)
    body, y = None, -46.0
    outline = rect(w, 92, 0, 0, 14)
    stripes = merge([rect(q, 200, x, 0) for x, q in ((27.0, 6.0), (35.0, 3.6), (40.6, 1.8))])
    for k, (h, d) in enumerate(zip(heights, depth)):
        piece = bevel(rounded(outline.intersection(shapely.box(-w, y, w, 60)), 8 if k else 13.9, 0), h, 0.8 if k == 0 else 0, 1.6)
        body = piece if body is None else body + piece
        y += d
    y = -46.0
    spots = []
    for k, (h, d) in enumerate(zip(heights, depth)):
        middle = y + d / 2 + (0.6 if k == 0 else 0)
        if k == 2:
            body = body - pocket(rect(62, 17, -11, middle, 3), 200, 26, 0.8)
        else:
            for x, yy in grid(4, 2, 15.4, 13.8, -14.5, middle):
                spots.append((x, yy, h))
                body = body - pocket(circle(11.4, x, yy), 200, 3 + 8 * k, 0.6)
        y += d
    marks, y = [], -46.0
    for k, (h, d) in enumerate(zip(heights, depth)):
        strip = stripes.intersection(outline.buffer(-2.6)).intersection(shapely.box(-w, y + (0 if k == 0 else 2.2), w, y + d - (0.05 if k < 2 else 2.4)))
        body, ink = inlay(body, strip, h)
        marks.append(ink)
        y += d
    ink = marks[0] + marks[1] + marks[2]
    pens = []
    colours = ("#F3F5F7", "#B5483F", "#1E1F22", "#E0B13E", "#1B49C8")
    for k, (x, yy, h) in enumerate(spots):
        if k % 3 != 1:
            pens += [(rod(7.6, 138, x, yy, 12), colours[k % 5]), (cone(7.6, 2, 9, x, yy, 150), "#D8B98A")]
    pens += [(block(30, 2.4, 150, -24, 30, 27), "#C9CED4")]
    return Plate([Part("block", body, ink=ink)], [(body, BLUE), (ink, WHITE)] + pens, view=(-26, 28), ground=GROUND)


# ---------------------------------------------------------------- 159


@item(159, "Letter and bill sorter", ROOM, PETG,
      "Four quarter circles stand one behind the other, like a setting sun, with room for post between them.",
      "Push the discs into the slots, tallest at the back. The white one is PLA from the auxiliary nozzle.", fits="Three gaps of 24 mm; 186 x 112 mm foot", colour=BLACK, look=LOOK)
def letter_and_bill_sorter():
    w, d, h, t = 186.0, 112.0, 16.0, 5.0
    foot = bevel(rect(w, d, 0, 0, 20), h, 0.8, 1.8)
    ys = [-41, -13.5, 14, 41.5]
    foot = foot - union([prism(rect(170, 14.5, 0, (a + b) / 2, 5), 9, h - 1.4) for a, b in zip(ys[:-1], ys[1:])])
    parts, scene = [], []
    for k, (r, colour) in enumerate(((84.0, BLUE), (108.0, WHITE), (132.0, GREY), (156.0, BLACK))):
        quarter = sector(0, r, 0, 90, 0, 0)
        rings_ = merge([sector(q - 1.2, q + 1.2, 6, 84) for q in np.arange(r - 12, 24, -14)]).intersection(sector(0, r, 0, 90))
        disc = bevel(rounded(merge([quarter]), 2.0), t, 0.6, 0.6) - prism(rings_, 1.2, t - 0.7)
        tenon = rect(r - 10, 11.4, r / 2, -5.6)
        disc = disc + bevel(tenon, t, 0.4, 0.4) + prism(rect(r - 10, 3, r / 2, 0), t - 1.2, 0.6)
        parts.append(Part(f"disc_{k + 1}", disc, colour=colour, plate=1))
        x0 = -w / 2 + 9
        foot = foot - prism(rect(r - 9.4, t + 0.45, x0 + r / 2, ys[k]), 40, h - 11.8)
        scene.append((disc.at(rx=90).at(x0, ys[k] + t / 2, h + 0.05), colour))
    parts.insert(0, Part("foot", foot, plate=2))
    scene.append((foot, BLACK))
    post = [(block(150, 0.8, 100, 6, ys[0] + 9 + 3 * k, h - 1.2), "#F3F0E6" if k % 2 else "#DCE4EA") for k in range(3)] + [(block(130, 0.8, 118, 0, ys[1] + 9 + 4 * k, h - 1.2), "#E8DCC4" if k else "#F3F5F7") for k in range(3)]
    post += [(block(160, 1.0, 126, 4, ys[2] + 12, h - 1.2), "#D9C49C")]
    return Plate(parts, scene + post, view=(-32, 26), ground=GROUND)


# ---------------------------------------------------------------- 160


@item(160, "Cable pebbles", ROOM, PETG,
      "Smooth weights with a groove on top. Press a cable in and its end stays on the desk, with no glue.",
      "Fill the hollow with coins, then press the lid in underneath.", needs="About 12 coins or washers to 25 mm", fits="Cables 3 to 5 mm; 58 x 46 x 24 mm each", colour=BLACK, look=LOOK)
def cable_pebbles():
    def pebble(w, d, h):
        levels = np.concatenate([np.linspace(0, 1.2, 4), np.linspace(1.2, h, 40)[1:]])

        def at_(z):
            if z <= 1.2:
                return squircle(w - 2 * (1.2 - z) - 4, d - 2 * (1.2 - z) - 4, 2.5, 200)
            q = (z - 1.2) / (h - 1.2)
            swell = 1 - max(0, (q - 0.22) / 0.78) ** 2.6 * 0.62
            foot = 4 * max(0, 1 - q / 0.22) ** 1.6
            return squircle(max(w * swell - foot, 6), max(d * swell - foot, 6), 2.5, 200)
        loops = []
        for z in levels:
            loops.append(np.column_stack([np.array(at_(z).exterior.coords)[:-1], np.full(200, z)]))
        body = loft(loops)
        body = body - rod(26.4, h - 11.5, z=-0.01) - cone(29.6, 28.4, 2.4, z=-0.01)
        cable = merge([circle(5.2, 0, h - 5.4), poly((-1.7, h - 5.4), (1.7, h - 5.4), (1.7, h - 2.6), (3.6, h + 0.6), (-3.6, h + 0.6), (-1.7, h - 2.6))])
        return body - prism(cable, 200, -100).at(rx=90)
    lid = bevel(circle(28.6), 2.2, 0.5, 0.0) - prism(rect(12, 2.4, 0, 0, 1), 1.0, -0.01)
    parts, scene = [], []
    for k, (w, d, h, colour, x, y, turn) in enumerate(((60, 48, 25, BLACK, -58, 0, 12), (54, 44, 24, BLUE, 8, 22, -18), (48, 42, 23, GREY, 66, -8, 30))):
        body = pebble(w, d, h)
        parts.append(Part(f"pebble_{k + 1}", body, colour=colour))
        parts.append(Part(f"lid_{k + 1}", lid, colour=colour))
        scene += [(body.at(x, y, 0, turn), colour)]
        a = math.radians(turn + 90)
        go = np.array([math.cos(a), math.sin(a)])
        p = np.array([x, y])
        z = h - 5.4
        scene += [(line_3d([(*(p + go * 120), 2.4), (*(p + go * 44), 2.4), (*(p + go * 25), z), (*(p - go * 25), z), (*(p - go * 40), z - 2)], 4.0), "#E9ECEF"), (line_3d([(*(p - go * 40), z - 2), (*(p - go * 56), z - 5)], 8.0), "#C9CED4")]
    return Plate(parts, scene, view=(-10, 36), ground=GROUND)


# ---------------------------------------------------------------- 161


@item(161, "Gear clicker", ROOM, PETG,
      "A fidget with its works on show: spin the blue wheel and four gears turn under the clear cover with a soft click.",
      "Drop the gears on their pins, press the cover on.", fits="84 mm across, 17 mm thick", colour=BLACK, look=LOOK)
def gear_clicker():
    m, big, small, gt = 1.6, 22, 14, 6.0
    reach, d, h, t = m * (big + small) / 2 + 0.15, 94.0, 14.4, 2.0
    rim = h - t
    base = bevel(circle(d), h, 0.8, 0.0) - rod(85.2, 40, z=2.4) - rod(86.6, 9, z=rim)
    base = base - union([prism(circle(d).buffer(2).difference(circle(d - 1.8)), 1.8, z) for z in (4, 8)])
    pins = [(0.0, 0.0)] + [tuple(polar(reach, a)) for a in (90, 210, 330)]
    base = base + union([rod(5.6, 8.0, x, y, 2.3) + rod(9.4, 0.5, x, y, 2.3) for x, y in pins])
    # The knob is as wide as its hole in the cover, so the wheel prints as one straight piece.
    knob = dressed(circle(26), 16.6, lambda u: reed(u, 20, 1.0), 20 * 16, 1.0, foot=0.0, top=0.9, low=11.6, high=15.4)
    centre = bevel(gear(m, big, 0.3), gt, 0.3, 0.3) + knob
    centre = centre - rod(6.1, 9.0, z=-0.01) - cone(6.1, 0.6, 2.8, z=8.95) - prism(ring(18.4, 15.6), 2, 16.0)
    planet = bevel(gear(m, small, 0.3).difference(circle(6.1)), gt, 0.3, 0.3) - prism(spun(circle(3.2, 6.6, 0), 5), 20, -1)
    # A thin leaf from the wall rides on the wheel's teeth.
    a0 = 2 * 360 / big
    leaf = line([polar(43.0, a0 + 38), polar(34, a0 + 24), polar(24, a0 + 9), polar(m * (big / 2 + 1) - 0.95 + 0.65, a0)], 1.3)
    base = base + prism(leaf, 6.4, 2.3)
    cover = bevel(circle(86.1).difference(merge([circle(26.8)] + [circle(19.5, x, y) for x, y in pins[1:]] + [circle(6, *polar(34, a)) for a in (30, 150, 270)])), t, 0.4, 0.4)
    cover = cover + union([rod(1.8, 1.4, *polar(42.5, a), 0.3) for a in range(0, 360, 30)])
    scene = [(base, BLACK), (centre.at(z=2.9), BLUE), (cover.at(z=rim + 0.02), CLEAR)]
    for (x, y), a in zip(pins[1:], (90, 210, 330)):
        phase = (a * big / 360) % 1  # where the wheel's teeth stand along the line to this gear; a gap faces angle 0
        scene.append((planet.at(rz=a + 180 + (phase + 0.5) * 360 / small).at(x, y, 2.9), WHITE if a == 90 else GREY))
    parts = [Part("base", base), Part("wheel", centre, colour=BLUE), Part("gear", planet, n=2, colour=GREY), Part("white_gear", planet, colour=WHITE), Part("cover", cover, colour=CLEAR)]
    return Plate(parts, scene, view=(-16, 44), ground=GROUND)


# ---------------------------------------------------------------- 162


@item(162, "Focus dial", ROOM, PETG,
      "Tells the room what you are doing. Roll the wheel until the window says focus, on a call, break or come in.",
      "Snap the wheel onto the back's pin, close the front over it and stand both in the foot.", fits="104 mm wide, 104 mm tall", colour=BLACK, look=LOOK)
def focus_dial():
    w, tall, t, wheel_d = 100.0, 117.0, 3.0, 108.0
    outline = rect(w, tall, 0, 0, 24)
    # The front prints face down. The wheel stands proud of both sides, where a thumb can roll it.
    window = rect(56, 17, 0, 37, 5)
    front = bevel(outline, 10.8, 1.0, 0.0) - prism(circle(wheel_d + 3), 30, t) - prism(rect(w - 5, tall - 5, 0, 0, 21.6), 20, 8.3)
    front = front - prism(window, 20, -1) - prism(shapely.box(-90, -24, 90, 24).difference(shapely.box(-w / 2 + 3, -90, w / 2 - 3, 90)), 30, t)
    rows = merge([rect(56, q, 0, y, q / 2 - 0.05) for q, y in ((6.0, 18), (4.2, 9), (3.0, 1.5))])
    marks = merge([rows, frame(window.buffer(3.2), 0, 1.2), dots(rect(56, 26, 0, -18, 0), 7.0, 3.0).difference(circle(16, 0, -18)), circle(9, 0, -18)])
    ink = prism(aff.scale(marks, -1, 1, origin=(0, 0)), 0.6)
    front = front - ink
    # The wheel: four words, a quarter turn apart.
    rim = dressed(circle(wheel_d), 4.4, lambda u: reed(u, 72, 1.0), 72 * 12, 0.9, foot=0.4, top=0.4, low=0.5, high=3.9)
    texts = merge([aff.rotate(words(p, 8.0, 0, 37, wide=46), 90 * k, origin=(0, 0)) for k, p in enumerate(("FOCUS", "ON A CALL", "BREAK", "COME IN"))])
    ink2 = prism(aff.scale(texts, -1, 1, origin=(0, 0)), 0.6)
    wheel = rim - rod(10.4, 20, z=-1) - ink2 - union([cone(4.0, 6.4, 1.2, *polar(17, a), 3.25) for a in (0, 90, 180, 270)])
    # The back: a pin for the wheel and a springy tongue with a bump, for the clicks.
    back = bevel(rect(w - 5.4, tall - 5.4, 0, 0, 21.4), 2.4, 0.4, 0.0)
    slot_ = merge([rect(1.2, 32, s * 5.6, 24) for s in (-1, 1)] + [rect(12.4, 1.2, 0, 8.6)])
    back = back - prism(slot_, 9, -1) - prism(rect(10.4, 26, 0, 26), 9, 1.6) + rod(10.0, 5.0, z=2.3) + cone(5.0, 3.0, 1.6, 0, 17, 1.55)
    foot = bevel(rect(100, 58, 0, 0, 18), 15, 0.8, 1.6)
    lean = 14.0
    foot = foot - (block(w + 9, 11.2, 60).at(rx=-lean).at(0, -4.0, 4.0) & block(200, 200, 90, 0, 0, 4.0))
    stand = lambda f: f.at(z=-5.4).at(ry=180).at(rx=90).at(0, 0, tall / 2).at(rx=-lean).at(0, -3.6, 5.6)
    inside = lambda f: f.at(z=t + 0.3)
    scene = [(foot, BLACK), (stand(front), BLACK), (stand(ink), WHITE), (stand(inside(wheel)), BLUE), (stand(inside(ink2)), WHITE), (stand(back.flip(0).at(z=10.75)), BLACK)]
    return Plate([Part("front", front, ink=ink), Part("wheel", wheel, ink=ink2, colour=BLUE), Part("back", back, plate=2), Part("foot", foot, plate=2)], scene, view=(-18, 22), ground=GROUND)



