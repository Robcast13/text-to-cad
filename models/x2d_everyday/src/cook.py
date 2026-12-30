"""Kitchen, 163 to 173: rounded like river pebbles, with soft ripples."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Kitchen", "Pebble", "fredoka-600"
GROUND = "#DDD8CC"
FOOD = "Wash it by hand. Printed plastic has fine grooves, so keep it to dry or wrapped food."


def words(text, cap, x=0.0, y=0.0, **more):
    return letters(text, FONT, cap, x, y, **{"track": 0.3, **more})


def wavy(w, d, waves, deep, count=720):
    """A long rounded bar whose edges swell and narrow."""
    base = rect(w, d, 0, 0, d / 2 - 0.01)
    spots, way, length = around(base, count)
    return shapely.Polygon(spots + way * (deep * np.cos(2 * np.pi * waves * np.arange(count) / count))[:, None])


# ---------------------------------------------------------------- 163


@item(163, "Wave bag clips", ROOM, PETG,
      "Roll the bag's top round the rod and slide the wavy sleeve over it. It seals along the whole width and has no spring to break.",
      "Fold the bag over the rod once, then slide the sleeve on from the end.", fits="Three sizes: bags to 90, 130 and 170 mm wide", colour=BLUE, look=LOOK)
def wave_bag_clips():
    parts, scene = [], []
    for k, (long, colour) in enumerate(((100, CLEAR), (140, GREY), (180, BLUE))):
        plan = wavy(long, 19, max(6, int(long / 11)), 1.1)
        sleeve = bevel(plan, 14.5, 1.0, 1.6)
        bore = merge([circle(9.0, 0, 7.4), rect(4.2, 20, 0, 17), poly((-2.1, 13), (2.1, 13), (4.4, 15), (-4.4, 15))])
        sleeve = sleeve - prism(bore, long + 40, -long / 2 + 5).at(rx=90, rz=90)
        section = merge([circle(6.8).intersection(shapely.box(-9, -2.9, 9, 9)), rect(4.4, 0.6, 0, -2.6)])
        rod_ = prism(section, long + 2, -long / 2).at(rx=90, rz=90).at(z=2.9)
        head = loft([np.column_stack([np.array(squircle(q, q * 0.92, 2.4, 80).exterior.coords)[:-1], np.full(80, z)]) for z, q in ((0, 11), (1.2, 13.6), (4, 15), (7, 14.4), (9, 12.6), (10.4, 9))]).at(long / 2 + 5, 0, 0)
        rod_ = rod_ + head
        parts += [Part(f"sleeve_{k + 1}", sleeve, colour=colour), Part(f"rod_{k + 1}", rod_, colour=colour)]
    colours = (CLEAR, GREY, BLUE)
    for k, (x, y, z) in enumerate(((-70, -60, 0), (-46, -26, 0))):
        scene += pose([(parts[2 * k].shape, colours[k]), (parts[2 * k + 1].shape.at(10, 0, 4.6), colours[k])], x, y, z, 6)
    bag = skin(rect(150, 46, 0, 0, 14), [0, 2, 40, 90, 120, 134], lambda u, z: np.full(1, {0: -3, 2: 0, 40: 3, 90: 1, 120: -8, 134: -20}[int(z)]), 300)
    bag = loft([np.column_stack([np.array(squircle(w, d, 4, 160).exterior.coords)[:-1], np.full(160, z)]) for z, w, d in ((0, 138, 48), (3, 146, 54), (50, 150, 58), (95, 148, 44), (126, 146, 16), (137, 146, 3.4))])
    scene += pose([(bag, "#C8A06A"), (block(84, 0.8, 58, 0, -29.6, 30), "#F6EFE0")], 26, 62)
    scene += pose([(parts[4].shape.at(rx=180), BLUE), (parts[5].shape.at(10, 0, 4.6).at(rx=180), BLUE)], 26, 62, 152)
    return Plate(parts, scene, view=(-18, 26), ground=GROUND)


# ---------------------------------------------------------------- 164


@item(164, "Paper towel stand", ROOM, PETG,
      "A rippled column that screws together from three short pieces, on a wide foot you can fill with sand so one hand is enough to tear a sheet.",
      "Fill the foot with sand or coins, press the rippled ring in on top, then screw the pieces together.", needs="About 300 g of sand or coins, if you like", fits="Rolls to 285 mm tall with a core over 38 mm; 162 mm foot",
      colour=BLACK, look=LOOK)
def paper_towel_stand():
    d, h = 162.0, 26.0
    levels = steps((0, 1.0, 0.5), (1.0, 14, 13), (14, h, 0.8))
    foot = skin(circle(d), levels, lambda u, z: np.full(1, -(1 - z) if z < 1 else (0 if z <= 14 else -((z - 14) / 12) ** 2 * 11)), 240)
    # An open tray for sand, closed from above by a rippled ring the roll stands on.
    foot = foot - prism(ring(126, 52), 60, 3.0) - prism(ring(133, 45), 60, h - 4.6)
    deck = relief(136, 136, lambda x, y: 3.0 + 0.8 * np.cos(np.hypot(x, y) * 2 * np.pi / 8.2), 0.8, face=circle(132.5).difference(circle(45.5)))
    thread = dict(pitch=4.0, depth=1.5)
    socket = screw(27, 16.4, grow=0.28, z=-0.02, **thread) + cone(28.4, 24, 2.2, z=-0.02) + cone(27.8, 17.8, 5.0, z=16.2)
    foot = foot + rod(40, 5, z=h - 2) - screw(27, 18, grow=0.28, z=h + 3 - 17, **thread)
    tall = 96.0
    wave = lambda z: 18.0 + 1.1 * math.cos(z / tall * 2 * math.pi * 6)
    column = skin(circle(36), np.linspace(0, tall, 97), lambda u, z: np.full(1, wave(z) - 18.0 - (max(0, 0.6 - z))), 120)
    piece = column + screw(27, 15, z=tall - 0.05, **thread) - socket
    knob = loft([np.column_stack([polar(r, np.arange(100) * 3.6), np.full(100, z)]) for z, r in [(0, 17.6), (0.6, 18.2)] + [(0.6 + 25 * (1 - math.cos(a)) / 2, 18.2 + 4.0 * math.sin(a) if a < 1.57 else 22.2 * math.sin(a) ** 0.8 + 0.2) for a in np.linspace(0.2, 3.0, 26)]])
    knob = knob - socket
    z0 = h + 3.05
    scene = [(foot, BLACK), (deck.at(z=h - 4.55), BLUE)] + [(piece.at(z=z0 + tall * k), BLUE) for k in range(3)] + [(knob.at(z=z0 + tall * 3), BLACK)]
    roll = [(prism(ring(112, 44), 270, z0 + 0.1), "#FBFAF6"), (block(0.6, 80, 270, 55.6, 40, z0 + 0.1), "#FBFAF6")]
    return Plate([Part("foot", foot), Part("knob", knob, plate=2), Part("deck", deck, colour=BLUE), Part("piece", piece, n=3, colour=BLUE)], scene + roll, view=(-24, 20), ground=GROUND)


# ---------------------------------------------------------------- 165


@item(165, "Leaf drying rack", ROOM, PETG,
      "Baby bottles, shakers and travel cups dry upside down on leaf stems. The rippled tray catches the drips.",
      "Push the leaves into the slots; pull them out to wash the tray.", fits="Eight leaves, 116 mm tall; 214 x 142 mm tray", colour=CLEAR, look=LOOK)
def leaf_drying_rack():
    w, d = 214.0, 142.0
    tray = bevel(squircle(w, d, 5), 17, 1.2, 1.2) - pocket(squircle(w - 7, d - 7, 5), 40, 2.6, 2.0)
    tray = tray + relief(196, 124, lambda x, y: 0.9 + 0.7 * np.cos(np.hypot(x * 0.8, y) * 2 * np.pi / 9), 0.9, 0, 0, 2.5, squircle(w - 12, d - 12, 5))
    spots = [(x, y, a) for (x, y), a in zip(grid(4, 2, 49, 62), (90, 90, 90, 90, 90, 90, 90, 90))]
    boss = union([bevel(rounded(rect(27, 12, x, y), 5), 14.5, 0, 0.8, z=2.0) for x, y, _ in spots])
    tray = tray + boss - union([block(17.4, 4.45, 30, x, y, 4.0) for x, y, _ in spots])
    # A leaf: two arcs meeting in a point, a midrib and veins cut into both faces.
    t = np.linspace(0, 1, 60)
    half = 17.5 * np.sin(np.pi * t ** 0.85) ** 0.9
    blade = shapely.Polygon(np.vstack([np.column_stack([half, 34 + 82 * t]), np.column_stack([-half, 34 + 82 * t])[::-1]])).buffer(0.6)
    leaf = merge([blade, rounded(poly((-8.5, -0), (8.5, 0), (8.5, 14), (4, 20), (3.2, 46), (-3.2, 46), (-4, 20), (-8.5, 14)), 0.5, 3)])
    veins = merge([line([(0, 26), (0, 108)], 1.4)] + [line([(0, 44 + 11 * k), (s * 15, 56 + 11 * k)], 1.1) for k in range(5) for s in (-1, 1)]).intersection(blade.buffer(-2.4).union(rect(1.4, 30, 0, 36)))
    leaf = bevel(rounded(leaf, 0.4, 2), 4.0, 0.4, 0.4) - prism(veins, 1, 3.4) - prism(veins, 0.6, -0.01)
    up = leaf.at(rx=90).at(0, 2.0, 4.1)
    scene = [(tray, CLEAR)] + [(up.at(x, y), GREY if (k // 4 + k) % 2 else BLUE) for k, (x, y, _) in enumerate(spots)]
    cup = lambda x, y, dia, tall, c: [((cone(dia, dia * 0.86, tall) - cone(dia - 3, dia * 0.86 - 3, tall - 2, z=-0.01)).at(x, y, 17.0), c)]
    scene += cup(spots[1][0], spots[1][1], 62, 108, "glass") + cup(spots[6][0], spots[6][1], 60, 112, "#F3C9BE")
    return Plate([Part("tray", tray), Part("leaf_a", leaf, n=4, colour=BLUE), Part("leaf_b", leaf, n=4, colour=GREY)], scene, view=(-20, 26), ground=GROUND)


# ---------------------------------------------------------------- 166


@item(166, "Fruit fly trap", ROOM, PETG,
      "Looks like a small vase, so it can stay by the fruit bowl. Flies follow the smell down the funnel and do not find the way out.",
      "Two fingers of cider vinegar and one drop of dish soap inside. Lift the funnel out to rinse it.", fits="84 mm wide, 92 mm tall", colour=BLUE, look=LOOK)
def fruit_fly_trap():
    tall = 78.0
    radius = lambda z: 27 + 15 * math.sin(min(1.0, z / 52) * math.pi / 2) - (0 if z < 34 else 15.5 * ((z - 34) / 44) ** 1.6)
    levels = np.concatenate([[0, 0.8], np.linspace(1.6, tall, 78)])
    n = 18

    def ripples(u, z):
        twist = z / tall * 0.10
        fade = np.clip(min((z - 4) / 8, (tall - 6 - z) / 8), 0, 1)
        return radius(z) - 30 - (0.8 - z if z < 0.8 else 0) - 1.5 * (1 - np.abs(np.sin(np.pi * ((u + twist) * n))) ** 0.7) * fade

    body = skin(circle(60), levels, ripples, 18 * 24)
    wall = 2.6
    inside = loft([np.column_stack([polar(max(radius(z) - wall - 1.4, 5), np.arange(180) * 2.0), np.full(180, z)]) for z in np.linspace(2.4, tall, 60)])
    inside = inside + rod(2 * (radius(tall) - 1.9), 5, z=tall - 4)
    body = body - inside
    r = radius(tall)
    # The funnel prints wide end down and drops in point first.
    rim = bevel(circle(2 * r + 2.4), 3.0, 0.8, 0.0) + rod(2 * (r - 2.2), 5.0, z=2.9)
    cup = cone(2 * (r - 5.0), 9.6, 27, z=2.9) + rod(9.6, 2.4, z=29.8)
    hole = cone(2 * (r - 6.8), 5.4, 27, z=-0.01) + rod(5.4, 40, z=0)
    funnel = rim + cup - hole
    funnel = funnel - prism(rays(r - 6.0, r - 1.4, 24, 0.4), 0.6)
    placed = funnel.at(rx=180).at(z=tall + 3.0)
    fruit = [(ball(33).at(78, 26, 33), "#E07A2F"), (ball(31).at(120, -8, 31), "#C8372D"), (ball(30).at(76, -36, 30), "#D9A62E")]
    return Plate([Part("vase", body), Part("funnel", funnel, colour=WHITE)], [(body, BLUE), (placed, WHITE)] + fruit, view=(-14, 26), ground=GROUND)


def ball(r):
    from lib.form import Manifold

    return Form(Manifold.sphere(r, 64))


# ---------------------------------------------------------------- 167


@item(167, "One-at-a-time toothpick holder", ROOM, PETG,
      "Turn the knob and one toothpick drops into the tray. Nobody's fingers go in the box.",
      "Press the cap on and push the drum through it. Fill it from the top with the picks lying across. If it sticks, turn back a little.", fits="Round picks to 67 mm long and 2.3 mm thick; 92 x 56 x 50 mm", colour=BLUE, look=LOOK)
def one_at_a_time_toothpick_holder():
    inner, wall, drum_r, axis = 69.0, 5.0, 9.0, (4.0, 17.0)
    outline = rounded(shapely.box(-32, 0, 24, 50), 12)  # seen from the side: x runs to the back, y up
    hopper = poly((-15.4, 90), (-15.4, 38), (axis[0] - 5.6, 25), (axis[0] - 5.6, axis[1]), (axis[0] + 5.6, axis[1]), (axis[0] + 5.6, 25), (16, 36), (16, 90))
    chute = poly((axis[0] - 2, axis[1] - 4), (axis[0] - drum_r - 1.4, axis[1] - 1.0), (-14, 17), (-22, 25), (-60, 25), (-60, 7.4), (-27.6, 7.4), (-27.6, 4.0), (-20, 4.0), (-14, 5.6), (axis[0] - 2, 7.2))
    room = merge([hopper, chute, circle(2 * drum_r + 0.6, *axis)])
    # The box prints on one end, so nothing hangs; the cap closes the other.
    box = bevel(outline, wall + inner, 1.4, 0.0) - prism(room, 200, wall) - rod(8.4, 40, *axis, -1)

    skin_ = outline.buffer(1).difference(outline.buffer(-0.8)).intersection(shapely.box(-40, 0, -14, 60))
    box = box - union([prism(skin_, 1.6, z) for z in np.arange(10, 70, 6.4)])
    plug = merge([q for q in shapely.get_parts(rounded(room.intersection(outline.buffer(-3.0)).buffer(-0.2), 0.6, 0)) if q.area > 60])
    hole = circle(2 * drum_r + 0.6, *axis)
    cap = bevel(aff.scale(outline, -1, 1, origin=(0, 0)), 4.0, 1.4, 0.0) + prism(aff.scale(plug.difference(hole.buffer(1.6)), -1, 1, origin=(0, 0)), 3.0, 3.99) - prism(aff.scale(hole, -1, 1, origin=(0, 0)), 40, -1)
    drum = prism(circle(2 * drum_r).difference(merge([rect(2.9, 5.6, 0, s * drum_r) for s in (-1, 1)])), inner - 0.6, 15.0)
    knob = dressed(circle(27), 9, lambda u: reed(u, 14, 1.0), 14 * 24, 1.4, foot=1.0, top=0.6, low=1.4, high=7.6)
    drum = knob + rod(2 * drum_r, 6.2, z=8.9) + drum + rod(7.9, 5.4, z=15 + inner - 0.7)
    up = lambda f: f.at(rx=90, rz=90).at(-wall - inner / 2, 0, 0)  # its long side across, the picks' tray in front
    end = wall + inner
    lid = lambda f: up(f.at(ry=180).at(z=end + 4.0))
    turn = lambda f: up(f.at(ry=180).at(*axis, end + 15.2))
    pick = lambda y, z: (rod(2.1, 65, 0, 0, -33.8).at(ry=90).at(0, y, z), "#E3C189")
    picks = [pick(y, z) for y, z in ((-12, 41), (-8, 37.4), (-4, 34), (0, 31), (4, 28.6), (8, 32), (12, 36), (-10, 44), (-5, 41), (0, 38), (5, 37), (9, 41), (-2, 44), (4, 44), (12, 45), (-23, 5.2))]
    return Plate([Part("box", box), Part("cap", cap), Part("drum", drum, colour=BLACK)], [(up(box), BLUE), (lid(cap), BLUE), (turn(drum), BLACK)] + picks, view=(-26, 34), ground=GROUND)


# ---------------------------------------------------------------- 168


@item(168, "Coffee pod tower", ROOM, PETG,
      "Three chutes: drop new pods in at the top and take the oldest from the bottom.",
      "It prints lying on its back. Stick it to the wall or a cabinet side with strong tape, or stand it in a corner.", fits="24 original-line pods, 37 mm rims; 142 x 226 x 48 mm", colour=BLACK, look=LOOK)
def coffee_pod_tower():
    w, h, d = 142.0, 226.0, 47.0
    bore, step = 39.6, 45.0
    plan = merge([rounded(rect(w, h, 0, 0), 14).intersection(rect(w, h, 0, -20)), rect(w, h, 0, 0, 5).intersection(rect(w, h, 0, 20))])
    body = bevel(plan, d, 1.0, 1.4)
    section_ = poly((-bore / 2, 0), (bore / 2, 0), (bore / 2, 31), (12.4, 31 + bore / 2 - 12.4), (12.4, 99), (-12.4, 99), (-12.4, 31 + bore / 2 - 12.4), (-bore / 2, 31))
    for k in (-1, 0, 1):
        chute = prism(section_, 500).at(rx=90).at(k * step, 220 + h / 2, 3.0)
        chute = chute & block(400, h - 5.0 + 200, 200, 0, 102.5, 0)
        body = body - chute
        # The lips swell in slow waves, and the bottom opens wide enough for a thumb and a pod.
        body = body - prism(rounded(merge([rect(bore, 33.5, k * step, -h / 2 + 5 + 16.6)]), 5), 60, 12)
    wave = np.linspace(-h / 2 - 5, h / 2 + 5, 160)
    for k in (-1, 0, 1):
        edge = 12.4 + 3.2 * (1 + np.cos((wave - 10) / 36 * 2 * np.pi)) / 2
        body = body - (prism(shapely.Polygon(np.vstack([np.column_stack([k * step + edge, wave]), np.column_stack([k * step - edge, wave])[::-1]])), 60, 31 + 3.4) & block(400, 178, 200, 0, 22, 0))
    up = body.at(rx=90).at(z=h / 2)
    pod = lambda c: [(cone(29, 23, 4, z=0).at(z=0), c), (cone(34, 30.5, 21, z=0).at(rx=180).at(z=26.6), c), (rod(37, 1.0, z=26.6), "#D8DADD")]
    pod = lambda c: [(cone(24, 30.5, 5), c), (cone(30.5, 32, 21, z=5), c), (rod(37, 1.2, z=26), "#D8DADD")]
    tones = ("#6B4A33", "#B79A54", "#1B49C8", "#7A2E2E", "#3A3D42")
    pods = [f for k in (-1, 0, 1) for j in range((7, 8, 5)[k + 1]) for f in pose(pod(tones[(j + 2 * k) % 5]), k * step, -(3.0 + bore / 2), 5.2 + 27.3 * j)]
    return Plate([Part("tower", body)], [(up, BLACK)] + pods, view=(-24, 18), ground=GROUND)


# ---------------------------------------------------------------- 169


@item(169, "Lid and board stand", ROOM, PETG,
      "Pebble-shaped dividers slide along two rails, so the gaps fit your lids, trays and chopping boards.",
      "Slide the dividers on from the end. A tilt locks each one where it stands.", fits="Five dividers on a 226 mm rail; 226 x 96 mm", colour=BLACK, look=LOOK)
def lid_and_board_stand():
    long, d, h = 226.0, 96.0, 15.0
    base = bevel(rect(long, d, 0, 0, 22), h, 1.0, 1.4)
    rail = lambda grow: merge([poly((y - 6.5 - grow, h + 0.01), (y + 6.5 + grow, h + 0.01), (y + 10.5 + grow, h - 8.5 - grow), (y - 10.5 - grow, h - 8.5 - grow)) for y in (-26, 26)])
    base = base - prism(rail(0.25), 400, -long / 2 + 9).at(rx=90, rz=90)
    base = base - prism(slots(rect(long - 34, 18, 0, 0, 6), 7, 2.6), 40, -1)
    t = 6.0
    blade = squircle(92, 104, 2.6)
    blade = move(blade, 0, 58).intersection(shapely.box(-90, 9.0, 90, 300))
    holes = merge([squircle(34, 40, 2.4)])
    tabs = merge([poly((y - 6.3, 12), (y - 6.3, 8.2), (y - 10.2, 0.2), (y + 10.2, 0.2), (y + 6.3, 8.2), (y + 6.3, 12)) for y in (-26, 26)])
    whole = merge([rounded(blade.difference(move(holes, 0, 64)), 1.4), tabs])
    div = bevel(whole, t, 0.5, 0.5) - union([prism(frame(blade.difference(move(holes, 0, 64)).buffer(-5.0 - 5 * k), 0, 1.0), 2, t - 0.6) for k in range(2)])
    xs = (-88, -58, -14, 34, 86)
    stand = lambda x: div.at(z=-t / 2).at(rx=90, rz=90).at(x, 0, h - 8.6)
    scene = [(base, BLACK)] + [(stand(x), (BLUE, GREY)[k % 2]) for k, x in enumerate(xs)]
    lids = [(rod(170, 3).at(ry=90).at(-78, 0, 100.1), "metal"), (rod(30, 9).at(ry=90).at(-75, 0, 100.1), "#2B2D31"), (rounded(rect(200, 160), 14), None)]
    things = lids[:2] + [(prism(rounded(rect(190, 150), 14), 10).at(rx=90, rz=90).at(-40, 0, 90.1), "#C99E5E"), (prism(rounded(rect(230, 170), 16), 3).at(rx=90, rz=90).at(8, 0, 100.1), "#C9CED4"), (rod(150, 3).at(ry=90).at(56, 0, 90.1), "metal"), (rod(26, 12).at(ry=90).at(59, 0, 90.1), "#2B2D31")]
    return Plate([Part("rail", base), Part("divider_a", div, n=3, colour=BLUE), Part("divider_b", div, n=2, colour=GREY)], scene + things, view=(-46, 24), ground=GROUND)


# ---------------------------------------------------------------- 170


@item(170, "Sunburst napkin holder", ROOM, PETG,
      "Two rising suns hold the napkins upright. The white rays are set into the blue, so they cannot peel.",
      "Push both suns into the foot.", fits="Napkins to 170 mm wide, a 42 mm stack", colour=BLUE, look=LOOK)
def sunburst_napkin_holder():
    r, t, h = 78.0, 5.0, 15.0
    disc = rounded(sector(0, r, 0, 180), 5)
    tenon = rect(118, 12.6, 0, -5.0)
    plate_ = bevel(disc, t, 0.6, 0.6) + bevel(tenon, t, 0.4, 0.4) + prism(rect(118, 4, 0, 1), t - 1.2, 0.6)
    art = merge([rays(24, r - 9, 11, 0.5, 0, 180).difference(merge([sector(46, 48.2, 0, 180)])), sector(0, 18, 0, 180), sector(r - 6.4, r - 4.2, 4, 176)]).intersection(shapely.box(-90, 2.2, 90, 90))
    ink = prism(rounded(art, 0.4, 0), 0.6)
    plate_ = plate_ - ink
    foot = bevel(rect(172, 74, 0, 0, 24), h, 1.0, 1.6)
    ys = (-24.6, 24.6)
    for y in ys:
        foot = foot - prism(rect(118.5, t + 0.45, 0, y), 40, h - 11.8)
    foot = foot - prism(rect(150, 41, 0, 0, 6), 9, h - 1.2) - prism(merge([rect(130, 2.2, 0, y, 1) for y in (-14, -7, 0, 7, 14)]), 9, h - 2.0)
    face = lambda f, y, back: f.at(z=-t / 2).at(ry=180).at(rx=90).at(rz=180 if back else 0).at(0, y, h + 0.05)
    scene = [(foot, BLACK)]
    for y, back in ((ys[0], False), (ys[1], True)):
        scene += [(face(plate_, y, back), BLUE), (face(ink, y, back), WHITE)]
    scene += [(block(165, 0.9, 118, 0, -17 + 2.1 * k, h + 0.05, 2), "#F7F3EA" if k % 2 else "#E4D9C6") for k in range(16)]
    return Plate([Part("sun", plate_, n=2, ink=ink), Part("foot", foot, colour=BLACK)], scene, view=(-24, 20), ground=GROUND)


# ---------------------------------------------------------------- 171


@item(171, "Woven fruit bowl", ROOM, PETG_STRONG,
      "Two sets of strands cross like a basket, so air gets to the fruit from every side.",
      "For whole fruit. " + FOOD.split(". ")[0] + ".", fits="227 mm across, 92 mm tall", colour=BLUE, look=LOOK)
def woven_fruit_bowl():

    r0, r1, h, n = 62.0, 108.0, 84.0, 22
    layers_ = 60
    # Each strand climbs and leans out faster near the top, like a drawn curve.

    def weave(way):
        rows = []
        for k in range(n):
            loops = []
            for q in np.linspace(0, 1, layers_ + 1):
                r = r0 + (r1 - r0) * (0.62 * q + 0.38 * q * q)
                a = 360 / n * k + way * 46 * q
                x, y = polar(r, a)
                c = polar(3.3, np.arange(14) * 360 / 14)
                loops.append(np.column_stack([c + (x, y), np.full(14, 4 + h * q)]))
            rows.append(loft(loops))
        return union(rows)
    bowl = weave(1) + weave(-1)
    base = bevel(circle(2 * r0 + 9), 7, 1.0, 1.0) - prism(merge([rays(16, r0 - 8, 22, 0.46).difference(merge([ring(72, 66)]))]), 40, -1)
    base = base + prism(ring(2 * r0 + 9, 2 * r0 - 7), 0.01, 3)
    top = 4 + h
    hoop = [(r1 - 6.4, top - 5.2), (r1 - 0.8, top - 5.2), (r1 + 4.6, top + 0.2), (r1 + 5.4, top + 1.8), (r1 + 3.0, top + 4.0), (r1 - 2.0, top + 4.0), (r1 - 6.0, top + 0.8), (r1 - 7.2, top - 3.6)]
    rim = wreath([np.column_stack([polar(r, np.arange(180) * 2.0), np.full(180, z)]) for r, z in hoop])
    # Each strand opens into a cone under the rim, so the rim starts on short spans.

    def lean(z):
        q = (z - 4) / h
        return r0 + (r1 - r0) * (0.62 * q + 0.38 * q * q), 46 * q

    z0, z1 = top - 14.6, top - 4.7
    band = cone(2 * lean(z0)[0] + 6.4, 2 * lean(z1)[0] + 6.4, z1 - z0, z=z0) - cone(2 * lean(z0)[0] - 6.4, 2 * lean(z1)[0] - 6.4, z1 - z0 + 0.02, z=z0 - 0.01)
    flare = []
    for k in range(n):
        for way in (-1, 1):
            (ra, aa), (rb, ab) = lean(z0), lean(z1)
            a, b = polar(ra, 360 / n * k + way * aa), polar(rb, 360 / n * k + way * ab)
            c = polar(1, np.arange(24) * 15)
            flare.append(loft([np.column_stack([c * 3.0 + a, np.full(24, z0)]), np.column_stack([c * 12.2 + b, np.full(24, z1)])]))
    bowl = (bowl & block(300, 300, top + 1, 0, 0, 0)) + (union(flare) & band) + base + rim
    fruit = [(ball(35).at(-34, 14, 48), "#E07A2F"), (ball(33).at(33, 20, 48), "#C8372D"), (ball(33).at(2, -36, 48), "#7FA63B"), (ball(32).at(2, 4, 97), "#E0B13E")]
    return Plate([Part("bowl", bowl)], [(bowl, BLUE)] + fruit, view=(-20, 30), ground=GROUND)


# ---------------------------------------------------------------- 172


@item(172, "Reeded utensil crock", ROOM, PETG,
      "A wide reeded crock that does not tip, with a lift-out cup that keeps wet spoons off the bottom.",
      "Lift the inner cup out to rinse it.", fits="132 mm wide, 142 mm tall", colour=GREY, look=LOOK)
def reeded_utensil_crock():
    d, h = 132.0, 142.0
    body = reeds(circle(d), h, 40, 2.4, per=18, foot=1.2, top=1.0, low=6, high=h - 9) - pocket(circle(d - 9.4), 300, 3.0, 2.0) + prism(rays(14, 54, 12, 0.12), 6.0, 2.9)
    cup_d = d - 10.4
    cup = bevel(circle(cup_d), 34, 1.0, 0.6) - pocket(circle(cup_d - 4), 90, 2.6, 1.0)
    drains = merge([p for p in shapely.get_parts(rays(12, 50, 18, 0.42).difference(ring(70, 58))) if p.area > 6])
    cup = cup - prism(drains, 40, -1)
    fins = merge([rect(2.4, cup_d / 2 - 2, 0, cup_d / 4 + 0.6)])
    cup = cup + union([prism(fins, 27, 2.5).at(rz=120 * k) for k in range(3)])
    tools = [(rod(9, 210, 0, 0, 0).at(-24, 14, 13, 0, -5, -8), "#C99E5E"), (rod(9, 220, 0, 0, 0).at(20, 20, 13, 0, -6, 7), "#B07C45"), (rod(8, 200, 0, 0, 0).at(4, -26, 13, 0, 6, 2), "#2B2D31")]
    tools += [(loft([np.column_stack([np.array(squircle(w, 9, 2.6, 60).exterior.coords)[:-1], np.full(60, z)]) for z, w in ((196, 8), (206, 30), (236, 48), (262, 40), (272, 14))]).at(-24, 14, 13, 0, -5, -8), "#C99E5E"),
              (loft([np.column_stack([np.array(squircle(w, 7, 5, 60).exterior.coords)[:-1], np.full(60, z)]) for z, w in ((206, 8), (214, 42), (282, 52), (284, 50))]).at(20, 20, 13, 0, -6, 7), "#B07C45"),
              (loft([np.column_stack([np.array(squircle(w, 5, 6, 60).exterior.coords)[:-1], np.full(60, z)]) for z, w in ((188, 8), (198, 50), (268, 56), (270, 54))]).at(4, -26, 13, 0, 6, 2), "#2B2D31")]
    return Plate([Part("crock", body), Part("cup", cup, colour=BLUE)], [(body, GREY), (cup.at(z=9.0), BLUE)] + tools, view=(-20, 24), ground=GROUND)


# ---------------------------------------------------------------- 173


@item(173, "Terrazzo coasters", ROOM, PETG,
      "Four coasters in the stand, every one with its own scatter of white chips.",
      "They print face down, so the top is as flat as the plate.", fits="Four coasters, 96 mm; stand 108 mm", colour=BLACK, look=LOOK)
def terrazzo_coasters():
    t, parts, scene, inks = 4.0, [], [], []
    shape = squircle(96, 96, 4.2)
    for k, colour in enumerate((BLACK, GREY, BLUE, BLACK)):
        rng = np.random.default_rng(173 + 7 * k)
        chips = []
        while len(chips) < 34:
            x, y = rng.uniform(-44, 44, 2)
            size = rng.choice([2.6, 3.6, 5.0, 7.0], p=[0.3, 0.35, 0.25, 0.1])
            a = np.sort(rng.uniform(0, 360, rng.integers(4, 7)))
            chip = shapely.Polygon(polar(1.0, a) * size * rng.uniform(0.75, 1.15, len(a))[:, None] + (x, y)).buffer(-0.3).buffer(0.55)
            if chip.is_empty or chip.geom_type != "Polygon" or chip.area < 5 or not shape.buffer(-3).contains(chip) or any(chip.distance(q) < 1.4 for q in chips):
                continue
            chips.append(chip)
        ink = prism(merge(chips), 0.6)
        coaster = bevel(shape, t, 0.8, 0.8) - bevel(circle(74), 9, 0.6, 0, z=t - 1.0) - ink
        parts.append(Part(f"coaster_{k + 1}", coaster, ink=ink, colour=colour, plate=1))
        inks.append((coaster, ink, colour))
    out = squircle(108, 108, 4.2)
    stand = bevel(out, 26, 1.0, 1.2) - pocket(squircle(97.6, 97.6, 4.2), 60, 3.0, 1.0) - prism(merge([rect(34, 200), rect(200, 34)]).difference(circle(60)), 60, 7)
    up = lambda f: f.flip(t)
    for k, (c, i, colour) in enumerate(inks[:3]):
        scene += [(up(c).at(0, 0, 3.1 + 4.1 * k), colour), (up(i).at(0, 0, 3.1 + 4.1 * k), WHITE)]
    c, i, colour = inks[3]
    scene = pose([(stand, BLUE)] + scene, -52, 30) + pose([(up(c), colour), (up(i), WHITE)], 58, -34, 0, 14)
    c, i, colour = inks[1]
    scene += pose([(up(c), colour), (up(i), WHITE)], -46, -92, 0, -9)
    return Plate(parts + [Part("stand", stand, colour=BLUE)], scene, view=(-14, 44), ground=GROUND)
