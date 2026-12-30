"""Four stands for the same shelf and devices as device_stand.py, each made of parts that print lying
down: low, on a broad foot, with nothing slimmer than 8 mm on the plate.

hooks    two brackets that slip over the board and lock with a wedge; no thread
cradle   a wide tray printed on its back, hung on one wedged bracket
panel    the cradle as a ribbed sheet, on a blue arm
clamps   two brackets with the thumbscrew and nut of device_stand.py

Axes as used are device_stand.py's. Check: cad run checks/flat_fit.py
"""

import math
import sys
from pathlib import Path

import build123d as bd
from cad import model

sys.path.insert(0, str(Path(__file__).resolve().parent))
import device_stand as d  # noqa: E402

ARM, ARM_REACH = 10.0, 30.0  # on the shelf's top
LEDGE, LIP, LIP_HEIGHT = 9.0, 8.0, 9.0
TAIL = 14.0  # behind the backrest

# The wedge's grip: on the board alone, in front of the bar.
GRIP, GRIP_JAW = 16.0, 14.0
GAP = 2.5  # board to jaw, at the bracket's middle
TAPER = math.tan(math.radians(3.0))
WEDGE = (60.0, 14.0, 1.4)  # length, width, thin end

HOOK_WIDTH = 26.0
CLAMP_WIDTH, SCREW_X = 40.0, -3.0  # the screw sits low as this prints, under its pocket's roof
CRADLE_ARM = 36.0

# The cradle: a tray PLATE thick, hung on two hooks of the bracket.
TRAY_WIDTH, TRAY_UP, PLATE = 150.0, 62.0, 10.0
TRAY_LEDGE, TRAY_LIP, TRAY_RISE = 8.0, 3.0, 7.0
NECK, TONGUE, TONGUE_UP, PLAY = 7.0, 4.0, 6.5, 0.3
NECKS = (8.0, 36.0)  # each neck's lower face, up the backrest
CORD = 17.0
# The panel: the tray with ribs REED apart, each part of a REED_ROUND circle.
PANEL_WIDTH, PANEL_LIP, REED, REED_ROUND = 150.0, 5.0, 6.0, 5.5

p = d.slot_point


def fillet_x(body, rounds):
    for radius, points in rounds:
        edges = [
            e
            for e in body.edges().filter_by(bd.Axis.X)
            if any(math.hypot(e.center().Y - q[0], e.center().Z - q[1]) < 0.01 for q in points)
        ]
        assert len(edges) == len(points), (len(edges), points)
        body = bd.fillet(edges, radius)
    return body


def profile(points, width):
    return bd.extrude(bd.make_face(bd.Plane.YZ * bd.Polyline(*points, close=True)), width / 2, both=True)


def seat():
    """The ledge and lip, from the tail's back corner round to the backrest's foot."""
    return [
        p(-LEDGE, -TAIL),
        p(-LEDGE, d.SLOT + LIP),
        p(LIP_HEIGHT, d.SLOT + LIP),
        p(LIP_HEIGHT, d.SLOT),
        p(0, d.SLOT),
        p(0, 0),
    ]


SEAT_ROUNDS = [(3, [p(LIP_HEIGHT, d.SLOT + LIP), p(LIP_HEIGHT, d.SLOT)]), (6, [p(-LEDGE, d.SLOT + LIP), p(-LEDGE, -TAIL)])]


def wedge_cut(width, hand):
    """Takes the jaw's top down to the wedge's slope; `hand` is the side the wedge goes in from."""
    top = -d.BOARD - GAP
    rise = TAPER * width / 2 * hand
    face = bd.make_face(
        bd.Plane.XZ
        * bd.Polyline(
            (-width / 2, top + rise), (width / 2, top - rise), (width / 2, -d.BOARD), (-width / 2, -d.BOARD), close=True
        )
    )
    return bd.Pos(0, -d.FRONT_GAP, 0) * bd.extrude(face, GRIP + 1, dir=(0, 1, 0))


def grip_points():
    """The wedge grip round the board, from the arm's back end to the jaw's lower corner."""
    low = -d.BOARD - GAP - GRIP_JAW
    return [
        (ARM_REACH, ARM),
        (ARM_REACH, 0),
        (-d.FRONT_GAP, 0),
        (-d.FRONT_GAP, -d.BOARD),
        (GRIP, -d.BOARD),
        (GRIP, low),
    ]


GRIP_ROUNDS = [(3, [(ARM_REACH, ARM), (ARM_REACH, 0)])]


