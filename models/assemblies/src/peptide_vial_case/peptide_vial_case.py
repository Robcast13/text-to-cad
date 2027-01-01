"""A latching case for 120 3 mL vials, with a loose-bead desiccant chamber in the lid.

Units: millimetres. Assembly frame: +Z up, the base's floor on z=0, the hinges on -X and the
latches on +X. The vials stand in a 10 x 12 hex-packed rack that is one piece with the base. The
lid's top holds the desiccant beads in nine cells behind a slotted cover, which tucks under the
hinge-side wall and snaps in at the latch side. A lip gasket sits in the base's rim.

Cases stack: four feet press into the base's underside and drop into sockets in the lid below. They
are parts of their own because the base and the lid both print flat on the very faces that meet.

Each part's own model stands as it prints, with no supports. Every joint (two hinges, two latch
pivots, two latch catches) takes the same pin, so the case needs no hardware; M5 screws fit too.

Check: cad model dfm "$ID" --build-volume 256x256x256
"""
import math

from bd_materials import glass, metals, plastics
from bd_materials.processes import fdm

from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import build123d as bd

# What a person tunes: measure a vial, then set its diameter and height (cap included).
VIAL_D = model.param("vial_diameter", 17.0, min=14, max=24, unit="mm")
CLEAR_H = model.param("max_vial_height", 42.0, min=36, max=60, unit="mm")
FIT = model.param("pocket_clearance", 0.6, min=0.2, max=1.5, unit="mm")  # on the diameter
POCKET_DEPTH = model.param("pocket_depth", 20.0, min=12, max=24, unit="mm")
BEAD_DEPTH = model.param("bead_chamber_depth", 8.0, min=5, max=20, unit="mm")

COLS, ROWS = 10, 12
WEB = 1.6                       # plastic between two pockets at their closest
MARGIN = 1.0                    # from the outermost pocket to the cavity wall

FLOOR = 2.4
WALL = 3.0
EDGE = 1.5                      # chamfer on the outside bottom and top edges
CORNER = 8.0                    # the cavity's corner radius; every outline is offset from it

# The rim: cavity wall, inner land, gasket groove, outer land.
LAND_IN, GROOVE_W, LAND_OUT = 2.0, 3.2, 2.4
GROOVE_DEPTH = 3.0
RIM_STRAIGHT = 4.5              # above it the rim flares back to the wall at 45 degrees
RIM_Z = 29.0                    # the base's rim
RIM_GAP = 0.4                   # the lid's rim stands this far off it, held by the latches

COVER_T = 2.4
LID_TOP = 2.4
COVER_FIT = 0.3
LEDGE = 3.0                     # the cover rests on this, and on the ribs
RIB = 1.6
BEAD_SLOT = (1.6, 16.0)         # narrower than the smallest bead, 2 mm

PIN_D = 5.0
LUG_R = 5.5
LUG_W, MID_W, SIDE_GAP = 6.0, 18.0, 0.4
STACK = 2 * LUG_W + MID_W + 2 * SIDE_GAP
HOLE_LUG, HOLE_MID = 5.4, 5.5   # the pin presses in the lug by its head and turns in the middle
HARDWARE_Y = 62.0               # hinges and latches, either side of the middle
LATCH_DROP = 13.5               # from the latch's pivot to its catch
OVER_CENTER = 0.5               # the catch stands outboard of the pivot, so tension holds it shut
DETENT = 0.35

SNAP_Y, SNAP_L, SNAP_STRIP = 58.0, 50.0, 2.4
TONGUES_Y, TONGUE_W = (-62.0, 0.0, 62.0), 20.0

# A stacking foot: a peg pressed in the base, and a nose that drops in the socket of the lid below.
PEG_D, PEG_L, PEG_HOLE = 7.0, 8.0, 7.05
NOSE_D, NOSE_STRAIGHT, NOSE_CONE = 11.0, 1.6, 2.6
SOCKET_FIT = 0.3
FOOT_INSET = 5.6                # from the cavity wall to a foot's axis

