"""The first of each look, which the rest of 101 to 200 follow."""

import math

import numpy as np
import shapely
import shapely.affinity as aff

from lib.catalog import BLACK, BLUE, CLEAR, GREY, PETG, PETG_FAST, PETG_STRONG, WHITE, Part, Plate, item
from lib.form import (around, bevel, block, circle, cone, cut_rect, letters, line, loft, merge, move,
                      pocket, prism, rect, ring, rod, rounded, sector, squircle, union, wreath)


# ---------------------------------------------------------------- 175, Pebble


def tufts(u, v, n, wide, tall, depth):
    """Button-tufted upholstery: pillows between diagonal creases, a button wherever creases cross."""
    a, b = u * n + v, u * n - v
    puff = ((np.sin(np.pi * a) * np.sin(np.pi * b)) ** 2 + 4e-4) ** 0.29 - 4e-4**0.29
    ra, rb = a - np.round(a), b - np.round(b)
    far = np.hypot((ra + rb) / 2 * wide, (ra - rb) / 2 * tall)
    return np.maximum(depth * puff, 1.9 * (1 - (far / 3.6) ** 2))


@item(175, "Tufted basket", "Bath and wardrobe", PETG_FAST,
      "A bathroom or shelf basket quilted all over like a Chesterfield sofa, with a rolled, swooping rim.",
      "Prints upright in one piece, no support. The quilting runs inside and out, so the wall stays thin and light.",
      fits="181 x 130 x 94 mm; the inside takes three rolled hand towels",
      colour=GREY, look="Pebble")
def tufted_basket():
    n, fine, rows = 14, 40, 2.5  # diamonds round, grid steps to a diamond, diamonds up
    count = n * fine
    base = squircle(168, 118, 2.7)
    spots, way, length = around(base, count)
    u = np.arange(count) / count
    # The rim swoops: high at the two ends, low in the middle of the long sides. The quilting follows it.
    angle = np.arctan2(spots[:, 1] / 59, spots[:, 0] / 84)
    top = 84 + 10 * np.cos(2 * angle)
    wall, r = 1.7, 3.9
    neck = top - r - r * math.sin(math.pi / 4) - 1.2
    loops, folds = [], []

    def loop(out, z, fold=0.0):
        loops.append(np.column_stack([spots + way * np.broadcast_to(out, count)[:, None], np.broadcast_to(z, count)]))
        folds.append(np.broadcast_to(fold, count))

    def quilt(t):
        z = 6 + (neck - 6) * t
        fade = np.clip(np.minimum((z - 7.5) / 9, (neck - z) / 10), 0, 1)
        puff = tufts(u, rows * t + 0.25, n, length / n, (neck - 6) / rows, 4.4) * fade
        return puff + 3.5 * z / 90, z, puff

    for z in np.linspace(0, 6, 9):  # the foot: 45 degrees off the bed, then round
        loop(-max(6 - math.sqrt(max(36 - (6 - z) ** 2, 0)), 0) if z > 1.76 else -(1.76 + 1.76 - z), z)
    climb = np.linspace(0, 1, int(rows * fine) + 1)
    for t in climb[1:]:
        loop(*quilt(t))
    lean = 3.5 * top / 90
    for a in np.linspace(-math.pi / 4, math.pi * 1.25, 22):  # the rolled rim
        loop(lean - wall / 2 + r * math.cos(a), top - r + r * math.sin(a))
    for t in climb[:0:-1]:
        out, z, puff = quilt(t)
        loop(out - wall, z, puff)
    for a in np.linspace(0, math.pi / 2, 8):
        loop(-wall - 5 * (1 - math.cos(a)), 7.4 - 5 * math.sin(a))
    basket = loft(loops, folds)

    def towel(x, y, z, turn, d=44, h=104, colour="#F4F1EA"):
        t = np.linspace(0.6, 6.4 * math.pi, 220)
        spiral = shapely.LineString(np.column_stack([t * np.cos(t), t * np.sin(t)]) * (d / 2 - 2.5) / t[-1]).buffer(2.3)
        return prism(spiral, h).at(ry=90).at(-h / 2, 0, 0).at(x, y, z, turn), colour

    scene = [(basket, GREY), towel(0, -25, 26, 0), towel(2, 24, 26, 180, colour="#E3D2C3"), towel(-2, 0, 63, 0, 42)]
    return Plate([Part("basket", basket)], scene, view=(-28, 27), ground="#D9CFC2")