def hook_body(hand):
    top = p((ARM + d.DROP) / math.cos(d.TILT), 0)
    low = grip_points()[-1]
    body = profile([top, *grip_points(), *seat()], HOOK_WIDTH)
    body = fillet_x(body, [*GRIP_ROUNDS, *SEAT_ROUNDS, (4, [top]), (5, [low])])
    body = body - wedge_cut(HOOK_WIDTH, hand)
    assert body.is_valid and len(body.solids()) == 1
    return d.printed(body.solid(), "hook_right" if hand > 0 else "hook_left", "#e9e9e6")


def wedge_body():
    """Flat on the plate, thin end at -X."""
    length, width, thin = WEDGE
    side = bd.make_face(
        bd.Plane.XZ
        * bd.Polyline((-length / 2, 0), (length / 2, 0), (length / 2, thin + length * TAPER), (-length / 2, thin), close=True)
    )
    body = bd.extrude(side, width / 2, both=True)
    body = bd.fillet(body.edges().filter_by(bd.Axis.Z), 3)
    return d.printed(body.solid(), "wedge", "#2747c7")


def wedge_in_place(hand):
    """Pushed in to where it fills the gap: its flat side on the board, its slope on the jaw's."""
    length, width, thin = WEDGE
    x = (GAP - thin) / TAPER - length / 2  # where the wedge is GAP thick
    wedge = bd.Pos(-x, 0, 0) * wedge_body()
    if hand < 0:
        wedge = bd.mirror(wedge, bd.Plane.YZ)
    wedge = bd.Pos(0, GRIP - width / 2 - 0.5, -d.BOARD) * bd.mirror(wedge, bd.Plane.XY)
    wedge.label = "wedge"
    return wedge


def clamp_body():
    top = p((ARM + d.DROP) / math.cos(d.TILT), 0)
    low = d.JAW_TOP - d.JAW
    body = profile(
        [top, (d.REACH, ARM), (d.REACH, 0), (-d.FRONT_GAP, 0), (-d.FRONT_GAP, d.JAW_TOP), (d.REACH, d.JAW_TOP), (d.REACH, low), (0, low), *seat()],
        CLAMP_WIDTH,
    )
    body = fillet_x(
        body,
        [(3, [(d.REACH, ARM), (d.REACH, 0), (d.REACH, d.JAW_TOP), (d.REACH, low)]), *SEAT_ROUNDS, (4, [top]), (8, [(0, low)])],
    )
    # A flat of the nut faces up as this prints, under a 45 degree roof.
    flats = d.NUT_FLATS + 2 * d.POCKET_GAP
    half, side = flats / 2, flats / math.sqrt(3) / 2
    roof = bd.make_face(bd.Polyline((half, -side), (half + side, 0), (half, side), close=True))
    pocket = bd.Rot(0, 0, 30) * d.hexagon(flats, d.POCKET + 1) + bd.extrude(roof, d.POCKET + 1)
    r = d.MAJOR / 2 + 0.5
    s = r * math.sqrt(0.5)
    drop = bd.Circle(r) + bd.make_face(bd.Polyline((0, 0), (s, s), (2 * s, 0), (s, -s), close=True))
    body = body - bd.Pos(SCREW_X, d.SCREW_Y, d.JAW_TOP - d.POCKET) * pocket
    body = body - bd.Pos(SCREW_X, d.SCREW_Y, low - 1) * bd.extrude(drop, d.JAW)
    assert body.is_valid and len(body.solids()) == 1
    return d.printed(body.solid(), "clamp", "#e9e9e6")


def cradle_arm_body():
    back = -PLATE - PLAY  # the face the tray hangs against
    top = p((ARM + d.DROP) / math.cos(d.TILT), 0)
    shoulder = TRAY_UP + TONGUE_UP + 1.8  # the tray goes on lifted over the tongues
    points = [top, *grip_points(), p(-4, back - 20), p(-4, back)]
    rounds = []
    for low in NECKS:
        out = -PLATE + 4.4 + PLAY  # the tray's web is 4.4 thick
        points += [p(low, back), p(low, out + TONGUE), p(low + NECK + TONGUE_UP, out + TONGUE), p(low + NECK + TONGUE_UP, out), p(low + NECK, out), p(low + NECK, back)]
        rounds.append(p(low + NECK + TONGUE_UP, out + TONGUE))
    points += [p(shoulder, back), p(shoulder, 0)]
    body = profile(points, CRADLE_ARM)
    body = fillet_x(body, [*GRIP_ROUNDS, (4, [top]), (5, [grip_points()[-1], p(-4, back - 20)]), (1.2, rounds)])
    body = body - wedge_cut(CRADLE_ARM, 1)
    assert body.is_valid and len(body.solids()) == 1
    return d.printed(body.solid(), "arm", "#e9e9e6")


