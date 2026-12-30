"""A rugged flip-lid travel case: four 10 mL insulin vials lying flat, wrapped 1 mL syringes, alcohol pads.

Closed, the interior is one vial deep. The vials lie in two rows, a long (Lantus) and a short (Humalog) one
end to end in each, caps toward the middle. The rows run opposite ways, so a long pocket always sits beside a
short one and the pair is narrower than two short ones. Syringes fill a bay along the front, pads on top of them.

Every vial is locked in a cell of its own. A pair of springs behind its base pushes its shoulder into a collar,
half of it in the base and half in the lid; past the collar its cap has a walled cell, so no two caps can meet.
Press a cap down and the vial tips up out of its pocket.

Frame: the interior's front left corner is the origin at x = y = 0, the case stands on z = 0, the hinge is at the
back (+y) and the clips at the front. `out` below is the distance outward from a wall's outer face.

Prints in PETG, 0.2 mm layers, no supports: base upright, lid upside down, clips on their sides. Hardware is four
M3 x 30 screws, one through each hinge and each clip, cutting their own thread in the last boss.
Check: cad model dfm "$ID" --process printing --material petg --build-volume 256x256x260
"""

import build123d as bd

from cad import model
from cad.build123d import configuration_sequence, mechanism_state, memo

# What it carries. A vial's lengths run from the top of its cap or from its base.
LANTUS_D = model.param("lantus_diameter", 22.5, min=20, max=26, step=0.1, unit="mm")
HUMALOG_D = model.param("humalog_diameter", 26.0, min=22, max=28, step=0.1, unit="mm")
LANTUS_H = model.param("lantus_height", 69.85, min=60, max=75, step=0.05, unit="mm")     # 2 3/4 in
HUMALOG_H = model.param("humalog_height", 57.15, min=45, max=62, step=0.05, unit="mm")   # 2 1/4 in
BAY_LENGTH = model.param("syringe_bay_length", 154.0, min=135, max=175, step=0.5, unit="mm")
BAY_WIDTH = model.param("syringe_bay_width", 52.0, min=30, max=70, step=0.5, unit="mm")
VIAL_FIT = model.param("vial_clearance", 1.0, min=0.4, max=2, step=0.1, unit="mm")       # on the diameter
COLLAR_D = 19.0                 # passes a cap, stops a shoulder
CAP_D = 17.5
SHOULDER = {"LANTUS": 13.4, "HUMALOG": 12.9}   # the cap's top down to where the shoulder fills the collar

# The shell, and the armor outside it: a band round the joint, corners and ribs, all as far out as each other
WALL, FLOOR, WEB = 3.0, 3.0, 1.6
INNER_R, EDGE = 5.6, 1.6
ARMOR, BAND = 3.0, 4.0
CORNER_LENGTH, RIB = 14.0, 6.5
LANTUS_LIFT = 2.0               # raises the thinner vial, so its cap has room to be pressed too
LANTUS_POCKET, HUMALOG_POCKET = LANTUS_D + VIAL_FIT, HUMALOG_D + VIAL_FIT
DEPTH = max(HUMALOG_POCKET, LANTUS_POCKET + LANTUS_LIFT)
LID_DEPTH = 7.0
RIM = FLOOR + DEPTH - LID_DEPTH
CEILING = FLOOR + DEPTH
TOP = CEILING + 3.0
BLOCK_TOP = FLOOR + HUMALOG_POCKET / 2 + 0.5
LENGTH = BAY_LENGTH
ROWS = BAY_WIDTH + WEB          # y where the vial rows start
WIDTH = ROWS + LANTUS_POCKET + WEB + HUMALOG_POCKET
BACK_INSET = 3.2                # keeps the back row's pockets out of the case's rounded corners
COLLAR = 3.0
DIVIDER = 2.4
LID_GAP = 0.4                   # the lid's ribs over the base's block, and over the vials
LETTERS = {"LANTUS": 11.0, "HUMALOG": 8.6}   # font size: as long as each pocket takes

# The springs behind a vial: where its base rests, how far their tips reach free, and the room they bend in
REST, SPRING_REACH, SPRING_ROOM, SPRING_T = 2.7, 4.4, 4.6, 0.9

