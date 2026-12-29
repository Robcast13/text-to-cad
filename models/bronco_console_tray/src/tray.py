"""One-piece console tray for a 2025-26 Ford Bronco, 4-door automatic (not the Sport).

Frame: as it prints and as it hangs. X across the vehicle, 0 at the console's centre; Y front to
back, 0 at the opening's rear wall and growing toward the dash; Z up from the tray's underside, so
the console's rim is at Z = HEIGHT. README.md says where the console's numbers come from.
"""

import json
from pathlib import Path

import build123d as bd
from cad import model

# The console, estimated from published sizes and photographs (README.md): change these to refit.
OPENING_WIDTH = 180.0  # wall to wall, between the two side shelves
OPENING_LENGTH = 192.0  # rear wall to front wall, at the rim
SHELF_WIDTH = 188.0  # outer face to outer face of the shelves the rails hang on
SHELF_DEPTH = 5.0  # rim down to the shelf
SHELF_SPAN = (14.0, 141.0)  # the shelves' two ends along Y
POCKET_WIDTH = 136.0  # the opening is this narrow behind POCKET_LENGTH
POCKET_LENGTH = 13.0
PANEL_TOP = 32.0  # rim down to where the USB and 12 V panel leaves the front wall

# The tray.
HEIGHT = 40.0  # above the USB ports, about 41 below the rim, so a plug still fits under it
WALL = 3.0
FLOOR = 4.0
BODY_WIDTH = OPENING_WIDTH - 6.0
FRONT = OPENING_LENGTH - 3.5
REAR = 2.5
SHOULDER = POCKET_LENGTH + 4.0
NECK_WIDTH = POCKET_WIDTH - 5.0
RAIL_THICKNESS = SHELF_DEPTH
RAIL_WIDTH = SHELF_WIDTH - 1.5
RAIL_SPAN = (SHELF_SPAN[0] + 4.0, SHELF_SPAN[1] - 3.0)
TAB_THICKNESS = 2.0
TAB_SPAN = (23.0, 52.0)  # each front tab, either side of the lid latch
TAB_REACH = 197.0
NOTCH_TOP = 44.0  # clears the lid latch, and passes a charging cable
NOTCH_BOTTOM = 38.0
NOTCH_DEPTH = 17.0
LIP = 3.0  # upright wall left under the notch, so its edge is not a knife's
SLOPE = HEIGHT - NOTCH_DEPTH - LIP  # the front wall leans back below this height, clear of the panel

# The horse: white, flush with the floor, on a wider key buried under the black.
HORSE_Y = 90.0
HORSE_FACE = 1.0
HORSE_KEY = 0.6

BLACK = "#1b1c1e"
WHITE = "#f4f4f1"

Z = (0, 0, 1)


def _prism(face, bottom, top):
    return bd.extrude(bd.Pos(0, 0, bottom) * face, top - bottom, dir=Z)


def _plan(inset=0.0):
    """The tray seen from above: the body, and the narrower neck between the lid's hinges."""
    half, neck = BODY_WIDTH / 2 - inset, NECK_WIDTH / 2 - inset
    rear, shoulder, front = REAR + inset, SHOULDER + inset, FRONT - inset
    points = [(-neck, rear), (neck, rear), (neck, shoulder), (half, shoulder), (half, front)]
    points += [(-half, front), (-half, shoulder), (-neck, shoulder)]
    face = bd.make_face(bd.Polyline(*points, close=True))

    def corners(test, radius):
        nonlocal face
        radius = max(radius, 1.0)
        face = bd.fillet([v for v in face.vertices() if test(abs(v.X), v.Y)], radius)

    corners(lambda x, y: y > front - 0.01, 8.0 - inset)
    corners(lambda x, y: x > half - 0.01 and y < shoulder + 0.01, 7.0 - inset)
    corners(lambda x, y: y < rear + 0.01, 7.0 - inset)
    corners(lambda x, y: abs(x - neck) < 0.01 and abs(y - shoulder) < 0.01, 2.0 + inset)
    return face