# Derived.
POCKET_D = VIAL_D + FIT
PITCH = POCKET_D + WEB
ROW_PITCH = PITCH * math.sqrt(3) / 2
HX = (COLS - 1) / 2 * PITCH + PITCH / 4 + POCKET_D / 2 + MARGIN   # the cavity's half sizes
HY = (ROWS - 1) / 2 * ROW_PITCH + POCKET_D / 2 + MARGIN
RIM = LAND_IN + GROOVE_W + LAND_OUT                               # the rim's width outside the cavity
LID_RIM_Z = RIM_Z + RIM_GAP
COVER_Z = FLOOR + CLEAR_H                                         # the cover's face over the vials
SEAT_Z = COVER_Z + COVER_T                                        # its other face, on the ledge
TOP_Z = SEAT_Z + BEAD_DEPTH + LID_TOP
PIN_X = HX + RIM + LUG_R + 0.5
HINGE_Z = RIM_Z + RIM_GAP / 2
PIVOT_Z = LID_RIM_Z + LUG_R + 1.1
CATCH_X, CATCH_Z = PIN_X + OVER_CENTER, PIVOT_Z - LATCH_DROP
PIN_FLAT = 0.45                 # shaved off the pin so it prints lying down

SHELL, ACCENT, SEAL = "#dfe3e6", "#2f6fb5", "#1f6fd0"


def pocket_centres():
    """Every vial's axis, a row at a time; alternate rows step by half a pitch."""
    return [
        ((c - (COLS - 1) / 2) * PITCH + (PITCH / 4 if r % 2 else -PITCH / 4), (r - (ROWS - 1) / 2) * ROW_PITCH)
        for r in range(ROWS)
        for c in range(COLS)
    ]


def slab(offset, z0, z1):
    """The cavity's outline grown by `offset`, from z0 to z1."""
    outline = bd.RectangleRounded(2 * (HX + offset), 2 * (HY + offset), CORNER + offset)
    return bd.Pos(0, 0, z0) * bd.extrude(outline, z1 - z0)


def prism(points, y0, y1):
    """An outline of (x, z) points, run from y0 to y1."""
    face = bd.make_face(bd.Polyline(*[(x, 0, z) for x, z in points], close=True))
    return bd.Pos(0, y0, 0) * bd.extrude(face, y1 - y0, dir=(0, 1, 0))


