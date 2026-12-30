"""Sliding console tray for a 2025-26 Ford Bronco, 4-door automatic (not the Sport).

Frame: as it prints and as it hangs, slid all the way back. X across the vehicle, 0 at the
console's centre, + toward the passenger; Y front to back, 0 at the opening's rear wall and growing
toward the dash; Z up from the tray's underside. README.md says where the console's numbers come from.
"""

import json
from pathlib import Path

import build123d as bd
from cad import model

# The console, estimated from published sizes and photographs (README.md): change these to refit.
OPENING_WIDTH = 180.0  # wall to wall, between the two side shelves; wider further down
OPENING_LENGTH = 192.0  # rear wall to front wall, at the rim
SHELF_WIDTH = 188.0  # outer face to outer face of the shelves the rails slide on
SHELF_DEPTH = 5.0  # rim down to the shelf
SHELF_SPAN = (14.0, 141.0)  # the shelves' two ends along Y: the front one stops the tray
POCKET_WIDTH = 136.0  # the opening is this narrow behind POCKET_LENGTH
POCKET_LENGTH = 13.0
BIN_DEPTH = 195.0  # rim to the bin's floor

# The tray.
HEIGHT = 97.0  # half of the bin's depth
LID_GAP = 0.4  # everything stays this far below the rim, so the lid closes over it
TRAVEL = 28.0  # forward until the rails meet the shelves' ends; back, it opens the way to the ports
WALL = 3.0
FLOOR = 4.0
LEAN = 12.0  # the rear is this much further forward at the bottom: the console's rear wall leans in
BODY_WIDTH = OPENING_WIDTH - 6.0
FRONT = 120.0  # leaves a plug its room in front even when the tray is all the way forward
REAR = 2.5
SHOULDER = POCKET_LENGTH + 4.0
NECK_WIDTH = POCKET_WIDTH - 5.0
RAIL_THICKNESS = SHELF_DEPTH - LID_GAP
RAIL_WIDTH = SHELF_WIDTH - 1.5
RAIL_SPAN = (SHOULDER + 1.0, SHELF_SPAN[1] - 0.75 - TRAVEL)
NOTCH_TOP = 58.0  # fingers pull the tray by it, and a cable passes into the tray
NOTCH_BOTTOM = 48.0
NOTCH_DEPTH = 20.0

# The horse: white, flush with the floor, on a wider key buried under the black.
HORSE_SCALE = 0.82
HORSE_Y = 66.8
HORSE_FACE = 1.0
HORSE_KEY = 0.6

BLACK = "#1b1c1e"
WHITE = "#f4f4f1"

Z = (0, 0, 1)


def _prism(face, bottom, top):
    return bd.extrude(bd.Pos(0, 0, bottom) * face, top - bottom, dir=Z)


def _plan(z, inset=0.0):
    """The tray's outline at height z: the body, and the narrower neck between the lid's hinges."""
    lean = LEAN * (1 - z / HEIGHT)
    half, neck = BODY_WIDTH / 2 - inset, NECK_WIDTH / 2 - inset
    rear, shoulder, front = REAR + lean + inset, SHOULDER + lean + inset, FRONT - inset
    points = [(-neck, rear), (neck, rear), (neck, shoulder), (half, shoulder), (half, front)]
    points += [(-half, front), (-half, shoulder), (-neck, shoulder)]
    face = bd.make_face(bd.Polyline(*points, close=True))

    def corners(test, radius):
        nonlocal face
        face = bd.fillet([v for v in face.vertices() if test(abs(v.X), v.Y)], radius)

    corners(lambda x, y: y > front - 0.01, 8.0 - inset)
    corners(lambda x, y: x > half - 0.01 and y < shoulder + 0.01, 7.0 - inset)
    corners(lambda x, y: y < rear + 0.01, 7.0 - inset)
    corners(lambda x, y: abs(x - neck) < 0.01 and abs(y - shoulder) < 0.01, 2.0 + inset)
    return bd.Pos(0, 0, z) * face


def _box(x, y, z):
    (x0, x1), (y0, y1), (z0, z1) = x, y, z
    centre = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    return centre * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def _column(bottom, top, inset=0.0):
    return bd.loft([_plan(bottom, inset), _plan(top, inset)], ruled=True)


def _notch():
    low = HEIGHT - NOTCH_DEPTH
    wide = NOTCH_BOTTOM / 2 + (NOTCH_TOP - NOTCH_BOTTOM) / 2 / NOTCH_DEPTH * (NOTCH_DEPTH + 5)
    outline = [(-NOTCH_BOTTOM / 2, low), (NOTCH_BOTTOM / 2, low), (wide, HEIGHT + 5), (-wide, HEIGHT + 5)]
    face = bd.make_face(bd.Polyline(*[(x, FRONT + 5, z) for x, z in outline], close=True))
    face = bd.fillet([v for v in face.vertices() if v.Z < low + 0.01], 8.0)
    return bd.extrude(face, 20, dir=(0, -1, 0))


