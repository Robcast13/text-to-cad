"""Models 37-48: a drawer system on the open Gridfinity grid (42 mm cells, 7 mm heights), so it also takes
the thousands of free bins other people have drawn. `cad run src/drawers.py` opens them."""


import build123d as bd

from lib.catalog import PETG, PETG_FAST, Part, Plate, item, shown
from lib.shapes import *  # noqa: F403

GROUP = "Drawer system"
CELL, UNIT = 42.0, 7.0


def grow(w, d, r, h, z):
    """A rounded rectangle at height z that widens at 45 degrees over h."""
    return bd.Pos(0, 0, z) * bd.extrude(bd.RectangleRounded(w, d, r), h, taper=-45)


def shrink(w, d, r, h, z):
    return bd.Pos(0, 0, z) * bd.extrude(bd.RectangleRounded(w, d, r), h, taper=45)


def straight(w, d, r, h, z):
    return bd.Pos(0, 0, z) * bd.extrude(bd.RectangleRounded(w, d, r), h)


def foot():
    """One cell's foot: 0.8 at 45 degrees, 1.8 straight, 2.15 at 45 degrees."""
    return grow(35.6, 35.6, 0.8, 0.8, 0) + straight(37.2, 37.2, 1.6, 1.8, 0.8) + grow(37.2, 37.2, 1.6, 2.15, 2.6)


def socket(z=0.0):
    """What a base plate loses for one foot."""
    return bd.Pos(0, 0, z) * (
        straight(36.3, 36.3, 1.15, 10, -10) + grow(36.3, 36.3, 1.15, 0.7, 0) + straight(37.7, 37.7, 1.85, 1.8, 0.7) + grow(37.7, 37.7, 1.85, 2.16, 2.5)
    )


def base_plate(nx, ny, rim=0.0, floor=0.0):
    w, d = nx * CELL + 2 * rim - 0.5, ny * CELL + 2 * rim - 0.5
    h = 4.65 + floor + (1.2 if rim else 0)
    body = bd.extrude(bd.RectangleRounded(w, d, 4 + rim), h)
    cut = socket(floor)
    if floor:
        cut = cut & block(200, 200, 60, 0, 0, floor)
    for x, y in grid(nx, ny, CELL):
        body = body - bd.Pos(x, y, 0) * cut
    if rim:
        body = body - straight(nx * CELL, ny * CELL, 4, 5, floor + 4.65)
    return one(body)


def bin_body(nx, ny, units, lip=True):
    """A solid bin with its feet and stacking lip: `hollow` or a pattern of holes is cut from it."""
    w, d, h = nx * CELL - 0.5, ny * CELL - 0.5, units * UNIT
    body = straight(w, d, 3.75, h - 4.74 + (4.4 if lip else 0), 4.74)
    for x, y in grid(nx, ny, CELL):
        body = body + bd.Pos(x, y, 0) * foot()
    if lip:
        # The next bin's feet sit in here.
        mouth = grow(w - 5.2, d - 5.2, 1.15, 0.7, h) + straight(w - 3.8, d - 3.8, 1.85, 1.8, h + 0.7) + grow(w - 3.8, d - 3.8, 1.85, 2.0, h + 2.5)
        body = body - mouth
    return body


