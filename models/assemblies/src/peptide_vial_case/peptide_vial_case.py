"""A latching case for 120 3 mL vials in two stacking inserts, with a desiccant cartridge in the lid.

Units: millimetres. Assembly frame: +Z up, the base's floor on z=0, the hinges on -X and the
latches on +X. The vials stand in two identical lift-out inserts of 60, hex packed 6 x 10. An insert
carries the next one on its end walls, clear of the vials: studs on its corners enter sockets under
the one above, and the base's floor has the same four studs. It fits either way round. Vents through
the inserts' ends carry the air down to the lower one.

The desiccant beads are in a cartridge that comes out of the lid: pull its two tabs and it swings off
the tongues on its hinge side. Out of the lid its slotted grille slides off along Y, to tip the old
beads out and pour new ones in. In the lid two fins stand in the grille's way, so it cannot open there.
A lip gasket sits in the base's rim.

Cases stack too: four feet press into the base's underside and drop into sockets in the lid below.
They are parts of their own because the base and the lid both print flat on the very faces that meet.

Each part's own model stands as it prints, with no supports. Every joint (two hinges, two latch
pivots, two latch catches) turns on an M3 x 30 screw with a lock nut: six of each.

Check: cad model dfm "$ID" --build-volume 220x220x220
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
SCREW_D = model.param("screw_diameter", 3.0, min=3, max=5, unit="mm")  # the hinge and latch screws
POCKET_DEPTH = model.param("pocket_depth", 20.0, min=12, max=24, unit="mm")
BEAD_DEPTH = model.param("bead_chamber_depth", 10.0, min=5, max=20, unit="mm")

COLS, ROWS, LAYERS = 6, 10, 2   # an insert's rack, and how many inserts the case holds
WEB = 1.6                       # plastic between two pockets at their closest
MARGIN = 1.2                    # from the outermost pocket to the insert's side

# An insert: the rack, and past each end of it a wall that carries the next insert. The space
# between is for fingertips, which hook under the wall's lip to lift it out.
INSERT_FIT = 0.6                # around the insert in the case
INSERT_FLOOR = 2.0
END = 15.0                      # from the last pocket to the insert's end
END_WALL = 3.0
LIP = 3.0
HEADROOM = 0.4                  # between the tallest vial and the insert above
POST_X, POST_W, POST_INSET = 53.0, 13.0, 6.3      # a corner post's centre and width, and its inset
STUD_D, STUD_H, STUD_TIP = 8.4, 2.5, 1.5          # on a post's top; its tip is a 45 degree chamfer
BOSS_H = 6.2                    # the same stud on the base's floor, tall enough to take a foot's peg
SOCKET_D, SOCKET_L = 9.2, 5.2   # under each post: straight, then closed by a 45 degree cone

FLOOR = 2.4
WALL = 3.0
EDGE = 2.5                      # chamfer on the outside bottom and top edges
CORNER = 8.0                    # the cavity's corner radius; every outline is offset from it

# The rim: cavity wall, inner land, gasket groove, outer land.
LAND_IN, GROOVE_W, LAND_OUT = 2.0, 3.2, 2.4
GROOVE_DEPTH = 3.0
RIM_STRAIGHT = 4.5              # above it the rim flares back to the wall at 45 degrees
RIM_Z = 66.0                    # the base's rim: low enough to reach the top insert, and to open flat
RIM_GAP = 0.4                   # the lid's rim stands this far off it, held by the latches

LID_TOP = 2.4
GRIP_W, GRIP_OUT, GRIP_T = 44.0, 7.0, 2.5     # the lip that opens the lid, out past the rim between the latches
LABEL = (69.0, 28.0, 0.6)       # a recess in the base's front for a 2 5/8 x 1 inch label

# The desiccant cartridge: a tray, and the slotted grille that slides over it in dovetail rails.
COVER_T = 2.4                   # the grille's space; the grille is GRILLE_T of it
GRILLE_T = 2.2
DOVETAIL = 1.6                  # how far a rail reaches over the grille's edge, at 45 degrees
SLIDE_FIT = 0.25
COVER_FIT = 0.3                 # between the cartridge and the lid, at the hinge side and behind it
SWING_FIT = 0.9                 # and at the latch side, whose corner swings out past the lid's wall
TRAY_FLOOR, TRAY_WALL, TRAY_SILL = 1.2, 2.0, 3.2              # the sill is the end the grille slides over
RIB = 1.6
BEAD_SLOT = (1.6, 14.0)         # narrower than the smallest bead, 2 mm
PULL = (3.0, 14.0, 7.0)         # a pull tab's thickness, width and drop below the grille
PULL_LIP = 1.2                  # the lip on its end, for a fingertip

LUG_R = 4.5
LUG_W, MID_W, SIDE_GAP = 4.5, 12.4, 0.4
STACK = 2 * LUG_W + MID_W + 2 * SIDE_GAP
HOLE_LUG, HOLE_MID = SCREW_D + 0.4, SCREW_D + 0.5   # the middle one turns on the screw
SCREW_L = 30.0                  # drawn at this; the joint is 22.2 mm wide, and a longer screw only stands out further
HARDWARE_Y = 62.0               # hinges and latches, either side of the middle
LATCH_DROP = 13.5               # from the latch's pivot to its catch
OVER_CENTER = 0.5               # the catch stands outboard of the pivot, so tension holds it shut
DETENT = 0.35

SNAP_Y, SNAP_L, SNAP_STRIP, SNAP_GAP = 50.0, 50.0, 1.2, 1.6   # a strip of the tray's wall, free to flex
TONGUES_Y, TONGUE_W = (-62.0, 0.0, 62.0), 20.0

# A foot: a peg pressed in the base, and a nose that drops in the socket of the lid below.
PEG_D, PEG_L, PEG_HOLE = 5.0, 5.5, 5.05
NOSE_D, NOSE_STRAIGHT, NOSE_CONE = 11.0, 1.6, 2.6
SOCKET_FIT = 0.3
BOSS_R = NOSE_D / 2 + SOCKET_FIT + 1.8      # around each socket, inside the lid

CELLS = (2, 3)                  # the tray's cells, across and along

# Derived.
POCKET_D = VIAL_D + FIT
PITCH = POCKET_D + WEB
ROW_PITCH = PITCH * math.sqrt(3) / 2
FIELD_X = (COLS - 1) / 2 * PITCH + PITCH / 4 + POCKET_D / 2       # the rack's half sizes
FIELD_Y = (ROWS - 1) / 2 * ROW_PITCH + POCKET_D / 2
HX = FIELD_X + MARGIN + INSERT_FIT                                # the cavity's half sizes
HY = FIELD_Y + END + INSERT_FIT
POST_Y = HY - INSERT_FIT - POST_INSET
INSERT_H = INSERT_FLOOR + CLEAR_H + HEADROOM                      # from one insert's floor to the next
RIM = LAND_IN + GROOVE_W + LAND_OUT                               # the rim's width outside the cavity
LID_RIM_Z = RIM_Z + RIM_GAP
COVER_Z = FLOOR + LAYERS * INSERT_H + STUD_H + 0.5                # the grille's face over the top insert
SEAT_Z = COVER_Z + COVER_T                                        # the beads' level, under the grille
BACK_Z = SEAT_Z + BEAD_DEPTH + TRAY_FLOOR                         # the cartridge's back, which it prints on
TOP_Z = BACK_Z + COVER_FIT + LID_TOP
TRAY_X = (-HX + COVER_FIT, HX - SWING_FIT)                        # the cartridge's sides: it fills the lid
TRAY_Y = POST_Y - BOSS_R - 0.6                                    # across, and ends short of the sockets
# The space for beads. On the latch side a wall, a gap and the snaps' strip stand outside it.
BEADS_X = (TRAY_X[0] + TRAY_WALL, TRAY_X[1] - SNAP_STRIP - SNAP_GAP - RIB)
BEADS_Y = (-TRAY_Y + TRAY_WALL, TRAY_Y - TRAY_SILL)
PIVOT_X = HX + RIM + LUG_R + 0.5
HINGE_Z = RIM_Z + RIM_GAP / 2
PIVOT_Z = LID_RIM_Z + LUG_R + 1.1
CATCH_X, CATCH_Z = PIVOT_X + OVER_CENTER, PIVOT_Z - LATCH_DROP
# The lid's far wall swings in an arc over the top insert: at the studs' height it has come this far in.
STUDS_UP, FAR_WALL = FLOOR + LAYERS * INSERT_H + STUD_H - HINGE_Z, PIVOT_X + HX
SWING_IN = FAR_WALL - math.sqrt(FAR_WALL ** 2 - STUDS_UP ** 2)
SHELL, ACCENT, SEAL, STEEL = "#dfe3e6", "#2f6fb5", "#1f6fd0", "#8d9399"


def pocket_centres():
    """An insert's vial axes, a row at a time; alternate rows step by half a pitch."""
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


