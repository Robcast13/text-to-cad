"""Games and gifts, 136 to 142: soft corners, one dial, stripes."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Games and gifts", "Retro", "righteous-400"
GROUND = "#D8D2C6"


def words(text, cap, x=0.0, y=0.0, **more):
    return letters(text, FONT, cap, x, y, **{"track": 0.3, **more})


def stripes(face, widths=((0, 5), (7, 3.4), (12.4, 2.0)), lean=0.0):
    """Three bands, each thinner than the last, across an outline from its left edge."""
    x0, y0, x1, y1 = face.bounds
    bands = merge([shapely.box(x0 + a, y0 - 200, x0 + a + w, y1 + 200) for a, w in widths])
    return aff.rotate(bands, lean, origin=((x0 + x1) / 2, (y0 + y1) / 2)).intersection(face)


# ---------------------------------------------------------------- 136


@item(136, "Tic-tac-toe box", ROOM, PETG,
      "The board is the lid. Lift it out and the ten pieces lie underneath, so nothing gets lost in a bag.",
      "Drop the pieces in their wells, then the board on top. The rings are white PLA from the auxiliary nozzle.", fits="106 x 106 x 16 mm", colour=BLACK, look=LOOK)
def tic_tac_toe_box():
    outer, seat, board_t, tall = 106.0, 98.0, 6.0, 16.0
    wells = [(x, y) for y, n in ((-29.5, 3), (0, 4), (29.5, 3)) for x in [(k - (n - 1) / 2) * 23.4 for k in range(n)]]
    tray = bevel(rect(outer, outer, 0, 0, 16), tall, 0.8, 0.8) - prism(rect(seat, seat, 0, 0, 12), 20, tall - board_t)
    tray = tray - union([pocket(circle(22.6, x, y), 30, 2.4, 0.8) for x, y in wells])
    tray = tray - bevel(circle(24, outer / 2, 0), 40, z=tall - board_t) - bevel(circle(24, -outer / 2, 0), 40, z=tall - board_t)
    face = rect(seat - 0.7, seat - 0.7, 0, 0, 11.7)
    cells = grid(3, 3, 30.0, 30.0)
    board = bevel(face, board_t, 0.4, 0.6)
    lines = merge([rect(2.4, 86, s * 15, 0, 1.19) for s in (-1, 1)] + [rect(86, 2.4, 0, s * 15, 1.19) for s in (-1, 1)])
    board, ink = inlay(board, lines, board_t)
    board = board - union([pocket(rect(24.4, 24.4, x, y, 6), 9, board_t - 1.4, 0.4) for x, y in cells])
    cross = bevel(rounded(merge([aff.rotate(rect(26.0, 6.6, 0, 0, 3), a, origin=(0, 0)) for a in (45, 135)]).intersection(circle(21.6)), 1.6, 1.6), 5.0, 0.4, 0.8)
    hoop = bevel(ring(21.6, 10.6), 5.0, 0.4, 0.8)
    lay = lambda f, k, turn=0: f.at(*cells[k], tall - 1.38, turn)
    play = [(lay(cross, 4, 8), BLUE), (lay(hoop, 0), WHITE), (lay(cross, 2, -5), BLUE), (lay(hoop, 6), WHITE), (lay(cross, 3, 3), BLUE)]
    shut = [(tray, BLACK), (board.at(z=tall - board_t), BLACK), (ink.at(z=tall - board_t), WHITE)] + play
    held = [((cross if k % 2 else hoop).at(x, y, 2.45, 9 * k), BLUE if k % 2 else WHITE) for k, (x, y) in enumerate(wells)]
    lean = [(f.at(rx=66).at(0, 0, 45.0), r) for f, r in ((board, BLACK), (ink, WHITE))]
    return Plate([Part("box", tray), Part("board", board, ink=ink, plate=2), Part("cross", cross, n=5, colour=BLUE), Part("ring", hoop, n=5, colour=WHITE)],
                 pose(shut, -46, -44, 0, 12) + pose([(tray, BLACK)] + held, 62, 54, 0, 12) + pose(lean, -52, 66, 0, 12), view=(-14, 44), ground=GROUND)


# ---------------------------------------------------------------- 137


@item(137, "Score dials, pair", ROOM, PETG,
      "Two wheels count to 99 for each player. They click from number to number and nobody loses the pencil.",
      "Drop both wheels in and press the back on. Roll them with your thumbs at the sides.", fits="122 x 72 x 11 mm each", colour=BLACK, look=LOOK)
def score_dials():
    w, tall, t, wheel_d, cx = 122.0, 72.0, 3.0, 63.0, 32.6
    outline = rect(w, tall, 0, 0, 20)
    windows = merge([rect(17, 15.4, s * 11.0, 0, 3.5) for s in (-1, 1)])
    front = bevel(outline, 10.8, 1.0, 0.0) - union([rod(wheel_d + 2.4, 30, s * cx, 0, t) for s in (-1, 1)]) - prism(rect(w - 5, tall - 5, 0, 0, 17.6), 20, 8.3)
    front = front - prism(windows, 20, -1) - prism(shapely.box(-90, -15, 90, 15).difference(shapely.box(-w / 2 + 3, -90, w / 2 - 3, 90)), 30, t)
    plate_ = rect(43.4, 22.4, 0, 0, 7)
    marks = frame(plate_, 0, 1.6)
    bands = merge([rect(90 - 12 * k, q, 0, s * y, q / 2 - 0.05) for k, (q, y) in enumerate(((4.6, 18.6), (3.2, 24.4), (2.0, 28.8))) for s in (-1, 1)])
    ink = prism(aff.scale(merge([marks, bands]), -1, 1, origin=(0, 0)), 0.6)
    front = front - ink
    rim = dressed(circle(wheel_d), 4.4, lambda u: reed(u, 40, 1.0), 40 * 14, 1.0, foot=0.4, top=0.4, low=0.5, high=3.9)
    dents = union([cone(4.0, 6.4, 1.2, *polar(13.4, 36 * k + 90), 3.25) for k in range(10)])

    def wheel(way):  # its digits stand upright where the window is: right of one wheel, left of the other
        digits = merge([aff.rotate(words(str(k), 10.0, way * (cx - 11.0), 0), -36 * k, origin=(0, 0)) for k in range(10)])
        cut = prism(aff.scale(digits, -1, 1, origin=(0, 0)), 0.6)
        return rim - rod(10.4, 20, z=-1) - cut - dents, cut
    (left, ink_l), (right, ink_r) = wheel(1), wheel(-1)
    back = bevel(rect(w - 5.4, tall - 5.4, 0, 0, 17.4), 2.4, 0.4, 0.0)
    for s in (-1, 1):
        slot_ = merge([rect(1.2, 21, s * cx + q * 5.6, 18.6) for q in (-1, 1)] + [rect(12.4, 1.2, s * cx, 8.7)])
        back = back - prism(slot_, 9, -1) - prism(rect(10.4, 17, s * cx, 17.6), 9, 1.6) + rod(10.0, 5.0, s * cx, 0, 2.3) + cone(5.0, 3.0, 1.6, s * cx, 13.4, 1.55)
    up = lambda f: f.flip(10.8)

    def unit(a, b):
        put = lambda f, x, k: up(f.at(rz=-36 * k).at(x, 0, t + 0.3))
        return [(up(front), BLACK), (up(ink), WHITE), (put(left, cx, -a), BLUE), (put(ink_l, cx, -a), WHITE), (put(right, -cx, -b), BLUE), (put(ink_r, -cx, -b), WHITE), (back.at(z=0.05), BLACK)]
    scene = pose(unit(2, 7), -22, 42, 0, 10) + pose(unit(1, 5), 22, -42, 0, 10)
    return Plate([Part("front", front, n=2, ink=ink), Part("left_wheel", left, n=2, ink=ink_l, colour=BLUE), Part("right_wheel", right, n=2, ink=ink_r, colour=BLUE), Part("back", back, n=2, plate=2)],
                 scene, view=(-10, 52), ground=GROUND)


# ---------------------------------------------------------------- 138


@item(138, "Tangram tray", ROOM, PETG,
      "Seven pieces, hundreds of pictures. They pack back into a square, which is the first puzzle.",
      "Push a piece at the notch to tip it out. Two pieces are white PLA from the auxiliary nozzle.", fits="122 x 146 x 9 mm; the square is 100 mm", colour=BLACK, look=LOOK)
def tangram_tray():
    u, t = 25.0, 6.0
    at = lambda *points: poly(*[(x * u - 50, y * u - 50) for x, y in points])
    pieces = [("big_1", at((0, 0), (4, 0), (2, 2)), BLUE), ("big_2", at((0, 0), (2, 2), (0, 4)), GREY), ("small_1", at((4, 0), (4, 2), (3, 1)), WHITE),
              ("square", at((2, 2), (3, 1), (4, 2), (3, 3)), BLUE), ("small_2", at((2, 2), (3, 3), (1, 3)), WHITE), ("middle", at((4, 4), (2, 4), (4, 2)), GREY),
              ("slant", at((0, 4), (1, 3), (3, 3), (2, 4)), BLUE)]
    solid = {n: bevel(rounded(f.buffer(-0.25, join_style="mitre"), 0.8, 0), t, 0.4, 0.7) for n, f, _ in pieces}
    plan = rect(122, 146, 0, 12, 12)
    tray = bevel(plan, 9.0, 0.8, 1.2)
    word = merge([words("TANGRAM", 9.0, 0, 70.6), rect(100, 3.0, 0, 61.2, 1.45), rect(100, 1.6, 0, 57.0, 0.75)])
    tray, ink = inlay(tray, word, 9.0)
    tray = tray - pocket(rect(100.8, 100.8, 0, 0, 0.8), 20, 2.6, 0.3) - bevel(circle(22, 0, -52), 20, z=2.6)
    home = [(solid[n].at(z=2.65), c) for n, _, c in pieces]
    # The same seven as a cat, sitting beside its tray.
    cat = {"square": ((0, -1), (1, 0), (0, 1), (-1, 0)), "small_1": ((-1, 0), (-1, 2), (0, 1)), "small_2": ((1, 0), (1, 2), (0, 1)), "middle": ((0, -1), (-2, -3), (0, -3)),
           "big_1": ((0, -1), (0, -5), (2, -3)), "big_2": ((2, -3), (0, -5), (4, -5)), "slant": ((4, -5), (6, -5), (7, -4), (5, -4))}
    loose = []
    for n, face, c in pieces:
        x, y, turn, over = onto(face, poly(*cat[n]), u)
        f = solid[n].at(ry=180).at(z=t) if over else solid[n]
        loose.append((f.at(x, y, 0.05, turn), c))
    return Plate([Part("tray", tray, ink=ink)] + [Part(n, solid[n], colour=c) for n, _, c in pieces], pose([(tray, BLACK), (ink, WHITE)] + home, -74, -10, 0, 8) + pose(loose, 58, 48, 0, -6), view=(-6, 56), ground=GROUND)


def onto(face, goal, scale):
    """The slide and turn (and whether to turn it over first) that lay one outline on another of the same shape."""
    b = np.array(aff.scale(goal, scale, scale, origin=(0, 0)).exterior.coords)[:-1]
    best = None
    for over in (False, True):
        a = np.array((aff.scale(face, -1, 1, origin=(0, 0)) if over else face).exterior.coords)[:-1]
        for way in (1, -1):
            for shift in range(len(a)):
                q = np.roll(b[::way], shift, 0)
                p0, q0 = a.mean(0), q.mean(0)
                turn = np.arctan2(((a - p0)[:, 0] * (q - q0)[:, 1] - (a - p0)[:, 1] * (q - q0)[:, 0]).sum(), ((a - p0) * (q - q0)).sum())
                c, s = np.cos(turn), np.sin(turn)
                spun_ = (a - p0) @ np.array([[c, s], [-s, c]])
                miss = np.abs(spun_ + q0 - q).max()
                slide = q0 - p0 @ np.array([[c, s], [-s, c]])
                if best is None or miss < best[0] - 1e-6:
                    best = (miss, slide[0], slide[1], np.degrees(turn), over)
    assert best[0] < 0.01, best
    return best[1:]


# ---------------------------------------------------------------- 139


@item(139, "Three spinning tops and a dish", ROOM, PETG,
      "Each top blurs into a different pattern when it spins. The dish keeps them from walking off the table.",
      "Press a white stem into each top. Hold the top by the stem and flick.", fits="Tops 48 mm across, dish 150 mm", colour=BLACK, look=LOOK)
def three_spinning_tops_and_a_dish():
    d = 48.0
    disc = circle(d - 7)
    swirl = []
    for k in range(5):
        a = np.linspace(0, 200, 40)
        mid = polar(1, a + 72 * k) * (7.0 + (a / 200) * 13.0)[:, None]
        swirl.append(shapely.union_all([shapely.LineString(mid[i:i + 2]).buffer(0.8 + 1.4 * i / 40) for i in range(39)]))
    arts = [merge(swirl).intersection(disc).difference(circle(12)), rays(7, 20, 9, 0.5), merge([ring(41, 35), ring(29, 25), ring(20, 17.4)])]

    def top(art, high):
        body = loft([np.column_stack([polar(r, np.arange(120) * 3.0), np.full(120, z)]) for r, z in ((d / 2 - 0.8, 0), (d / 2, 0.8), (d / 2, 4.6), (d / 2 - 2.2, 6.6), (d / 2 * 0.55, 9.4), (d / 2 * 0.3, high * 0.72), (2.2, high - 1.6), (0.9, high))])
        ink = prism(art, 0.6)
        return body - ink - rod(6.15, 7.4, z=-1) - cone(7.2, 6.1, 0.6, z=-0.01), ink
    tops = [top(a, h) for a, h in zip(arts, (19.0, 17.0, 21.0))]
    stem = reeds(circle(9.4), 21, 12, 0.8, foot=0.8, top=1.0, low=1.4, high=19) + cone(6.0, 5.6, 6.0, z=20.95)
    dish = bevel(circle(150), 12, 1.0, 1.2) - loft([np.column_stack([polar(r, np.arange(180) * 2.0), np.full(180, 2.6 + 6.4 * (r / 70) ** 2)]) for r in np.linspace(3, 70, 30)] + [np.column_stack([polar(70, np.arange(180) * 2.0), np.full(180, 30.0)])])
    parts, scene, hues = [], [(dish, BLACK)], (BLUE, GREY, BLUE)
    whole = lambda f, z: f.at(rx=180).at(z=z)
    for k, ((body, ink), hue) in enumerate(zip(tops, hues)):
        high = (19.0, 17.0, 21.0)[k]
        parts.append(Part(f"top_{k + 1}", body, ink=ink, colour=hue))
        x, y, tilt = ((-24, 20, 8), (30, 14, -10), (0, -30, 6))[k]
        r = math.hypot(x, y)
        z = 2.6 + 6.4 * (r / 70) ** 2 + 0.5
        scene += [(whole(f, high).at(rz=40 * k).at(x, y, z, 0, tilt), c) for f, c in ((body, hue), (ink, WHITE))]
        scene.append((stem.at(rx=180).at(z=21.0).at(z=high + 0.05).at(x, y, z, 0, tilt), WHITE))
    return Plate([Part("dish", dish)] + parts + [Part("stem", stem, n=3, colour=WHITE)], scene, view=(-20, 40), ground=GROUND)


# ---------------------------------------------------------------- 140


@item(140, "Dominoes in a box", ROOM, PETG,
      "A full double-six set, black with white pips, in a box with a striped lid.",
      "The pips print from the auxiliary nozzle, so the whole set comes off one plate.", fits="28 tiles, 20 x 40 x 6 mm; box 95 x 91 x 27 mm", colour=BLACK, look=LOOK)
def dominoes_in_a_box():
    q = 5.6
    spots = {0: [], 1: [(0, 0)], 2: [(-q, q), (q, -q)], 3: [(-q, q), (0, 0), (q, -q)], 4: [(-q, q), (q, q), (-q, -q), (q, -q)],
             5: [(-q, q), (q, q), (0, 0), (-q, -q), (q, -q)], 6: [(-q, q), (q, q), (-q, 0), (q, 0), (-q, -q), (q, -q)]}
    blank = bevel(rect(20, 40, 0, 0, 2.6), 6, 0.6, 0.8)

    def tile(a, b):
        art = merge([rect(13, 1.2, 0, 0, 0.55)] + [circle(3.6, x, y + s * 10) for n, s in ((a, 1), (b, -1)) for x, y in spots[n]])
        return inlay(blank, art, 6)
    tiles = {(a, b): tile(a, b) for a in range(7) for b in range(a, 7)}
    iw, idp, deep = 14 * 6.1 + 1.6, 82.0, 21.0
    w, d = iw + 6.4, idp + 6.4
    box = bevel(rect(w, d, 0, 0, 10), 2.4 + deep, 0.8, 0.0) - pocket(rect(iw, idp, 0, 0, 3), 60, 2.4, 0.6)
    box = box - prism(rounded(rect(30, d + 9, 0, 0), 0.01), 30, 2.4 + deep - 5.0)
    lid = bevel(rect(w, d, 0, 0, 10), 3.0, 0.8, 0.0) + (prism(rect(iw - 0.5, idp - 0.5, 0, 0, 2.8).difference(rect(iw - 4.1, idp - 4.1, 0, 0, 1.2)), 4.4, 2.95))
    face = rect(w - 7, d - 7, 0, 0, 7)
    art = merge([aff.rotate(merge([rect(200, s, 0, y) for s, y in ((9, 22), (6, 11), (3.4, 3))]), 24, origin=(0, 0)).intersection(face), circle(17, 20, -22), frame(face, 0, 1.4)])
    ink = prism(aff.scale(art, -1, 1, origin=(0, 0)), 0.6)
    lid = lid - ink
    parts = [Part("box", box, colour=BLUE), Part("lid", lid, ink=ink, colour=BLUE, plate=2)] + [Part(f"tile_{a}{b}", f, ink=i) for (a, b), (f, i) in tiles.items()]
    put = lambda ab, x, y, turn: [(f.at(x, y, 0.05, turn), r) for f, r in zip(tiles[ab], (BLACK, WHITE))]
    chain = put((6, 6), 0, 0, 0) + put((4, 6), 31, 0, -90) + put((3, 4), 72, 0, 90 + 180) + put((3, 3), 103, 0, 0) + put((5, 6), -31, 0, 90) + put((2, 5), -72, 0, 90)
    rest = [ab for ab in tiles if ab not in ((6, 6), (4, 6), (3, 4), (3, 3), (5, 6), (2, 5))][:22]
    inside = [(f.at(ry=90).at(-iw / 2 + 0.7 + 6.1 * (k % 14), (-20.2, 20.2)[k // 14], 12.5), r) for k, ab in enumerate(rest) for f, r in zip(tiles[ab], (BLACK, WHITE))]
    lean = [(f.flip(3.0), r) for f, r in ((lid, BLUE), (ink, WHITE))]
    return Plate(parts, pose([(box, BLUE)] + inside, -44, 58, 0, 6) + pose(lean, 62, 60, 4.5, -8) + pose(chain, -14, -26, 0, 4), view=(-10, 46), ground=GROUND)


# ---------------------------------------------------------------- 141


@item(141, "Jointed koi", ROOM, PETG,
      "A fish that swims in your hand. It prints flat in one piece, joints and all.",
      "Bend each joint gently once to free it. No assembly.", fits="196 x 78 x 12 mm", colour=BLUE, look=LOOK)
def jointed_koi():
    h, gap = 12.0, 0.45
    xs = np.array([0, 6, 16, 32, 52, 78, 104, 126, 136.0])
    half = np.array([5, 11.5, 17, 21.5, 23, 19.5, 14.5, 10.8, 10.0])
    along = np.linspace(0, 136, 120)
    from scipy.interpolate import PchipInterpolator

    side_ = PchipInterpolator(xs, half)(along)
    trunk = rounded(shapely.Polygon(np.vstack([np.column_stack([along, side_]), np.column_stack([along, -side_])[::-1]])), 4.5, 0)
    joints = [44.0, 64.0, 84.0, 103.0, 121.0]
    socket, wall = 4.8 + gap, 2.3
    swing = math.tan(math.radians(14))
    tail = rounded(merge([trunk.intersection(shapely.box(121, -30, 150, 30)), poly((128, -7), (128, 7), (152, 17), (188, 38), (182, 14), (172, 0), (182, -14), (188, -38), (152, -17))]), 2.4, 5)
    fins = merge([rounded(poly((20, s * 14), (34, s * 15), (52, s * 36), (46, s * 39), (30, s * 34)), 3, 4) for s in (-1, 1)])
    parts_ = []
    for k in range(len(joints) + 1):
        area = trunk if k < len(joints) else tail
        lo, hi = joints[k - 1] if k else -9, joints[k] if k < len(joints) else 400
        face = area.intersection(shapely.box(lo, -60, hi, 60))
        if k < len(joints):  # its back end slopes away on both sides, round a socket
            c = joints[k]
            face = face.intersection(poly((-99, -99), (c - 0.5 - 60 * swing * 1.1, -63), (c - 0.5, -3), (c - 0.5, 3), (c - 0.5 - 60 * swing * 1.1, 63), (-99, 99)))
            face = merge([face, circle(2 * (socket + wall), c, 0)])
        if k:
            face = face.difference(circle(2 * (socket + wall + 0.5), lo, 0))
        solid = bevel(rounded(face, 0.8, 0.0), h, 0.4, 1.2)
        waist = lambda grow, x: cone(2 * (4.8 + grow), 2 * (3.6 + grow), h / 2, x, 0, 0) + cone(2 * (3.6 + grow), 2 * (4.8 + grow), h / 2 + 0.01, x, 0, h / 2 - 0.005)
        if k < len(joints):
            mouth = poly((c, -2.05), (c + 20, -2.05 - 20 * swing), (c + 20, 2.05 + 20 * swing), (c, 2.05))
            solid = solid - waist(gap, c) - prism(mouth, 40, -1)
        if k:
            solid = solid + waist(0, lo) + prism(shapely.box(lo, -1.6, lo + socket + wall + 1.6, 1.6), h)
        if k == 0:
            solid = solid + bevel(fins.difference(trunk.buffer(-2)), 4.2, 0.4, 0.8)
            solid = solid - union([prism(line([(26 + 7 * j, s * (21 + 1.5 * j)), (33 + 7 * j, s * (31 + 1 * j))], 1.1), 9, 3.4) for j in range(2) for s in (-1, 1)])
        if k == len(joints):
            low = prism(shapely.box(136, -60, 400, 60), 40, 6.0) + union([block(400, 200, 40, 336 - 0.6 * j, 0, 12 - 0.6 * j) for j in range(10)])
            solid = solid - low
            solid = solid - union([prism(line([(146, s * y0), (178, s * y1)], 1.2), 9, 5.2) for s in (-1, 1) for y0, y1 in ((3.5, 9), (9, 21))])
        parts_.append(solid)
    blots = merge([move(squircle(26, 22, 2.4), 24, 5, 20), move(squircle(17, 12, 2.2), 33, -9, -30), move(squircle(22, 19, 2.3), 74, -6, 15), move(squircle(13, 10, 2.2), 57, 11, 0), move(squircle(20, 14, 2.3), 111, 3, -10)])
    eyes = merge([circle(4.4, 10, s * 8.0) for s in (-1, 1)])
    keep = lambda f: _shape_at(f, h - 0.02).buffer(-0.9)
    skins = [merge([blots.difference(eyes.buffer(1.2)), eyes]).intersection(keep(f)) for f in parts_]
    skins = [merge([p for p in shapely.get_parts(s) if p.buffer(-0.5).area > 0.5]) for s in skins]
    inks = [prism(s, 0.6, h - 0.6) for s in skins if not s.is_empty]
    ink = union(inks)
    fish = union(parts_) - ink
    # In the picture it swims: each joint turned a little.

    def swim(bends):
        out, things = np.eye(3), []
        for k, f in enumerate(parts_):
            if k:
                a, c = math.radians(bends[k - 1]), joints[k - 1]
                turn = np.array([[math.cos(a), -math.sin(a), c - c * math.cos(a)], [math.sin(a), math.cos(a), -c * math.sin(a)], [0, 0, 1]])
                out = out @ turn
            rz = math.degrees(math.atan2(out[1, 0], out[0, 0]))
            for g, r in ((f - ink, BLUE), (prism(skins[k], 0.6, h - 0.6) if not skins[k].is_empty else None, WHITE)):
                if g is not None:
                    things.append((g.at(out[0, 2], out[1, 2], 0, rz), r))
        return things
    scene = pose(swim((9, 11, 6, -10, -12)), -108, 62, 0, -10) + pose(swim((-10, -8, 4, 11, 11)), 96, -58, 0, 176)
    return Plate([Part("koi", fish.at(-98, 0, 0), ink=ink.at(-98, 0, 0))], scene, view=(-8, 54), ground=GROUND)


def _shape_at(form, z):
    from lib.form import _shape

    return _shape(form.m.slice(z))


# ---------------------------------------------------------------- 142


@item(142, "Can mug handles, pair", ROOM, PETG_STRONG,
      "Clips round a cold can and turns it into a mug. Your hand stays dry and the drink stays cold.",
      "Push the can in from the open side. Wash by hand.", fits="Standard 12 oz and 330 ml cans, 66 mm wide", colour=BLUE, look=LOOK)
def can_mug_handles():
    d, thick, h = 66.0, 3.0, 44.0
    grip = sector(d / 2, d / 2 + thick, 38, 322)
    lips = merge([circle(6.4, *polar(d / 2 + 3.0, s * 38)) for s in (-1, 1)]).difference(circle(d))
    loop = rounded(rect(44, 40, -d / 2 - 20, 0, 0), 15, 0).difference(circle(d + 1))
    inner = rounded(merge([rect(23, 27, -d / 2 - 20.0, 0)]), 10, 0)
    outline = rounded(merge([grip, lips, loop.difference(inner)]), 0.9, 3.0).difference(circle(d))
    body = bevel(outline, h, 0.8, 0.8)
    # Three bands run round it, each thinner than the last.
    for z, q in ((9.0, 5.2), (19.0, 3.8), (27.4, 2.6)):
        skin_ = outline.difference(outline.buffer(-0.9)).difference(circle(d + 2 * thick - 2.0))
        body = body - prism(skin_, q, z + 0.9) - union([prism(outline.difference(outline.buffer(-0.3 * k)).difference(circle(d + 2 * thick - 2.0)), q + 0.6 * (3 - k), z + 0.9 - 0.3 * (3 - k)) for k in (1, 2)])

    def can(hue, z=0.0):
        return [(cone(54, 66, 6, z=z), "metal"), (rod(65.8, 98, z=z + 6), hue), (cone(65.8, 54, 12, z=z + 104), "metal"), (ring_top(54, z + 116), "metal")]
    lift = 26.0
    scene = pose([(body.at(z=lift), BLUE)] + can("#F3F5F7"), -44, 26, 0, -150) + pose([(body.at(z=lift), GREY)] + can("#C8372D"), 52, -26, 0, 128)
    return Plate([Part("blue", body), Part("grey", body, colour=GREY)], scene, view=(-20, 18), ground=GROUND)


def ring_top(d, z):
    return rod(d, 1.0, z=z) + prism(ring(d, d - 3), 2.0, z)
