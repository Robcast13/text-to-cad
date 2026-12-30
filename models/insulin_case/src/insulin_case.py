"""A compact flip-lid travel case: four 10 mL insulin vials lying flat, wrapped 1 mL syringes, alcohol pads.

Closed, the interior is one vial deep. The vials lie in two rows, a long (Lantus) and a short (Humalog) one
end to end in each, caps toward a shared well in the middle: press a cap down and the vial tips up out of its
pocket. The rows run opposite ways, so a long pocket always sits beside a short one and the pair is narrower
than two short ones. Syringes fill a bay along the front, with the pads flat on top of them.

Frame: the interior's front left corner is the origin at x = y = 0, the case stands on z = 0, the hinge is at the
back (+y) and the clip at the front. `out` below is the distance outward from a wall's outer face.

Prints in PETG, 0.2 mm layers, no supports: base upright, lid upside down, clip on its side. Hardware is three
27 mm lengths of 1.75 mm filament, the hinge's two pins and the clip's one.
Check: cad model dfm "$ID" --process printing --material petg --build-volume 256x256x260
"""

import build123d as bd

from cad import model
from cad.build123d import configuration_sequence, mechanism_state

# What it carries. A vial's lengths run from its base: where the shoulder starts, where it is as narrow as the
# cap's notch (the pocket ends there), and the top of the cap.
LANTUS_D = model.param("lantus_diameter", 22.5, min=20, max=26, step=0.1, unit="mm")
HUMALOG_D = model.param("humalog_diameter", 26.0, min=22, max=28, step=0.1, unit="mm")
LANTUS_H = model.param("lantus_height", 69.85, min=60, max=75, step=0.05, unit="mm")     # 2 3/4 in
HUMALOG_H = model.param("humalog_height", 57.15, min=45, max=62, step=0.05, unit="mm")   # 2 1/4 in
BAY_LENGTH = model.param("syringe_bay_length", 154.0, min=135, max=175, step=0.5, unit="mm")
BAY_WIDTH = model.param("syringe_bay_width", 52.0, min=30, max=70, step=0.5, unit="mm")
VIAL_FIT = model.param("vial_clearance", 1.0, min=0.4, max=2, step=0.1, unit="mm")       # on the diameter
CAP_NOTCH = 19.0
CAP_D = 17.5
CAP_AND_NECK = 12.5             # the cap's top down to where the shoulder has closed in to the neck

# The shell
WALL, FLOOR, WEB = 2.4, 2.0, 1.6
CORNER, EDGE = 8.0, 1.6
LANTUS_LIFT = 2.0               # raises the thinner vial, so its cap has room to be pressed too
LANTUS_POCKET, HUMALOG_POCKET = LANTUS_D + VIAL_FIT, HUMALOG_D + VIAL_FIT
DEPTH = max(HUMALOG_POCKET, LANTUS_POCKET + LANTUS_LIFT)
LID_DEPTH = 7.0
RIM = FLOOR + DEPTH - LID_DEPTH
CEILING = FLOOR + DEPTH
TOP = CEILING + FLOOR
BLOCK_TOP = FLOOR + HUMALOG_POCKET / 2 + 0.5
LENGTH = BAY_LENGTH
ROWS = BAY_WIDTH + WEB          # y where the vial rows start
WIDTH = ROWS + LANTUS_POCKET + WEB + HUMALOG_POCKET
END_SLACK = 0.8                 # behind each vial's base
LANTUS_SEAT = LANTUS_H - CAP_AND_NECK + END_SLACK
HUMALOG_SEAT = HUMALOG_H - CAP_AND_NECK + END_SLACK
BACK_INSET = 3.2                # keeps the back row's vials out of the case's rounded corners
STOP = 3.5                      # the posts a vial's shoulder meets, low enough for it to tip over them
STOP_TOP = FLOOR + 9.0
LETTERS = {"LANTUS": 11.0, "HUMALOG": 8.6}   # font size: as long as each pocket takes

# The rim's tongue and the lid's groove for it
TONGUE, TONGUE_H, TONGUE_GAP = 1.0, 1.5, 0.25

# Hinge and clip, both on filament pins
PIN_OUT, KNUCKLE_R = 3.1, 2.8
PIN_HOLE, PIN_GRIP, PIN_D, PIN_LENGTH = 2.15, 1.9, 1.75, 27.0
SIDE_GAP, SKIN = 0.3, 1.2
HINGE_XS = (32.0, LENGTH - 32.0)
KNUCKLE_BASE, KNUCKLE_LID = 7.0, 14.0
CLIP_W, LUG_W = 18.0, 5.0
CLIP_Z = RIM + 4.2
CATCH_Z = 9.5                   # the flat under the base's catch
CATCH_OUT, HOOK_BITE = 2.1, 0.8

