"""Rugged vial case: 4x 10 ml and 10x 3 ml vials upright, 1x 30 ml vial lying down, alcohol pads
on their long edge, and a lane of sealed syringe packages. Every hole goes down to the floor; a
raised block in the lid holds the shorter vials. Rounded shell with a thick rim band, ribs, and
a tongue and groove lid. Six M3 x 30 socket cap screws: a pin in each of two hinges, and a pivot
and a catch for each of two latches. FDM, PETG.

Print `base` open side up, `lid_print` top face down, `latch` on its side (twice).
Check: cad model dfm "$ID" --process printing --technology fdm --material petg --build-volume 235x255x255
"""
import math

import build123d as bd
from cad import model

# =============================== PARAMETERS (mm) ===============================
# --- Contents: outside diameter over the glass, height ---
V3_D, V3_H = 16.0, 37.0                    # 35 bare, about 2 more with a push-on cap
V10_D, V10_H = 22.2, 54.0                   # by the printed gauge (hole 3); about 53 tall, screw cap on
V30_D, V30_H = 26.8, 60.5                   # by the printed gauge (hole 1); about 60 long, lies along Y
PAD_L, PAD_H, PAD_T, PAD_N = 55.0, 47.0, 1.2, 20    # alcohol pad packet: long edge down, short edge up
SYR_L, SYR_W, SYR_T = 150.0, 30.0, 12.0     # one sealed syringe package
SYR_EDGE, SYR_FLAT = 6, 2                   # packages on edge below, laid flat on top of them
# --- Fits ---
POCKET_CLEAR = 0.6          # pocket diameter = vial OD + this
POCKET_WALL = 1.6
FOAM_T = 2.0                # foam sheet on the lid
PRESS = 1.0                 # the 3 ml and the 30 ml vials stand this far into the foam
DECK_H = 16.0               # vial deck above the floor: the depth of every hole
DIVIDER_H = 30.0            # the walls round the syringe lane
PAD_LIFT = 5.0              # the pad slot's floor is raised this much, so the pads stand up to the foam
CAP3_D, CAP10_D = 17.0, 24.0                # push-on caps, wider than the glass (estimated from a photo)
CORNER_SLACK = 3.3          # keeps the square packages off the round corners
# --- Body ---
WALL, FLOOR, LID_TOP = 3.0, 2.4, 2.4
INNER_R = 9.0               # inside vertical corners; outside is this + WALL
EDGE_C = 2.5                # chamfer round the floor and the lid top
BASE_IN = 40.0              # interior height below the parting plane
BAND_OUT, BAND_H = 3.0, 5.0 # rim band, on the base and on the lid
RIB_OUT, RIB_W = 4.6, 7.0
RIBS_Y = (-47.0, -31.0, 31.0, 47.0)         # on both ends
RIBS_X = (-9.0, 9.0)        # front and back, between the hinges and the latches
TONGUE_IN, TONGUE_T, TONGUE_H, TONGUE_GAP = 2.0, 1.8, 2.5, 0.3  # tongue: from the inside face
# --- Layout: (x from left wall, y from back wall) ---
# Two rows behind the syringes, 10 ml then 3 ml; the 30 ml vial and the pads in a column on the right.
ROWS = (12.6, 38.1)
POS10 = [(x, y) for y in ROWS for x in (12.6, 38.1)]
POS3 = [(61.0 + 20.0 * i, y) for y in ROWS for i in range(5)]
ZONE = 51.2                 # depth of the vial deck behind the syringes
COL_X = CORNER_SLACK + SYR_L + 0.8 + POCKET_WALL     # the right-hand column starts here
COL_W = 30.0
IW = COL_X + COL_W
ID = ZONE + SYR_EDGE * SYR_T + 0.5 + CORNER_SLACK
V30_BAY = 20.0              # finger bay at the lying vial's cap end
V30_Y = 5.2                 # where the lying vial's cradle starts, clear of the round corner
PAD_Y = V30_Y + V30_H + 0.8 + POCKET_WALL
PAD_X = COL_X + (PAD_N * PAD_T + 1) / 2         # middle of the pad stack, clear of the round corner
BLOCK_X, BLOCK_Y = 53.5, 49.0                   # the lid block: from here to the right, this far forward
BLOCK_Y30 = 62.0                                # and this far forward over the 30 ml vial
# --- Screws: M3 x 30 socket cap ---
SCREW_L, SCREW_D, HEAD_D, HEAD_H = 30.0, 3.0, 5.5, 3.0
CLEAR_D, THREAD_D = 3.4, 2.8
CBORE_D, CBORE_H = 6.0, 3.2
# --- Hinge and latch ears ---
EAR_R = 4.6
EAR_A, MID, EAR_B, SIDE_GAP = 8.2, 15.4, 10.0, 0.3   # head ear, moving part, threaded ear
EAR_OUTER_X = 76.0          # outer face of the head ear, from the centre
SWING_GAP = 0.4
# --- Latch ---
PIVOT_DZ, CATCH_DZ = -14.0, 6.5     # pivot below, catch screw above the parting plane
PRELOAD = 0.2               # hook seat this much shorter than the screw spacing
CAM_BUMP = 0.2              # extra squeeze just before the seat: what keeps it shut
LATCH_KR = 4.2
ARM_T, ARM_IN = 3.0, 1.65
HOOK_T = 3.6
# finger lip: a hollow behind the latch's top edge that a fingertip hooks into and pulls outward
GRIP_R, GRIP_FLOOR = 7.0, 3.2       # radius of the hollow, plastic left between it and the catch screw
GRIP_OUT, LIP_T = 1.0, 3.0  # the hollow's centre outboard of the catch, thickness of the lip
OPEN_MAX = 110.0
# ===============================================================================