def rod(x, z, radius, y0, y1):
    along_y = bd.Plane((x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return along_y * bd.Cylinder(radius, y1 - y0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def lug(side, x, z, flat_z, gusset, y0, y1):
    """A pin's lug on the wall at `side` (+1 or -1). `gusset` is the way the wall runs to that
    part's bed: -1 down for the base, +1 up for the lid. It reaches the wall at 45 degrees there and
    is level with flat_z on the other face."""
    k = LUG_R / math.sqrt(2)
    wall = HX + WALL - 0.5
    tangent = (x + k, z + gusset * k)
    foot = (wall, tangent[1] + gusset * (tangent[0] - wall))
    outline = [(x, flat_z), (wall, flat_z), foot, tangent]
    return prism([(side * px, pz) for px, pz in outline], y0, y1) + rod(side * x, z, LUG_R, y0, y1)


def outer_lugs(y):
    half = STACK / 2
    return ((y - half, y - half + LUG_W), (y + half - LUG_W, y + half))


def up_cylinder(radius, height):
    return bd.Cylinder(radius, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def up_cone(r0, r1, height):
    return bd.Cone(r0, r1, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def feet_centres():
    """Four feet, each at the end of a row that stops short of the wall, so its peg is in solid
    plastic between the vials: the outermost such row at each corner."""
    def at(side, row):
        return side * (HX - FOOT_INSET), (row - (ROWS - 1) / 2) * ROW_PITCH

    return [at(1, 0), at(1, ROWS - 2), at(-1, 1), at(-1, ROWS - 1)]


def socket():
    """The space a foot's nose drops into, from the lid's top face at z=0 down."""
    r = NOSE_D / 2 + SOCKET_FIT
    cone = NOSE_CONE + 0.7
    return bd.Rot(180, 0, 0) * (up_cylinder(r, NOSE_STRAIGHT) + bd.Pos(0, 0, NOSE_STRAIGHT) * up_cone(r, r - cone, cone))


def foot_body():
    """A foot as it prints, standing on its nose."""
    nose = NOSE_CONE + NOSE_STRAIGHT
    body = up_cone(NOSE_D / 2 - NOSE_CONE, NOSE_D / 2, NOSE_CONE)
    body += bd.Pos(0, 0, NOSE_CONE) * up_cylinder(NOSE_D / 2, NOSE_STRAIGHT)
    peg = up_cylinder(PEG_D / 2, PEG_L)
    peg = peg.chamfer(0.6, None, peg.faces().sort_by(bd.Axis.Z)[-1].edges())
    return body + bd.Pos(0, 0, nose) * peg


def rim_block(z_face, toward):
    """The rim's outside: straight, then flared back to the wall at 45 degrees."""
    flare = RIM - WALL
    z_far = z_face + toward * (RIM_STRAIGHT + flare)
    block = slab(RIM, min(z_face, z_far), max(z_face, z_far))
    edges = block.faces().sort_by(bd.Axis.Z)[0 if toward < 0 else -1].edges()
    return block.chamfer(flare - 0.001, None, edges)


def base_body():
    """The base, standing on its floor as it prints."""
    shell = slab(WALL, 0, RIM_Z)
    shell = shell.chamfer(EDGE, None, shell.faces().sort_by(bd.Axis.Z)[0].edges())
    body = shell + rim_block(RIM_Z, -1)
    for y in (-HARDWARE_Y, HARDWARE_Y):
        for y0, y1 in outer_lugs(y):
            body += lug(-1, PIN_X, HINGE_Z, RIM_Z, -1, y0, y1)
            body += lug(1, CATCH_X, CATCH_Z, CATCH_Z + LUG_R, -1, y0, y1)

    rack_top = FLOOR + POCKET_DEPTH
    lead = 0.4
    pocket = bd.Cylinder(POCKET_D / 2, POCKET_DEPTH + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    pocket += bd.Pos(0, 0, POCKET_DEPTH - lead) * bd.Cone(
        POCKET_D / 2, POCKET_D / 2 + lead + 0.1, lead + 0.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    groove = slab(LAND_IN + GROOVE_W, RIM_Z - GROOVE_DEPTH, RIM_Z + 1) - slab(LAND_IN, RIM_Z - GROOVE_DEPTH - 1, RIM_Z + 2)
    # The cavity over the rack comes out first, then the groove, the pockets and the pin holes.
    # The cavity and the groove stop at the rim; the hinge lugs stand above it, outside both.
    body -= slab(0, rack_top, RIM_Z + 1)
    body -= groove
    body -= [bd.Pos(x, y, FLOOR) * pocket for x, y in pocket_centres()]
    holes = []
    for y in (-HARDWARE_Y, HARDWARE_Y):
        holes.append(rod(-PIN_X, HINGE_Z, HOLE_LUG / 2, y - STACK, y + STACK))
        holes.append(rod(CATCH_X, CATCH_Z, HOLE_LUG / 2, y - STACK, y + STACK))
    # The peg holes end in a 45 degree cone, so they close over without support.
    peg = PEG_HOLE / 2
    peg_hole = up_cylinder(peg, PEG_L + 0.4) + bd.Pos(0, 0, PEG_L + 0.4) * up_cone(peg, 1.5, peg - 1.5)
    holes += [bd.Pos(x, y, 0) * peg_hole for x, y in feet_centres()]
    body -= holes
    return body


def tongue_outline(grow=0.0):
    """The cover's tongue as (out from the cover's edge, in from the seat): 45 degrees on the face
    that holds it, so the slot it sits in prints without support. `grow` is the slot's clearance."""
    reach, tip = 1.6, 0.9
    out = reach + grow
    slope = reach + tip + grow * math.sqrt(2)
    return [(-1.0, 0.0), (out, 0.0), (out, slope - out), (0.0, slope), (-1.0, slope)]


def snap_outline(grow=0.0):
    """The snap's bump, the same way: a lead-in on the seat's side, 45 degrees on the other."""
    reach = 1.2 + grow
    slope = 2.3 + grow * math.sqrt(2)
    foot = [(reach, 0.0)] if grow else [(reach - 0.8, 0.0), (reach, 0.8)]
    return [(-0.5, 0.0), *foot, (reach, slope - reach), (0.0, slope), (-0.5, slope)]


def on_cover_edge(side, outline):
    edge = HX - COVER_FIT
    return [(side * (edge + out), SEAT_Z - up) for out, up in outline]


def rib_lines(half):
    return (-half / 3, half / 3)


def lid_closed():
    """The lid where it stands on the closed case."""
    shell = slab(WALL, LID_RIM_Z, TOP_Z)
    shell = shell.chamfer(EDGE, None, shell.faces().sort_by(bd.Axis.Z)[-1].edges())
    body = shell + rim_block(LID_RIM_Z, 1)
    for y in (-HARDWARE_Y, HARDWARE_Y):
        body += lug(-1, PIN_X, HINGE_Z, LID_RIM_Z, 1, y - MID_W / 2, y + MID_W / 2)
        for y0, y1 in outer_lugs(y):
            body += lug(1, PIN_X, PIVOT_Z, PIVOT_Z - LUG_R, 1, y0, y1)
    body -= slab(0, LID_RIM_Z - 1, SEAT_Z)

    beads = slab(-LEDGE, SEAT_Z - 1, SEAT_Z + BEAD_DEPTH)
    mid = SEAT_Z + BEAD_DEPTH / 2
    beads -= [bd.Pos(x, 0, mid) * bd.Box(RIB, 2 * HY, BEAD_DEPTH + 4) for x in rib_lines(HX)]
    beads -= [bd.Pos(0, y, mid) * bd.Box(2 * HX, RIB, BEAD_DEPTH + 4) for y in rib_lines(HY)]
    # Each socket stands in a boss of its own, so it never opens into the beads.
    deep = NOSE_STRAIGHT + NOSE_CONE + 0.7 + 1.6
    beads -= [bd.Pos(x, y, TOP_Z - deep) * up_cylinder(NOSE_D / 2 + SOCKET_FIT + 1.8, deep) for x, y in feet_centres()]
    body -= beads
    body -= [bd.Pos(x, y, TOP_Z) * socket() for x, y in feet_centres()]

    side = 0.3
    cuts = [prism(on_cover_edge(-1, tongue_outline(0.3)), y - TONGUE_W / 2 - side, y + TONGUE_W / 2 + side)
            for y in TONGUES_Y]
    cuts += [prism(on_cover_edge(1, snap_outline(0.25)), y - 8 - side, y + 8 + side) for y in (-SNAP_Y, SNAP_Y)]
    for y in (-HARDWARE_Y, HARDWARE_Y):
        cuts.append(rod(-PIN_X, HINGE_Z, HOLE_MID / 2, y - STACK, y + STACK))
        cuts.append(rod(PIN_X, PIVOT_Z, HOLE_LUG / 2, y - STACK, y + STACK))
    return body - cuts


def pull_tab_rows():
    """The rows that end short at the latch side, where a tab has room between the vials."""
    short = [r for r in range(ROWS) if not r % 2]
    return [(r - (ROWS - 1) / 2) * ROW_PITCH for r in (short[1], short[-1])]


def cover_closed():
    """The desiccant cover where it stands in the closed lid."""
    hx, hy = HX - COVER_FIT, HY - COVER_FIT
    plate = bd.Pos(0, 0, COVER_Z) * bd.extrude(bd.RectangleRounded(2 * hx, 2 * hy, CORNER - COVER_FIT), COVER_T)
    for y in TONGUES_Y:
        plate += prism(on_cover_edge(-1, tongue_outline()), y - TONGUE_W / 2, y + TONGUE_W / 2)
    for y in (-SNAP_Y, SNAP_Y):
        plate += prism(on_cover_edge(1, snap_outline()), y - 8, y + 8)
    tab_x = HX - 7.0
    for y in pull_tab_rows():
        plate += bd.Pos(tab_x, y, COVER_Z - 3.5) * bd.Box(3.0, 12.0, 7.5)

    width, length = BEAD_SLOT
    mid = COVER_Z + COVER_T / 2
    slot = bd.extrude(bd.SlotOverall(length, width, rotation=90), COVER_T + 2, both=True)
    cells_x, cells_y = ([i * (half / 3 + RIB / 2 + half - LEDGE) / 2 for i in (-1, 0, 1)] for half in (HX, HY))
    plate -= [
        bd.Pos(cx + (i - 3.5) * 7.0, cy + j * 20.0, mid) * slot
        for cx in cells_x for cy in cells_y for i in range(8) for j in (-1, 0, 1)
    ]
    # The slot that frees each snap's strip to flex.
    flex = bd.extrude(bd.SlotOverall(SNAP_L, 1.6, rotation=90), COVER_T + 2, both=True)
    plate -= [bd.Pos(hx - SNAP_STRIP - 0.8, y, mid) * flex for y in (-SNAP_Y, SNAP_Y)]
    return plate


def clasp_closed():
    """One latch arm, centred on y=0, where it stands closed."""
    inner = CATCH_X + PIN_D / 2 + 0.5
    outer = inner + 3.0
    seat = CATCH_Z - PIN_D / 2
    lip = seat + DETENT
    under = seat - 3.2
    k = LUG_R / math.sqrt(2)
    shoulder = PIVOT_Z + 2 * k - (outer - PIN_X)     # where the barrel's 45 degree tangent meets the arm
    outline = [
        (PIN_X, PIVOT_Z), (PIN_X + k, PIVOT_Z + k), (outer, shoulder), (outer, lip - 1.5),
        (outer + 4.4, lip - 12.0), (outer + 1.6, lip - 13.0), (inner, under), (CATCH_X - 3.4, under),
        (CATCH_X - 3.4, lip - 0.6), (CATCH_X - 2.8, lip), (inner, lip), (inner, PIVOT_Z),
    ]
    half = MID_W / 2
    arm = prism(outline, -half, half)
    # Round where the load turns (inside the hook, under it) and where a thumb goes.
    for x, z, radius in ((inner, lip, 1.5), (inner, under, 1.5), (outer, lip - 1.5, 6.0),
                         (outer + 4.4, lip - 12.0, 1.2), (outer + 1.6, lip - 13.0, 1.2),
                         (CATCH_X - 3.4, under, 1.0)):
        near = [e for e in arm.edges().filter_by(bd.Axis.Y)
                if abs(e.center().X - x) < 1e-4 and abs(e.center().Z - z) < 1e-4]
        assert len(near) == 1
        arm = arm.fillet(radius, near)
    arm += rod(PIN_X, PIVOT_Z, LUG_R, -half, half)
    pocket = PIN_D / 2 + 0.2
    return arm - [rod(PIN_X, PIVOT_Z, HOLE_MID / 2, -half - 1, half + 1),
                  rod(CATCH_X, seat + pocket, pocket, -half - 1, half + 1)]


def pin_body():
    """A joint's pin, lying on its flat as it prints, along Y with its head at -Y."""
    z = PIN_D / 2 - PIN_FLAT
    half = STACK / 2
    shaft = rod(0, z, PIN_D / 2, -half - 1, half)
    shaft = shaft.chamfer(0.6, None, shaft.faces().sort_by(bd.Axis.Y)[-1].edges())
    body = shaft + rod(0, z, HOLE_LUG / 2 - 0.025, -half - 1, -half + LUG_W - 1) + rod(0, z, 4.2, -half - 2.4, -half)
    return body - bd.Pos(0, 0, -10) * bd.Box(40, 2 * STACK, 20)


def gasket_free():
    """The printed gasket, free: a bead that fills the groove, and a thin lip leaning outward that
    the lid folds down. The lip, not the bead, makes the seal, so two latches can close it."""
    bottom = RIM_Z - GROOVE_DEPTH
    bead = slab(LAND_IN + GROOVE_W - 0.15, bottom, bottom + 2.4) - slab(LAND_IN + 0.15, bottom - 1, bottom + 4)

    def ring(offset, z):
        outline = bd.RectangleRounded(2 * (HX + offset), 2 * (HY + offset), CORNER + offset)
        return bd.Pos(0, 0, z) * outline

    low, high, thick = bottom + 2.2, RIM_Z + 1.2, 1.05
    start = LAND_IN + 0.25
    lean = high - low
    lip = (bd.loft([ring(start + thick, low), ring(start + thick + lean * 0.75, high)], ruled=True)
           - bd.loft([ring(start, low), ring(start + lean * 0.75, high)], ruled=True))
    return bead + lip


def finish(part, label, colour, material, on_bed=True):
    assert not on_bed or abs(part.bounding_box().min.Z) < 1e-3, f"{label} does not stand on the bed"
    part.label = label
    part.material = material
    part.color = colour
    return part


def petg():
    return plastics.petg(process=fdm(layer_height_mm=0.2))


# A part stands as it prints; the assembly puts it back with the inverse.
def flip_to_bed():
    return bd.Pos(0, 0, TOP_Z) * bd.Rot(180, 0, 0)


def cover_to_bed():
    return bd.Pos(0, 0, SEAT_Z) * bd.Rot(180, 0, 0)


def clasp_to_bed():
    return bd.Rot(-90, 0, 0) * bd.Pos(-PIN_X, -MID_W / 2, -CATCH_Z)


def gasket_to_bed():
    return bd.Pos(0, 0, GROOVE_DEPTH - RIM_Z)


@model
def base():
    """120 pockets in one piece with the box."""
    body = base_body()
    assert len(body.solids()) == 1
    bores = [f for f in body.faces().filter_by(bd.GeomType.CYLINDER) if abs((f.radius or 0) - POCKET_D / 2) < 1e-6]
    assert len(bores) == COLS * ROWS == 120, f"{len(bores)} pockets"
    return finish(body, "base", SHELL, petg())


@model
def lid():
    body = flip_to_bed() * lid_closed()
    assert len(body.solids()) == 1
    return finish(body, "lid", SHELL, petg())


@model
def desiccant_cover():
    body = cover_to_bed() * cover_closed()
    assert len(body.solids()) == 1
    return finish(body, "desiccant_cover", ACCENT, petg())


@model
def clasp():
    """Print two."""
    return finish(clasp_to_bed() * clasp_closed(), "clasp", ACCENT, petg())


@model
def pin():
    """Print six."""
    return finish(pin_body(), "pin", ACCENT, petg())


@model
def foot():
    """Print four, for a case that stacks or stands clear of a freezer shelf."""
    return finish(foot_body(), "foot", ACCENT, petg())


@model
def small_parts():
    """The two clasps, six pins and four feet on one plate."""
    one_clasp, one_pin = clasp(), pin()
    plate = [placed(one_clasp, bd.Pos(i * 24, 0, 0), f"clasp_{i + 1}") for i in range(2)]
    plate += [placed(one_pin, bd.Pos(-10 + i * 13, -45, 0), f"pin_{i + 1}") for i in range(6)]
    one_foot = foot()
    plate += [placed(one_foot, bd.Pos(-8 + i * 18, 42, 0), f"foot_{i + 1}") for i in range(4)]
    return bd.Compound(children=plate, label="small_parts")


@model
def gasket():
    """Print one in TPU, or press 4 mm soft silicone foam cord in the groove instead."""
    return finish(gasket_to_bed() * gasket_free(), "gasket", SEAL, plastics.tpu(process=fdm(layer_height_mm=0.2)))


@model
def vial():
    """A 3 mL vial to check and picture the case with: 38.1 mm over its flip cap. Not printed."""
    r, neck = VIAL_D / 2, 13.0 / 2
    glass_body = bd.Cylinder(r, 27, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    glass_body += bd.Pos(0, 0, 27) * bd.Cone(r, neck - 1, 4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    finish(glass_body, "glass", "#cfe3ea", glass.borosilicate())
    cap = bd.Pos(0, 0, 31) * bd.Cylinder(neck, 7.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    finish(cap, "cap", "#3c7fc4", metals.aluminum(), on_bed=False)
    cap.color = "#3c7fc4"
    return bd.Compound(children=[glass_body, cap], label="vial")


def placed(handle, location, label):
    part = location * handle.shape
    part.label = label
    return part


def case_parts():
    bottom = placed(base(), bd.Location(), "base")
    top = placed(lid(), flip_to_bed().inverse(), "lid")
    cover = placed(desiccant_cover(), cover_to_bed().inverse(), "desiccant_cover")
    seal = placed(gasket(), gasket_to_bed().inverse(), "gasket")
    lift = PIN_D / 2 - PIN_FLAT                       # the pin's axis over the bed
    one_pin, one_clasp = pin(), clasp()

    down = (0, -1, 0)                                 # a positive angle opens
    hinge = bd.RevoluteJoint("lid", bottom, axis=bd.Axis((-PIN_X, 0, HINGE_Z), down), angular_range=(0, 180))
    bd.RigidJoint("lid", top, hinge.location)
    hinge.connect_to(top.joints["lid"], angle=0)

    def ride(part, name):
        """`part` moves with the lid."""
        bd.RigidJoint(name, top, bd.Location()).connect_to(bd.RigidJoint(name, part, bd.Location()))

    ride(cover, "cover_seat")
    parts = [bottom, top, cover, seal]
    one_foot = foot()
    for i, (x, y) in enumerate(feet_centres()):
        parts.append(placed(one_foot, bd.Pos(x, y, -NOSE_CONE - NOSE_STRAIGHT), f"foot_{i + 1}"))
    for name, y in (("left", -HARDWARE_Y), ("right", HARDWARE_Y)):
        for where, x, z in (("hinge", -PIN_X, HINGE_Z), ("catch", CATCH_X, CATCH_Z), ("latch", PIN_X, PIVOT_Z)):
            # The catch's flat faces the box, clear of the clasp's seat.
            turn = bd.Rot(0, 90, 0) if where == "catch" else bd.Location()
            part = placed(one_pin, bd.Pos(x, y, z) * turn * bd.Pos(0, 0, -lift), f"{where}_pin_{name}")
            if where == "latch":
                ride(part, f"latch_pin_{name}")
            parts.append(part)
        arm = placed(one_clasp, bd.Pos(0, y, 0) * clasp_to_bed().inverse(), f"clasp_{name}")
        swing = bd.RevoluteJoint(f"latch_{name}", top, axis=bd.Axis((PIN_X, y, PIVOT_Z), down), angular_range=(0, 120))
        bd.RigidJoint(f"latch_{name}", arm, swing.location)
        swing.connect_to(arm.joints[f"latch_{name}"], angle=0)
        parts.append(arm)
    return parts


def with_motion(assembly):
    mechanism_state(assembly, "closed", lid=0, latch_left=0, latch_right=0)
    mechanism_state(assembly, "unlatched", lid=0, latch_left=75, latch_right=75)
    mechanism_state(assembly, "open", lid=110, latch_left=75, latch_right=75)
    mechanism_state(assembly, "flat", lid=180, latch_left=75, latch_right=75)
    return configuration_sequence(
        assembly, "open_and_close",
        [(0, "closed"), (0.8, "unlatched"), (2.6, "flat"), (4.0, "flat"), (5.8, "unlatched"), (6.6, "closed")])


@model
def peptide_vial_case():
    """The case, empty."""
    return with_motion(bd.Compound(children=case_parts(), label="peptide_vial_case"))


@model
def peptide_vial_case_loaded():
    """The case with its 120 vials."""
    one = vial()
    vials = [placed(one, bd.Pos(x, y, FLOOR), f"vial_{i + 1:03d}") for i, (x, y) in enumerate(pocket_centres())]
    assert len(vials) == 120
    rack = bd.Compound(children=vials, label="vials")
    return with_motion(bd.Compound(children=[*case_parts(), rack], label="peptide_vial_case_loaded"))


@model
def peptide_vial_case_stacked():
    """Two cases, one standing on the other: the upper base rests on the lower lid."""
    case = peptide_vial_case()
    return bd.Compound(
        children=[placed(case, bd.Pos(0, 0, i * TOP_Z), name) for i, name in enumerate(("lower", "upper"))],
        label="peptide_vial_case_stacked")


if __name__ == "__main__":
    peptide_vial_case()
    peptide_vial_case_stacked()
    peptide_vial_case_loaded()
