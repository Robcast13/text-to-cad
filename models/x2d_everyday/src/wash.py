"""Bath and wardrobe, 174 to 182: river stones, ripples and soft edges."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Bath and wardrobe", "Pebble", "fredoka-600"
GROUND = "#DFE3E2"


def along(face, x0, x1):
    """An outline drawn in y and z, pulled along x."""
    return prism(face, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)


def stone(w, d, h, power=2.6, round_=0.62, x=0.0, y=0.0, count=240):
    """A flat-bottomed pebble."""
    loops = []
    for z in np.concatenate([[0, 0.8, 1.6], np.linspace(2.4, h, 44)]):
        q = max(0.0, (z - h * 0.25) / (h * 0.75))
        k = (1 - q ** 2.5) ** round_ if q < 1 else 0.0
        foot = max(0.0, (1.6 - z)) * 1.0
        k = max(k, 0.12)
        loops.append(np.column_stack([np.array(squircle(w * k - 2 * foot, d * k - 2 * foot, power, count).exterior.coords)[:-1] + (x, y), np.full(count, z)]))
    return loft(loops)


# ---------------------------------------------------------------- 174


@item(174, "Ratchet tube squeezer", ROOM, PETG_STRONG,
      "Thread the end of a toothpaste tube through the slot and wind. It clicks tooth by tooth and does not uncoil.",
      "Push the roller in until its tip shows on the far side. To change tubes, press the blue leaf and pull the roller out.", fits="Tubes to 64 mm wide", colour=GREY, look=LOOK)
def ratchet_tube_squeezer():
    inner, wall, deep, tall = 67.0, 5.0, 32.0, 28.0
    axis = 16.6
    half = wall + inner / 2
    # A trough with two cheeks; the wheel turns outside the right-hand cheek, against a leaf.
    foot = rounded(rect(2 * half + 9, deep, 4.5, 0), 9)
    body = bevel(foot, tall, 1.0, 1.4)
    body = body - prism(rounded(rect(inner, deep + 40), 0.01, 0), 60, 3.2)
    lip = side(poly((-inner / 2 - 0.1, 3), (inner / 2 + 0.1, 3), (inner / 2 + 0.1, 5.2), (-inner / 2 - 0.1, 5.2)), 4)
    body = body + lip.at(y=-deep / 2 + 3.4) + lip.at(y=deep / 2 - 3.4)
    body = body - block(9.4, deep + 9, 60, half + 4.9, 0, 3.2) - block(9, deep + 9, 60, half + 14, 0, 3.2)
    body = body - pin_hole(12.6, 60, -half + 30, 0, axis) - pin_hole(12.6, 60, half - 14, 0, axis)
    # The leaf stands on the foot beside the wheel, its tip leaning on the teeth.
    teeth, r = 16, 12.6
    leaf = poly((r + 1.4, 0), (r + 2.6, 0), (r + 2.4, axis + 5.6), (r - 1.0, axis + 1.4), (r + 1.2, axis + 1.0))
    body = body + along(leaf.buffer(0.25).intersection(shapely.box(-90, 0, 90, 90)), half + 1.2, half + 7.4)
    ratchet = shapely.Polygon(np.vstack([polar(r - 2.4 * q, 360 / teeth * (k + q * 0.999)) for k in range(teeth) for q in (0, 0.5, 1)]))
    knob = loft([np.column_stack([np.array(squircle(s, s * 0.68, 2.4, 160).exterior.coords)[:-1], np.full(160, z)]) for z, s in ((0, 25), (1.4, 28), (8, 30), (13, 29), (15, 24))])
    roller = knob + cone(17.2, 25.2, 4.0, z=13.05) + prism(ratchet, 6.2, 17.0) + rod(12.0, 2 * half + 3.6, z=23.1) - block(1.5, 20, 66, 0, 0, 23.1 + wall + 1.3)
    placed = roller.at(ry=-90).at(half + 24.0 + 0.3, 0, axis)
    tube = loft([np.column_stack([np.array(squircle(w, d, 3, 120).exterior.coords)[:-1], np.full(120, z)]) for z, w, d in ((0, 34, 34), (6, 42, 40), (70, 58, 26), (108, 62, 6), (118, 62, 1.0))])
    paste = tube.at(rx=-90).at(0, -132, 20.6)
    return Plate([Part("frame", body), Part("roller", roller, colour=BLUE)], [(body, GREY), (placed, BLUE), (paste, "#F3F5F7"), (rod(22, 16).at(rx=90).at(0, -132, 20.6), "#1B9AAA")], view=(30, 34), ground=GROUND)


# ---------------------------------------------------------------- 176


@item(176, "Razor stand", ROOM, PETG,
      "A smooth stone with one hole. The razor stands head up and drips through into a hidden channel.",
      "Lift it now and then and rinse it.", fits="Handles to 15 mm thick; 104 x 78 x 38 mm", colour=GREY, look=LOOK)
def razor_stand():
    body = stone(108, 80, 40, 2.5)
    hole = rod(15.6, 90, 0, 0, -20).at(ry=12).at(14, 4, 0)
    body = body - hole - cone(17, 25, 6, 21.4, 4, 33.6)
    body = body - side(poly((-3.6, -1), (3.6, -1), (3.6, 3), (0, 6.6), (-3.6, 3)), 200).at(x=14)
    # A few drawn ripples, one inside the other, round the hole.
    for k, r in enumerate((13.5, 18.5, 23.5, 28.5)):
        body = body - (prism(ring(2 * r + 1.3, 2 * r, 20.5, 4), 60, 10) - stone(108 - 1.4, 80 - 1.4, 40 - 0.75, 2.5))
    razor = [(rod(11, 104, 0, 0, 5).at(ry=12).at(14, 4, 0), "#2B2D31"), (block(44, 12, 8, 0, 0, 112, 3).at(ry=12).at(14, 4, 0), "#8C949C"), (block(40, 3, 6, 0, -7, 113, 1).at(ry=12).at(14, 4, 0), "metal")]
    return Plate([Part("stone", body)], [(body, GREY)] + razor, view=(-22, 26), ground=GROUND)


# ---------------------------------------------------------------- 177


@item(177, "Toothbrush travel case", ROOM, PETG,
      "Slides open like a pencil box. Slots under the head let the brush dry in your bag.",
      "Shake the brush off before you pack it.", fits="Manual brushes to 198 mm long and 18 mm wide", colour=BLUE, look=LOOK)
def toothbrush_travel_case():
    from vials import slide_case

    bed = rounded(shapely.box(-2.2, -9.6, 203, 9.6), 5)
    ripple = lambda inner: merge([frame(circle(2 * r, inner.bounds[0] + 26, 0), 0, 1.0) for r in np.arange(4, 40, 3.8)] + [frame(circle(2 * r, inner.bounds[2] - 26, 0), 0, 1.0) for r in np.arange(4, 40, 3.8)]).intersection(inner)
    body, lid, ink, tall, middle, z = slide_case(bed, [], "BRUSH", ripple, 210.0, 28.0, 17.0, 8.0)
    body = body - prism(slots(shapely.box(2, -7.4, 44, 7.4), 5.4, 2.2), 20, -1)
    brush = [(rounded(shapely.Polygon([(0, -5), (30, -5.4), (60, -3), (110, -5.6), (192, -5), (192, 5), (110, 5.6), (60, 3), (30, 5.4), (0, 5)]), 2.5), 5.0, 3.2)]
    lying = [(bevel(brush[0][0], 5.0, 1.2, 1.2, z=3.2).at(4), "#F3F5F7"), (block(27, 9.5, 9.5, 18, 0, 8.1, 2), "#7FB2E5")]
    up, ink_up = lid.flip(tall), ink.flip(tall)
    scene = pose([(body, BLUE), (up, BLUE), (ink_up, WHITE)], -middle, -24) + pose([(body, BLUE), (up.at(112), BLUE), (ink_up.at(112), WHITE)] + lying, -middle - 36, 20)
    return Plate([Part("case", body), Part("lid", lid, ink=ink)], scene, view=(-20, 46), ground=GROUND)


# ---------------------------------------------------------------- 178


@item(178, "Ring and jewellery dish", ROOM, PETG,
      "A small island: white contour lines climb from the shore to a peak that holds your rings.",
      "The white lines are set into each step of the dish.", fits="136 mm across, 52 mm tall", colour=BLUE, look=LOOK)
def ring_and_jewellery_dish():
    def shore(scale_, seed=0.0):
        a = np.linspace(0, 2 * np.pi, 240, endpoint=False)
        r = scale_ * (1 + 0.085 * np.sin(2 * a + 0.6 + seed) + 0.05 * np.sin(3 * a + 2.1 - seed) + 0.03 * np.sin(5 * a + seed))
        return shapely.Polygon(np.column_stack([r * np.cos(a), r * np.sin(a)]))
    outline = squircle(136, 136, 2.8)
    body = bevel(outline, 13, 1.2, 1.4) - pocket(squircle(127, 127, 2.8), 60, 3.0, 1.6)
    steps_ = [(49.0, 5.4), (38.5, 7.8), (28.5, 10.2), (19.5, 12.6)]
    inks = None
    for k, (r, h) in enumerate(steps_):
        face = aff.translate(shore(r, 0.35 * k), 10 - 1.5 * k, 6 - 1.0 * k)
        body = body + bevel(face, h - 1.2, 0, 0.0, z=1.2)
    for k, (r, h) in enumerate(steps_):
        face = aff.translate(shore(r, 0.35 * k), 10 - 1.5 * k, 6 - 1.0 * k)
        line_ = face.buffer(-0.9).difference(face.buffer(-2.6))
        body, ink = inlay(body, line_, h)
        inks = ink if inks is None else inks + ink
    x, y = 10 - 1.5 * 3, 6 - 3.0
    peak = loft([np.column_stack([polar(r, np.arange(90) * 4.0) + (x, y), np.full(90, z)]) for z, r in ((12.0, 11.5), (13.4, 10.8), (18, 9.0), (28, 6.9), (40, 5.4), (48, 4.2), (51, 2.6), (52, 1.0))])
    body = body + peak
    gold = lambda r, x, y, z, tilt=0: (wreath([np.column_stack([polar(r + 1.0 * math.cos(a), np.arange(60) * 6.0), np.full(60, 1.0 * math.sin(a))]) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]).at(x, y, z, 0, tilt), "#D9A62E")
    things = [gold(9.6, x, y, 21.4), gold(10.2, x + 1, y, 25.5, 6), gold(9.4, -41, -37, 4.3), (ball(3.4).at(40, -38, 7.0), "#F6F1EA"), (ball(3.4).at(47, -30, 7.0), "#F6F1EA")]
    return Plate([Part("dish", body, ink=inks)], [(body, BLUE), (inks, WHITE)] + things, view=(-20, 40), ground=GROUND)


def ball(r):
    from lib.form import Manifold

    return Form(Manifold.sphere(r, 48))


# ---------------------------------------------------------------- 179


@item(179, "Two-watch stand", ROOM, PETG,
      "Two soft C-shaped arms rise from a rippled base, each holding a watch by its strap.",
      "Push the arms into the base. The arms print lying down, so they will not snap at a layer line.", fits="Watches on closed or clasped straps; 176 x 104 x 104 mm", colour=GREY, look=LOOK)
def two_watch_stand():
    w, d, h = 176.0, 104.0, 14.0
    face = squircle(w, d, 3.2)
    ripple = relief(170, 98, lambda x, y: 1.0 + 0.8 * np.cos((np.minimum(np.hypot(x + 42, y - 22), np.hypot(x - 42, y - 22))) * 2 * np.pi / 7.4), 0.7, 0, 0, h - 1.82, squircle(w - 9, d - 9, 3.2))
    base = bevel(face, h, 1.2, 1.4) - prism(squircle(w - 9, d - 9, 3.2), 9, h - 1.6) + ripple
    # The arm from the side: a C that opens to the front, so a closed strap slides on over its top.
    wide, r = 34.0, 27.0
    top = [(-30, 86.5), (-18, 84.4), (-6, 83.2)] + [(4 + r * math.cos(math.radians(a)), 56 + r * math.sin(math.radians(a))) for a in range(90, -36, -6)]
    curve = merge([line(top + [(21, 26), (20, 14), (20, -4)], 11), circle(16, -30, 87)])
    arm_face = merge([rounded(curve, 3, 14).intersection(shapely.box(-90, -0.1, 90, 200)), poly((11, 0), (29, 0), (27, 16), (14.6, 16)), rect(18, 11, 20, -5.4)])
    arm = bevel(rounded(arm_face, 0.4, 6).union(rect(18, 11, 20, -5.4)), wide, 1.4, 1.4)
    for x in (-42, 42):
        base = base - prism(rect(wide + 0.4, 18.4, x, 24), 40, 3.0)
    stand = lambda x: arm.at(z=-wide / 2).at(rx=90, rz=90).at(x, 4, 14.05)
    ring_z = 78.4  # where the middle of a closed strap hangs
    strap = squircle(66, 62, 2.6)
    watch = lambda x, c, face_c: [(prism(strap.difference(strap.buffer(-2)), 20, -10).at(rx=90).at(x, 3, ring_z), c), (rod(38, 9).at(x, 3, ring_z + 31), "metal"), (rod(34, 0.5, x, 3, ring_z + 40.1), face_c), (block(1.6, 12, 0.5, x, 8, ring_z + 40.7), "#F7F7F4"), (block(7.6, 1.6, 0.5, x + 4.7, 3, ring_z + 40.7), "#F7F7F4")]
    scene = [(base, GREY), (stand(-42), BLUE), (stand(42), BLUE)] + watch(-42, "#2B2D31", "#14213D") + watch(42, "#8A5A3B", "#1E1F22")
    return Plate([Part("base", base), Part("arm", arm, n=2, colour=BLUE)], scene, view=(-30, 24), ground=GROUND)


# ---------------------------------------------------------------- 180


@item(180, "Sunglasses rail", ROOM, PETG_STRONG,
      "Four noses climb a wavy rail beside the door. Each holds a pair of glasses by the bridge.",
      "Screw it to the wall through the two holes, or use strong tape.", needs="Two screws to 4 mm", fits="Four pairs, one above the other; 62 x 230 x 36 mm", colour=BLUE, look=LOOK)
def sunglasses_rail():
    long, pitch = 230.0, 54.0
    y = np.linspace(-long / 2 + 14, long / 2 - 14, 200)
    sway = 5 * np.cos(y / pitch * 2 * np.pi)
    plan = shapely.Polygon(np.vstack([np.column_stack([17 + sway, y]), np.column_stack([-17 + sway, y])[::-1]])).buffer(9)
    body = bevel(plan, 6.0, 0.8, 1.4)
    for k in range(1, 4):
        body = body - prism(frame(plan, 3.0 + 3.4 * k, 1.2), 3, 5.2)
    middles = [-86.0 + pitch * k for k in range(4)]
    for cy in middles:
        # Drawn from the wall outwards: it drifts up as it comes, so glasses cannot slide off.
        loops = []
        for z, wide, high, up in ((5.0, 25, 40, 0), (9, 21, 34, 1), (16, 18.5, 29, 5), (24, 18.5, 27, 10.5), (31, 19, 25, 15.5), (34.5, 16, 21, 17.6), (36, 10, 13, 18.4)):
            loops.append(np.column_stack([np.array(squircle(wide, high, 2.3, 120).exterior.coords)[:-1] + (0, cy + up - 4), np.full(120, z)]))
        body = body + loft(loops)
    for sy in (middles[0] + pitch / 2, middles[2] + pitch / 2):
        body = body - rod(4.4, 30, 0, sy, -1) - cone(4.4, 9, 2.6, 0, sy, 3.5) - rod(9, 40, 0, sy, 6.05)
    up = lambda f: f.at(rx=90).at(0, 0, 128)

    def glasses(cy, colour):
        rims = merge([move(squircle(48, 40, 3), s * 38, -9) for s in (-1, 1)])
        front = merge([rims.difference(rims.buffer(-3)), line([(-14, 1), (0, 6), (14, 1)], 4.0)])
        return [(up(f.at(0, cy + 14.2, 0)), r) for f, r in ((prism(front, 3, 17), colour), (prism(rims.buffer(-3.05), 1.2, 17.8), "glass"))]
    scene = [(block(190, 4, 256, 0, 2.1, 0), "#ECEBE6"), (up(body), BLUE)] + glasses(middles[3], "#2B2D31") + glasses(middles[1], "#8A5A3B")
    return Plate([Part("rail", body)], scene, view=(-26, 14), ground="#E9EAE6")


# ---------------------------------------------------------------- 181


@item(181, "Curved hat holders", ROOM, PETG,
      "A cap sits on a curve the shape of a forehead, so the front does not crease. Several climb the wall in a line.",
      "One screw at the top, one at the bottom. Leave 90 mm between holders if you hang caps over each other.", needs="Two screws to 4 mm each", fits="Two holders, 150 mm wide, 96 mm deep, 40 mm tall", colour=BLACK, look=LOOK)
def curved_hat_holders():
    tall = 42.0
    a = np.linspace(-62, 62, 90)
    bow = shapely.LineString(polar(92, a + 90) - (0, 0)).buffer(3.0)
    legs = [line([tuple(polar(90, 90 + s * 34)), (s * 20, 14), (s * 20, 3)], 6.0) for s in (-1, 1)]
    plate_ = rect(74, 6, 0, 3, 2.9)
    loops_ = [line([tuple(polar(90 - 11 * k, q + 90)) for q in np.linspace(-34 + 4 * k, 34 - 4 * k, 50)], 2.6) for k in (1, 2, 3)]
    shape = rounded(merge([bow, plate_] + legs + loops_), 0.8, 3.0)
    body = bevel(shape, tall, 0.8, 0.8)
    # The rim edge dips in the middle so the crown rests on two broad shoulders.
    for z in (9.5, 32.5):
        body = body - pin_hole(4.3, 30, 0, 0, 0).at(rz=90).at(0, 3, z) - prism(circle(9), 60, 3.8).at(rx=-90).at(0, 0, z)
    hang = lambda f, z: f.at(rz=180).at(0, 0, z)
    wall = (block(260, 4, 250, 0, 2.1, 0, 0), "#ECEBE6")
    scene = [wall, (hang(body, 160), BLACK), (hang(body, 40), BLUE)]
    return Plate([Part("holder_a", body), Part("holder_b", body, colour=BLUE)], scene, view=(-30, 20), ground="#E9EAE6")


# ---------------------------------------------------------------- 182


@item(182, "Folding travel hanger", ROOM, PETG_STRONG,
      "Folds to the size of a comb case. The weight of the clothes pushes the arms against their stops, so it stays open by itself.",
      "Press the pins through the hub and both arms, and snap the second hub plate over them.", fits="450 mm open, 216 x 100 x 17 mm folded; shirts to about 1 kg", colour=BLUE, look=LOOK)
def folding_travel_hanger():
    t, hub_t, gap = 7.0, 4.4, 0.4
    px, slope = 33.0, 17.0
    # An arm drawn from its pivot, out along x, a shoulder curve at the end.
    end = rounded(merge([line([(0, 0), (150, 0)], 15), line([(150, 0), (176, -4), (186, -10)], 15), circle(26)]), 1, 14)
    arm = bevel(end.difference(circle(9.4)), t, 1.0, 1.0)
    for k in range(9):
        arm = arm - prism(circle(6.4 - 0.4 * k * 0, 26 + 13.4 * k, 0), 40, -1)
    notch = merge([line([(158, 12), (158, 5.5)], 3.0)])
    arm = arm - prism(notch, 30, -1)
    # Hub: a hook, two pivots, and shoulders the arms' roots come to rest on.
    hook_path = np.vstack([[(0, 0), (0, 32)], [(20 * math.sin(math.radians(q)), 56 - 20 * math.cos(math.radians(q))) for q in range(12, 254, 6)]])
    hub_face = merge([rounded(poly((-50, 10), (-48, -20), (48, -20), (50, 10), (15, 23), (-15, 23)), 7), line(hook_path, 8.0)])
    hub_face = rounded(hub_face, 1.0, 6)
    plate_ = bevel(hub_face, hub_t, 0.8, 0.0)
    stop = hub_face.difference(shapely.box(-90, -4, -20, 90)).difference(shapely.box(20, -4, 90, 24)).union(line(hook_path, 8.0))
    left = lambda f: f.mirror(1, 0, 0)
    arm_there = arm.at(rz=-slope).at(px, 0, hub_t + gap / 2)
    middle = prism(stop.intersection(hub_face.buffer(-0.05)), t + gap, hub_t - 0.01)
    clear = union([prism(end.buffer(0.35), t + 2 * gap, hub_t - gap).at(-0, 0, 0).at(rz=a).at(px, 0, 0) for a in np.linspace(-slope, 92, 40)])
    middle = middle - clear - left(clear)
    pins = union([rod(9.0, t + gap, s * px, 0, hub_t - 0.01) for s in (-1, 1)])
    pegs = union([rod(5.0, 3.0, x, y, hub_t + t + gap - 0.02) for x, y in ((-px, 0), (px, 0), (0, 16), (20 * math.sin(math.radians(160)), 56 - 20 * math.cos(math.radians(160))))])
    front = plate_ + middle + pins + pegs
    holes = merge([circle(5.2, -x, y) for x, y in ((-px, 0), (px, 0), (0, 16), (20 * math.sin(math.radians(160)), 56 - 20 * math.cos(math.radians(160))))])
    back = bevel(aff.scale(hub_face, -1, 1, origin=(0, 0)), hub_t, 0.8, 0.0) - prism(holes, 30, 1.2)
    back_there = back.flip(0).at(z=2 * hub_t + t + gap)
    scene = [(front, BLUE), (arm_there, GREY), (left(arm_there), GREY), (back_there, BLUE)]
    scene = pose(scene, 0, 62)
    folded = [(front, BLUE), (arm.at(rz=90).at(px, 0, hub_t + gap / 2), GREY), (left(arm.at(rz=90).at(px, 0, hub_t + gap / 2)), GREY), (back_there, BLUE)]
    scene += pose(folded, 84, -90, 0, 90)
    return Plate([Part("hub", front), Part("hub_back", back), Part("arm", arm, n=2, colour=GREY)], scene, view=(-10, 60), ground=GROUND)
