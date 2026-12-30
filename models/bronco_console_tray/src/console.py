"""The console the tray slides in, as estimated, with two plugs in its USB-C ports: for checks and pictures."""

import build123d as bd
import tray as t
from cad import model

RIM = t.HEIGHT + t.LID_GAP
# At the depth of a safe's plate, whose published size the photographs are scaled by.
PLATE = 78.0
WIDE_AT_PLATE = 197.0
REAR_AT_PLATE = 9.0  # the most the photographs give: 2 to 9
SHOULDER_AT_PLATE = 24.5
PANEL_AT_PLATE = 177.0
PANEL_TOP = 32.0  # rim down to where the USB and 12 V panel leaves the front wall
PORT_DEPTH = 41.0
PORTS = (-53.0, -28.0)  # the driver's side
PLUG_LENGTH = 30.0  # a cable's moulded end, straight out of the port
PLUG_WIDTH = 12.0
CABLE_BEND = 8.0  # further out before the cable has turned


def _section(depth):
    """The bin's outline at a depth below the rim."""
    low = depth / PLATE
    # As wide as at the shelves, where it was measured, down to them; wider from there.
    widens = min(max(depth - t.SHELF_DEPTH, 0) / (PLATE - t.SHELF_DEPTH), 1)
    half = (t.OPENING_WIDTH + (WIDE_AT_PLATE - t.OPENING_WIDTH) * widens) / 2
    neck, rear = t.POCKET_WIDTH / 2, REAR_AT_PLATE * low
    shoulder = t.POCKET_LENGTH + (SHOULDER_AT_PLATE - t.POCKET_LENGTH) * low
    points = [(-neck, rear), (neck, rear), (neck, shoulder), (half, shoulder)]
    points += [(half, t.OPENING_LENGTH), (-half, t.OPENING_LENGTH), (-half, shoulder), (-neck, shoulder)]
    return bd.Pos(0, 0, RIM - depth) * bd.make_face(bd.Polyline(*points, close=True))


def _panel_y(depth):
    lean = (t.OPENING_LENGTH - PANEL_AT_PLATE) / (PLATE - PANEL_TOP)
    return t.OPENING_LENGTH - lean * max(depth - PANEL_TOP, 0)


def space_body(depth=130.0):
    """The room inside: the bin, the shelves' recesses and the latch's slot, less the leaning panel."""
    upper = bd.loft([_section(-1), _section(t.SHELF_DEPTH), _section(PLATE)], ruled=True)
    lower = bd.loft([_section(PLATE), _section(depth)], ruled=True)
    side = [(200, PANEL_TOP), (_panel_y(PANEL_TOP), PANEL_TOP), (_panel_y(depth + 5), depth + 5), (200, depth + 5)]
    face = bd.make_face(bd.Polyline(*[(0, y, RIM - z) for y, z in side], close=True))
    room = (upper + lower) - bd.extrude(face, 120, dir=(1, 0, 0), both=True)
    room += t._box((-t.SHELF_WIDTH / 2, t.SHELF_WIDTH / 2), t.SHELF_SPAN, (RIM - t.SHELF_DEPTH, RIM + 1))
    return room + t._box((0, 20), (t.OPENING_LENGTH - 2, t.OPENING_LENGTH + 12), (RIM - 20, RIM + 1))


def console_body(depth=130.0):
    block = bd.Pos(0, 100, RIM - depth / 2 - 5) * bd.Box(224, 236, depth + 10) - space_body(depth)
    block.label, block.color = "console_estimate", "#8d9299"
    return block


def plug_bodies():
    """A plug in each port, square to the panel, as long as its cable needs before it has turned."""
    lean = _panel_y(PANEL_TOP) - _panel_y(PLATE)
    out = bd.Vector(0, -(PLATE - PANEL_TOP), lean).normalized()
    plugs = []
    for number, x in enumerate(PORTS, 1):
        at = bd.Plane(origin=(x, _panel_y(PORT_DEPTH), RIM - PORT_DEPTH), x_dir=(1, 0, 0), z_dir=out)
        plug = bd.extrude(at * bd.RectangleRounded(PLUG_WIDTH, 7, 3), PLUG_LENGTH, dir=out)
        plug += bd.extrude(at * bd.Circle(2.2), PLUG_LENGTH + CABLE_BEND, dir=out)
        plug.label, plug.color = f"plug_{number}", "#d8d8d2"
        plugs.append(plug)
    return plugs


def _installed(name, slid):
    horse = t.horse_body()
    parts = [console_body(), *plug_bodies()]
    for part in (t.tray_body(horse), horse):
        moved = bd.Pos(0, slid, 0) * part
        moved.label, moved.color = part.label, part.color
        parts.append(moved)
    return bd.Compound(label=name, children=parts)


@model
def bronco_tray_back():
    return _installed("bronco_tray_back", 0)


@model
def bronco_tray_forward():
    return _installed("bronco_tray_forward", t.TRAVEL)


if __name__ == "__main__":
    bronco_tray_back()
    bronco_tray_forward()
