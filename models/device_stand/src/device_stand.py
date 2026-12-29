"""A clamp-on stand that holds a cased iPad mini 6 or iPhone at a monitor shelf's front edge.

Axes as used: X along the shelf, +Y back under the monitor from the shelf's front edge, Z up from
the shelf's top surface. Three printed parts: the stand, a hex nut dropped into it and a thumbscrew.

Check: cad model dfm "$ID" --process printing --technology fdm
"""

import math

import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

# The shelf, read from the owner's tape-measure photos.
BOARD = 15.0  # board thickness
BAR = 19.0  # the metal bar under it, square
BAR_SETBACK = 22.0  # board's front edge to the bar's front face
BOLT_HEAD = (10.0, 3.0, 94.0)  # diameter, height below the bar, spacing (height is a guess)

# The devices, in their cases (width, height, thickness).
IPAD = (205.0, 154.0, 14.0)  # thickness taped; width and height scaled from a photo
IPHONE = (83.0, 169.0, 12.7)  # half an inch thick, as the owner said

DROP = 101.6  # shelf top to the lowest edge of the iPad's case: 4 in, the owner's number
TILT = math.radians(15.0)

WIDTH = 150.0
SLOT = 17.0  # 14 mm case and room to drop it in
BACK = 6.0  # backrest
LEDGE = 5.0
LIP, LIP_HEIGHT = 4.0, 9.0
ARM = 5.0  # plate on the shelf's top
WALL = 6.0  # behind the backrest, in front of the board
FRONT_GAP = 0.5
REACH = 50.0  # arm and jaw, back past the bar and the nut
JAW_TOP, JAW = -42.0, 16.0  # opening clears the bar and its bolt heads
PLUG = 16.0  # charging hole's width at the backrest

SCREW_Y = BAR_SETBACK + BAR / 2
SHANK = 30.0
PITCH, MAJOR, DEPTH, CREST = 5.0, 16.0, 1.6, 0.9
CLEARANCE = 0.3  # thread, each side
NUT_FLATS, NUT_HEIGHT, POCKET = 24.0, 10.6, 11.0
POCKET_GAP = 0.25  # each side

# The backrest's front face starts here: the lowest edge of a device standing on the ledge.
FOOT_Y = -37.25


def slot_point(up, out):
    """(y, z) of a point `up` along the backrest and `out` in front of it."""
    s, c = math.sin(TILT), math.cos(TILT)
    return (FOOT_Y + up * s - out * c, -DROP + up * c + out * s)


def slot_plane():
    """Origin at the slot's back corner, x along the shelf, y out of the backrest, z up it."""
    y, z = slot_point(0, 0)
    return bd.Plane(origin=(0, y, z), x_dir=(-1, 0, 0), z_dir=(0, math.sin(TILT), math.cos(TILT)))


def printed(part, label, color):
    part.label = label
    part.material = plastics.petg(process=fdm(layer_height_mm=0.2))
    part.color = color
    return part


def hexagon(flats, height):
    """A hexagonal prism up from z=0, a corner toward +X (up, as the stand prints)."""
    return bd.extrude(bd.RegularPolygon(flats / math.sqrt(3), 6), height)


def nut_pocket(height):
    """The nut's hexagon with its +X corner drawn up to a 45 degree roof, which prints unsupported."""
    corner = (NUT_FLATS + 2 * POCKET_GAP) / math.sqrt(3)
    x, y = corner / 2, corner * math.sqrt(3) / 2
    roof = bd.make_face(bd.Polyline((x, -y), (x + y, 0), (x, y), close=True))
    return hexagon(NUT_FLATS + 2 * POCKET_GAP, height) + bd.extrude(roof, height)


def thread_body(radius, length, extra):
    """A threaded rod up from z=0; `extra` grows it on every side (the nut's cut)."""
    root = radius - DEPTH + extra
    crest = CREST / 2 + extra * math.tan(math.radians(22.5))
    foot = crest + DEPTH
    sink = 0.3
    helix = bd.Helix(PITCH, length + 3 * PITCH, root)
    helix = bd.Pos(0, 0, -1.5 * PITCH) * helix
    start = bd.Plane(origin=helix @ 0, x_dir=(1, 0, 0), z_dir=helix % 0)
    section = start * bd.make_face(
        bd.Polyline((-sink, -foot), (0, -foot), (DEPTH, -crest), (DEPTH, crest), (0, foot), (-sink, foot), close=True)
    )
    ridge = bd.sweep(section, path=helix, is_frenet=True)
    core = bd.Pos(0, 0, length / 2) * bd.Cylinder(root, length)
    trim = bd.Pos(0, 0, length / 2) * bd.Cylinder(radius + 5, length)
    return core + (ridge & trim)