def _behind_slope(offset=0.0):
    """Everything behind the front wall's 45 degree lean, moved `offset` into the tray."""
    shift = offset * 2**0.5
    foot, top = FRONT - SLOPE - shift, HEIGHT + 20.0
    side = [(-50, -10), (foot - 10, -10), (foot + top, top), (-50, top)]
    face = bd.make_face(bd.Polyline(*[(0, y, z) for y, z in side], close=True))
    return bd.extrude(face, 300, dir=(1, 0, 0), both=True)


def _notch(depth=NOTCH_DEPTH, back=30.0):
    low = HEIGHT - depth
    flare = (NOTCH_TOP - NOTCH_BOTTOM) / 2 / NOTCH_DEPTH
    wide = NOTCH_BOTTOM / 2 + flare * (depth + 10)
    outline = [(-NOTCH_BOTTOM / 2, low), (NOTCH_BOTTOM / 2, low), (wide, HEIGHT + 10), (-wide, HEIGHT + 10)]
    face = bd.make_face(bd.Polyline(*[(x, FRONT + 20, z) for x, z in outline], close=True))
    face = bd.fillet([v for v in face.vertices() if v.Z < low + 0.01], min(5.0, depth / 3))
    return bd.extrude(face, 20 + back, dir=(0, -1, 0))


def _hangers():
    """The two side rails, full thickness on the shelves, and the two tabs on the front rim."""
    solids = []
    low, half = HEIGHT - RAIL_THICKNESS, BODY_WIDTH / 2
    y0, y1 = RAIL_SPAN
    for side in (-1, 1):
        rail = bd.Pos(side * (RAIL_WIDTH / 2 - 5), (y0 + y1) / 2, 0) * bd.Rectangle(10, y1 - y0)
        ends = [v for v in rail.vertices() if abs(v.X) > RAIL_WIDTH / 2 - 0.01]
        solids.append(_prism(bd.fillet(ends, 2.5), low, HEIGHT))
        # The gusset under the rail sits in the gap between the body and the console's wall.
        web = [(half - 1, low), (half + 2, low), (half - 1, low - 3)]
        face = bd.make_face(bd.Polyline(*[(side * x, y0 + 2, z) for x, z in web], close=True))
        solids.append(bd.extrude(face, y1 - y0 - 4, dir=(0, 1, 0)))
        a, b = TAB_SPAN
        tab = bd.Pos(side * (a + b) / 2, (FRONT - WALL + TAB_REACH) / 2, 0)
        tab = tab * bd.Rectangle(b - a, TAB_REACH - FRONT + WALL)
        ends = [v for v in tab.vertices() if v.Y > TAB_REACH - 0.01]
        solids.append(_prism(bd.fillet(ends, 3.0), HEIGHT, HEIGHT + TAB_THICKNESS))
        web = [(FRONT - 1, HEIGHT), (FRONT + 2, HEIGHT), (FRONT - 1, HEIGHT - 3)]
        face = bd.make_face(bd.Polyline(*[(side * (a + 1), y, z) for y, z in web], close=True))
        solids.append(bd.extrude(face, b - a - 2, dir=(side, 0, 0)))
    return solids


def _shell():
    body = _prism(_plan(), 0, HEIGHT) & _behind_slope()
    body = bd.chamfer(body.faces().sort_by(bd.Axis.Z)[0].edges(), 1.0)
    cavity = _prism(_plan(WALL), FLOOR, HEIGHT + 5) & _behind_slope(WALL + 0.4)
    cavity = bd.fillet(cavity.faces().sort_by(bd.Axis.Z)[0].edges(), 3.0)
    return body, cavity


def _horse(name, bottom, top):
    points = json.loads(Path(__file__).with_name("horse_outline.json").read_text())[name]
    # Hooves toward the dash, tail toward the rear seat.
    placed = [(-x, HORSE_Y - y) for x, y in points]
    return _prism(bd.make_face(bd.Polyline(*placed, close=True)), bottom, top)