# The rim's tongue and the lid's groove for it
TONGUE, TONGUE_H, TONGUE_GAP = 1.2, 2.0, 0.25

# Hinges and clips, all on M3 x 30 screws
SCREW_LENGTH, SCREW_D, SCREW_HOLE, SCREW_TAP = 30.0, 3.0, 3.2, 2.6
KNUCKLE_R, SIDE_GAP = 4.0, 0.3
HINGE_OUT, CLIP_OUT = 6.0, 4.3
HINGE_XS = CLIP_XS = (34.0, LENGTH - 34.0)
KNUCKLE_BASE, KNUCKLE_LID = 8.0, 14.0
CLIP_W, LUG_W = 18.0, 6.0
CLIP_Z = RIM + KNUCKLE_R + 0.4
CATCH_Z = 10.0                  # the flat under the base's catch
CATCH_OUT, HOOK_BITE = 5.8, 1.1
GUARD_OUT = 6.5                 # the ribs either side of a clip

MIN = bd.Align.MIN
MID = bd.Align.CENTER
CORNERED = (MIN, MIN, MIN)
FRONT, BACK = -WALL, WIDTH + WALL


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos(x0, y0, z0) * bd.Box(x1 - x0, y1 - y0, z1 - z0, align=CORNERED)


def slab(grow, z0, z1):
    """The interior's rounded outline grown by `grow`, from z0 to z1."""
    outline = bd.Pos(LENGTH / 2, WIDTH / 2) * bd.RectangleRounded(
        LENGTH + 2 * grow, WIDTH + 2 * grow, INNER_R + grow)
    return bd.Pos(0, 0, z0) * bd.extrude(outline, z1 - z0)


def along_x(points, x0, x1):
    """A closed (y, z) profile extruded from x0 to x1."""
    wire = bd.Polyline(*[(x0, y, z) for y, z in points], close=True)
    return bd.extrude(bd.make_face(wire), x1 - x0, dir=(1, 0, 0))