# ---------------------------------------------------------------- 183, Slat


@item(183, "Slatted lantern lamp", "Home, light and plants", PETG,
      "A small table lantern: 30 slats round a softly swelling body, with light glowing between them.",
      "Drop a battery puck light in the base, or Bambu's LED lamp kit in the adapter ring, and set the shade over it. The cap lifts for the switch.",
      needs="a puck light up to 87 mm across and 28 mm tall, or Bambu's LED Lamp Kit 001. LED only, never a flame",
      fits="112 mm across, 225 mm tall with the handle",
      colour=BLACK, look="Slat")
def slatted_lantern_lamp():
    n, tall, deep = 30, 138.0, 4.6
    count = 360
    turn = 2 * np.pi * np.arange(count) / count

    def radius(z):  # the cage's inner face
        return 46.2 + 7.0 * math.sin(math.pi * z / tall)

    def hoop(z0, z1, out, foot=0.0, under=0.0, over=0.0):
        """A ring that follows the swell, its lower and upper outer edges cut back at 45 degrees."""
        levels = sorted({z0, z0 + max(foot, under, 0.01), z1 - max(over, 0.01), z1, *np.arange(math.ceil(z0) + 1, z1 - 1, 2.0)})
        cut = {z0: max(foot, under), z1: over}
        solid = loft([_loop(radius(z) + out - cut.get(z, 0), z, turn) for z in levels])
        return solid - loft([_loop(radius(z), z + d, turn) for z, d in [(z0, -1)] + [(z, 0) for z in levels] + [(z1, 1)]])

    # Slats stand proud of plain bands; three thin hoops behind them hold them straight as they print.
    zs = np.linspace(0, tall, 60)
    line_out = [(radius(z) + deep - 0.6, z) for z in zs]
    line_in = [(radius(z), z) for z in zs[::-1]]
    blade = prism(shapely.Polygon(line_out + line_in), 3.0).at(rx=90).at(0, 1.5, 0)
    cage = union([blade.at(rz=360 * k / n) for k in range(n)])
    cage = cage + hoop(0, 7, deep, foot=0.5) + hoop(tall - 9, tall, deep, under=deep - 0.9, over=0.8)

    def arches(z, wide):
        # A hoop springs from the slats in small 45 degree arches, so nothing hangs.
        gap = math.pi * radius(z) / n - 1.5
        arch = np.clip(np.abs((np.arange(count) * n / count + 0.5) % 1 - 0.5) * 2 * math.pi * radius(z) / n - 1.5, 0, gap)
        low, high = z - 0.8 - (gap - arch), np.full(count, z + 0.8)
        out = lambda level, more: np.column_stack([(np.vectorize(radius)(level) + more) * np.cos(turn), (np.vectorize(radius)(level) + more) * np.sin(turn), level])
        return wreath([out(low, 0), out(low, wide), out(high, wide), out(high, 0)])

    for k in range(1, 4):
        cage = cage + arches(tall * k / 4, 1.6)
    shade = cage + arches(tall - 9.8, 1.0)
    diffuser = rod(2 * 45.9, tall - 14.4) - rod(2 * (45.9 - 0.84), 300, z=-1)
    diffuser = diffuser + prism(ring(91.6, 87.6), 0.8)

    # The base: a stepped foot, a well for the puck, a collar the shade drops over.
    collar = 91.4
    base = bevel(circle(112), 9, 0.8, 1.2) + bevel(circle(105), 5.2, 0.0, 1.0, z=8) + rod(collar, 7.0, z=13)
    base = base - rod(87.6, 30, z=2.4) - block(8, 60, 30, 0, 45, 2.4)
    adapter = bevel(ring(87.0, 60.4), 9, 0.4, 0.6) - rod(61.4, 20, z=1.6) - block(8, 40, 30, 0, 35, -1)
    adapter = adapter + (rod(66, 1.6) - rod(48, 5, z=-1))

    # The cap floats 6 mm over the shade on a slotted collar, so light and warmth get out.
    inside = 2 * radius(tall) - 0.6
    cap = bevel(circle(110), 4.2, 0.6, 1.4) + rod(98, 1.4, z=4.0)
    cap = cap + (rod(inside, 13, z=4.0) - rod(inside - 6, 30, z=3))
    for k in range(6):
        cap = cap - block(200, 15, 30, 0, 0, 5.4).at(rz=30 * k + 15)
    seat = bevel(ring(2 * radius(tall) + 2 * deep - 2, inside - 6), 5.5, 0, 0.4, z=5.3)
    cap = cap + (seat & (rod(120, 30) - union([block(200, 14.9, 40).at(rz=30 * k + 15) for k in range(6)])))
    for x in (-34, 34):
        cap = cap - block(10.4, 6.4, 3.0, x, 0, -0.01)

    # The handle: one flat arch, printed lying down.
    outer_arch = shapely.LineString([(-34, 0), (-34, 14)] + [(34 * math.cos(a), 14 + 26 * math.sin(a)) for a in np.linspace(math.pi, 0, 40)] + [(34, 14), (34, 0)])
    arch = rounded(outer_arch.buffer(4.0, cap_style="flat", quad_segs=16), 0.8)
    feet = merge([rect(10, 2.8, -34, -1.4), rect(10, 2.8, 34, -1.4), rect(12, 3, -34, 1.5), rect(12, 3, 34, 1.5)])
    handle = bevel(merge([arch, feet]), 6, 0.4, 0.4)

    z = 13.2
    scene = [(base, BLACK), (shade.at(z=z), BLACK), (cap.flip(tall + z + 10.8), BLACK),
             (handle.at(rx=90).at(0, 3, tall + z + 10.8), BLACK),
             (diffuser.at(z=z + 7.2), "lit"), (rod(80, 14, z=2.6), "glow")]
    parts = [Part("shade", shade), Part("handle", handle), Part("diffuser", diffuser, plate=3, colour=CLEAR), Part("base", base, plate=2, colour=BLACK), Part("cap", cap, plate=2, colour=BLACK),
             Part("led_kit_adapter", adapter, plate=2, colour=BLACK)]
    return Plate(parts, scene, view=(-20, 12), ground="#8E857A")