def tray_body():
    """In the slot's frame: x along the shelf, y out of the backrest, z up it."""
    lip = d.SLOT + TRAY_RISE + TRAY_LIP
    section = bd.make_face(
        bd.Plane.YZ
        * bd.Polyline(
            (-PLATE, -TRAY_LEDGE), (lip, -TRAY_LEDGE), (lip, TRAY_RISE), (d.SLOT + TRAY_RISE, TRAY_RISE), (d.SLOT, 0), (0, 0), (0, TRAY_UP), (-PLATE, TRAY_UP), close=True
        )
    )
    body = bd.extrude(section, TRAY_WIDTH / 2, both=True)
    corners = [e for e in body.edges().filter_by(bd.Axis.Y) if abs(e.center().X) > TRAY_WIDTH / 2 - 0.01 and (e.center().Z > TRAY_UP - 0.01 or e.center().Z < -TRAY_LEDGE + 0.01)]
    assert len(corners) == 4, len(corners)
    body = bd.fillet(corners, 6)
    # The cord's slot, open to the front.
    body = body - bd.Pos(0, 30.5, 0) * bd.Box(CORD, 61, 60)
    return hung(body, "tray")


def hung(body, label):
    """`body` with the openings it hangs by on the arm's necks."""
    wide = CRADLE_ARM + 0.8
    web = -PLATE + 4.4
    for low in NECKS:
        seat_z = low + NECK  # the web's lower edge, resting on the neck
        under, over = NECK + TONGUE_UP + 1.0, TONGUE_UP + 1.0
        body = body - bd.Pos(0, web - 20, seat_z - under / 2) * bd.Box(wide, 40, under)
        window = bd.Box(wide, 6, under + over)
        window = bd.fillet(window.edges().filter_by(bd.Axis.Y), 1)
        body = body - bd.Pos(0, web + 2.99, seat_z + (over - under) / 2) * window
    body = body.solids().sort_by(bd.SortBy.VOLUME)
    assert len(body) == 1
    return d.printed(body[0], label, "#e9e9e6")


def reeds(face, low, high):
    """What to cut from a face at y=`face` to leave rounded ribs up it, their crests on the face."""
    depth = REED_ROUND - math.sqrt(REED_ROUND**2 - (REED / 2) ** 2)
    count = round(PANEL_WIDTH / REED)
    plan = bd.Pos(0, face - depth / 2 + 1) * bd.Rectangle(PANEL_WIDTH + 2, depth + 2)
    for i in range(count):
        plan = plan - bd.Pos((i - (count - 1) / 2) * REED, face - REED_ROUND) * bd.Circle(REED_ROUND)
    return bd.Pos(0, 0, low) * bd.extrude(plan, high - low)


def panel_body():
    """The tray as one ribbed sheet with a curled lip, in the slot's frame."""
    lip = d.SLOT + TRAY_RISE + PANEL_LIP
    outline = [(-PLATE, -TRAY_LEDGE), (lip, -TRAY_LEDGE), (lip, TRAY_RISE), (d.SLOT + TRAY_RISE, TRAY_RISE), (d.SLOT, 0), (0, 0), (0, TRAY_UP), (-PLATE, TRAY_UP)]
    body = profile(outline, PANEL_WIDTH)
    body = fillet_x(body, [(7, [(lip, -TRAY_LEDGE)]), (1.8, [(lip, TRAY_RISE)])])
    face = bd.Plane.XZ * bd.Pos(0, (TRAY_UP - TRAY_LEDGE) / 2) * bd.Rectangle(PANEL_WIDTH, TRAY_UP + TRAY_LEDGE)
    face = bd.fillet(face.vertices().group_by(bd.Axis.Z)[-1], 22)
    face = bd.fillet(face.vertices().group_by(bd.Axis.Z)[0], 12)
    body = (body & bd.extrude(face, 100, both=True)).solid()
    body = body - reeds(0, 0, TRAY_UP + 1)
    slot = bd.Pos(0, 30.5, 0) * bd.Box(CORD, 61, 60)
    body = body - slot
    for x in (-1, 1):  # the lip's corners at the cord
        middle = bd.Pos(x * (CORD / 2 + 5), 30, TRAY_RISE - 5) * bd.Rot(90, 0, 0)
        corner = bd.Pos(x * (CORD / 2 + 2.5), 30, TRAY_RISE - 2.5) * bd.Box(5, 40, 5)
        body = body - (corner - middle * bd.Cylinder(5, 50))
    return hung(body, "panel")