MIN = bd.Align.MIN
MID = bd.Align.CENTER
CORNERED = (MIN, MIN, MIN)
FRONT, BACK = -WALL, WIDTH + WALL


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos(x0, y0, z0) * bd.Box(x1 - x0, y1 - y0, z1 - z0, align=CORNERED)


def slab(grow, z0, z1):
    """The interior's rounded outline grown by `grow`, from z0 to z1."""
    outline = bd.Pos(LENGTH / 2, WIDTH / 2) * bd.RectangleRounded(
        LENGTH + 2 * grow, WIDTH + 2 * grow, CORNER - WALL + grow)
    return bd.Pos(0, 0, z0) * bd.extrude(outline, z1 - z0)


def along_x(points, x0, x1):
    """A closed (y, z) profile extruded from x0 to x1."""
    wire = bd.Polyline(*[(x0, y, z) for y, z in points], close=True)
    return bd.extrude(bd.make_face(wire), x1 - x0, dir=(1, 0, 0))


def rod(y, z, d, x0, x1):
    return bd.Pos(x0, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(d / 2, x1 - x0, align=(MID, MID, MIN))


def knuckle(side, z, x0, x1, brace):
    """A pin's boss on the front (-1) or back (+1) wall, braced to it at 45 degrees below (-1) or above (+1)."""
    wall = BACK if side > 0 else FRONT
    k = KNUCKLE_R / 2 ** 0.5
    reach = PIN_OUT + k
    profile = [(-0.8, z), (PIN_OUT, z), (reach, z + brace * k), (0, z + brace * (k + reach)),
               (-0.8, z + brace * (k + reach))]
    boss = along_x([(wall + side * out, h) for out, h in profile], x0, x1)
    return boss + rod(wall + side * PIN_OUT, z, 2 * KNUCKLE_R, x0, x1)


def hinge_spans(x):
    """(base, lid, base) x spans of one hinge about x."""
    a = x - KNUCKLE_LID / 2 - SIDE_GAP
    b = x + KNUCKLE_LID / 2 + SIDE_GAP
    return (a - KNUCKLE_BASE, a), (a + SIDE_GAP, b - SIDE_GAP), (b, b + KNUCKLE_BASE)


def pin_bore(y, z, start, end):
    """A pin's hole from the open end `start`, loose, then tight in the last boss, stopping in it short of `end`."""
    way = 1 if end > start else -1
    grip = end - way * 5.0
    stop = end - way * SKIN
    lo, hi = sorted((start - way, grip))
    a, b = sorted((grip - way * 0.1, stop))
    return rod(y, z, PIN_HOLE, lo, hi) + rod(y, z, PIN_GRIP, a, b)


def hinge_ends():
    """Each hinge's pin goes in from the case's nearer side: (open end x, blind end x)."""
    left, right = (hinge_spans(x) for x in HINGE_XS)
    return (left[0][0], left[2][1]), (right[2][1], right[0][0])


def pockets():
    """The four vials, front row then back: (name, x of its base, way its cap points, y, seat length, pocket d,
    floor z)."""
    lantus = (LANTUS_SEAT, LANTUS_POCKET, FLOOR + LANTUS_LIFT)
    humalog = (HUMALOG_SEAT, HUMALOG_POCKET, FLOOR)
    second_left = ROWS + LANTUS_POCKET + WEB
    second_right = ROWS + HUMALOG_POCKET + WEB
    return [
        ("LANTUS", 0, 1, ROWS + LANTUS_POCKET / 2, *lantus),
        ("HUMALOG", LENGTH, -1, ROWS + HUMALOG_POCKET / 2, *humalog),
        ("HUMALOG", BACK_INSET, 1, second_left + HUMALOG_POCKET / 2, *humalog),
        ("LANTUS", LENGTH - BACK_INSET, -1, second_right + LANTUS_POCKET / 2, *lantus),
    ]


def base_body():
    shell = slab(WALL, 0, RIM)
    shell = bd.chamfer(shell.faces().sort_by(bd.Axis.Z)[0].edges(), EDGE)
    body = shell - slab(0, FLOOR, RIM + 1)
    body += slab(TONGUE, RIM - 1, RIM + TONGUE_H) - slab(0, RIM - 2, RIM + 3)
    body += box(-0.5, LENGTH + 0.5, BAY_WIDTH, ROWS, FLOOR - 0.5, RIM)
    body += box(-1, LENGTH + 1, ROWS - 0.5, WIDTH + 1, FLOOR - 0.5, BLOCK_TOP) & slab(0.5, FLOOR - 0.5, BLOCK_TOP)

    # The well the caps reach into: each row's runs between its own two stops, and they meet in the middle.
    front_a, front_b, back_a, back_b = (x + way * (seat + STOP) for _, x, way, _, seat, _, _ in pockets())
    left_web, right_web = ROWS + LANTUS_POCKET, ROWS + HUMALOG_POCKET
    top = BLOCK_TOP + 1
    body -= box(front_a, front_b, ROWS, right_web, FLOOR, top)
    body -= box(back_a, back_b, left_web + WEB, WIDTH, FLOOR, top)
    body -= box(max(front_a, back_a), min(front_b, back_b), left_web - 0.1, right_web + WEB + 0.1, FLOOR, top)

    for name, x, way, y, seat, d, floor in pockets():
        x0, x1 = sorted((x, x + way * seat))
        axis = floor + d / 2
        body -= rod(y, axis, d, x0, x1)
        body -= box(x0, x1, y - d / 2, y + d / 2, axis, top)
        n0, n1 = sorted((x + way * (seat - 0.1), x + way * (seat + STOP + 0.1)))
        body -= box(n0, n1, y - CAP_NOTCH / 2, y + CAP_NOTCH / 2, FLOOR, top)
        body -= box(n0, n1, y - d / 2, y + d / 2, STOP_TOP, top)
        letters = bd.Text(name, font_size=LETTERS[name], align=(MID, MID))
        # Off the pocket's lowest line, where a letter's corner on it would leave the mesh pinched
        body -= bd.Pos(x + way * seat / 2, y + 0.23, floor - 0.6) * bd.extrude(letters, 3)

    for spans, (start, end) in zip(map(hinge_spans, HINGE_XS), hinge_ends()):
        for span in (spans[0], spans[2]):
            body += knuckle(1, RIM, *span, brace=-1)
        body -= pin_bore(BACK + PIN_OUT, RIM, start, end)

    slope = CATCH_OUT - 1.0
    catch = [(-0.5, CATCH_Z - slope), (0, CATCH_Z - slope), (slope, CATCH_Z), (CATCH_OUT, CATCH_Z),
             (CATCH_OUT, CATCH_Z + 1.2), (0, CATCH_Z + 4.8), (-0.5, CATCH_Z + 4.8)]
    half = CLIP_W / 2 + 1
    body += along_x([(FRONT - out, z) for out, z in catch], LENGTH / 2 - half, LENGTH / 2 + half)
    body.label, body.color = "base", "#2f5fa8"
    return body


def clip_span():
    return LENGTH / 2 - CLIP_W / 2, LENGTH / 2 + CLIP_W / 2


def lid_body():
    shell = slab(WALL, RIM, TOP)
    shell = bd.chamfer(shell.faces().sort_by(bd.Axis.Z)[-1].edges(), EDGE)
    body = shell - slab(0, RIM - 1, CEILING)
    body -= slab(TONGUE + TONGUE_GAP, RIM - 1, RIM + TONGUE_H + 0.3)
    # Keeps syringes and pads on their side, down to just over the base's web
    body += box(-0.2, LENGTH + 0.2, BAY_WIDTH, ROWS, RIM + 2.2, CEILING + 0.5)
    body += box(1.2, LENGTH - 1.2, BAY_WIDTH, ROWS, RIM + 0.4, RIM + 2.3)
    # The thinner vials are held down by ribs, the thicker ones by the lid itself
    for name, x, way, y, seat, d, floor in pockets():
        gap = CEILING - (floor + d)
        if gap > 0.6:
            for along in (0.25, 0.75):
                at = x + way * seat * along
                body += box(at - 1, at + 1, y - 8, y + 8, floor + d - 0.2, CEILING + 0.5)

    for spans, (start, end) in zip(map(hinge_spans, HINGE_XS), hinge_ends()):
        body += knuckle(1, RIM, *spans[1], brace=1)
        body -= rod(BACK + PIN_OUT, RIM, PIN_HOLE, spans[1][0] - 1, spans[1][1] + 1)

    x0, x1 = clip_span()
    lugs = [(x0 - SIDE_GAP - LUG_W, x0 - SIDE_GAP), (x1 + SIDE_GAP, x1 + SIDE_GAP + LUG_W)]
    for span in lugs:
        body += knuckle(-1, CLIP_Z, *span, brace=1) & box(0, LENGTH, FRONT - 20, 0, RIM, TOP)
    body -= pin_bore(FRONT - PIN_OUT, CLIP_Z, lugs[0][0], lugs[1][1])
    body.label, body.color = "lid", "#3f74c4"
    return body


def clip_body():
    """The spring clip: its head sits flat on the lid's wall and cannot turn, so its arm has to bend to let go."""
    top_of_hook = CATCH_Z - 0.2
    inner, thick = CATCH_OUT + 0.3, 1.5
    tip = CATCH_OUT - HOOK_BITE
    head_top, head_foot = TOP - 1.2, RIM + 0.5
    profile = [
        (0.15, head_top - 0.6), (0.75, head_top), (4.6, head_top), (5.4, head_top - 0.8),
        (5.4, head_foot + 1.8), (inner + thick, head_foot - 0.8),
        (inner + thick, top_of_hook - 1.0), (6.4, 5.4), (6.4, 4.0), (5.2, 4.0),
        (inner, 6.0), (tip, top_of_hook - 1.2), (tip, top_of_hook),
        (inner, top_of_hook), (inner, head_foot), (0.15, head_foot)]
    x0, x1 = clip_span()
    body = along_x([(FRONT - out, z) for out, z in profile], x0, x1)
    body -= rod(FRONT - PIN_OUT, CLIP_Z, PIN_HOLE, x0 - 1, x1 + 1)
    body.label, body.color = "clip", "#f2f2f2"
    return body


def pin_body(y, z, start, end, label):
    way = 1 if end > start else -1
    x0, x1 = sorted((end - way * (SKIN + 0.1), end - way * (SKIN + 0.1 + PIN_LENGTH)))
    pin = rod(y, z, PIN_D, x0, x1)
    pin.label, pin.color = label, "#d0d0d0"
    return pin


def vial_body(name):
    """A vial standing on its base: body, rounded shoulder, neck and crimped cap."""
    d, h = (LANTUS_D, LANTUS_H) if name == "LANTUS" else (HUMALOG_D, HUMALOG_H)
    r, neck, cap = d / 2, 6.5, CAP_D / 2
    shoulder, collar = h - 19.0, h - 12.5
    line = bd.Polyline((0, 0), (r - 1, 0), (r, 1), (r, shoulder))
    arc = bd.Spline((r, shoulder), (neck, collar), tangents=((0, 1), (-1, 0)))
    rest = bd.Polyline((neck, collar), (neck, h - 8), (cap, h - 8), (cap, h - 1), (cap - 1, h), (0, h), (0, 0))
    body = bd.revolve(bd.Plane.XZ * bd.make_face([*line.edges(), *arc.edges(), *rest.edges()]), bd.Axis.Z)
    body.label = name.lower()
    body.color = "#cfc4ea" if name == "LANTUS" else "#8e2036"
    return body


def contents():
    """What the case is for, as placed for a look and for the fit checks: not printed."""
    parts = []
    for i, (name, x, way, y, seat, d, floor) in enumerate(pockets(), 1):
        vial = vial_body(name)
        radius = (LANTUS_D if name == "LANTUS" else HUMALOG_D) / 2
        placed = bd.Pos(x + way * END_SLACK, y, floor + radius + 0.02) * bd.Rot(0, 90 * way, 0) * vial
        placed.label, placed.color = f"{name.lower()}_{i}", vial.color
        parts.append(placed)
    for i in range(6):
        layer, column = divmod(i, 3)
        y, z = BAY_WIDTH * (column + 0.5) / 3, FLOOR + 5.2 + layer * 9.4
        x = 14 if (column + layer) % 2 else LENGTH - 14
        way = 1 if x < LENGTH / 2 else -1

        def seg(d, a, b, *, y=y, z=z, x=x, way=way):
            return rod(y, z, d, *sorted((x + way * a, x + way * b)))
        syringe = seg(8, 0, 24) + seg(4.4, 23, 32) + seg(9.2, 31, 33.5) + seg(7.6, 33, 98) + seg(6, 97, 126)
        syringe.label, syringe.color = f"syringe_{i + 1}", "#f39a3d"
        parts.append(syringe)
    for i, x in enumerate((LENGTH / 2 - 27, LENGTH / 2 + 27), 1):
        pads = bd.Pos(x, BAY_WIDTH / 2, FLOOR + 20) * bd.Box(50, 50, 4, align=(MID, MID, MIN))
        pads.label, pads.color = f"alcohol_pads_{i}", "#ffffff"
        parts.append(pads)
    return parts


HINGE_AXIS = ((0, BACK + PIN_OUT, RIM), (-1, 0, 0))   # +angle lifts the lid


@model
def insulin_case():
    base, lid, clip = base_body(), lid_body(), clip_body()
    pins = [pin_body(BACK + PIN_OUT, RIM, *ends, f"hinge_pin_{i}") for i, ends in enumerate(hinge_ends(), 1)]
    x0, x1 = clip_span()
    clip_pin = pin_body(FRONT - PIN_OUT, CLIP_Z, x0 - SIDE_GAP - LUG_W, x1 + SIDE_GAP + LUG_W, "clip_pin")

    hinge = bd.RevoluteJoint("lid", base, axis=bd.Axis(*HINGE_AXIS), angular_range=(0, 180))
    bd.RigidJoint("lid", lid, hinge.location)
    hinge.connect_to(lid.joints["lid"], angle=0)
    for part, name in ((clip, "clip"), (clip_pin, "clip_pin")):
        bd.RigidJoint(name, lid, bd.Location())
        bd.RigidJoint(name, part, bd.Location())
        lid.joints[name].connect_to(part.joints[name])
    case = bd.Compound(children=[base, lid, clip, *pins, clip_pin,
                                 bd.Compound(children=contents(), label="contents")], label="insulin_case")
    mechanism_state(case, "closed", lid=0)
    mechanism_state(case, "open", lid=110)
    mechanism_state(case, "flat", lid=180)
    return configuration_sequence(case, "open_close", [(0, "closed"), (2, "open"), (4, "closed")])


def lid_as_printed():
    lid = bd.Pos(0, WIDTH, TOP) * bd.Rot(180, 0, 0) * lid_body()
    lid.label, lid.color = "lid", "#3f74c4"
    return lid


def clip_as_printed():
    clip = bd.Rot(0, -90, 0) * bd.Pos(-LENGTH / 2 + CLIP_W / 2, 0, 0) * clip_body()
    box_ = clip.bounding_box()
    clip = bd.Pos(-box_.min.X, -box_.min.Y, -box_.min.Z) * clip
    clip.label, clip.color = "clip", "#f2f2f2"
    return clip


@model
def print_base():
    return base_body()


@model
def print_lid():
    return lid_as_printed()


@model
def print_clip():
    return clip_as_printed()


@model
def print_plate():
    """Everything the case needs on one 256 x 256 bed. One color throughout: a slicer gives a second one its own
    filament, and a prime tower that lands on a part."""
    base = base_body()
    lid = bd.Pos(LENGTH, 2 * WIDTH + 14.7, 0) * bd.Rot(0, 0, 180) * lid_as_printed()   # its hinge faces away
    clip = bd.Pos(LENGTH + 12, 20, 0) * clip_as_printed()
    lid.label, clip.label = "lid", "clip"
    for part in (lid, clip):
        part.color = "#2f5fa8"
    return bd.Compound(children=[base, lid, clip], label="print_plate")


@model
def fit_gauge():
    """Print this first: rings a step under, at and over each pocket's size, and the notch a cap must pass."""
    rows = [[HUMALOG_POCKET - 1, HUMALOG_POCKET, HUMALOG_POCKET + 1],
            [LANTUS_POCKET - 1, LANTUS_POCKET, LANTUS_POCKET + 1, CAP_NOTCH]]
    gap, text, thick = 4.0, 7.0, 4.0
    width = max(sum(row) + gap * (len(row) + 1) for row in rows)
    height = sum(max(row) + gap + text for row in rows) + gap
    plate = bd.extrude(bd.Pos(width / 2, height / 2) * bd.RectangleRounded(width, height, 4), thick)
    y = gap
    for row in rows:
        pitch = (width - sum(row)) / (len(row) + 1)
        x = pitch
        for d in row:
            plate -= bd.Pos(x + d / 2, y + text + max(row) / 2) * bd.Cylinder(d / 2, 3 * thick)
            words = bd.Text(f"{d:g}", font_size=6.5, align=(MID, MID))
            low = y + text + max(row) / 2 - d / 2
            plate -= bd.Pos(x + d / 2, low - 3.8, thick - 0.6) * bd.extrude(words, 2)
            x += d + pitch
        y += max(row) + gap + text
    plate.label, plate.color = "fit_gauge", "#e8a33d"
    return plate


if __name__ == "__main__":
    insulin_case()
    print_base()
    print_lid()
    print_clip()
    print_plate()
    fit_gauge()