def stand_body():
    y = slot_point
    up_top = (ARM + DROP) / math.cos(TILT)
    jaw_bottom = JAW_TOP - JAW
    rear_foot = y(0, -BACK)
    rear_y = rear_foot[0] + (jaw_bottom - rear_foot[1]) * math.tan(TILT)
    outline = bd.make_face(
        bd.Plane.YZ
        * bd.Polyline(
            y(up_top, 0),
            (REACH, ARM),
            (REACH, 0),
            (-FRONT_GAP, 0),
            (-FRONT_GAP, JAW_TOP),
            (REACH, JAW_TOP),
            (REACH, jaw_bottom),
            (rear_y, jaw_bottom),
            y(-LEDGE, -BACK),
            y(-LEDGE, SLOT + LIP),
            y(LIP_HEIGHT, SLOT + LIP),
            y(LIP_HEIGHT, SLOT),
            y(0, SLOT),
            y(0, 0),
            close=True,
        )
    )
    # Every layer is this outline, so the stand prints on its end without support.
    body = bd.extrude(outline, WIDTH / 2, both=True)

    def along_x(points, radius):
        nonlocal body
        edges = [
            e
            for e in body.edges().filter_by(bd.Axis.X)
            if any(math.hypot(e.center().Y - p[0], e.center().Z - p[1]) < 0.01 for p in points)
        ]
        assert len(edges) == len(points), (len(edges), points)
        body = bd.fillet(edges, radius)

    along_x([(REACH, ARM), (REACH, JAW_TOP), (REACH, jaw_bottom), y(LIP_HEIGHT, SLOT), y(LIP_HEIGHT, SLOT + LIP)], 1.5)
    along_x([y(up_top, 0), y(-LEDGE, SLOT + LIP), y(-LEDGE, -BACK)], 3)
    along_x([(rear_y, jaw_bottom)], 8)

    # Arm and jaw narrow at 45 degrees toward the back: that is what carries them as they print.
    half = WIDTH / 2
    plan = bd.make_face(
        bd.Polyline((-half, -90), (half, -90), (half, 0), (half - REACH, REACH), (REACH - half, REACH), (-half, 0), close=True)
    )
    body = body & (bd.Pos(0, 0, -150) * bd.extrude(plan, 200))

    # The charging hole: straight below, just over 45 degrees above as printed, open through the lip
    # so the cord slides in from the front.
    steep = 1.05
    run = SLOT + LIP + 2
    notch = bd.make_face(
        bd.Polyline((PLUG / 2, -0.01), (PLUG / 2, run), (-PLUG / 2 - run * steep, run), (-PLUG / 2, -0.01), close=True)
    )
    body = body - slot_plane() * (bd.Pos(0, 0, -LEDGE - 5) * bd.extrude(notch, LEDGE + LIP_HEIGHT + 10))
    # The lip above the hole slopes up from the ledge too: cut square, its first layers are a strip as
    # long as the lip is high, in mid-air.
    corner = PLUG / 2 + (SLOT + LIP) * steep
    rise = LIP_HEIGHT + 2
    slope = bd.make_face(
        bd.Plane.XZ * bd.Polyline((0, 0), (-corner, 0), (-corner - rise * steep, rise), (0, rise), close=True)
    )
    body = body - slot_plane() * (bd.Pos(0, SLOT - 0.05, 0) * bd.extrude(slope, LIP + 2, dir=(0, 1, 0)))

    # The nut's pocket, open upward: tightening pulls the nut down onto its floor.
    pocket = bd.Pos(0, SCREW_Y, JAW_TOP - POCKET) * nut_pocket(POCKET + 1)
    r = MAJOR / 2 + 0.5
    tip = r / math.cos(math.radians(45))
    drop = bd.Circle(r) + bd.make_face(
        bd.Polyline((0, 0), (r * math.sqrt(0.5), r * math.sqrt(0.5)), (tip, 0), (r * math.sqrt(0.5), -r * math.sqrt(0.5)), close=True)
    )
    shaft = bd.Pos(0, SCREW_Y, jaw_bottom - 1) * bd.extrude(drop, JAW)
    body = body - pocket - shaft
    assert body.is_valid and len(body.solids()) == 1
    return printed(body.solid(), "stand", "#e9e9e6")


def nut_body():
    blank = hexagon(NUT_FLATS, NUT_HEIGHT)
    blank = bd.chamfer(blank.edges().filter_by(bd.Axis.Z, reverse=True), 0.6)
    body = blank - bd.Pos(0, 0, -PITCH) * thread_body(MAJOR / 2, NUT_HEIGHT + 2 * PITCH, CLEARANCE)
    assert body.is_valid and len(body.solids()) == 1
    return printed(body.solid(), "nut", "#3b3f45")