def on_side(part, up=1):
    """Turned so +X (or -X) is up, on the plate."""
    turned = bd.Rot(0, -90 * up, 0) * part
    return seated(turned, part.label)


def seated(part, label):
    box = part.bounding_box()
    moved = bd.Pos(-box.center().X, -box.center().Y, -box.min.Z) * part
    moved.label = label
    return moved


# What each part is on the plate.
PRINTS = {
    "hook_right": lambda: on_side(hook_body(1)),
    "hook_left": lambda: on_side(hook_body(-1)),
    "wedge": lambda: seated(wedge_body(), "wedge"),
    "clamp": lambda: on_side(clamp_body()),
    "nut": lambda: seated(d.nut_body(), "nut"),
    "thumbscrew": lambda: seated(d.screw_body(), "thumbscrew"),
    "arm": lambda: on_side(cradle_arm_body()),
    "panel_arm": lambda: on_side(panel_arm_body()),
    "panel": lambda: seated(bd.Rot(90, 0, 0) * panel_body(), "panel"),
    "tray": lambda: seated(bd.Rot(90, 0, 0) * tray_body(), "tray"),
}


def shifted(part, x):
    moved = bd.Pos(x, 0, 0) * part
    moved.label = part.label
    return moved


def hooks_parts(spread):
    parts = []
    for hand in (1, -1):
        x = hand * spread / 2
        parts += [shifted(hook_body(hand), x), shifted(wedge_in_place(hand), x)]
    return parts


def cradle_parts():
    tray = d.slot_plane() * tray_body()
    tray.label = "tray"
    return [cradle_arm_body(), wedge_in_place(1), tray]


def panel_arm_body():
    """The cradle's arm with its seen edges eased."""
    body = cradle_arm_body()
    side = CRADLE_ARM / 2
    sides = [e for e in body.edges() if abs(abs(e.center().X) - side) < 0.01]
    top = [e for e in sides if e.center().Z > ARM - 0.01]
    front = [e for e in sides if e.length > 15 and e.center().Y < -5 and e.center().Z > -20]
    between = [e for e in sides if e.geom_type == bd.GeomType.CIRCLE and e.center().Z > ARM / 2 and e.center().Y < 0]
    assert len(top) == len(front) == len(between) == 2
    body = bd.chamfer([*top, *front, *between], 1.5)
    for x in (-side, side):  # the end's corners, 45 degrees both ways up
        body = body - bd.Pos(x, ARM_REACH, ARM / 2) * bd.Rot(0, 0, 45) * bd.Box(9, 9, ARM + 2)
    assert body.is_valid and len(body.solids()) == 1
    return d.printed(body.solid(), "panel_arm", "#2747c7")


def panel_parts():
    arm = panel_arm_body()
    panel = d.slot_plane() * panel_body()
    panel.label = "panel"
    return [arm, wedge_in_place(1), panel]


def clamps_parts(spread):
    parts = []
    whole = d.assembly(bd.Box(1, 1, 1))
    nut, screw = (next(c for c in whole.children if c.label == name) for name in ("nut", "thumbscrew"))
    turn = bd.Pos(SCREW_X, d.SCREW_Y, 0) * bd.Rot(0, 0, 30) * bd.Pos(0, -d.SCREW_Y, 0)
    for x in (-spread / 2, spread / 2):
        parts += [shifted(part, x) for part in (clamp_body(), turn * nut, turn * screw)]
    for i, name in enumerate(["clamp", "nut", "thumbscrew"] * 2):
        parts[i].label = name
    return parts


IPAD_SPREAD, IPHONE_SPREAD = 116.0, 54.0  # bracket middles
CLAMP_IPAD_SPREAD, CLAMP_IPHONE_SPREAD = 130.0, 57.0  # clear of the bar's bolts


def in_place(label, parts, device):
    return bd.Compound(label=label, children=[*parts, d.shelf_mock(), device])


def ipad():
    return d.device_mock(d.IPAD, "ipad", "#2b2d31")


@model
def hooks():
    return in_place("hooks", hooks_parts(IPAD_SPREAD), ipad())


@model
def cradle():
    return in_place("cradle", cradle_parts(), ipad())


@model
def panel():
    return in_place("panel", panel_parts(), ipad())


@model
def panel_alone():
    return bd.Compound(label="panel_alone", children=[*panel_parts(), d.shelf_mock()])


@model
def clamps():
    return in_place("clamps", clamps_parts(CLAMP_IPAD_SPREAD), ipad())


if __name__ == "__main__":
    hooks()
    cradle()
    panel()
    panel_alone()
    clamps()