def hollow(nx, ny, units, cells=(1, 1), wall=1.2, rib=1.2, lip=True, scoop=0.0, label=0.0):
    """The room inside, in cells, under a lip that slopes in at 45 degrees."""
    w, d, h = nx * CELL - 0.5, ny * CELL - 0.5, units * UNIT
    low = 7.0
    iw, idp = w - 2 * wall, d - 2 * wall
    neck = 1.4 if lip else 0.0
    room = straight(iw, idp, 2.5, h - low - neck + (0 if lip else 1), low)
    room = bd.chamfer(room.faces().sort_by(Z)[0].edges(), 0.8)
    if lip:
        room = room + shrink(iw, idp, 2.5, neck, h - neck - 0.001) + straight(iw - 2 * neck, idp - 2 * neck, 1.1, 3, h - 0.01)
    cx, cy = cells
    for i in range(1, cx):
        room = room - block(rib, idp + 2, h, -iw / 2 + iw * i / cx, 0, low - 1)
    for j in range(1, cy):
        room = room - block(iw + 2, rib, h, 0, -idp / 2 + idp * j / cy, low - 1)
    if scoop:
        # A curve at the front of each row, so small parts slide out under a finger.
        for j in range(cy):
            y = -idp / 2 + idp * j / cy + (rib / 2 if j else 0)
            if not j and lip:
                y += neck
            corner = bd.make_face(bd.Polyline((y - 3, low - 1), (y + scoop, low - 1), (y + scoop, low), (y, low + scoop), (y - 3, low + scoop), close=True))
            corner = corner - bd.Pos(y + scoop, low + scoop) * bd.Circle(scoop)
            solid = bd.extrude(bd.Plane.YZ * corner, w, both=True)
            if not j and lip:
                face = block(w, neck + 3, h, 0, y - (neck + 3) / 2, low + scoop - 0.01) & block(w, neck + 3, h - neck - low - scoop, 0, y - (neck + 3) / 2, low + scoop - 0.01)
                solid = solid + face
            room = room - solid
    if label:
        shelf = bd.make_face(bd.Polyline((idp / 2 + 1, h - 0.6), (idp / 2 - label, h - 0.6), (idp / 2 - label, h - 1.8), (idp / 2 + 1, h - 1.8 - label - 1), close=True))
        room = room - bd.extrude(bd.Plane.YZ * shelf, w, both=True)
    return room


def simple_bin(nx, ny, units, **kwargs):
    return one(bin_body(nx, ny, units, kwargs.get("lip", True)) - hollow(nx, ny, units, **kwargs))


@item(37, "Drawer grid, 5 x 5", GROUP, PETG,
      "The base every bin in this group clicks into. One plate covers 210 x 210 mm of a drawer or desk.",
      "Lay it in the drawer. Print more and set them side by side for a bigger one.", fits="209.5 x 209.5 mm, 25 cells", brim=False)
def grid_5x5():
    return Plate([Part("grid", base_plate(5, 5))], view=(-30, 42))


@item(38, "Desktop tray base, 4 x 2", GROUP, PETG,
      "The same grid with a floor and a rim: a neat island on the desk for the bins you use daily.",
      fits="174 x 90 mm, 8 cells")
def tray_4x2():
    base = base_plate(4, 2, rim=3.0, floor=1.2)
    return Plate([Part("tray", base)], view=(-30, 40))


@item(39, "Small bins, set of 6", GROUP, PETG,
      "One-cell cups for screws, SIM pins, rings and guitar picks. They stack.", fits="1 x 1 cell, 21 mm tall")
def bins_1x1():
    b = simple_bin(1, 1, 3)
    base = base_plate(3, 2)
    scene = [(base, "#2B2D31")] + [(at(x, y) * b, "body") for x, y in grid(3, 2, CELL)[:5]] + [(at(CELL, CELL / 2, 30) * b, "body")]
    return Plate([Part("bin", b, 6)], scene)


@item(40, "Label bins, set of 4", GROUP, PETG,
      "Two-cell bins with a label shelf at the back and a curved front, so small parts slide up under a finger.",
      "Write on tape and stick it on the shelf.", fits="2 x 1 cells, 28 mm tall")
def bins_2x1():
    b = simple_bin(1, 2, 4, scoop=11, label=11)
    scene = [(at(CELL * k) * b, "body") for k in range(4)] + [(at(1.5 * CELL, 0, -4.65) * base_plate(4, 2), "#2B2D31")]
    return Plate([Part("bin", b, 4)], scene, view=(-28, 40))


@item(41, "Four-way bin", GROUP, PETG,
      "Splits a square bin into quarters for paper clips, pins, rubber bands and batteries.", fits="2 x 2 cells, 28 mm tall")
def bin_quarters():
    return Plate([Part("bin", simple_bin(2, 2, 4, cells=(2, 2), scoop=9), 2)], [(simple_bin(2, 2, 4, cells=(2, 2), scoop=9), "body")], view=(-30, 42))


@item(42, "Long pen tray", GROUP, PETG,
      "A four-cell trough for pens, a stylus, tweezers or a toothbrush.", fits="4 x 1 cells, 164 mm long inside, 21 mm tall")
def pen_tray():
    b = simple_bin(4, 1, 3)
    pens = [(bd.Pos(0, y, 7 + 4.6) * bd.Rot(0, 90, 0) * bd.extrude(bd.Circle(4.5), 72, both=True), "ghost") for y in (-9, 1)]
    return Plate([Part("tray", b, 2)], [(b, "body")] + pens, view=(-30, 40))