def screw_body():
    """Knob down on the bed, tip up."""
    knob_height = 12.0
    knob = bd.Pos(0, 0, knob_height / 2) * bd.Cylinder(18, knob_height)
    knob = bd.chamfer(knob.edges().filter_by(bd.GeomType.CIRCLE), 1.5)
    for k in range(8):
        a = math.radians(45 * k)
        knob = knob - bd.Pos(21 * math.cos(a), 21 * math.sin(a), knob_height / 2) * bd.Cylinder(5.5, knob_height)
    tip = bd.Pos(0, 0, SHANK / 2) * bd.Cylinder(MAJOR / 2, SHANK)
    tip = bd.chamfer(tip.faces().sort_by(bd.Axis.Z)[-1].edges(), 2.5)
    shank = thread_body(MAJOR / 2, SHANK, 0) & tip
    body = knob + bd.Pos(0, 0, knob_height - 0.01) * shank
    assert body.is_valid and len(body.solids()) == 1
    return printed(body.solid(), "thumbscrew", "#3b3f45")


def shelf_mock():
    board = bd.Pos(0, 90, -BOARD / 2) * bd.Box(320, 180, BOARD)
    board.label, board.color = "board", "#d8cfc0"
    bar = bd.Pos(0, SCREW_Y, -BOARD - BAR / 2) * bd.Box(320, BAR, BAR)
    bar.label, bar.color = "bar", "#b9bcc0"
    diameter, height, spacing = BOLT_HEAD
    parts = [board, bar]
    for x in (-spacing / 2, spacing / 2):
        head = bd.Pos(x, SCREW_Y, -BOARD - BAR - height / 2) * bd.Cylinder(diameter / 2, height)
        head.label, head.color = "bolt", "#8a8d91"
        parts.append(head)
    return bd.Compound(label="shelf", children=parts)


def device_mock(size, label, color):
    width, height, thickness = size
    block = bd.Pos(0, thickness / 2, height / 2) * bd.Box(width, thickness, height)
    block = bd.fillet(block.edges().filter_by(bd.Axis.Y), 10)
    part = slot_plane() * block
    part.label, part.color = label, color
    return part


def assembly(device):
    stand = stand_body()
    nut = bd.Pos(0, SCREW_Y, JAW_TOP - POCKET) * nut_body()
    # The tip touches the bar; the thread's phase is set to run inside the nut's.
    tip_z = -BOARD - BAR
    shank_z = tip_z - SHANK
    phase = 360 * ((JAW_TOP - POCKET - PITCH - shank_z) / PITCH % 1)
    screw = bd.Pos(0, SCREW_Y, shank_z - 12) * bd.Rot(0, 0, -phase) * screw_body()
    nut.label, screw.label = "nut", "thumbscrew"
    return bd.Compound(label="device_stand", children=[stand, nut, screw, shelf_mock(), device])


@model
def device_stand():
    """In place on the shelf, holding the iPad."""
    return assembly(device_mock(IPAD, "ipad", "#2b2d31"))


@model
def device_stand_iphone():
    """In place on the shelf, holding the iPhone."""
    return assembly(device_mock(IPHONE, "iphone", "#2b2d31"))


def stand_on_end():
    part = bd.Pos(0, 0, WIDTH / 2) * bd.Rot(0, -90, 0) * stand_body()
    part.label = "stand"
    return part


@model
def stand_print():
    """The stand on its end, as it prints."""
    return stand_on_end()


@model
def print_plate():
    """All three parts as they print, side by side on one plate, centred on the origin."""
    gap = 12.0  # room for the stand's brim
    parts = [stand_on_end(), nut_body(), screw_body()]
    boxes = [part.bounding_box() for part in parts]
    column = max(boxes[1].size.X, boxes[2].size.X)
    left = -(boxes[0].size.X + gap + column) / 2
    side = left + boxes[0].size.X + gap + column / 2
    spots = [(left + boxes[0].size.X / 2, 0), (side, 25), (side, -25)]
    placed = []
    for part, box, (x, y) in zip(parts, boxes, spots):
        middle = box.center()
        moved = bd.Pos(x - middle.X, y - middle.Y, -box.min.Z) * part
        moved.label = part.label
        placed.append(moved)
    return bd.Compound(label="print_plate", children=placed)


@model
def nut_print():
    return nut_body()


@model
def thumbscrew_print():
    return screw_body()


if __name__ == "__main__":
    device_stand()
    device_stand_iphone()
    stand_print()
    print_plate()
    nut_print()
    thumbscrew_print()