def _loop(r, z, turn):
    return np.column_stack([r * np.cos(turn), r * np.sin(turn), np.full(len(turn), float(z))])


# ---------------------------------------------------------------- 102, Workshop


CARE = (("TUBE", "EVERY 2 MONTHS"), ("DESICCANT", "EVERY 5 WEEKS"), ("CUTTER", "EVERY 8 ROLLS"), ("CAMERA", "EVERY 6 MONTHS"))


@item(102, "Printer care dial", "Printer care", PETG,
      "Four click wheels that show when the feed tube, desiccant, cutter and camera are next due.",
      "Turn a wheel with your thumb until the month (or, for the cutter, the number of rolls) sits in the window. It clicks and stays.",
      fits="210 x 73 x 9 mm, leaning in its two feet",
      colour=GREY, look="Workshop")
def printer_care_dial():
    n, pitch, w, low, high, wheel = 4, 49.0, 210.0, -36.0, 32.0, 23.5
    axis, face_t, room, back_t = 15.0, 2.4, 4.3, 2.4
    xs = [(k - 1.5) * pitch for k in range(n)]
    d, cy = high - low, (high + low) / 2
    outline = cut_rect(w, d, (6, 6, 16, 6), 0, cy)

    # Face, drawn as it is read, then mirrored to print face down.
    windows = merge([sector(11.6, 21.2, -90 - 17, -90 + 17, x, axis) for x in xs])
    ink, lines = [], []
    for x, (name, often) in zip(xs, CARE):
        ink += [letters(name, "rajdhani-700", 6.0, x, -14.6), letters(often, "barlow-condensed-600", 4.0, x, -22.4, track=0.25)]
        ink.append(shapely.Polygon([(x - 3.2, axis - 5.0), (x + 3.2, axis - 5.0), (x, axis - 9.6)]))
        ink.append(sector(11.6 - 1.4, 21.2 + 1.4, -90 - 23, -90 + 23, x, axis).difference(sector(11.6, 21.2, -90 - 17, -90 + 17, x, axis).buffer(0.9)).difference(rect(60, 1.6, x, axis - 9.4)))
        for k in range(-3, 4):
            far = 13.0 if k % 3 == 0 else 11.4
            lines.append(move(rect(1.0, far - 7.5, 0, (far + 7.5) / 2), x, axis - 1.5, 28 * k))
        lines.append(sector(25.6, 26.6, 200, 340, x, axis).intersection(rect(pitch - 5, 90, x, 0)))
    ink.append(letters("NEXT CARE DUE", "rajdhani-700", 5.0, -79, -31.0, "left", 0.5))
    bars = merge([shapely.Polygon([(q, -33.5), (q + 3.4, -33.5), (q + 8.4, -28.5), (q + 5.0, -28.5)]) for q in np.arange(-18, 72, 6.4)])
    ink.append(bars)
    lines += [line([(-w / 2 + 4, -26.2), (-30, -26.2), (-23, -33.2), (-23, -40)], 1.0), line([(-26, -26.2), (w / 2 - 4, -26.2)], 1.0)]
    ink = merge(ink)
    lines = merge(lines).difference(ink.buffer(0.7)).difference(windows.buffer(1.5))

    cavity = merge([circle(2 * wheel + 1.4, x, axis) for x in xs])
    slots = merge([rect(36.4, 14, x, high) for x in xs])
    front = bevel(outline, face_t + room, 0.6)
    front = front - prism(merge([cavity, slots.intersection(shapely.box(-200, axis, 200, 60))]), room + 1, face_t)
    front = front - prism(windows, 9, -1) - prism(lines, 0.6, -0.01)
    spots = [(-98.5, -20), (98.5, -20), (-49, -13), (0, -13), (49, -13), (-98.5, 27), (100, 0), (-49, 27), (0, 27), (49, 27)]
    hollow = outline.buffer(-2.0, join_style="mitre").difference(merge([cavity.buffer(1.6), slots.buffer(1.6)] + [circle(9, *q) for q in spots]))
    front = front - prism(rounded(hollow, 0.8), room + 1, face_t) - union([rod(4.3, 9, *q, z=1.4) for q in spots])
    front = front - union([cone(9.4, 8.8, 0.5, x, axis, face_t - 0.5) for x in xs])
    ink_solid = prism(ink, 0.6)
    front, ink_solid = (front - ink_solid).mirror(1), ink_solid.mirror(1)

    # A wheel, numbers face down, notches for a thumb, a dimple behind each number.
    rim = circle(2 * wheel).difference(merge([circle(3.2, (wheel + 0.8) * math.cos(t), (wheel + 0.8) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 36, endpoint=False)]))
    rim = rounded(rim, 0.4)
    numbers = merge([move(letters(str(k + 1), "rajdhani-700", 6.0, 0, -16.3), turn=-30 * k) for k in range(12)])
    num = prism(numbers, 0.6).mirror(1)
    disc = bevel(rim, 3.2, 0.3, 0.3).mirror(1) - num - rod(8.5, 9, z=-1)
    disc = disc - union([cone(1.4, 3.6, 1.11, 19.0 * math.cos(t), 19.0 * math.sin(t), 3.2 - 1.1) for t in np.radians(np.arange(12) * 30 + 90)])

    # The back: axles, press pins, and a sprung finger behind each wheel.
    back = bevel(outline, back_t, 0.6)
    for x in xs:
        a = axis - 19.0
        finger = rect(6, 17, x, a + 5.5)
        gap = finger.buffer(0.8, join_style="mitre").difference(finger).difference(rect(20, 2, x, a + 5.5 + 8.5 + 0.6))
        back = back - prism(gap, 9, -1) - prism(finger, 9, 1.4)
        back = back + rod(3.4, 1.3, x, a, 1.3) + cone(3.2, 1.2, 1.0, x, a, 2.6)
        back = back + bevel(circle(8, x, axis), room - 0.1 + 0.3, 0, 0.5, z=back_t)
    back = back + union([bevel(circle(4.0, *q), 5.2, 0, 0.5, z=back_t - 0.01) for q in spots])

    # Two feet hold it leaning back; it can also be stuck flat with tape.
    lean, thick = 16, face_t + room + back_t + 0.5
    channel = aff.rotate(rect(thick, 60, 0, 30), lean, origin=(0, 0))
    channel = aff.translate(channel, 0, 4.6)
    shoe = shapely.Polygon([(-34, 0), (20, 0), (24, 4), (24, 8), (20, 12), (0, 12), (-10, 30), (-21, 30), (-34, 8)]).difference(channel)
    foot = bevel(rounded(shoe, 0.6), 14, 0.5, 0.5)

    total = face_t + room + back_t
    values = (3, 1, 8, 6)
    scene = [(front.flip(0).at(z=0), GREY), (ink_solid.flip(0), WHITE)]
    for x, v in zip(xs, values):
        scene += [(disc.flip(0).at(z=-face_t - 0.3).at(x, axis, rz=30 * (v - 1)), BLUE), (num.flip(0).at(z=-face_t - 0.3).at(x, axis, rz=30 * (v - 1)), WHITE)]
    scene.append((back.at(z=-total), GREY))
    up = [(f.at(0, -low, 0).at(rx=90).at(0, -total / 2, 0).at(rx=-lean).at(0, 0, 4.7), role) for f, role in scene]
    for x in (-90, 90):
        up.append((foot.at(rx=90).at(rz=-90).at(x - 7, 0, 0), GREY))
    parts = [Part("face", front, ink=ink_solid), Part("wheel", disc, n=4, ink=num, plate=2, colour=BLUE), Part("back", back, plate=3), Part("foot", foot, n=2, plate=3)]
    return Plate(parts, up, view=(-22, 20), ground="#C9CDD2")