def _rails():
    """The two side rails: they carry the tray and slide on the console's shelves."""
    solids = []
    low, half = HEIGHT - RAIL_THICKNESS, BODY_WIDTH / 2
    y0, y1 = RAIL_SPAN
    for side in (-1, 1):
        rail = bd.Pos(side * (RAIL_WIDTH / 2 - 5), (y0 + y1) / 2, 0) * bd.Rectangle(10, y1 - y0)
        ends = [v for v in rail.vertices() if abs(v.X) > RAIL_WIDTH / 2 - 0.01]
        rail = _prism(bd.fillet(ends, 2.5), low, HEIGHT)
        # Soft where a hand meets it and the lid comes down beside it.
        top = rail.faces().sort_by(bd.Axis.Z)[-1].edges()
        inner = min(top, key=lambda e: abs(e.center().X))
        solids.append(bd.fillet([e for e in top if e is not inner], 0.8))
        # The gusset under the rail sits in the gap between the body and the console's wall.
        web = [(half - 1, low), (half + 1.6, low), (half - 1, low - 2.6)]
        face = bd.make_face(bd.Polyline(*[(side * x, y0 + 4, z) for x, z in web], close=True))
        solids.append(bd.extrude(face, y1 - y0 - 6, dir=(0, 1, 0)))
    return solids


def cavity_body():
    cavity = _column(FLOOR, HEIGHT + 5, WALL)
    return bd.fillet(cavity.faces().sort_by(bd.Axis.Z)[0].edges(), 3.0)


def _horse(name, bottom, top):
    data = json.loads(Path(__file__).with_name("horse_outline.json").read_text())
    # Hooves toward the dash, tail toward the rear seat.
    placed = [(-x * HORSE_SCALE, HORSE_Y - y * HORSE_SCALE) for x, y in data[name]]
    return _prism(bd.make_face(bd.Polyline(*placed, close=True)), bottom, top)


def horse_body():
    under = FLOOR - HORSE_FACE
    horse = _horse("outline", under, FLOOR) + _horse("key", under - HORSE_KEY, under)
    horse.label, horse.color = "horse_white", WHITE
    return horse


def tray_body(horse):
    body = _column(0, HEIGHT)
    body = bd.chamfer(body.faces().sort_by(bd.Axis.Z)[0].edges(), 1.0)
    body = body + _rails()
    body = body - cavity_body() - _notch()
    body = bd.fillet([e for e in body.edges() if _is_notch_edge(e)], 1.0)
    body = body - horse
    body.label, body.color = "tray_black", BLACK
    return body


def _is_notch_edge(edge):
    """The notch's bottom edges and its rounded corners, where a cable and fingers rub."""
    box = edge.bounding_box()
    low = HEIGHT - NOTCH_DEPTH
    across = box.size.X > 1 and box.max.X < NOTCH_TOP / 2 and box.min.X > -NOTCH_TOP / 2
    return across and box.size.Y < 0.01 and low - 0.01 < box.min.Z and box.max.Z < low + 9


def check_body():
    """The tray's rails, top edge and corners at full depth, thin: it slides as the tray will."""
    thin, ring = 2.0, 8.0
    half, neck, back = BODY_WIDTH / 2, NECK_WIDTH / 2, SHOULDER + LEAN + 10
    wall = _column(0, HEIGHT) - _column(-1, HEIGHT + 1, thin)
    keep = _box((-100, 100), (-5, 200), (HEIGHT - ring, HEIGHT))
    for side in (-1, 1):
        for x, y in (((neck - 10, half), (0, back)), ((half - 14, half), (FRONT - 14, FRONT))):
            keep += _box(sorted((side * x[0], side * x[1])), y, (0, HEIGHT))
    # A strip in front of the USB ports, with a rib: where the tray's front will be, at their depth.
    keep += _box((-52, -28), (FRONT - thin, FRONT), (0, HEIGHT))
    body = (wall & keep) + _rails() - _column(-1, HEIGHT + 1, thin)
    body += _box((-41, -39), (FRONT - 9, FRONT - 1), (0, HEIGHT))
    body.label, body.color = "fit_check", BLACK
    return body


@model
def bronco_console_tray():
    horse = horse_body()
    return bd.Compound(label="bronco_console_tray", children=[tray_body(horse), horse])


@model
def bronco_fit_check():
    # Rim down, as it prints: nothing overhangs.
    return bd.Pos(0, 0, HEIGHT) * bd.Rot(0, 180, 0) * check_body()


if __name__ == "__main__":
    bronco_console_tray()
    bronco_fit_check()