def rod(y, z, d, x0, x1):
    return bd.Pos(x0, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(d / 2, x1 - x0, align=(MID, MID, MIN))


def knuckle(side, out, z, x0, x1, brace):
    """A screw's boss on the front (-1) or back (+1) wall, braced to it at 45 degrees below (-1) or above (+1)."""
    wall = BACK if side > 0 else FRONT
    k = KNUCKLE_R / 2 ** 0.5
    reach = out + k
    profile = [(-0.8, z), (out, z), (reach, z + brace * k), (0, z + brace * (k + reach)),
               (-0.8, z + brace * (k + reach))]
    boss = along_x([(wall + side * o, h) for o, h in profile], x0, x1)
    return boss + rod(wall + side * out, z, 2 * KNUCKLE_R, x0, x1)


def three_spans(x, middle, side):
    """The x spans of a screw's three bosses about x: a side one, the middle one, a side one."""
    a, b = x - middle / 2, x + middle / 2
    return (a - SIDE_GAP - side, a - SIDE_GAP), (a, b), (b + SIDE_GAP, b + SIDE_GAP + side)


def hinges():
    """Each hinge's (spans, the x its screw goes in at, the x it ends toward): in from the case's nearer end."""
    left, right = (three_spans(x, KNUCKLE_LID, KNUCKLE_BASE) for x in HINGE_XS)
    return [(left, left[0][0], left[2][1]), (right, right[2][1], right[0][0])]


def clips():
    """Each clip's, as `hinges`: its screw goes in from between the two clips, clear of the armor."""
    left, right = (three_spans(x, CLIP_W, LUG_W) for x in CLIP_XS)
    return [(left, left[2][1], left[0][0]), (right, right[0][0], right[2][1])]


def screw_bore(y, z, start, end, last):
    """A screw's hole: loose from `start` to the last boss, `last` long, and tight through that."""
    way = 1 if end > start else -1
    grip = end - way * last
    return (rod(y, z, SCREW_HOLE, *sorted((start - way, grip)))
            + rod(y, z, SCREW_TAP, *sorted((grip - way * 0.1, end + way))))


def armor(outer, clear):
    """What takes a fall, outside the wall of the half that ends at z = `outer`: a band round the joint, the
    corners and ribs. Its slopes are 45 degrees, to print as each half lies. `clear` is cut from it."""
    lo, hi = sorted((outer, RIM))
    away = 0 if outer < RIM else -1
    full = slab(WALL + ARMOR, lo, hi)
    full = bd.chamfer(full.faces().sort_by(bd.Axis.Z)[away].edges(), ARMOR + EDGE)   # carries on the shell's slope
    tall = BAND + ARMOR
    band = slab(WALL + ARMOR, *sorted((RIM, RIM - tall if outer < RIM else RIM + tall)))
    band = bd.chamfer(band.faces().sort_by(bd.Axis.Z)[away].edges(), ARMOR - 0.01)
    ends = [(-20, CORNER_LENGTH), (LENGTH - CORNER_LENGTH, LENGTH + 20)]
    sides = [(-20, CORNER_LENGTH), (WIDTH - CORNER_LENGTH, WIDTH + 20)]
    posts = [box(*xs, *ys, lo, hi) for xs in ends for ys in sides]
    for offset in (-1, 1):
        a, b = sorted((offset * 8.0, offset * (8.0 + RIB)))
        posts += [box(*xs, WIDTH / 2 + a, WIDTH / 2 + b, lo, hi) for xs in ends]
        posts += [box(LENGTH / 2 + a, LENGTH / 2 + b, -20, WIDTH + 20, lo, hi)]
    body = band + (full & bd.Compound(children=posts))
    body -= slab(WALL - 0.5, lo - 1, hi + 1)
    for cut in clear:
        body -= cut
    return body


def pockets():
    """The four vials, front row then back: (name, x of its end wall, way its cap points, y, x of its collar, x of
    the wall past its cap, pocket d, floor z)."""
    rows = [(("LANTUS", 0, 1, LANTUS_POCKET, 0), ("HUMALOG", LENGTH, -1, HUMALOG_POCKET, 0)),
            (("HUMALOG", BACK_INSET, 1, HUMALOG_POCKET, LANTUS_POCKET + WEB),
             ("LANTUS", LENGTH - BACK_INSET, -1, LANTUS_POCKET, HUMALOG_POCKET + WEB))]
    found = []
    for row in rows:
        heights = [LANTUS_H if vial[0] == "LANTUS" else HUMALOG_H for vial in row]
        middle = sum(x + way * (REST + h) for (_, x, way, _, _), h in zip(row, heights)) / 2
        for (name, x, way, d, start), h in zip(row, heights):
            floor = FLOOR + (LANTUS_LIFT if name == "LANTUS" else 0)
            found.append((name, x, way, ROWS + start + d / 2, x + way * (REST + h - SHOULDER[name]),
                          middle - way * DIVIDER / 2, d, floor))
    return found


def springs(x, way, y, d, reach):
    """The two leaves behind a vial, from the pocket's sides toward its middle, their tips `reach` off the end wall.
    Each starts at the floor by its side and rises from it at 45 degrees, so it prints in the air and bends freely."""
    length = min(d / 2 - 0.8, 11.7)
    pair = []
    for side in (-1, 1):
        plan = [(-0.6, 0), (-0.6, SPRING_T), (0, SPRING_T), (length, reach), (length, reach - SPRING_T), (0, 0)]
        wire = bd.Polyline(*[(x + way * r, y + side * (d / 2 - s), FLOOR - 0.5) for s, r in plan], close=True)
        leaf = bd.extrude(bd.make_face(wire), BLOCK_TOP - FLOOR + 0.5, dir=(0, 0, 1))
        under = [(y + side * (d / 2 - s), FLOOR + h) for s, h in
                 ((0, 0), (length + 1, length + 1), (length + 1, -2), (0, -2))]
        pair.append(leaf - along_x(under, *sorted((x - way, x + way * (reach + 1)))))
    return pair


@memo
def base_without_springs():
    shell = slab(WALL, 0, RIM)
    shell = bd.chamfer(shell.faces().sort_by(bd.Axis.Z)[0].edges(), EDGE)
    clear = [rod(BACK + HINGE_OUT, RIM, 2 * KNUCKLE_R + 0.8, a - SIDE_GAP, b + SIDE_GAP)
             for (_, (a, b), _), _, _ in hinges()]
    clear += [box(first[0], last[1], FRONT - 20, FRONT, -1, RIM + 1) for (first, _, last), _, _ in clips()]
    body = shell + armor(0, clear) - slab(0, FLOOR, RIM + 1)
    body += slab(TONGUE, RIM - 1, RIM + TONGUE_H) - slab(0, RIM - 2, RIM + 3)
    body += box(-0.5, LENGTH + 0.5, BAY_WIDTH, ROWS, FLOOR - 0.5, RIM)
    body += box(-1, LENGTH + 1, ROWS - 0.5, WIDTH + 1, FLOOR - 0.5, BLOCK_TOP) & slab(0.5, FLOOR - 0.5, BLOCK_TOP)

    top = BLOCK_TOP + 1
    for name, x, way, y, collar, end, d, floor in pockets():
        axis = floor + d / 2

        def cut(a, b, width, low, *, y=y):
            return box(*sorted((a, b)), y - width / 2, y + width / 2, low, top)
        body -= cut(x, x + way * SPRING_ROOM, d, FLOOR)
        for start, stop, bore, middle in (
                (x + way * (SPRING_ROOM - 0.1), collar, d, axis),
                (collar - way * 0.1, collar + way * (COLLAR + 0.1), COLLAR_D, axis - VIAL_FIT / 2)):
            body -= rod(y, middle, bore, *sorted((start, stop))) + cut(start, stop, bore, middle)
        body -= cut(collar + way * COLLAR, end, d, FLOOR)
        letters = bd.Text(name, font_size=LETTERS[name], align=(MID, MID))
        # Off the pocket's lowest line, where a letter's corner on it would leave the mesh pinched
        body -= bd.Pos((x + way * SPRING_ROOM + collar) / 2, y + 0.23, floor - 0.6) * bd.extrude(letters, 3)
    for (first, _, last), start, end in hinges():
        for span in (first, last):
            body += knuckle(1, HINGE_OUT, RIM, *span, brace=-1)
        body -= screw_bore(BACK + HINGE_OUT, RIM, start, end, KNUCKLE_BASE)

    slope = CATCH_OUT - 1.3
    catch = [(-0.5, CATCH_Z - slope), (0, CATCH_Z - slope), (slope, CATCH_Z), (CATCH_OUT, CATCH_Z),
             (CATCH_OUT, CATCH_Z + 1.2), (0, CATCH_Z + 7.0), (-0.5, CATCH_Z + 7.0)]
    guard = [(-0.5, 5.0), (0, 5.0), (GUARD_OUT, 5.0 + GUARD_OUT), (GUARD_OUT, RIM), (-0.5, RIM)]
    for (first, middle, last), _, _ in clips():
        body += along_x([(FRONT - out, z) for out, z in catch], first[1] - 0.5, last[0] + 0.5)
        for span in (first, last):
            body += along_x([(FRONT - out, z) for out, z in guard], *span)
    return body


@memo
def base_body(loaded=False):
    """The base as printed, or with its springs bent as the vials bend them."""
    body = base_without_springs()
    for name, x, way, y, collar, end, d, floor in pockets():
        for leaf in springs(x, way, y, d, REST - 0.03 if loaded else SPRING_REACH):
            body += leaf
    body.label, body.color = "base", "#2f5fa8"
    return body


@memo
def lid_body():
    shell = slab(WALL, RIM, TOP)
    shell = bd.chamfer(shell.faces().sort_by(bd.Axis.Z)[-1].edges(), EDGE)
    clear = [rod(BACK + HINGE_OUT, RIM, 2 * KNUCKLE_R + 0.8, a - SIDE_GAP, b + SIDE_GAP)
             for (first, _, last), _, _ in hinges() for a, b in (first, last)]
    (left, _, _), (right, _, _) = clips()
    clear.append(box(left[0][0], right[2][1], FRONT - 20, FRONT, RIM - 1, TOP + 1))
    body = shell + armor(TOP, clear) - slab(0, RIM - 1, CEILING)
    body -= slab(TONGUE + TONGUE_GAP, RIM - 1, RIM + TONGUE_H + 0.3)
    # Keeps syringes and pads on their side, down to just over the base's web
    body += box(-0.2, LENGTH + 0.2, BAY_WIDTH, ROWS, RIM + TONGUE_H + 0.5, CEILING + 0.5)
    body += box(1.4, LENGTH - 1.4, BAY_WIDTH, ROWS, RIM + 0.4, RIM + TONGUE_H + 0.6)
    low, high = BLOCK_TOP + LID_GAP, CEILING + 0.5
    for i, (name, x, way, y, collar, end, d, floor) in enumerate(pockets()):
        axis = floor + d / 2
        y0, y1 = (ROWS + 0.6, y + d / 2 + WEB) if i < 2 else (y - d / 2 - WEB, WIDTH - 0.6)
        # The collar's upper half, past the base's so that it never pushes a vial back. A vial lies on its pocket's
        # floor, so its middle, and the collar's, is lower than the pocket's.
        middle = axis - VIAL_FIT / 2
        a, b = sorted((collar + way * 0.5, collar + way * COLLAR))
        body += box(a, b, y0, y1, low, high) - rod(y, middle, COLLAR_D, a - 1, b + 1)
        # Two saddles over its body
        for along in (0.32, 0.8):
            at = x + (collar - x) * along
            body += (box(at - 1, at + 1, y - 9, y + 9, axis, high)
                     - rod(y, axis - LID_GAP, d, at - 2, at + 2))
        if way > 0:      # The wall between this cap and the one it faces
            body += box(end + 0.1, end + DIVIDER - 0.1, y0, y1, low, high)

    for spans, _, _ in hinges():
        body += knuckle(1, HINGE_OUT, RIM, *spans[1], brace=1) & box(0, LENGTH, 0, BACK + 20, 0, TOP)
        body -= rod(BACK + HINGE_OUT, RIM, SCREW_HOLE, spans[1][0] - 1, spans[1][1] + 1)
    for (first, _, last), start, end in clips():
        for span in (first, last):
            body += knuckle(-1, CLIP_OUT, CLIP_Z, *span, brace=1) & box(0, LENGTH, FRONT - 20, 0, RIM, TOP)
        body -= screw_bore(FRONT - CLIP_OUT, CLIP_Z, start, end, LUG_W)
    body.label, body.color = "lid", "#3f74c4"
    return body


def clip_body(x=CLIP_XS[0]):
    """A spring clip: its head sits flat on the lid's wall and cannot turn, so its arm has to bend to let go. Its
    hook pulls in line with its screw, so a pull on the lid does not lever it open."""
    top_of_hook = CATCH_Z - 0.2
    inner, thick = CATCH_OUT + 0.3, 1.7
    tip, face = CATCH_OUT - HOOK_BITE, CLIP_OUT + KNUCKLE_R
    head_top, head_foot = TOP - 1.2, RIM + 1.4
    profile = [
        (0.15, head_top - 0.6), (0.75, head_top), (face - 0.8, head_top), (face, head_top - 0.8),
        (face, head_foot + 1.6), (inner + thick, head_foot + 0.6),
        (inner + thick, top_of_hook - 1.0), (9.4, 5.4), (9.4, 4.0), (8.2, 4.0),
        (inner, 6.6), (tip, top_of_hook - 1.2), (tip, top_of_hook),
        (inner, top_of_hook), (inner, head_foot), (0.15, head_foot)]
    body = along_x([(FRONT - out, z) for out, z in profile], x - CLIP_W / 2, x + CLIP_W / 2)
    body -= rod(FRONT - CLIP_OUT, CLIP_Z, SCREW_HOLE + 0.2, x - CLIP_W / 2 - 1, x + CLIP_W / 2 + 1)
    body.label, body.color = "clip", "#f2f2f2"
    return body


def screw_body(y, z, start, end, last, label):
    """An M3 screw in its hole, its thread drawn at its root where it cuts the last boss."""
    way = 1 if end > start else -1
    grip, tip = end - way * last, start + way * SCREW_LENGTH
    screw = (rod(y, z, 5.5, *sorted((start - way * 3.05, start - way * 0.05)))
             + rod(y, z, SCREW_D, *sorted((start - way, grip - way * 0.2)))
             + rod(y, z, SCREW_TAP - 0.1, *sorted((grip - way, tip))))
    screw.label, screw.color = label, "#9a9a9a"
    return screw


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
    for i, (name, x, way, y, collar, end, d, floor) in enumerate(pockets(), 1):
        vial = vial_body(name)
        radius = (LANTUS_D if name == "LANTUS" else HUMALOG_D) / 2
        placed = bd.Pos(x + way * REST, y, floor + radius + 0.02) * bd.Rot(0, 90 * way, 0) * vial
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


HINGE_AXIS = ((0, BACK + HINGE_OUT, RIM), (-1, 0, 0))   # +angle lifts the lid


@model
def insulin_case():
    base, lid = base_body(loaded=True), lid_body()
    fixed = [screw_body(BACK + HINGE_OUT, RIM, start, end, KNUCKLE_BASE, f"hinge_screw_{i}")
             for i, (_, start, end) in enumerate(hinges(), 1)]
    riding = []
    for i, (x, (_, start, end)) in enumerate(zip(CLIP_XS, clips()), 1):
        clip = clip_body(x)
        clip.label = f"clip_{i}"
        riding += [clip, screw_body(FRONT - CLIP_OUT, CLIP_Z, start, end, LUG_W, f"clip_screw_{i}")]

    hinge = bd.RevoluteJoint("lid", base, axis=bd.Axis(*HINGE_AXIS), angular_range=(0, 180))
    bd.RigidJoint("lid", lid, hinge.location)
    hinge.connect_to(lid.joints["lid"], angle=0)
    for part in riding:
        bd.RigidJoint(part.label, lid, bd.Location())
        bd.RigidJoint(part.label, part, bd.Location())
        lid.joints[part.label].connect_to(part.joints[part.label])
    case = bd.Compound(children=[base, lid, *riding, *fixed,
                                 bd.Compound(children=contents(), label="contents")], label="insulin_case")
    mechanism_state(case, "closed", lid=0)
    mechanism_state(case, "open", lid=110)
    mechanism_state(case, "flat", lid=180)
    return configuration_sequence(case, "open_close", [(0, "closed"), (2, "open"), (4, "closed")])


@model
def print_base():
    return base_body()


@model
def print_lid():
    lid = bd.Pos(0, WIDTH, TOP) * bd.Rot(180, 0, 0) * lid_body()
    lid.label, lid.color = "lid", "#3f74c4"
    return lid


@model
def print_clip():
    """One clip on its side, so that it bends along its layers: the case takes two."""
    clip = bd.Rot(0, -90, 0) * clip_body()
    box_ = clip.bounding_box()
    clip = bd.Pos(-box_.min.X, -box_.min.Y, -box_.min.Z) * clip
    clip.label, clip.color = "clip", "#f2f2f2"
    return clip


@model
def pocket_test():
    """Print this before the base: the pocket of one vial of each kind, as the base has them, on a thinner floor."""
    _, _, _, _, _, end, _, _ = pockets()[0]
    piece = base_body() & box(-WALL, end + DIVIDER, BAY_WIDTH, WIDTH + WALL, EDGE, BLOCK_TOP)
    piece = bd.Pos(0, 0, -EDGE) * piece
    piece.label, piece.color = "pocket_test", "#e8a33d"
    return piece


@model
def fit_gauge():
    """Print this first: rings a step under, at and over each pocket's size, and the collar a cap must pass."""
    rows = [[HUMALOG_POCKET - 1, HUMALOG_POCKET, HUMALOG_POCKET + 1],
            [LANTUS_POCKET - 1, LANTUS_POCKET, LANTUS_POCKET + 1, COLLAR_D]]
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
    pocket_test()
    fit_gauge()