def holder(nx, ny, units, cutter, spots, low):
    """A solid bin with a pattern of pockets, no lip."""
    body = bin_body(nx, ny, units, lip=False)
    body = bd.chamfer(body.faces().sort_by(Z)[-1].edges(), 0.8)
    for x, y in spots:
        body = body - bd.Pos(x, y, low) * cutter
    return one(body)


@item(43, "AA battery block", GROUP, PETG,
      "Twenty-five AA cells standing in rows, so you see at a glance when to buy more.", fits="2 x 2 cells, 25 AA")
def block_aa():
    b = holder(2, 2, 4, rod(14.9, 60) + cone(14.9, 17.1, 1.1, 0, 0, 28 - 6 - 1.09), grid(5, 5, 16.1), 6)
    cells = [(rod(14.3, 50.5, x, y, 6), "metal") for x, y in grid(5, 5, 16.1)[7:]]
    return Plate([Part("block", b)], [(b, "body")] + cells)


@item(44, "AAA battery block", GROUP, PETG,
      "Eighteen AAA cells in half the space of a shoebox corner.", fits="2 x 1 cells, 18 AAA")
def block_aaa():
    spots = grid(6, 3, 13.1, 12.6)
    b = holder(2, 1, 4, rod(11.0, 60) + cone(11.0, 12.2, 0.6, 0, 0, 28 - 6 - 0.59), spots, 6)
    cells = [(rod(10.4, 44.5, x, y, 6), "metal") for x, y in spots[5:]]
    return Plate([Part("block", b)], [(b, "body")] + cells)


@item(45, "Screwdriver bit block", GROUP, PETG,
      "Twenty-one quarter-inch bits, held upright and easy to pick out.", fits="2 x 1 cells, 1/4 inch hex bits")
def block_bits():
    hexa = bd.extrude(bd.RegularPolygon(6.75 / 2, 6, major_radius=False), 60)
    spots = grid(7, 3, 11.4, 12.2)
    b = holder(2, 1, 3, hexa + cone(7.8, 9.4, 0.8, 0, 0, 21 - 7 - 0.79), spots, 7)
    bits = [(bd.Pos(x, y, 7) * (bd.extrude(bd.RegularPolygon(3.17, 6, major_radius=False), 14) + cone(5.5, 3.5, 11, 0, 0, 13.9)), "metal") for x, y in spots[6:]]
    return Plate([Part("block", b, 2)], [(b, "body")] + bits)


@item(46, "Six-way sorting tray", GROUP, PETG,
      "Half a drawer of coins, keys, chargers and earbuds, kept apart.", fits="4 x 3 cells, 28 mm tall")
def tray_six():
    b = simple_bin(4, 3, 4, cells=(3, 2), rib=1.6)
    return Plate([Part("tray", b)], view=(-30, 44))


@item(47, "Precision tool block", GROUP, PETG,
      "Holds twelve precision screwdrivers, tweezers, a spudger and a knife by their shafts.", fits="3 x 1 cells, shafts to 9 mm, blades to 12 x 4 mm")
def block_tools():
    body = bin_body(3, 1, 5, lip=False)
    body = bd.chamfer(body.faces().sort_by(Z)[-1].edges(), 0.8)
    for k, (x, y) in enumerate(grid(6, 2, 14.2, 16)):
        size = 5.2 if k < 6 else 9.2
        body = body - rod(size, 60, x - 21, y - 1.5, 7) - cone(size, size + 1.6, 0.8, x - 21, y - 1.5, 35 - 0.79)
    for k in range(2):
        for j in range(2):
            body = body - pocket(12.5, 4.6, 60, 1.2, 26.5 + 17.5 * k, 8.5 - 17 * j, 7)
    return Plate([Part("block", one(body))], view=(-28, 38))


@item(48, "Deep bins, set of 2", GROUP, PETG_FAST,
      "Tall square bins for chargers, tape, glue and other things that never lie flat.", fits="2 x 2 cells, 56 mm tall")
def bins_deep():
    b = simple_bin(2, 2, 8)
    return Plate([Part("bin", b, 2)], [(b, "body"), (at(2 * CELL) * b, "body"), (at(CELL, 0, -4.65) * base_plate(4, 2), "#2B2D31")], view=(-30, 34))


if __name__ == "__main__":
    from cad import model

    for name, shape in shown(__name__):
        model(shape, name=name)