IN_H = max(PAD_LIFT + PAD_H, V10_H) + FOAM_T
LID_IN = IN_H - BASE_IN
W, D = IW + 2 * WALL, ID + 2 * WALL
RIM = FLOOR + BASE_IN
LID_H = LID_IN + LID_TOP
TOP = RIM + LID_H
LOW_TOP = FLOOR + V3_H                      # the 3 ml and the 30 ml vials end here
BLOCK_Z = LOW_TOP - PRESS + FOAM_T          # underside of the lid block
HINGE_S = BAND_OUT + SWING_GAP + EAR_R      # hinge axis outboard of the wall
LATCH_S = BAND_OUT + EAR_R                  # pivot and catch axes outboard of the wall
PIVOT_Z, CATCH_Z = RIM + PIVOT_DZ, RIM + CATCH_DZ
REACH = CATCH_Z - PIVOT_Z
MIN_Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


# --- helpers ---------------------------------------------------------------------
def rbox(w, d, h, r, z0):
    return bd.Pos(0, 0, z0) * bd.extrude(bd.RectangleRounded(w, d, r), h)


def cyl(d, h, x, y, z0):
    return bd.Pos(x, y, z0) * bd.Cylinder(d / 2, h, align=MIN_Z)


def xcyl(d, x0, x1, y, z):
    return bd.Pos(min(x0, x1), y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(d / 2, abs(x1 - x0), align=MIN_Z)


def wall_y(back, s, depth):
    """World Y of a point s outboard of the back (or front) wall of a case `depth` deep."""
    return depth / 2 + s if back else -depth / 2 - s


def prism(sz, x0, x1, back, depth):
    pts = [bd.Vector(min(x0, x1), wall_y(back, s, depth), z) for s, z in sz]
    return bd.extrude(bd.Face(bd.Wire.make_polygon(pts, close=True)), abs(x1 - x0), dir=(1, 0, 0))


def spans(side, outer=EAR_OUTER_X):
    """X spans of (head ear, moving part, threaded ear), the head on the outer end."""
    a = (outer - EAR_A, outer)
    m = (a[0] - SIDE_GAP - MID, a[0] - SIDE_GAP)
    b = (m[0] - SIDE_GAP - EAR_B, m[0] - SIDE_GAP)
    return [(side * p, side * q) for p, q in (a, m, b)]


def ear(x0, x1, s, z, brace, fill, back, depth):
    """A round ear braced to the wall at 45 degrees towards `brace` (+1 up, -1 down), so it
    prints unsupported; `fill` also joins its other half to the wall."""
    t = EAR_R / math.sqrt(2)
    pts = [(-0.5, z), (-0.5, z + brace * (s + 0.5 + 2 * t)), (s + t, z + brace * t), (s, z)]
    if fill:
        pts = pts[:3] + [(s, z), (s, z - brace * EAR_R), (-0.5, z - brace * EAR_R)]
    return prism(pts, x0, x1, back, depth) + xcyl(2 * EAR_R, x0, x1, wall_y(back, s, depth), z)


def drill(side, sp, s, z, back, depth):
    a, _, b = sp
    y = wall_y(back, s, depth)
    outer = a[1]
    return (xcyl(CLEAR_D, a[0] - side, outer + side, y, z)
            + xcyl(CBORE_D, outer - side * CBORE_H, outer + side, y, z)
            + xcyl(THREAD_D, b[0] - side, b[1] + side, y, z))


BASE_RIB = [(-0.5, 2.5), (RIB_OUT, 3 + RIB_OUT), (RIB_OUT, RIM), (-0.5, RIM)]
LID_RIB = [(-2.5, RIM), (RIB_OUT, RIM), (RIB_OUT, TOP - 3), (RIB_OUT - 3, TOP), (-2.5, TOP)]


def ribs(profile, w):
    """The pairs on both ends, and the pair front and back."""
    out = []
    for side in (1, -1):
        for y in RIBS_Y:
            pts = [bd.Vector(side * (w / 2 + s), y - RIB_W / 2, z) for s, z in profile]
            out.append(bd.extrude(bd.Face(bd.Wire.make_polygon(pts, close=True)), RIB_W, dir=(0, 1, 0)))
        out += [prism(profile, x - RIB_W / 2, x + RIB_W / 2, side > 0, D) for x in RIBS_X]
    return out


def base_shell(iw, idp, z0, sides, outer, rib=()):
    """Shell, rim band, ribs, ears and tongue; hollow, floor at z0."""
    w, d, r = iw + 2 * WALL, idp + 2 * WALL, INNER_R + WALL
    s = rbox(w, d, RIM - z0, r, z0)
    s = bd.chamfer(s.faces().sort_by(bd.Axis.Z)[0].edges(), EDGE_C)
    b = rbox(w + 2 * BAND_OUT, d + 2 * BAND_OUT, BAND_H + BAND_OUT, r + BAND_OUT, RIM - BAND_H - BAND_OUT)
    s += bd.chamfer(b.faces().sort_by(bd.Axis.Z)[0].edges(), BAND_OUT - 0.01)
    for q in rib:
        s += q
    foot = [(p, max(z, z0 + z)) for p, z in BASE_RIB[:2]] + BASE_RIB[2:]
    for side in sides:
        sp = spans(side, outer)
        for e in (sp[0], sp[2]):
            for back in (True, False):
                s += prism(foot, *e, back, d)
            s += ear(*e, HINGE_S, RIM, -1, False, True, d)
            s += ear(*e, LATCH_S, PIVOT_Z, -1, True, False, d)
    k = TONGUE_IN + TONGUE_T
    t = rbox(iw + 2 * k, idp + 2 * k, TONGUE_H + 1, INNER_R + k, RIM - 1)
    t -= rbox(iw + 2 * TONGUE_IN, idp + 2 * TONGUE_IN, 20, INNER_R + TONGUE_IN, RIM - 2)
    s += bd.chamfer(t.faces().sort_by(bd.Axis.Z)[-1].edges(), 0.6)
    s -= rbox(iw, idp, 200, INNER_R, z0 + FLOOR)
    for side in sides:
        sp = spans(side, outer)
        s -= drill(side, sp, HINGE_S, RIM, True, d)
        s -= drill(side, sp, LATCH_S, PIVOT_Z, False, d)
    return s


def lid_shell(iw, idp, sides, outer, rib=()):
    w, d, r = iw + 2 * WALL, idp + 2 * WALL, INNER_R + WALL
    s = rbox(w, d, LID_H, r, RIM)
    s = bd.chamfer(s.faces().sort_by(bd.Axis.Z)[-1].edges(), EDGE_C)
    b = rbox(w + 2 * BAND_OUT, d + 2 * BAND_OUT, BAND_H + BAND_OUT, r + BAND_OUT, RIM)
    s += bd.chamfer(b.faces().sort_by(bd.Axis.Z)[-1].edges(), BAND_OUT - 0.01)
    for q in rib:
        s += q
    for side in sides:
        sp = spans(side, outer)
        s += prism(LID_RIB, *sp[1], True, d) + ear(*sp[1], HINGE_S, RIM, 1, False, True, d)
        for e in (sp[0], sp[2]):
            s += prism(LID_RIB, *e, False, d) + ear(*e, LATCH_S, CATCH_Z, 1, True, False, d)
    s -= bd.Pos(0, 0, TOP) * bd.Box(500, 500, 50, align=MIN_Z)      # ears end on the print bed
    g = TONGUE_IN - TONGUE_GAP
    k = TONGUE_IN + TONGUE_T + TONGUE_GAP
    s -= rbox(iw, idp, LID_IN, INNER_R, RIM)
    s -= rbox(iw + 2 * k, idp + 2 * k, TONGUE_H + TONGUE_GAP, INNER_R + k, RIM) \
        - rbox(iw + 2 * g, idp + 2 * g, 20, INNER_R + g, RIM - 5)
    for side in sides:
        sp = spans(side, outer)
        s -= drill(side, sp, LATCH_S, CATCH_Z, False, d)
        s -= xcyl(CLEAR_D, sp[1][0] - side, sp[1][1] + side, wall_y(True, HINGE_S, d), RIM)
    return s


def world(x, y):
    return x - IW / 2, ID / 2 - y


def block(x0, x1, y0, y1, z0, z1):
    """A box given in the layout's coordinates."""
    a, b = world(x0, y0), world(x1, y1)
    return bd.Pos((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0) * bd.Box(b[0] - a[0], a[1] - b[1], z1 - z0, align=MIN_Z)


V30_AXIS = ((COL_X + IW) / 2, LOW_TOP - V30_D / 2)         # layout x, z


def lying(dia, y0, length):
    x, y = world(V30_AXIS[0], y0)
    return bd.Pos(x, y, V30_AXIS[1]) * bd.Rot(90, 0, 0) * bd.Cylinder(dia / 2, length, align=MIN_Z)


# --- parts -----------------------------------------------------------------------
def base_body():
    top, wall = FLOOR + DECK_H, FLOOR + DIVIDER_H
    deck = block(-1, COL_X, -1, ZONE, FLOOR - 0.5, top)
    deck += block(-1, COL_X, ZONE - POCKET_WALL, ZONE, FLOOR - 0.5, wall)
    deck += block(COL_X - POCKET_WALL, COL_X, -1, ID + 1, FLOOR - 0.5, wall)
    deck += block(COL_X - 0.5, IW + 1, -1, ID + 1, FLOOR - 0.5, V30_AXIS[1] + 0.5)
    deck &= rbox(IW + 1, ID + 1, 100, INNER_R + 0.5, 0)
    for pos, dia in ((POS3, V3_D), (POS10, V10_D)):
        for p in pos:
            deck -= cyl(dia + POCKET_CLEAR, top - FLOOR, *world(*p), FLOOR)
    # the 30 ml vial's cradle, open above its axis
    d30 = V30_D + POCKET_CLEAR
    deck -= lying(d30, V30_Y, V30_H + 0.8)
    x = V30_AXIS[0]
    deck -= block(x - d30 / 2, x + d30 / 2, V30_Y, V30_Y + V30_H + 0.8, V30_AXIS[1], 100)
    end = V30_Y + V30_H + 0.8
    deck -= block(x - d30 / 2, x + d30 / 2, end - V30_BAY, end, FLOOR + 3, 100)
    deck -= block(COL_X, IW + 2, end - V30_BAY, end, FLOOR + 16, 100)    # and beside the cap
    # the pad slot; the pads stand well proud of it
    t = PAD_N * PAD_T + 1
    deck -= block(PAD_X - t / 2, PAD_X + t / 2, PAD_Y, ID + 2, FLOOR + PAD_LIFT, 100)
    body = base_shell(IW, ID, 0, (1, -1), EAR_OUTER_X, ribs(BASE_RIB, W)) + deck
    body.label, body.color = "base", "#3b4046"
    return body


def lid_block(z0, z1):
    """The raised block's outline between two heights: over the 3 ml vials, and on over the 30 ml one."""
    b = block(BLOCK_X, IW, 0, BLOCK_Y, z0, z1) + block(COL_X + 0.6, IW, 0, BLOCK_Y30, z0, z1)
    return b & rbox(IW - 3, ID - 3, 200, INNER_R - 1.5, 0)


def lid_body():
    body = lid_shell(IW, ID, (1, -1), EAR_OUTER_X, ribs(LID_RIB, W)) + lid_block(BLOCK_Z, TOP - 1)
    body.label, body.color = "lid", "#4a5058"
    return body


def squeeze(u):
    """Hook squeeze on the catch screw, u mm along its path from the seat (negative: entering)."""
    pts = [(-9, -1.6), (-4.4, -0.9), (-3.0, 0.0), (-1.7, PRELOAD + CAM_BUMP), (0, PRELOAD)]
    for (u0, p0), (u1, p1) in zip(pts, pts[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0)
            return p0 + (p1 - p0) * (1 - math.cos(math.pi * t)) / 2
    return PRELOAD


def latch_body(width=MID):
    """The latch on its side as it prints: profile in XY, pivot at the origin, the catch at
    (0, REACH), the case towards -X."""
    def poly(p):
        return bd.make_face(bd.Polyline(*p, close=True))
    r = SCREW_D / 2
    out = ARM_IN + ARM_T
    head = REACH + r + HOOK_T
    gy = REACH + r + GRIP_FLOOR + GRIP_R        # centre of the finger hollow, above the catch
    hollow = [(GRIP_OUT + GRIP_R * math.sin(t), gy - GRIP_R * math.cos(t)) for t in (math.radians(5 * k) for k in range(18))]
    (lip, tip), far = hollow[-1], hollow[-1][0] + LIP_T     # it ends upright, so a finger cannot slide off
    prof = poly([(ARM_IN, 0), (out, 0), (out, REACH - 2), (far, REACH + 8), (far, tip - 1), (far - 1, tip)]
                + hollow[::-1] + [(-1.5, head), (-4.0, head), (-4.0, REACH), (ARM_IN, REACH)])
    for k in (9, 12, 15):                       # shallow grooves across the lip, for bite
        prof -= bd.Pos(*hollow[k]) * bd.Circle(0.4)
    prof += bd.Circle(LATCH_KR)
    prof += poly([(0, 0), (out, 0), (out, 7), (ARM_IN, 7)])
    # what the catch screw needs: the cam path above it, the seat round it, free air below
    cam = []
    for i in range(37):
        u = -7.2 + 0.2 * i
        rad, ang = REACH + r - squeeze(u), u / REACH
        cam.append((rad * math.sin(ang), rad * math.cos(ang)))
    zc = REACH - PRELOAD
    seat = [(ARM_IN * math.sin(t), zc + r * math.cos(t)) for t in (math.pi / 2 * k / 10 for k in range(1, 11))]
    prof -= poly(cam + seat + [(ARM_IN, REACH - 4), (-9, REACH - 4)])
    prof -= bd.Circle(CLEAR_D / 2)
    part = bd.extrude(prof, width)
    part.label, part.color = "latch", "#e07a3f"
    return part


def place_latch(shape, side, swing, depth, outer=EAR_OUTER_X):
    """A printed latch on its pivot, swung open by `swing` degrees."""
    m = sorted(spans(side, outer)[1])
    # profile X -> outboard (-Y), profile Y -> +Z, extrusion -> along X
    frame = bd.Plane(origin=(m[0], wall_y(False, LATCH_S, depth), PIVOT_Z), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    out = frame.location * bd.Rot(0, 0, -swing) * bd.Pos(0, 0, -MID) * shape
    out.label = f"latch_{'right' if side > 0 else 'left'}"
    return out


def screw(side, s, z, back, depth, name, outer=EAR_OUTER_X):
    y = wall_y(back, s, depth)
    seat = side * (outer - CBORE_H)
    part = xcyl(HEAD_D, seat, seat + side * HEAD_H, y, z) + xcyl(SCREW_D, seat - side * SCREW_L, seat, y, z)
    part.label, part.color = f"screw_{name}_{'right' if side > 0 else 'left'}", "#33363a"
    return part


def lid_swing(angle, depth):
    y = wall_y(True, HINGE_S, depth)
    return bd.Pos(0, y, RIM) * bd.Rot(-angle, 0, 0) * bd.Pos(0, -y, -RIM)


def contents():
    """Every item as a solid, in its place."""
    items = []

    def add(shape, label, color):
        shape.label, shape.color = label, color
        items.append(shape)
    for pos, dia, h, n, c in ((POS3, V3_D, V3_H, "3ml", "#7fb4d6"), (POS10, V10_D, V10_H, "10ml", "#5fa777")):
        for i, p in enumerate(pos):
            add(cyl(dia, h, *world(*p), FLOOR), f"vial_{n}_{i + 1}", c)
    add(lying(V30_D, V30_Y + 0.4, V30_H), "vial_30ml", "#c96f52")
    x, t = PAD_X, PAD_N * PAD_T / 2
    add(block(x - t, x + t, PAD_Y + 0.5, PAD_Y + 0.5 + PAD_L, FLOOR + PAD_LIFT, FLOOR + PAD_LIFT + PAD_H), "alcohol_pads", "#d8cf7c")
    packs = [(ZONE + 0.25 + i * SYR_T, SYR_T, FLOOR, SYR_W) for i in range(SYR_EDGE)]
    packs += [(ZONE + 0.25 + i * SYR_W, SYR_W, FLOOR + SYR_W + k * SYR_T, SYR_T) for k in range(SYR_FLAT) for i in range(2)]
    for i, (y, dy, z, dz) in enumerate(packs):
        add(block(CORNER_SLACK, CORNER_SLACK + SYR_L, y, y + dy, z, z + dz), f"syringe_{i + 1}",
            "#f0e6e2" if (i + (i > 7)) % 2 else "#e6a072")
    return items


def foam(squash=0.0):
    """Three pieces: on the block (pressed by `squash`), over the 10 ml vials and over the pads."""
    z = TOP - LID_TOP - FOAM_T
    f = lid_block(BLOCK_Z - FOAM_T + squash, BLOCK_Z)
    f += block(1, BLOCK_X - 1, 1, BLOCK_Y, z, z + FOAM_T) & rbox(IW - 1, ID - 1, 200, INNER_R - 0.5, 0)
    f += block(COL_X + 0.6, IW, PAD_Y, ID, z, z + FOAM_T) & rbox(IW - 3, ID - 3, 200, INNER_R - 1.5, 0)
    f.label, f.color = "foam", "#8b8f94"
    return f


# --- models ----------------------------------------------------------------------
@model
def base():
    return base_body()


@model
def lid():
    return lid_body()


@model
def lid_print():
    part = bd.Pos(0, 0, TOP) * bd.Rot(180, 0, 0) * lid().shape
    part.label = "lid_print"
    return part


@model
def latch():
    return latch_body()


def case_at(angle=0.0, swing=0.0, filled=True):
    r = lid_swing(angle, D)
    parts = [base().shape]
    top = [lid().shape] + ([foam()] if filled else [])
    for side in (1, -1):
        parts += [place_latch(latch().shape, side, swing, D),
                  screw(side, HINGE_S, RIM, True, D, "hinge"), screw(side, LATCH_S, PIVOT_Z, False, D, "pivot")]
        top.append(screw(side, LATCH_S, CATCH_Z, False, D, "catch"))
    for t in top:
        q = r * t
        q.label, q.color = t.label, t.color
        parts.append(q)
    return bd.Compound(children=parts + (contents() if filled else []), label="rugged_case")


@model
def case_closed():
    return case_at()


@model
def case_open():
    return case_at(OPEN_MAX, 120)


# --- test piece: a small box with one real hinge and one real latch, and a vial size gauge ---
TEST_IW, TEST_ID, TEST_Z0 = 44.0, 34.0, RIM - 32.0
TEST_OUTER = (EAR_A + MID + EAR_B + 2 * SIDE_GAP) / 2


def test_bodies():
    """The test box's base and lid in the case's frame."""
    return (base_shell(TEST_IW, TEST_ID, TEST_Z0, (1,), TEST_OUTER),
            lid_shell(TEST_IW, TEST_ID, (1,), TEST_OUTER))


@model
def test_base():
    part = bd.Pos(0, 0, -TEST_Z0) * test_bodies()[0]
    part.label = "test_base"
    return part


@model
def test_lid():
    part = bd.Pos(0, 0, TOP) * bd.Rot(180, 0, 0) * test_bodies()[1]
    part.label = "test_lid"
    return part


GAUGE = (-0.6, 0.0, 0.6)     # holes 1, 2, 3 against the case's own pockets


@model
def test_pockets():
    """A size gauge: three through holes for the 10 ml vial and three for the 30 ml, 2 being the case's."""
    d10, d30 = V10_D + POCKET_CLEAR, V30_D + POCKET_CLEAR
    px, m = d30 + GAUGE[-1] + 2.4, 7.0
    depth = d10 + d30 + 2 * GAUGE[-1] + 2.4 + 2 * m
    part = rbox(3 * px + 2.4, depth, 8, 4, 0)
    for row, d in ((1, d10), (-1, d30)):
        for i, e in enumerate(GAUGE):
            x, y = (i - 1) * px, row * (depth / 2 - m - (d + GAUGE[-1]) / 2)
            part -= cyl(d + e, 30, x, y, -1)
            part -= bd.Pos(x, row * (depth / 2 - m / 2 + 0.2), 7.2) * bd.extrude(bd.Text(str(i + 1), 5), 2)
    part.label = "test_pockets"
    return part


if __name__ == "__main__":
    for m in (base, lid, lid_print, latch, case_closed, case_open, test_base, test_lid, test_pockets):
        m()
