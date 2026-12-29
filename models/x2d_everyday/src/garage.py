"""Models 84-93: garage, tools and workshop. `cad run src/garage.py` opens them."""

import math

import build123d as bd

from lib.catalog import PETG, PETG_STRONG, PLA, PLA_STRONG, TWO, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Garage & tools"
INCH = 25.4

# A profile drawn as (out of the wall, up the wall), hung on a wall that faces the viewer.
HUNG = bd.Location(bd.Plane((0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
PEG_T = 5.2  # with its edges bevelled this passes a 1/4 inch (6.35 mm) hole


def along_x(face, length):
    return bd.extrude(bd.Plane.YZ * face, length / 2, both=True)


def peg_profile(front, corners):
    """A pegboard hook: an upturned peg one inch over a straight one, then `front`, which goes on from
    the top of the back bar, round the hook, and back to the bar's foot."""
    pegs = [(0, -INCH - 2.3), (-4.6, -INCH - 2.3), (-4.6, -INCH + 2.3), (0, -INCH + 2.3), (0, -2.4), (-9.6, -2.4), (-9.6, 7.6), (-5.0, 7.6), (-5.0, 2.4), (0, 2.4)]
    round_ = {5: 4.2, 6: 1.6, 7: 1.6, 8: 1.0}
    round_.update({len(pegs) + k: r for k, r in corners.items()})
    return one(profile(pegs + front, PEG_T, corners=round_, edge=1.1))


def pegboard(w, h, x=0.0, z=0.0):
    board = bd.Pos(x, 2.6, z) * bd.Box(w, 3.2, h)
    return board


@item(84, "Pegboard hooks, set of 9", GROUP, PETG_STRONG,
      "Short, medium and long hooks that lock in without a clip: tip them up, push them in, let them drop.",
      "Tilt the hook up, feed the upper peg through, then swing it down so the lower peg goes in.",
      fits="US pegboard: 1/4 inch holes, 1 inch apart, boards to 3/16 inch thick")
def peg_hooks():
    def hook(reach, tip):
        front = [(0, 9), (6, 9), (6, -12), (reach, -12), (reach + tip * 0.35, -12 + tip), (reach + tip * 0.35 + 6, -12 + tip - 1.5), (reach + 5, -20.5), (13, -20.5), (6, -31), (0, -31)]
        return peg_profile(front, {0: 2, 1: 2, 2: 4, 3: 4, 4: 1.8, 5: 1.8, 6: 6, 7: 8, 8: 2, 9: 2})

    hooks = [("short", hook(24, 9), 4), ("medium", hook(48, 11), 3), ("long", hook(86, 13), 2)]
    scene, x = [], -76.2
    for name, shape, n in hooks:
        for _ in range(n):
            scene.append((bd.Pos(x + PEG_T / 2, 0, 0) * HUNG * shape, "body"))
            x += 25.4
    board = pegboard(260, 130, 25, -10)
    scene.append((board, "ghost"))
    return Plate([Part(n, s, c) for n, s, c in hooks], scene, view=(-42, 24))


@item(85, "Pegboard parts bin", GROUP, PETG,
      "A deep bin for screws, bits and glue that lifts off its hangers when you want it on the bench.",
      "Hook both hangers in the board 3 inches apart, then lower the bin onto their tongues.",
      fits="US pegboard with 1 inch spacing; bin 124 x 84 x 56 mm")
def peg_bin():
    w, d, h, wall, back = 124, 84, 56, 1.8, 9.2
    body = slab(w, d, h, 6)
    room = pocket(w - 2 * wall, d - wall - back, 90, 4.2, 0, (wall - back) / 2, 1.8, floor=1.2)
    body = body - room
    body = body - along_x(outline([(-d, 34), (-d / 2 + 4, 34), (-d / 2 + 34, h), (-d / 2 + 34, h + 9), (-d, h + 9)]), 200)
    for s in (-1, 1):
        body = body - block(PEG_T + 0.8, 5.6, 27, s * 1.5 * INCH, d / 2 - 1.9 - 2.8, -1)
    body = one(body)
    # The tongue rises in the bin's back wall, whose outer skin drops between it and the bar.
    front = [(0, 9), (4.6, 9), (4.6, -26.0), (7.2, -26.0), (7.2, -3.5), (11.8, -3.5), (11.8, -31.5), (0, -31.5)]
    hanger = peg_profile(front, {0: 1.6, 1: 1.6, 4: 1.3, 5: 1.6, 6: 3, 7: 1.5})
    scene = [(bd.Pos(s * 1.5 * INCH + PEG_T / 2, 0, 0) * HUNG * hanger, "alt") for s in (-1, 1)]
    scene += [(bd.Pos(0, -4.9 - d / 2, -26.0) * body, "body"), (pegboard(200, 130, 0, 0), "ghost")]
    return Plate([Part("bin", body), Part("hanger", hanger, 2)], scene, view=(-35, 26))


@item(86, "Screwdriver and plier rack", GROUP, PLA_STRONG,
      "Eight screwdrivers and two pairs of pliers on the wall over the bench. Prints upside down with no support.",
      needs="2 wood screws, #8 or 4 mm, into a stud or wall plugs", fits="224 mm wide; shafts to 10 mm", infill=20)
def tool_rack():
    w, d, t = 224, 58, 6.0
    top = bd.Pos(0, -d / 2, 0) * slab(w, d, t, 7, foot=0.8)
    back = bd.chamfer(block(w, 6, 40, 0, -3, 0).edges().filter_by(bd.Axis.Y).group_by(Z)[-1], 10)
    body = top + back
    for x in (-w / 2 + 2.5, -62.5, 62.5, w / 2 - 2.5):
        brace = outline([(0, 0), (-50, 0), (-50, t + 1), (-6, 38), (0, 38)], corners={2: 2})
        body = body + bd.Pos(x, 0, 0) * along_x(brace, 5)
    for k in range(5):
        body = body - rod(10.6, 40, (k - 2) * 24.0, -43, -1) - cone(12.6, 10.6, 1.0, (k - 2) * 24.0, -43, -0.01)
    for k in range(3):
        body = body - rod(7.6, 40, (k - 1) * 36, -20, -1) - cone(9.6, 7.6, 1.0, (k - 1) * 36, -20, -0.01)
    for x in (-87, 87):
        body = body - pocket(36, 15, 40, 5, x, -33, -1)
    for x in (-87, 87):
        body = body - bd.Pos(x, 0, 24) * bd.Rot(90, 0, 0) * bd.Pos(0, 0, -1) * (rod(4.6, 20) + cone(4.6, 9.4, 2.4, 0, 0, 6 - 1.4) + rod(9.6, 100, 0, 0, 7 - 0.001))
    body = one(body)
    pose = bd.Rot(0, 180, 0)
    drivers = [(rod(6, 110, (k - 2) * 24.0, -43, -104) + rod(24 - 2, 86, (k - 2) * 24.0, -43, 6), "ghost") for k in (0, 2, 4)]
    wall = bd.Pos(0, 3, -16) * bd.Box(300, 6, 190)
    return Plate([Part("rack", body)], [(pose * body, "body"), (wall, "ghost")] + drivers, view=(-34, 26))


def sunk(words, size, x, y, z, depth=0.8, wide=None):
    return capitals(words, size, depth + 1, x, y, z - depth, wide=wide)


@item(87, "Drill bit index, 1 to 10 mm", GROUP, PLA,
      "Nineteen bits in half-millimetre steps, each with its size next to it. An empty hole tells you what is missing.",
      fits="1.0 to 10.0 mm in 0.5 mm steps")
def bit_index():
    w, d, low, high = 184, 58, 22, 32
    body = slab(w, d, high, 6)
    body = body - block(w + 2, 60, 40, 0, -30 + 1, low)
    body = bd.chamfer([e for e in body.edges() if e.center().Z > low + 0.1 and e.center().Z > high - 0.01], 0.8)
    small = [1 + 0.5 * k for k in range(10)]
    large = [6 + 0.5 * k for k in range(9)]
    label = lambda v: f"{v:g}"
    for k, size in enumerate(small):
        x = (k - 4.5) * 17.4
        body = body - rod(size + 0.4, 60, x, -12, 3) - cone(size + 0.4, size + 1.6, 0.6, x, -12, low - 0.59) - sunk(label(size), 7.4, x, -21.5, low)
    for k, size in enumerate(large):
        x = (k - 4) * 19.6
        body = body - rod(size + 0.4, 60, x, 19.5, 3) - cone(size + 0.4, size + 1.6, 0.6, x, 19.5, high - 0.59) - sunk(label(size), 7.4, x, 7.5, high)
    body = one(body)
    bits = [(rod(s, 44 + 5 * s, (k - 4.5) * 17.4, -12, 3), "metal") for k, s in enumerate(small) if k != 4]
    bits += [(rod(s, 70 + 5 * s, (k - 4) * 19.6, 19.5, 3), "metal") for k, s in enumerate(large)]
    return Plate([Part("index", body)], [(body, "body")] + bits, view=(-24, 32))


@item(88, "Straight-hole drill guide", GROUP, PLA_STRONG,
      "Hold it on the work and the bit goes in square. The groove underneath sits on a pipe, a dowel or an edge.",
      "Line the notches up with your mark, clamp or press the block down, and let the bit cool: plastic guides melt if it spins hot.",
      fits="Bits 2, 3, 4, 5, 6, 8 and 10 mm; dowels to 30 mm", infill=40)
def drill_guide():
    w, d, h = 142, 34, 30
    body = slab(w, d, h, 4, foot=0, top=0.8)
    groove = outline([(-9, -0.01), (9, -0.01), (0, 9)])
    body = body - along_x(groove, w + 2)
    x = -60
    for size in (2, 3, 4, 5, 6, 8, 10):
        wide = size + 0.35
        x += size / 2
        body = body - rod(wide, 60, x, 0, -1) - sunk(f"{size}", 7.5, x, -11.5, h)
        for s in (-1, 1):
            body = body - bd.Pos(x, s * d / 2, 0) * bd.extrude(bd.Rot(0, 0, 45) * bd.Rectangle(1.8, 1.8), 40)
        x += size / 2 + 13.6
    body = one(body)
    wood = bd.Pos(0, 0, -9) * bd.Box(230, 90, 18)
    bit = rod(4, 90, -60 + 2 + 13.6 + 3 + 13.6 + 2, 0, 0)
    return Plate([Part("guide", body)], [(body, "body"), (wood, "ghost"), (bit, "metal")], view=(-28, 30))


@item(89, "Screw and bolt gauge", GROUP, TWO,
      "Which screw is this? Try the holes for the size and lay it on the ruler for the length.",
      needs="Two colours of PLA", fits="M2 to M12, #4 to 1/2 inch, 80 mm ruler")
def bolt_gauge():
    w, d, t = 164, 74, 3.0
    metric = [("M2", 2), ("2.5", 2.5), ("M3", 3), ("M4", 4), ("M5", 5), ("M6", 6), ("M8", 8), ("M10", 10), ("M12", 12)]
    inch = [("#4", 2.84), ("#6", 3.51), ("#8", 4.17), ("#10", 4.83), ("1/4", 6.35), ("5/16", 7.94), ("3/8", 9.53), ("7/16", 11.1), ("1/2", 12.7)]
    lines, holes = [], []
    for row, y in ((metric, 25), (inch, -1)):
        for k, (name, size) in enumerate(row):
            x = -70 + 17.5 * k
            lines.append((name, 6.6, x, y - 12.4, "center"))
            holes.append((x, y, size + 0.3))
    rules = [(-40 + mm, -37 + (3.4 if mm % 10 == 0 else 2.7 if mm % 5 == 0 else 1.9), 0.5, 6.8 if mm % 10 == 0 else 5.4 if mm % 5 == 0 else 3.8) for mm in range(0, 81)]
    lines += [(f"{mm}", 5.4, -40 + mm, -26.6, "center") for mm in range(0, 81, 10)] + [("MM", 6, -56, -30, "center")]
    body, ink = card(w, d, t, lines, rules, r=6)
    body = one(body - [rod(size, 20, -x, y, -1) for x, y, size in holes])
    return Plate([Part("gauge", body, 1, ink)], [(flip(body, t), "body"), (flip(ink, t), "ink")], view=(-12, 58))


@item(90, "Sanding block with wedges", GROUP, PLA_STRONG,
      "Takes a quarter sheet of sandpaper and holds it tight with two wedges. A proper grip, a flat face.",
      "Wrap the paper round, push its ends into the slots and press the wedges in after them.",
      needs="A quarter sheet of sandpaper, 114 x 140 mm", fits="Face 114 x 66 mm", infill=20)
def sanding_block():
    w, d = 112, 66
    body = slab(w, d, 19, 3, foot=0.8, top=1.5)
    handle = outline([(-13, 17), (13, 17), (17, 34), (14, 45), (-14, 45), (-17, 34)], corners={2: 7, 3: 6, 4: 6, 5: 7})
    handle = bd.extrude(bd.Plane.YZ * handle, 43, both=True)
    handle = bd.chamfer(handle.faces().filter_by(bd.Axis.X).edges(), 2.5)
    body = body + handle
    for s in (-1, 1):
        body = body - along_x(outline([(s * 20.4, 6), (s * 25.6, 6), (s * 26.2, 30), (s * 19.8, 30)]), w + 2)
    body = one(body)
    # The wedge lies on its side to print: its whole length is on the bed.
    face = outline([(-(w - 4) / 2, 0), ((w - 4) / 2, 0), ((w - 4) / 2, 12.6), (14, 12.6), (14, 21), (-14, 21), (-14, 12.6), (-(w - 4) / 2, 12.6)], corners={4: 3, 5: 3, 2: 1, 7: 1})
    wedge = finish(bd.extrude(face, 5.0), 0.5, 0.5)
    pose = lambda s: bd.Pos(0, s * 23 + 2.5, 6.4) * bd.Rot(90, 0, 0)
    scene = [(body, "body"), (pose(-1) * wedge, "alt"), (pose(1) * wedge, "alt"), (block(114, 67, 0.8, 0, 0, -0.8), "ghost")]
    return Plate([Part("block", body), Part("wedge", wedge, 2)], scene, view=(-32, 28))


@item(91, "Finger-saver nail holders, pair", GROUP, PETG,
      "Holds the nail while you hold the handle. Slits for brads, finish nails and framing nails.",
      "Push the nail into a slit, tap it in until it stands, then pull the holder off sideways.", fits="Nails from 1 to 4.5 mm")
def nail_holders():
    face = bd.make_hull((bd.Pos(-62, 0) * bd.Circle(13)).edges() + (bd.Pos(52, 0) * bd.Circle(21)).edges())
    face = face - bd.Pos(-62, 0) * bd.Circle(4.5)
    for angle, size in ((0, 2.6), (52, 1.6), (-52, 3.6)):
        a = math.radians(angle)
        tip = (52 + 8 * math.cos(a), 8 * math.sin(a))
        slit = bd.Pos(tip[0] + 10 * math.cos(a), tip[1] + 10 * math.sin(a)) * bd.Rot(0, 0, angle) * bd.Rectangle(20, size * 0.72)
        mouth = bd.Pos(52 + 21.4 * math.cos(a), 21.4 * math.sin(a)) * bd.Rot(0, 0, angle + 45) * bd.Rectangle(5, 5)
        face = face - slit - mouth - bd.Pos(*tip) * bd.Circle(size / 2)
    body = one(finish(bd.extrude(face, 5.0), 0.5, 0.8))
    nail = rod(2.4, 58, 60, 0, -14) + rod(6, 1.2, 60, 0, 44)
    return Plate([Part("holder", body, 2)], [(body, "body"), (nail, "metal"), (at(-8, 58) * body, "alt")], view=(-35, 32))


@item(92, "Clamping squares, set of 4", GROUP, PLA_STRONG,
      "Hold two boards at exactly 90 degrees while the glue dries: boxes, frames, drawers.",
      "Clamp one leg to each board through the holes. The cut corner keeps glue off the square.", fits="100 mm legs", infill=15)
def corner_squares():
    face = outline([(0, 0), (100, 0), (100, 30), (30, 100), (0, 100)], corners={1: 3, 2: 8, 3: 8, 4: 3})
    face = face - bd.Rot(0, 0, 45) * bd.Rectangle(15, 15)
    # Room for a clamp's jaw behind each leg.
    face = face - outline([(22, 20), (72, 20), (20, 72), (20, 22)], corners={0: 1, 1: 6, 2: 6, 3: 1})
    body = one(finish(bd.extrude(face, 12), FOOT, FOOT))
    scene = [(at(0, 0) * body, "body"), (bd.Pos(70, -9, 25) * bd.Box(158, 18, 50), "ghost"), (bd.Pos(-9, 52, 25) * bd.Box(18, 140, 50), "ghost")]
    return Plate([Part("square", body, 4)], scene, view=(38, 40))


@item(93, "Hose and extension cord hanger", GROUP, PETG_STRONG,
      "A wide cradle that keeps a coiled cord, hose or rope off the floor without kinking it.",
      needs="2 wood screws, #10 or 5 mm, 40 mm long, into a stud", fits="Coils to 90 mm thick; about 8 kg into a stud")
def cord_hanger():
    points = [(0, -84), (0, 62), (9, 62), (9, 6), (30, -4), (78, -4), (94, 12), (100, 40), (112, 38), (107, 2), (90, -20), (44, -27), (9, -60), (9, -84)]
    body = profile(points, 30, corners={0: 3, 1: 3, 2: 3, 3: 12, 4: 24, 5: 26, 6: 16, 7: 5.5, 8: 5.5, 9: 18, 10: 22, 11: 40, 12: 10, 13: 3}, edge=1.6)
    for y in (46, -74):
        cutter = rod(5.4, 60, 0, 0, -5) + cone(5.4, 10.6, 2.6, 0, 0, 9 - 2.6) + rod(10.8, 120, 0, 0, 9 - 0.001)
        body = body - bd.Pos(0, y, 15) * bd.Rot(0, 90, 0) * cutter
    body = one(body)
    wall = bd.Pos(0, 3, -12) * bd.Box(170, 6, 200)
    coil = bd.Pos(0, -52, -60) * bd.Rot(90, 0, 0) * bd.Torus(76, 9)
    return Plate([Part("hanger", body)], [(bd.Pos(15, 0, 0) * HUNG * body, "body"), (wall, "ghost"), (coil, "ghost")], view=(-50, 22))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