def box(x, y, z):
    """A box from its (low, high) along each axis."""
    size = [b - a for a, b in (x, y, z)]
    return bd.Pos(*[(a + b) / 2 for a, b in (x, y, z)]) * bd.Box(*size)


def rod(x, z, radius, y0, y1):
    along_y = bd.Plane((x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return along_y * bd.Cylinder(radius, y1 - y0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def lug(side, x, z, flat_z, gusset, y0, y1):
    """A screw's lug on the wall at `side` (+1 or -1). `gusset` is the way the wall runs to that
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


def post_centres():
    """An insert's corner posts, the base's studs and the case's feet all stand on these."""
    return [(sx * POST_X, sy * POST_Y) for sx in (1, -1) for sy in (1, -1)]


def stud(height):
    r = STUD_D / 2
    return up_cylinder(r, height - STUD_TIP) + bd.Pos(0, 0, height - STUD_TIP) * up_cone(r, r - STUD_TIP, STUD_TIP)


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
            body += lug(-1, PIVOT_X, HINGE_Z, RIM_Z, -1, y0, y1)
            body += lug(1, CATCH_X, CATCH_Z, CATCH_Z + LUG_R, -1, y0, y1)

    groove = slab(LAND_IN + GROOVE_W, RIM_Z - GROOVE_DEPTH, RIM_Z + 1) - slab(LAND_IN, RIM_Z - GROOVE_DEPTH - 1, RIM_Z + 2)
    # The cavity and the groove stop at the rim; the hinge lugs stand above it, outside both.
    body -= slab(0, FLOOR, RIM_Z + 1)
    body -= groove
    front, (wide, tall, deep) = HX + WALL, LABEL
    low, high = EDGE + 8, EDGE + 8 + tall       # its top edge slopes, so nothing overhangs
    body -= prism([(front - deep, low), (front + 1, low), (front + 1, high + deep + 1), (front - deep, high)],
                  -wide / 2, wide / 2)
    for x, y in post_centres():
        body += bd.Pos(x, y, FLOOR - 0.5) * stud(BOSS_H + 0.5)
    holes = []
    for y in (-HARDWARE_Y, HARDWARE_Y):
        holes.append(rod(-PIVOT_X, HINGE_Z, HOLE_LUG / 2, y - STACK, y + STACK))
        holes.append(rod(CATCH_X, CATCH_Z, HOLE_LUG / 2, y - STACK, y + STACK))
    # The peg holes end in a 45 degree cone, so they close over without support.
    peg = PEG_HOLE / 2
    peg_hole = up_cylinder(peg, PEG_L + 0.4) + bd.Pos(0, 0, PEG_L + 0.4) * up_cone(peg, 1.0, peg - 1.0)
    holes += [bd.Pos(x, y, 0) * peg_hole for x, y in post_centres()]
    body -= holes
    return body


def insert_body():
    """An insert standing on its floor, as it prints."""
    hx, hy = HX - INSERT_FIT, HY - INSERT_FIT

    def outline(z0, z1):
        return slab(-INSERT_FIT, z0, z1)

    rack_end = FIELD_Y + MARGIN
    inner = hy - END_WALL
    block_h = INSERT_FLOOR + POCKET_DEPTH
    body = outline(0, INSERT_FLOOR)
    body += outline(0, block_h) & bd.Pos(0, 0, block_h / 2) * bd.Box(2 * hx, 2 * rack_end, block_h)
    # The posts stand inside the insert's outline and, corners included, inside the lid's swing.
    swept = bd.RectangleRounded(2 * (HX - SWING_IN - INSERT_FIT), 2 * HY, CORNER)
    upright = outline(0, INSERT_H) & bd.extrude(swept, INSERT_H)
    ends = []
    for side in (-1, 1):
        # The wall between the posts, with the lip on its inside leaning out at 45 degrees.
        wall = [(hy, 0), (hy, INSERT_H), (inner - LIP, INSERT_H), (inner - LIP, INSERT_H - 1.5), (inner, INSERT_H - 1.5 - LIP), (inner, 0)]
        face = bd.make_face(bd.Polyline(*[(0, side * y, z) for y, z in wall], close=True))
        ends.append(bd.Pos(-POST_X, 0, 0) * bd.extrude(face, 2 * POST_X, dir=(1, 0, 0)))
        for x in (-POST_X, POST_X):
            reach = hy - rack_end + 1.0                     # into the rack's block, which it joins
            ends.append(upright & bd.Pos(x, side * (hy - reach / 2), INSERT_H / 2) * bd.Box(POST_W, reach, INSERT_H))
    for part in ends:
        body += part
    for x, y in post_centres():
        body += bd.Pos(x, y, INSERT_H - 0.5) * stud(STUD_H + 0.5)

    lead = 0.4
    pocket = up_cylinder(POCKET_D / 2, INSERT_H)
    pocket += bd.Pos(0, 0, POCKET_DEPTH - lead) * up_cone(POCKET_D / 2, POCKET_D / 2 + lead + 0.1, lead + 0.1)
    body -= [bd.Pos(x, y, INSERT_FLOOR) * pocket for x, y in pocket_centres()]
    r = SOCKET_D / 2
    seat = up_cylinder(r, SOCKET_L) + bd.Pos(0, 0, SOCKET_L) * up_cone(r, 2.4, r - 2.4)
    vent = bd.extrude(bd.SlotOverall(24.0, 6.0), INSERT_FLOOR + 1, both=True)
    cuts = [bd.Pos(x, y, 0) * seat for x, y in post_centres()]
    cuts += [bd.Pos(x, side * (rack_end + inner) / 2, 0) * vent for side in (-1, 1) for x in (-29, 0, 29)]
    return body - cuts


def edge_outline(reach, tip, grow):
    """A ridge on the tray's side as (out from the side, up from the seat), 45 degrees on both faces
    so that it, and the slot it sits in, print without support. `grow` is the slot's clearance."""
    out = reach + grow
    half = tip / 2 + reach + grow * math.sqrt(2)
    return [(-0.6, -half), (0.0, -half), (out, out - half), (out, half - out), (0.0, half), (-0.6, half)]


def tongues(grow=0.0, side=0.0):
    """On the hinge side, which the cartridge swings about."""
    outline = [(TRAY_X[0] - out, SEAT_Z + up) for out, up in edge_outline(1.6, 0.9, grow)]
    return [prism(outline, y - TONGUE_W / 2 - side, y + TONGUE_W / 2 + side) for y in TONGUES_Y]


def snaps(grow=0.0, side=0.0):
    """On the latch side, in the middle of each strip: 0.9 mm into the lid's wall."""
    outline = [(TRAY_X[1] + out, SEAT_Z + up) for out, up in edge_outline(SWING_FIT + 0.9, 0.6, grow)]
    return [prism(outline, y - 8 - side, y + 8 + side) for y in (-SNAP_Y, SNAP_Y)]


def cells(low, high, count):
    """The bead cells between low and high as (centre, width): `count` of them, a rib apart."""
    width = (high - low - (count - 1) * RIB) / count
    return [(low + width / 2 + i * (width + RIB), width) for i in range(count)]


def lid_closed():
    """The lid where it stands on the closed case."""
    shell = slab(WALL, LID_RIM_Z, TOP_Z)
    shell = shell.chamfer(EDGE, None, shell.faces().sort_by(bd.Axis.Z)[-1].edges())
    body = shell + rim_block(LID_RIM_Z, 1)
    for y in (-HARDWARE_Y, HARDWARE_Y):
        body += lug(-1, PIVOT_X, HINGE_Z, LID_RIM_Z, 1, y - MID_W / 2, y + MID_W / 2)
        for y0, y1 in outer_lugs(y):
            body += lug(1, PIVOT_X, PIVOT_Z, PIVOT_Z - LUG_R, 1, y0, y1)
    # The lip a finger opens the lid by. Its upper face leans back to the wall at 45 degrees.
    wall, out, level = HX + WALL - 0.5, HX + RIM + GRIP_OUT, LID_RIM_Z + GRIP_T
    grip = prism([(wall, LID_RIM_Z), (out, LID_RIM_Z), (out, level), (wall, level + out - wall)], -GRIP_W / 2, GRIP_W / 2)
    ends = [e for e in grip.edges().filter_by(bd.Axis.Z) if e.center().X > out - 1e-4]
    assert len(ends) == 2
    body += grip.chamfer(2.0, None, ends)
    hollow = slab(0, LID_RIM_Z - 1, BACK_Z + COVER_FIT)
    # Each socket stands in a boss of its own, past the cartridge's ends.
    deep = NOSE_STRAIGHT + NOSE_CONE + 0.7 + 1.6
    hollow -= [bd.Pos(x, y, TOP_Z - deep) * up_cylinder(BOSS_R, deep) for x, y in post_centres()]
    # The fins that keep the grille shut.
    fin_y = (TRAY_Y + 0.4, HY + 1)
    fin_z = (COVER_Z + 0.3, TOP_Z)
    hollow -= [bd.Pos(x, sum(fin_y) / 2, sum(fin_z) / 2) * bd.Box(2.0, fin_y[1] - fin_y[0], fin_z[1] - fin_z[0])
               for x in (-30, 30)]
    body -= hollow
    body -= [bd.Pos(x, y, TOP_Z) * socket() for x, y in post_centres()]

    cuts = tongues(0.3, side=0.3) + snaps(0.25, side=0.3)
    for y in (-HARDWARE_Y, HARDWARE_Y):
        cuts.append(rod(-PIVOT_X, HINGE_Z, HOLE_MID / 2, y - STACK, y + STACK))
        cuts.append(rod(PIVOT_X, PIVOT_Z, HOLE_LUG / 2, y - STACK, y + STACK))
    return body - cuts


def pull_tab_rows():
    """The rows that end short at the latch side, where a tab has room between the vials."""
    short = [r for r in range(ROWS) if not r % 2]
    return [(r - (ROWS - 1) / 2) * ROW_PITCH for r in (short[1], short[-1])]


def dovetail(grow):
    """The space the grille slides in: under the rails, and out through the +Y end. The grille itself
    is the same outline at no clearance."""
    (x0, x1), y0 = BEADS_X, BEADS_Y[0]
    fit = SLIDE_FIT - grow
    narrow = bd.Pos(0, 0, COVER_Z) * bd.make_face(bd.Polyline(
        (x0 + fit + DOVETAIL, y0 + fit + DOVETAIL), (x1 - fit - DOVETAIL, y0 + fit + DOVETAIL),
        (x1 - fit - DOVETAIL, TRAY_Y + grow), (x0 + fit + DOVETAIL, TRAY_Y + grow), close=True))
    wide = bd.Pos(0, 0, COVER_Z + DOVETAIL) * bd.make_face(bd.Polyline(
        (x0 + fit, y0 + fit), (x1 - fit, y0 + fit), (x1 - fit, TRAY_Y + grow), (x0 + fit, TRAY_Y + grow), close=True))
    top = COVER_T if grow else GRILLE_T
    return (bd.loft([narrow, wide], ruled=True)
            + box((x0 + fit, x1 - fit), (y0 + fit, TRAY_Y + grow), (COVER_Z + DOVETAIL, COVER_Z + top)))


def detents(grow=0.0):
    """Two ridges on the tray's sill that the grille clicks over."""
    middle, sill, up = sum(BEADS_X) / 2, TRAY_Y - TRAY_SILL / 2 - 0.2, 0.8 + grow
    outline = [(sill - up, SEAT_Z), (sill + up, SEAT_Z), (sill, SEAT_Z - up)]
    face = bd.make_face(bd.Polyline(*[(0, y, z) for y, z in outline], close=True))
    half = 5 + grow
    return [bd.Pos(middle + x - half, 0, 0) * bd.extrude(face, 2 * half, dir=(1, 0, 0)) for x in (-40, 40)]


def tray_closed():
    """The cartridge's tray where it stands in the closed lid, its open side down."""
    outline = bd.RectangleRounded(TRAY_X[1] - TRAY_X[0], 2 * TRAY_Y, 3.0)
    body = bd.Pos(sum(TRAY_X) / 2, 0, COVER_Z) * bd.extrude(outline, BACK_Z - COVER_Z)
    body += tongues() + snaps()
    thick, wide, drop = PULL
    wall = BEADS_X[1] + RIB
    for y in pull_tab_rows():
        body += box((wall - thick, wall), (y - wide / 2, y + wide / 2), (COVER_Z - drop, COVER_Z + 1))
        near, low = wall - thick, COVER_Z - drop
        body += prism([(near + 1, low), (near - PULL_LIP, low), (near - PULL_LIP, low + 0.8),
                       (near, low + 0.8 + PULL_LIP), (near + 1, low + 0.8 + PULL_LIP)], y - wide / 2, y + wide / 2)
    body -= [box((cx - wx / 2, cx + wx / 2), (cy - wy / 2, cy + wy / 2), (SEAT_Z - 0.01, SEAT_Z + BEAD_DEPTH))
             for cx, wx in cells(*BEADS_X, CELLS[0]) for cy, wy in cells(*BEADS_Y, CELLS[1])]
    body -= dovetail(SLIDE_FIT)
    body += detents()
    # What frees each snap's strip to flex: a gap behind it, through the tray's back.
    gap = (TRAY_X[1] - SNAP_STRIP - SNAP_GAP, TRAY_X[1] - SNAP_STRIP)
    body -= [box(gap, (y - SNAP_L / 2, y + SNAP_L / 2), (COVER_Z - 1, BACK_Z + 1)) for y in (-SNAP_Y, SNAP_Y)]
    return body


def grille_closed():
    """The cartridge's grille, shut."""
    plate = dovetail(0.0)
    middle = sum(BEADS_X) / 2
    inner_z = COVER_Z + GRILLE_T
    # A bar to pull it open by, and a lead on its front edge to start it over the detents.
    plate += box((middle - 25, middle + 25), (TRAY_Y - 3, TRAY_Y), (COVER_Z - 1.6, COVER_Z + 1))
    front = [e for e in plate.edges().filter_by(bd.Axis.X)
             if abs(e.center().Z - inner_z) < 1e-4 and e.center().Y < 0]
    assert len(front) == 1
    plate = plate.chamfer(0.5, None, front)
    plate -= detents(0.2)
    width, length = BEAD_SLOT
    slot = bd.Pos(0, 0, COVER_Z) * bd.extrude(bd.SlotOverall(length, width, rotation=90), COVER_T + 2, both=True)
    plate -= [
        bd.Pos(cx + (i - (across - 1) / 2) * 5.0, cy + j * 17.0, 0) * slot
        for cx, wx in cells(*BEADS_X, CELLS[0]) for cy, _ in cells(*BEADS_Y, CELLS[1])
        for across in (int((wx - 9) / 5) + 1,) for i in range(across) for j in (-1, 0, 1)
    ]
    return plate


def clasp_closed():
    """One latch arm, centred on y=0, where it stands closed."""
    inner = CATCH_X + SCREW_D / 2 + 0.5
    outer = inner + 3.4
    seat = CATCH_Z - SCREW_D / 2
    lip = seat + DETENT
    under = seat - 3.2
    k = LUG_R / math.sqrt(2)
    shoulder = PIVOT_Z + 2 * k - (outer - PIVOT_X)     # where the barrel's 45 degree tangent meets the arm
    outline = [
        (PIVOT_X, PIVOT_Z), (PIVOT_X + k, PIVOT_Z + k), (outer, shoulder), (outer, lip - 1.5),
        (outer + 4.4, lip - 12.0), (outer + 1.6, lip - 13.0), (inner, under), (CATCH_X - 3.4, under),
        (CATCH_X - 3.4, lip - 0.6), (CATCH_X - 2.8, lip), (inner, lip), (inner, PIVOT_Z),
    ]
    half = MID_W / 2
    arm = prism(outline, -half, half)
    # Round where the load turns (inside the hook, under it) and where a thumb goes.
    for x, z, radius in ((inner, lip, 1.0), (inner, under, 1.5), (outer, lip - 1.5, 6.0),
                         (outer + 4.4, lip - 12.0, 1.2), (outer + 1.6, lip - 13.0, 1.2),
                         (CATCH_X - 3.4, under, 1.0)):
        near = [e for e in arm.edges().filter_by(bd.Axis.Y)
                if abs(e.center().X - x) < 1e-4 and abs(e.center().Z - z) < 1e-4]
        assert len(near) == 1
        arm = arm.fillet(radius, near)
    arm += rod(PIVOT_X, PIVOT_Z, LUG_R, -half, half)
    pocket = SCREW_D / 2 + 0.2
    return arm - [rod(PIVOT_X, PIVOT_Z, HOLE_MID / 2, -half - 1, half + 1),
                  rod(CATCH_X, seat + pocket, pocket, -half - 1, half + 1)]


def screw_body():
    """A joint's screw and lock nut along Y, its head at -Y: a plain shape to check the room with."""
    half = STACK / 2
    head, nut, nut_h = 1.85 * SCREW_D, 2.1 * SCREW_D, 1.35 * SCREW_D   # the nut across its corners
    return (rod(0, 0, SCREW_D / 2, -half - 1, SCREW_L - half) + rod(0, 0, head / 2, -half - SCREW_D, -half)
            + rod(0, 0, nut / 2, half, half + nut_h))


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


def tray_to_bed():
    return bd.Pos(0, 0, BACK_Z) * bd.Rot(180, 0, 0)


def grille_to_bed():
    return bd.Pos(0, 0, COVER_Z + GRILLE_T) * bd.Rot(180, 0, 0)


def clasp_to_bed():
    return bd.Rot(-90, 0, 0) * bd.Pos(-PIVOT_X, -MID_W / 2, -CATCH_Z)


def gasket_to_bed():
    return bd.Pos(0, 0, GROOVE_DEPTH - RIM_Z)


@model
def base():
    body = base_body()
    assert len(body.solids()) == 1
    return finish(body, "base", SHELL, petg())


@model
def insert():
    """Print two. Each holds 60 vials and stacks on the other, in the case or out of it."""
    body = insert_body()
    assert len(body.solids()) == 1
    bores = [f for f in body.faces().filter_by(bd.GeomType.CYLINDER) if abs((f.radius or 0) - POCKET_D / 2) < 1e-6]
    assert len(bores) == COLS * ROWS == 60, f"{len(bores)} pockets"
    return finish(body, "insert", SHELL, petg())


@model
def lid():
    body = flip_to_bed() * lid_closed()
    assert len(body.solids()) == 1
    return finish(body, "lid", SHELL, petg())


@model
def desiccant_tray():
    body = tray_to_bed() * tray_closed()
    assert len(body.solids()) == 1
    return finish(body, "desiccant_tray", SHELL, petg())


@model
def desiccant_grille():
    body = grille_to_bed() * grille_closed()
    assert len(body.solids()) == 1
    return finish(body, "desiccant_grille", ACCENT, petg())


@model
def clasp():
    """Print two."""
    return finish(clasp_to_bed() * clasp_closed(), "clasp", ACCENT, petg())


@model
def screw():
    """A screw and its lock nut, to check the joints with. Bought, not printed: six."""
    return finish(screw_body(), "screw", STEEL, metals.stainless(), on_bed=False)


@model
def foot():
    """Print four, for a case that stacks or stands clear of a freezer shelf."""
    return finish(foot_body(), "foot", ACCENT, petg())


@model
def small_parts():
    """The two clasps and four feet on one plate."""
    one_clasp, one_foot = clasp(), foot()
    plate = [placed(one_clasp, bd.Pos(i * 24, 0, 0), f"clasp_{i + 1}") for i in range(2)]
    plate += [placed(one_foot, bd.Pos(-8 + i * 18, 30, 0), f"foot_{i + 1}") for i in range(4)]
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
    tray = placed(desiccant_tray(), tray_to_bed().inverse(), "desiccant_tray")
    grille = placed(desiccant_grille(), grille_to_bed().inverse(), "desiccant_grille")
    seal = placed(gasket(), gasket_to_bed().inverse(), "gasket")
    one_screw, one_clasp, one_insert = screw(), clasp(), insert()

    down = (0, -1, 0)                                 # a positive angle opens
    hinge = bd.RevoluteJoint("lid", bottom, axis=bd.Axis((-PIVOT_X, 0, HINGE_Z), down), angular_range=(0, 180))
    bd.RigidJoint("lid", top, hinge.location)
    hinge.connect_to(top.joints["lid"], angle=0)

    def ride(part, name):
        """`part` moves with the lid."""
        bd.RigidJoint(name, top, bd.Location()).connect_to(bd.RigidJoint(name, part, bd.Location()))

    ride(tray, "tray_seat")
    ride(grille, "grille_seat")
    parts = [bottom, top, tray, grille, seal]
    parts += [placed(one_insert, bd.Pos(0, 0, FLOOR + i * INSERT_H), f"insert_{i + 1}") for i in range(LAYERS)]
    one_foot = foot()
    for i, (x, y) in enumerate(post_centres()):
        parts.append(placed(one_foot, bd.Pos(x, y, -NOSE_CONE - NOSE_STRAIGHT), f"foot_{i + 1}"))
    for name, y in (("left", -HARDWARE_Y), ("right", HARDWARE_Y)):
        for where, x, z in (("hinge", -PIVOT_X, HINGE_Z), ("catch", CATCH_X, CATCH_Z), ("latch", PIVOT_X, PIVOT_Z)):
            part = placed(one_screw, bd.Pos(x, y, z), f"{where}_screw_{name}")
            if where == "latch":
                ride(part, f"latch_screw_{name}")
            parts.append(part)
        arm = placed(one_clasp, bd.Pos(0, y, 0) * clasp_to_bed().inverse(), f"clasp_{name}")
        swing = bd.RevoluteJoint(f"latch_{name}", top, axis=bd.Axis((PIVOT_X, y, PIVOT_Z), down), angular_range=(0, 120))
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
    """The case with its two inserts, and no vials."""
    return with_motion(bd.Compound(children=case_parts(), label="peptide_vial_case"))


def vials_at(z, layer):
    """One insert's 60 vials, the insert standing at z."""
    one = vial()
    return bd.Compound(
        children=[placed(one, bd.Pos(x, y, z + INSERT_FLOOR), f"vial_{i + 1:02d}") for i, (x, y) in enumerate(pocket_centres())],
        label=f"vials_{layer + 1}")


@model
def peptide_vial_case_loaded():
    """The case with its 120 vials."""
    layers = [vials_at(FLOOR + i * INSERT_H, i) for i in range(LAYERS)]
    assert sum(len(layer.children) for layer in layers) == 120
    return with_motion(bd.Compound(children=[*case_parts(), *layers], label="peptide_vial_case_loaded"))


@model
def inserts_stacked():
    """The two inserts out of the case, full, one on the other."""
    one = insert()
    children = [placed(one, bd.Pos(0, 0, i * INSERT_H), f"insert_{i + 1}") for i in range(LAYERS)]
    return bd.Compound(children=children + [vials_at(i * INSERT_H, i) for i in range(LAYERS)], label="inserts_stacked")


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
    inserts_stacked()
    peptide_vial_case_loaded()