def horse_body():
    under = FLOOR - HORSE_FACE
    horse = _horse("outline", under, FLOOR) + _horse("key", under - HORSE_KEY, under)
    horse.label, horse.color = "horse_white", WHITE
    return horse


def tray_body(horse):
    body, cavity = _shell()
    body = body + _hangers()
    body = body - cavity - _notch()
    body = bd.fillet([e for e in body.edges() if _is_rail_edge(e)], 0.8)
    body = bd.fillet([e for e in body.edges() if _is_notch_edge(e)], 0.8)
    body = body - horse
    body.label, body.color = "tray_black", BLACK
    return body


def _is_rail_edge(edge):
    """The rails' outer top edges: what a hand meets, and what the lid comes down beside."""
    box = edge.bounding_box()
    level = box.max.Z < HEIGHT + 0.01 and box.min.Z > HEIGHT - 0.01
    return level and abs(edge.center().X) > BODY_WIDTH / 2 + 1


def _is_notch_edge(edge):
    """The notch's bottom edges and its rounded corners, where a cable and fingers rub."""
    box = edge.bounding_box()
    low = HEIGHT - NOTCH_DEPTH
    across = box.size.X > 1 and box.max.X < NOTCH_TOP / 2 and box.min.X > -NOTCH_TOP / 2
    return across and box.size.Y < 0.01 and low - 0.01 < box.min.Z and box.max.Z < low + 6


def ring_body():
    """The tray's top edge alone: rails, tabs and outline, to try in the console before the tray."""
    low = HEIGHT - 8.0
    outer = _plan()
    band = _prism(outer, low, HEIGHT) - _prism(_plan(WALL), low - 1, HEIGHT + 1)
    foot = _prism(outer, low, low + 1.6) - _prism(_plan(7.0), low - 1, low + 3)
    # The latch swings through here: carry the foot around it.
    around = bd.Pos(0, FRONT - 13, 0) * bd.Rectangle(NOTCH_TOP + 24, 26)
    ring = band + foot + _prism(around, low, low + 1.6) + _hangers()
    ring = ring - _notch(depth=20.0, back=12.0)
    keep = bd.Pos(0, 100, low + 20) * bd.Box(400, 400, 40)
    ring = bd.Pos(0, 0, -low) * (ring & keep)
    ring.label, ring.color = "fit_ring", BLACK
    return ring


def card_body():
    """The tray's side view, 2.4 mm thick: held upright in the bin it shows the depth and the panel."""
    side = bd.make_face(
        bd.Polyline(
            (REAR, 0), (FRONT - SLOPE, 0), (FRONT, SLOPE), (FRONT, HEIGHT), (TAB_REACH, HEIGHT),
            (TAB_REACH, HEIGHT + TAB_THICKNESS), (REAR, HEIGHT + TAB_THICKNESS), close=True,
        )
    )
    hole = bd.Pos((REAR + FRONT - SLOPE) / 2, HEIGHT / 2 + 1) * bd.SlotOverall(140, 24)
    card = bd.extrude(side - hole, 2.4, dir=Z)
    card.label, card.color = "depth_card", BLACK
    return card


@model
def bronco_console_tray():
    horse = horse_body()
    return bd.Compound(label="bronco_console_tray", children=[tray_body(horse), horse])


@model
def bronco_fit_check():
    ring = ring_body()
    card = bd.Pos(RAIL_WIDTH / 2 + 5 + HEIGHT + TAB_THICKNESS, 0, 0) * bd.Rot(0, 0, 90) * card_body()
    ring.label, card.label = "fit_ring", "depth_card"
    return bd.Compound(label="bronco_fit_check", children=[ring, card])


if __name__ == "__main__":
    bronco_console_tray()
    bronco_fit_check()