# ---------------------------------------------------------------- 126, Field


@item(126, "Cold travel case", "Vials and syringes", PETG_STRONG,
      "A rugged cooler for vials: an ice pack underneath, an air gap, and a lift-out tray that cradles twelve vials and a stack of pads.",
      "Freeze a slim ice pack, drop it in the bottom, set the tray over it and snap both latches. The air gap keeps vials off the ice. It is not insulated, and how long it stays cold is untested.",
      needs="a slim ice pack up to 152 x 102 x 18 mm. All hinges, pins and latches are printed",
      fits="four 10 ml and eight 3 ml vials, plus sealed pads. 173 x 143 x 55 mm",
      colour=GREY, look="Field")
def cold_travel_case():
    iw, idp, wall, proud, floor = 162.0, 114.0, 2.4, 2.0, 2.4
    split, lid_h = 43.2, 11.8
    w, d = iw + 2 * wall, idp + 2 * wall  # the wall; bands and ribs stand `proud` of it
    big = lambda by: cut_rect(iw + 2 * by, idp + 2 * by, (8 + 0.586 * by,) * 4)
    front, back = -(d / 2 + proud), d / 2 + proud

    def side(points, x0, x1):
        """A (y, z) profile pulled along x."""
        return prism(shapely.Polygon(points) if isinstance(points, list) else points, x1 - x0).at(rx=90, rz=90).at(x0)

    def ribs(z0, z1, both):
        """Chunky uprights on all four sides, running into the bands at 45 degrees."""
        bars, p = [], proud
        shape = lambda y, s: [(y - s, z0), (y + s * p, z0 + p), (y + s * p, z1 - (p if both else 0)), (y - s, z1)]
        for x in np.arange(-63, 64, 14):
            for s in (-1, 1):
                bars.append(side(shape(s * d / 2, s), x - 3.4, x + 3.4))
        for y in np.arange(-35, 36, 14):
            for s in (-1, 1):
                bars.append(prism(shapely.Polygon(shape(s * w / 2, s)), 6.8).at(rx=90).at(0, y + 3.4, 0))
        return union(bars)

    band = 10.0
    shell = bevel(big(wall), split, 1.2)
    foot = bevel(big(wall + proud), 4.0, 1.2, 2.0)
    rim = bevel(big(wall + proud), band + 2, 2.0, 0.6, z=split - band - 2)
    body = shell + foot + rim + ribs(3.0, split - 5, False)
    body = body - pocket(big(0), 80, floor, 1.0)
    rest = 27.4
    for s in (-1, 1):  # posts that carry the tray, 155 x 105 mm between them
        for x in (-60, -20, 20, 60):
            body = body + block(10, (idp - 105) / 2 + 1, rest - floor, x, s * (idp / 4 + 105 / 4 + 0.5), floor - 0.01)
        for y in (-30, 30):
            body = body + block((iw - 155) / 2 + 1, 10, rest - floor, s * (iw / 4 + 155 / 4 + 0.5), y, floor - 0.01)

    # Where things lie in the tray, left to right: small vials, big vials, small vials with the pads in front.
    tw, td = iw - 0.8, idp - 0.8
    x0, y0 = -tw / 2, -td / 2
    left, mid, right, end = x0 + 1.6, x0 + 41.6, x0 + 41.6 + 57.6, -x0 - 1.6
    pad_top = y0 + 1.6 + 52
    mid_y, big_y = [(k - 2) * 19.6 for k in range(5)], [(k - 1.5) * 26.2 for k in range(4)]
    end_y = [pad_top + 2 + 9.0 + 18.2 * k for k in range(3)]

    # Knuckles and lugs: a ring on a 45 degree gusset. `up` tells which side of the axis the gusset runs.
    def lug(y, z, face, r, x0, x1, up, hole):
        s = 1 if y > face else -1
        low = z + up * (abs(y - face) + r * 1.4142)
        gusset = [(face - s * 3.2, z), (y, z), (y + s * r * 0.7071, z + up * r * 0.7071), (face - s * 3.2, low + up * 3.2)]
        return side(merge([shapely.Polygon(gusset), circle(2 * r, y, z)]), x0, x1) - side(circle(hole, y, z), x0 - 1, x1 + 1)

    hy, hz = back + 5.6, split
    for g in (-46, 46):
        for a, b in ((g - 18.5, g - 9.5), (g + 9.5, g + 18.5)):
            body = body + lug(hy, hz, back, 4.6, a, b, -1, 4.1)
    ly, low_z, high_z = front - 5.8, split - 13.0, split + 5.4
    for g in (-46, 46):
        for a, b in ((g - 21.5, g - 15.5), (g + 15.5, g + 21.5)):
            body = body + lug(ly, low_z, front, 4.2, a, b, -1, 4.1)

    # The lid, built as it sits, then turned over to print on its face.
    lid = bevel(big(wall + proud), lid_h, 0.6, 3.4, z=split)
    lid = lid - pocket(big(0), lid_h - 2.6, 0, 1.0).at(rx=180).at(z=split + lid_h - 2.6)
    lid = lid + _lip(big, split)
    ceiling = split + lid_h - 2.6
    for x in (left + 8, left + 27):  # rails that keep the small vials in their cradles
        lid = lid + block(2.4, 92, 3.2, x, 0, ceiling - 3.2 + 0.01)
    for x in (right + 8, right + 27):
        lid = lid + block(2.4, -y0 - pad_top - 8, 3.2, x, (pad_top - y0) / 2, ceiling - 3.2 + 0.01)
    for g in (-46, 46):
        lid = lid + lug(hy, hz, back, 4.6, g - 9.0, g + 9.0, 1, 4.4)
        for a, b in ((g - 21.5, g - 15.5), (g + 15.5, g + 21.5)):
            lid = lid + lug(ly, high_z, front, 4.2, a, b, 1, 4.1)
    top = split + lid_h
    lid = lid & block(400, 400, top, 0, 0, 0)

    # Its face: stencil lettering, a snowflake and warning stripes inside a cut-corner frame.
    field = big(wall + proud - 3.4)
    frame = field.buffer(-5.5, join_style="mitre").difference(field.buffer(-7.1, join_style="mitre"))
    arm = merge([line([(0, 0), (17.5, 0)], 2.6, "flat")] + [line([(q, 0), (q + 4.6 * 0.5, s * 4.6 * 0.866)], 2.2, "flat") for q in (7.0, 12.0) for s in (-1, 1)])
    flake = move(merge([move(arm, turn=60 * k + 30) for k in range(6)]), -49, 5)
    words = merge([letters("KEEP", "stardos-stencil-700", 13, -22, 15, "left", 1.0), letters("COLD", "stardos-stencil-700", 13, -22, -4.5, "left", 1.0)])
    small = merge([letters("DO NOT FREEZE", "barlow-condensed-700", 5.4, -65, -27.5, "left", 0.5), letters("VIALS", "barlow-condensed-700", 5.4, 65, -27.5, "right", 0.5)])
    stripes = merge([shapely.Polygon([(q, -42), (q + 7, -42), (q + 15, -34), (q + 8, -34)]) for q in np.arange(-90, 90, 14)]).intersection(shapely.box(-65, -42, 65, -34))
    ticks = merge([rect(16 if k % 3 == 0 else 9, 1.8, 63 - (8 if k % 3 == 0 else 4.5), -10 + 5.2 * k) for k in range(7)])
    face = merge([frame, flake, words, small, stripes, ticks])
    ink = prism(face, 0.6, top - 0.6)
    lid = lid - ink

    # The tray: combs that carry the vials over a slotted floor, so cold air rises through it.
    tz, centre = rest, 40.6
    plan = cut_rect(tw, td, (8,) * 4)
    rim_h = centre - tz - 0.4
    tray = bevel(plan, rim_h, 0.5) - prism(plan.buffer(-1.6, join_style="mitre"), 40, 1.6)
    walls = [shapely.box(mid - 2, y0 + 1, mid, -y0 - 1), shapely.box(right - 2, y0 + 1, right, -y0 - 1), shapely.box(right - 1, pad_top, end + 1, pad_top + 2)]
    tray = tray + prism(merge(walls), rim_h - 1.0, 1.0)

    def comb(x, y0_, y1, ys, bore):
        profile = shapely.box(y0_, 0.8, y1, rim_h).difference(merge([circle(bore, y, centre - tz) for y in ys]))
        return side(rounded(profile, 0.5, 0.01), x - 1.2, x + 1.2)

    combs = [comb(x, y0 + 1, -y0 - 1, mid_y, 16.6) for x in (left + 8, left + 27)]
    combs += [comb(x, y0 + 1, -y0 - 1, big_y, 22.8) for x in (mid + 11, mid + 42)]
    combs += [comb(x, pad_top + 1, -y0 - 1, end_y, 16.6) for x in (right + 8, right + 27)]
    combs.append(prism(shapely.box(right + 38, pad_top + 1, right + 40, -y0 - 1), rim_h - 1, 1))
    tray = tray + union(combs)
    slots = merge([rect(20, 3.2, x, y, 1.59) for x in np.arange(-66, 67, 26.4) for y in np.arange(-44, 45, 8)])
    tray = tray - prism(slots.intersection(plan.buffer(-6)).difference(merge(walls).buffer(1.2)), 2.62, -1)

    # A latch: one flat profile, printed on its side so no layer line crosses the hook.
    reach = high_z - low_z
    q = reach  # the upper pin; the hook reaches over it and a thin tongue springs up behind it
    shape = merge([circle(9.4), shapely.Polygon([(-4.7, 0), (1.5, 0), (1.5, q - 6.6), (-1.0, q - 4.35), (-1.0, q + 5.2), (-6.8, q + 5.2), (-6.8, q - 8)]),
                   shapely.Polygon([(-6.8, q), (4.2, q), (4.2, q + 3.6), (2.6, q + 5.2), (-6.8, q + 5.2)]),
                   shapely.Polygon([(-6.8, q + 0.4), (-2, q + 5.2), (-2, q + 6.6), (-11.4, q + 6.6), (-11.4, q + 5.0)])])
    shape = shape.difference(merge([circle(4.4), circle(4.3, 0, q), shapely.box(0, q - 2.15, 9, q + 2.15), shapely.box(-3.9, q - 4.35, 9, q - 2.15).difference(circle(4.3, 0, q))]))
    shape = shape.union(shapely.Polygon([(-5, q - 3.15), (4.5, q - 3.15), (4.5, q - 2.7), (2.5, q - 1.35), (2.1, q - 1.35), (1.1, q - 2.15), (-5, q - 2.15)]))
    shape = shape.difference(merge([rect(2.4, 1.6, -5.4, z) for z in (4.4, 7.6)]))
    latch = bevel(rounded(shape, 0.35, 0.3), 30.2, 0.3, 0.3)
    pin = lambda length: (rod(3.9, length) + cone(3.9, 4.16, 1.0, z=0.8) + rod(4.16, 3.6, z=1.8) + cone(4.16, 3.9, 0.6, z=5.4)).at(ry=90).at(z=1.8) - block(200, 20, 9, 0, 0, -9)
    hinge_pin, latch_pin = pin(37.0), pin(43.0)

    # Pictured open, with a shut one in front.
    swing = lambda f, deg: f.at(0, -hy, -hz).at(rx=-deg).at(0, hy, hz)
    lie = lambda f, x, y, z: f.at(ry=90).at(x, y, z)

    def case(opened, let_go):
        out = [(body, GREY), (swing(lid, opened), GREY), (swing(ink, opened), WHITE)]
        for g in (-46, 46):
            out += [(hinge_pin.at(g - 18.5, hy, hz - 1.8), BLACK), (latch_pin.at(g - 21.5, ly, low_z - 1.8), BLACK),
                    (swing(latch_pin.at(g - 21.5, ly, high_z - 1.8), opened), BLACK), (latch.at(rx=90, rz=90).at(rx=let_go).at(g - 15.1, ly, low_z), BLUE)]
        return out

    full = case(104, 100) + [(tray.at(z=rest), BLACK)]
    caps = ("#C8CDD2", "#3F6FB5", "#C8CDD2", "#B5483F")
    for k, y in enumerate(big_y):
        full += [(lie(rod(22.2, 46), mid + 0.8, y, centre), "glass"), (lie(rod(20.4, 26, z=1), mid + 0.8, y, centre), "#E9F0F2"), (lie(rod(14, 8, z=46), mid + 0.8, y, centre), caps[k])]
    for k, (x, y) in enumerate([(left + 0.5, y) for y in mid_y] + [(right + 0.5, y) for y in end_y]):
        full += [(lie(rod(16, 27), x, y, centre), "glass"), (lie(rod(14.4, 9, z=1), x, y, centre), "#F2F2EE"), (lie(rod(13, 9, z=27.5), x, y, centre), caps[(k + 1) % 4])]
    for k in range(5):
        full.append((block(55, 47, 1.0, (right + end) / 2, (y0 + 1.6 + pad_top) / 2, rest + 1.7 + 1.3 * k), "#F3F5F7"))
    scene = [(f.at(88, 78, 0), role) for f, role in full] + [(f.at(-88, -48, 0), role) for f, role in case(0, 0)]
    parts = [Part("body", body), Part("lid", lid.at(z=0).flip(top), ink=ink.flip(top), plate=2), Part("tray", tray, plate=3, colour=BLACK),
             Part("latch", latch, n=2, plate=4, colour=BLUE), Part("hinge_pin", hinge_pin, n=2, plate=3, colour=BLACK), Part("latch_pin", latch_pin, n=4, plate=3, colour=BLACK)]
    return Plate(parts, scene, view=(-20, 33), ground="#B9B5A6")


def _lip(big, split):
    """A tongue inside the lid's rim that steps into the case below the split."""
    tongue = bevel(big(-0.35), 2.3, 0.5, 0, z=split - 2.3) + prism(big(0.6), 2.0, split)
    return tongue - prism(big(-1.9), 9, split - 5) - bevel(big(0.05), 2.01, 0, 1.95, z=split).mirror(0, 0, 1).at(z=2 * split + 2.0)
