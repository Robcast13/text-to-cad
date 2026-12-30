"""Decor and reading, 143 to 148: slats, arches and crescents."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import PETG, PETG_STRONG, Part, Plate, item
from lib.kit import *  # noqa: F403

ROOM, LOOK, FONT = "Decor and reading", "Slat", "josefin-sans-700"
GROUND = "#D3CDC2"


def words(text, cap, x=0.0, y=0.0, **more):
    return letters(text, FONT, cap, x, y, **{"track": 0.6, **more})


def arch(w, h, x=0.0, y=0.0):
    """A door with a round top, standing on y."""
    return merge([rect(w, h - w / 2, x, y + (h - w / 2) / 2), circle(w, x, y + h - w / 2)])


def across(face, x0, x1):
    """An outline drawn in y and z, pulled along x."""
    return prism(face, x1 - x0).at(rx=90, rz=90).at(x0, 0, 0)


# ---------------------------------------------------------------- 143


@item(143, "Slatted sunburst clock", ROOM, PETG,
      "Forty-eight slats in three lengths round a calm face. It takes the cheap clock movements sold for crafts.",
      "Set the face in the rays and push the movement's shaft through both. Glue the ring on behind: it stands the clock off the wall and hangs on a nail.",
      needs="A 56 mm quartz movement for dials to 6 mm, with hands to 60 mm; a nail", fits="226 mm across, 26 mm deep", colour=BLACK, look=LOOK)
def slatted_sunburst_clock():
    lengths = (113.0, 97.0, 105.0, 97.0)
    slats = []
    for k in range(48):
        r = lengths[k % 4]
        slats.append(move(rounded(poly((50, -2.9), (r, -3.5), (r, 3.5), (50, 2.9)), 1.2, 0), 0, 0, 7.5 * k))
    hub = circle(128)
    rays_ = bevel(rounded(merge(slats).difference(circle(126)), 0.6, 0.4), 6.0, 0.4, 1.0) + bevel(merge([hub, merge([ring(170, 164)])]), 3.0, 0.4, 0.4)
    rays_ = rays_ + bevel(ring(134, 125.4), 6.0, 0.4, 0.8) - rod(8.4, 30, z=-1)
    face = bevel(circle(124.8), 3.0, 0.3, 0.5)
    marks = []
    for k in range(60):
        if k % 15 == 0:
            marks.append(move(rect(16, 4.4, 48, 0, 1.2), 0, 0, 6 * k))
        elif k % 5 == 0:
            marks.append(move(rect(10, 2.6, 51, 0, 1.2), 0, 0, 6 * k))
        else:
            marks.append(circle(1.7, *polar(55, 6 * k)))
    marks.append(ring(74, 72.4))
    face, ink = inlay(face, merge(marks), 3.0)
    face = face - rod(8.4, 30, z=-1)
    foot = bevel(ring(124, 108), 18.0, 0.6, 0.6)
    foot = foot - prism(poly((-5, 50), (5, 50), (5, 55.6), (1.8, 58.8), (-1.8, 58.8), (-5, 55.6)), 5, -0.1)  # it hangs on a nail's head
    up = lambda f, z: f.at(z=z).at(rx=90).at(0, -18, 122)
    hand = lambda long, wide, turn, z: up(prism(rounded(poly((-wide * 0.7, -12), (wide * 0.7, -12), (wide * 0.35, long), (-wide * 0.35, long)), 0.6), 0.8), z).at(0, 0, -122).at(ry=turn).at(0, 0, 122)
    wall = [(block(300, 3, 262, 0, 1.6, 0), "#D9CDBB")]
    scene = wall + [(up(foot, -18.05), BLACK), (up(rays_, 0), BLACK), (up(face, 3.05), BLUE), (up(ink, 3.05), WHITE), (hand(38, 5, -55, 7.0), "#F3F5F7"), (hand(54, 3.6, 62, 8.4), "#F3F5F7"), (up(rod(9, 2.6, z=6.6), 0), "metal")]
    return Plate([Part("rays", rays_), Part("face", face, ink=ink, colour=BLUE), Part("ring", foot, plate=2)], scene, view=(-20, 10), ground=GROUND)


# ---------------------------------------------------------------- 144


@item(144, "Arched photo frame", ROOM, PETG,
      "Three arches, one inside the other, round a 4 x 6 photo.",
      "Lay the photo in face down, press the back on and push the leg into its slot.", fits="A 4 x 6 inch print, upright; 132 x 196 x 13 mm", colour=BLACK, look=LOOK)
def arched_photo_frame():
    w, h = 132.0, 196.0
    pw, ph = 102.6, 153.4
    outer, opening = arch(w, h), arch(92, 143, 0, 22)
    # Printed on its face: steps climb from the outer edge to the window.
    body = bevel(outer, 11.0, 1.2, 0.0) - prism(opening, 40, -1)
    body = body - prism(merge([ring_line(outer, q, 1.4) for q in (4.0, 7.4, 14.6)]), 0.8, -0.001)
    photo_y = 22 - (ph - 143) / 2
    rebate = rect(pw, ph, 0, photo_y + ph / 2, 0.6)
    body = body - prism(rebate, 40, 4.0) - prism(merge([rebate.buffer(4.0)]), 40, 7.0)
    # A hairline of white round the window.
    line_ = ring_line(outer, 10.8, 1.6)
    ink = prism(line_, 0.6)
    body = body - ink
    plate_ = rebate.buffer(3.8)
    back = bevel(plate_, 3.8, 0.4, 0.4) - prism(rect(4.4, 46, 0, 52), 20, -1)
    ridge = bevel(rect(18, 62, 0, 52, 4), 3, 0, 0.8, z=3.75) - prism(rect(4.4, 46, 0, 52), 20, -1)
    back = back + ridge
    lean = 12.0
    # The leg prints flat; its tongue goes through the back plate.
    leg = bevel(rounded(poly((0, 29.2), (7, 29.2), (7, 15), (56, 11.1), (66, 13.2), (68, 18), (22, 74.8), (0, 74.8)), 1.2, 0.4), 4.0, 0.3, 0.3)
    front = lambda f: f.at(ry=180).at(rx=90).at(rx=-lean).at(0, 0, 11.0 * math.sin(math.radians(lean)))
    picture = [(prism(rect(100, 151, 0, photo_y + ph / 2), 0.4, 4.1), "#E9D8C0"), (prism(circle(46, 14, 112), 0.35, 3.72), "#D9793B")]
    picture += [(prism(poly((-50, photo_y + 2), (50, photo_y + 2), (50, 84), (22, 66), (-6, 90), (-30, 70), (-50, 82)), 0.3, 3.4), "#2E5B66"), (prism(poly((-50, photo_y + 2), (50, photo_y + 2), (50, 52), (10, 62), (-50, 44)), 0.3, 3.05), "#1D3B47")]
    picture = [(f & prism(opening, 40, -1), c) for f, c in picture[1:]] + picture[:1]
    scene = [(front(body), BLACK), (front(ink), WHITE), (front(back.at(z=7.1)), BLACK)] + [(front(f), c) for f, c in picture]
    scene += [(front(leg.at(ry=-90).at(2.0, 0, 7.1)), BLACK)]
    return Plate([Part("frame", body, ink=ink), Part("back", back, plate=2), Part("leg", leg, plate=2)], scene, view=(-24, 14), ground=GROUND)


def ring_line(face, inside, width):
    outer = face.buffer(-inside)
    return outer.difference(outer.buffer(-width))


# ---------------------------------------------------------------- 145


@item(145, "Now-playing record stand", ROOM, PETG,
      "Holds the sleeve of the record that is on, tipped back so the whole room can see it.",
      "Set the sleeve in the slot. It also holds a tablet or a cookbook.", fits="Sleeves to 7 mm thick; 214 x 78 x 34 mm", colour=BLACK, look=LOOK)
def now_playing_record_stand():
    w, d, h, lean = 214.0, 78.0, 34.0, 13.0
    body = ribs(rect(w, d, 0, 0, d / 2 - 0.01), h, 64, 2.0, 0.6, foot=1.0, top=1.0, low=4.4, high=h - 4)
    slot_ = block(400, 7.6, 90, 0, 0, 0).at(rx=-lean).at(0, 5.0, 9.0) & block(400, 200, 90, 0, 0, 9.0)
    body = body - slot_
    step = prism(rounded(rect(w, d, 0, 0, d / 2 - 0.01).intersection(shapely.box(-200, -90, 200, -2.6)).buffer(-5.4), 3), 1.0, h - 1.0)
    body = body - step
    word = merge([words("NOW PLAYING", 9.6, 0, -19.4), rect(120, 1.2, 0, -9.6, 0.5)] + [rect(3.0 - 0.36 * k, 14, s * (58 + 6.0 * k), -20, 0.8) for k in range(4) for s in (-1, 1)])
    body, ink = inlay(body, word, h - 1.0)
    sleeve = lambda f: f.at(rx=-lean).at(0, 5.0, 9.6)
    art = [(sleeve(block(315, 4, 315, 0, 0, 0)), "#C9512E"), (sleeve(rod(210, 0.6).at(rx=90).at(0, -2.1, 160)), "#F0E3C8"), (sleeve(rod(140, 0.6).at(rx=90).at(0, -2.8, 160)), "#E0A33E"), (sleeve(rod(70, 0.6).at(rx=90).at(0, -3.5, 160)), "#2B2D31")]
    return Plate([Part("stand", body, ink=ink)], [(body, BLACK), (ink, WHITE)] + art, view=(-22, 16), ground=GROUND)


# ---------------------------------------------------------------- 146


@item(146, "Book saddle", ROOM, PETG,
      "Lay an open book over the ridge and it keeps your page. Glasses and a phone go inside.",
      "It prints standing on one end, so every slat is a clean wall.", fits="Paperbacks and hardbacks; 152 x 112 x 118 mm", colour=BLUE, look=LOOK)
def book_saddle():
    long = 112.0
    # Seen from the end: two slatted slopes on a floor.
    apex, foot = 116.0, 72.0
    tent = poly((-foot, 0), (foot, 0), (4.0, apex), (-4.0, apex))
    shell = rounded(tent, 4.0, 0)
    inner = rounded(poly((-foot + 9.5, 4.0), (foot - 9.5, 4.0), (0, apex - 13)), 6.0, 0)
    slope = math.hypot(foot - 4, apex)
    way = np.array([-(foot - 4) / slope, apex / slope])
    grooves = []
    for s in (-1, 1):
        for k in range(11):
            p = np.array([foot, 0]) + way * (15 + 10.0 * k)
            grooves.append(rounded(aff.rotate(rect(4.6, 4.4), math.degrees(math.atan2(way[1], way[0])), origin=(0, 0)), 0.8, 0))
            grooves[-1] = aff.translate(grooves[-1], s * p[0], p[1]) if s > 0 else aff.translate(aff.scale(grooves[-1], -1, 1, origin=(0, 0)), -p[0], p[1])
    plan = rounded(shell.difference(inner).difference(merge(grooves)), 0.6, 0.4)
    body = bevel(plan, long, 0.6, 0.6)
    up = lambda f: f.at(rx=90).at(0, long / 2, 0)
    lean = math.degrees(math.atan2(apex, foot - 4))
    # An open book lies face down over it, one half on each slope.

    def flipped(s):  # pages against the saddle, covers outside
        pages, cover = block(140, 192, 11, 73, 0, 0.6), block(148, 200, 2.4, 74, 0, 11.7)
        turn = lambda f: f.at(ry=lean).at(4.0, 0, apex - 0.5)
        return [((turn(f) if s > 0 else turn(f).at(rz=180)), c) for f, c in ((pages, "#F1E9D8"), (cover, "#7A2E3A"))]
    glasses = [(prism(frame(squircle(40, 27, 3), 0, 3), 3).at(rx=90).at(s * 22.5, -30, 18.4), "#2B2D31") for s in (-1, 1)] + [(block(8, 3, 3, 0, -31.5, 20), "#2B2D31")]
    clip = lambda things: [(f & block(400, 128, 300, 0, 24, 2), c) for f, c in things]
    return Plate([Part("saddle", body)], [(up(body), BLUE)] + clip(flipped(1) + flipped(-1)) + glasses, view=(-28, 16), ground=GROUND)


# ---------------------------------------------------------------- 147


@item(147, "Page rings, set of three", ROOM, PETG,
      "Slip one on your thumb and it holds a book open in one hand. A moon, a sun and a wave.",
      "Pick the size that sits below the knuckle.", fits="Thumbs of 18, 20 and 22 mm", colour=BLUE, look=LOOK)
def page_rings():
    t = 7.0
    out = []
    # Each has a long straight foot that presses on the pages.
    moon = merge([circle(72, 0, 20)]).difference(circle(66, 0, 40)).intersection(shapely.box(-60, -6, 60, 60))
    moon = merge([moon, rect(52, 12, 0, 0), circle(32, 0, 12)])
    sun = merge([sector(0, 24, 0, 180, 0, -5), spikes(24, 34, 11, 0, 180, 0, -5), rect(62, 11, 0, -1.5)])
    x = np.linspace(-40, 40, 90)
    wave = shapely.Polygon(np.vstack([np.column_stack([x, 7 + 5.0 * np.cos(x / 80 * 6 * np.pi) + 15 * np.exp(-(x / 15) ** 2)]), [[40, -6], [-40, -6]]]))
    for face, bore, y, name in ((moon, 18.6, 11, "moon"), (sun, 20.6, 7.4, "sun"), (wave, 22.6, 8.6, "wave")):
        collar = circle(bore + 9, 0, y)
        plan = rounded(merge([face, collar]).intersection(shapely.box(-99, -6, 99, 99)), 1.4, 2.0).difference(circle(bore, 0, y))
        out.append((name, bevel(plan, t, 0.8, 1.2)))
    parts = [Part(n, f, n=1, colour=c) for (n, f), c in zip(out, (BLUE, WHITE, BLACK))]
    flat = [(out[1][1].at(74, -72, 0.05, 14), WHITE), (out[2][1].at(-34, -86, 0.05, -8), BLACK)]
    # The moon holds a book open.
    pages = []
    for s in (-1, 1):
        y = np.linspace(0, 1, 24)
        top = 13 * np.sin(np.pi * np.minimum(1, y * 1.15 + 0.06)) ** 0.7 + 4 * (1 - y)
        prof = shapely.Polygon(np.vstack([np.column_stack([s * 105 * y, top]), [[s * 105, 0], [0, 0]]])).buffer(0)
        pages.append((prof_y(prof, 150), "#F3ECDD"))
    cover = [(block(216, 156, 1.6, 0, 0, -1.7), "#24415E")]
    book = [(f.at(0, 46, 1.8, 12), c) for f, c in cover + pages]
    ring_ = [(out[0][1].at(0, -22, 19.4).at(0, 46, 1.8, 12), BLUE)]
    return Plate(parts, book + ring_ + flat, view=(-12, 46), ground=GROUND)


def prof_y(face, long):
    return prism(face, long, -long / 2).at(rx=90)


def spikes(r0, r1, n, a0, a1, x=0.0, y=0.0):
    """Points round an arc, like a crown."""
    step = (a1 - a0) / n
    return merge([poly(*(polar(r0 - 1, a0 + step * k) + (x, y), polar(r1, a0 + step * (k + 0.5)) + (x, y), polar(r0 - 1, a0 + step * (k + 1)) + (x, y))) for k in range(n)])


# ---------------------------------------------------------------- 148


@item(148, "Cuttings bar", ROOM, PETG_STRONG,
      "Three clear bottles hang in an arched stand, so you can watch cuttings root in water.",
      "Push the legs into the deck and drop the bottles in. Fill them over the sink once first and check that none weeps.", fits="208 x 60 x 128 mm; bottles hold 70 ml", colour=BLACK, look=LOOK)
def cuttings_bar():
    w, d, t, tall = 208.0, 60.0, 7.0, 112.0
    deck = bevel(rect(w, d, 0, 0, 12), t, 0.6, 1.2)
    spots = [(-62, 0), (0, 0), (62, 0)]
    deck = deck - union([bevel(circle(43.4, x, y), t + 2, 0, 0, z=-1) for x, y in spots]) - union([cone(43.4, 46.4, 1.52, x, y, t - 1.5) for x, y in spots])
    deck = deck - prism(merge([rect(6.3, 30.4, s * 95.5, 0) for s in (-1, 1)]), 20, -1) - prism(merge([rect(70, 1.4, 0, s * 24.2, 0.6) for s in (-1, 1)]), 3, t - 0.8)
    # A leg: an arch in an arch, with a tenon on top. It prints flat.
    plan = merge([arch(d - 4, tall + 6, 0, 0).intersection(shapely.box(-99, 0, 99, tall)), rect(30, t + 1.0, 0, tall + (t + 1.0) / 2 - 0.01)])
    hole = arch(30, 82, 0, -4)
    leg = bevel(rounded(plan, 1.0, 0.0).difference(hole), 6.0, 0.5, 0.5) - prism(ring_line(arch(44, 90, 0, -6), 0, 1.4).intersection(shapely.box(-99, 3, 99, 99)), 4, 5.2)
    # The bottle: a round belly, a narrow neck and a wide lip that hangs on the deck.
    zs = np.array([0, 3, 12, 26, 42, 58, 70, 78, 84, 96.5, 100])
    rs = np.array([13, 15, 18.4, 20.6, 21.0, 18.6, 14.6, 12.6, 12.4, 24.0, 24.4])
    from scipy.interpolate import PchipInterpolator

    prof = PchipInterpolator(zs, rs)
    levels = np.concatenate([np.linspace(0, 84, 60), np.linspace(85, 100, 16)])
    n = 24 * 12
    u = np.arange(n) / n
    loops = lambda r_of, zz: [np.column_stack([polar(1, u * 360) * r_of(z)[:, None], np.full(n, z)]) for z in zz]
    flute = lambda z: 0.9 * np.clip(min((z - 4) / 6, (76 - z) / 8), 0, 1)
    outside = loft(loops(lambda z: prof(z) - flute(z) * (1 - np.abs(np.sin(np.pi * u * 24)) ** 0.6), levels))
    inside = loft(loops(lambda z: np.full(n, prof(min(z, 100)) - 2.6), np.concatenate([np.linspace(2.4, 84, 56), np.linspace(85, 100, 16)]))) + rod(2 * (24.4 - 2.6), 2, z=99.99)
    bottle = outside - inside
    water = loft(loops(lambda z: np.full(n, prof(z) - 2.7), np.linspace(2.5, 62, 40)))
    top = tall
    drop = np.arange(84, 96.5, 0.05)  # it hangs where the lip meets the hole's sloping edge
    rests = max(top + t - 1.5 + max(0.0, prof(q) - 21.7) - q for q in drop if 21.7 <= prof(q) <= 23.2)
    hang = lambda f: f.at(z=rests + 0.03)
    scene = [(deck.at(z=top), BLACK)] + [(leg.at(z=-3).at(rx=90, rz=90).at(s * 95.5, 0, 0), BLACK) for s in (-1, 1)]
    for k, (x, y) in enumerate(spots):
        scene += [(hang(bottle).at(x, y, 0), CLEAR), (hang(water).at(x, y, 0), "#BFD9DE")]
        for j in range(3 + k % 2):
            a = 120 * j + 40 * k
            stem = [polar(1.5, a) * q for q in (0, 1, 3, 7, 12)]
            zz = (40, 70, 110, 140, 156)
            path = [(p[0] + x, p[1] + y, z + 15 - 6 * (j % 2)) for p, z in zip(stem, zz)]
            scene.append((tube(path, 1.3), "#5C8A4A"))
            leaf = loft([np.column_stack([np.array(squircle(max(w_, 0.6), max(w_ * 0.16, 0.5), 2, 40).exterior.coords)[:-1], np.full(40, z)]) for z, w_ in ((0, 1), (6, 13), (15, 19), (26, 14), (36, 1))])
            for q, bend in ((3, 40), (4, 28)):
                scene.append((leaf.at(rz=90).at(ry=bend, rz=a + 50 * (q - 3)).at(*path[q]), "#6FA35A" if (j + q) % 2 else "#4E7D45"))
    return Plate([Part("deck", deck), Part("leg", leg, n=2), Part("bottle", bottle, n=3, colour=CLEAR)], scene, view=(-24, 14), ground=GROUND)


def tube(path, r):
    return loft([np.column_stack([polar(r, np.arange(10) * 36.0) + p[:2], np.full(10, p[2])]) for p in path])
