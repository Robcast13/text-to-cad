"""Screw-hinged vial case: 8x 3 ml, 3x 10 ml and 1x 30 ml vials upright, alcohol pads on
edge and sealed syringe packages on edge. Six M3 x 30 socket cap screws: a pin in each of
two hinges, and a pivot and a catch for each of two latches. FDM, PETG.

Print `base` open side up, `lid_print` top face down, `latch` on its side (twice).
Check: cad model dfm "$ID" --process printing --technology fdm --material petg --build-volume 235x255x255
"""
import math

import build123d as bd
from cad import model

# =============================== PARAMETERS (mm) ===============================
# --- Contents: outside diameter over the glass, height ---
V3_D, V3_H = 16.0, 35.0
V10_D, V10_H = 24.0, 45.0
V30_D, V30_H = 37.0, 63.0
PAD_W, PAD_T, PAD_N = 52.0, 1.2, 20         # alcohol pad packet (square), thickness, count
SYR_L, SYR_W, SYR_T = 150.0, 30.0, 12.0     # one sealed syringe package
SYR_ACROSS, SYR_TIERS = 8, 2                # packages side by side, stacked
# --- Fits ---
POCKET_CLEAR = 0.6          # pocket diameter = vial OD + this
POCKET_WALL = 1.6
FOAM_T = 2.0                # foam sheet under the lid
DECK_H = 45.0               # vial deck above the floor; every vial stands V30_H - DECK_H proud
LANE_CLEAR = 2.0            # slack across the packages, for fingers and lid swing
# --- Layout, from the tightest-packing search: (x from left wall, y from back wall) ---
POS3 = [(70.65, 44.64), (98.66, 39.34), (33.86, 44.61), (82.56, 30.82),
        (48.20, 9.79), (8.31, 44.69), (115.65, 26.11), (116.08, 44.69)]
POS10 = [(97.33, 12.74), (70.28, 12.30), (52.30, 31.81)]
POS30 = [(20.92, 18.85)]
NOTCH = (87.46, 9.0)        # finger notch on the lane: x, radius
IW = SYR_L + 1.0            # interior length, X
VIAL_D = 53.0               # depth of the vial and pad zone, Y
PAD_SLOT = (PAD_N * PAD_T + 1.0, PAD_W + 1.0)
# --- Body ---
WALL, FLOOR, LID_TOP = 2.4, 2.0, 2.0
CORNER_R = 4.0              # outside vertical corners
EDGE_C = 0.8                # chamfer round the floor and the lid top
BASE_IN = 47.0              # interior height below the parting plane
LIP_H, LIP_T, LIP_GAP = 3.0, 1.0, 0.3
# --- Screws: M3 x 30 socket cap ---
SCREW_L, SCREW_D, HEAD_D, HEAD_H = 30.0, 3.0, 5.5, 3.0
CLEAR_D, THREAD_D = 3.4, 2.8
CBORE_D, CBORE_H = 6.0, 3.2
# --- Hinge and latch ears ---
EAR_R = 4.6
EAR_A, MID, EAR_B, SIDE_GAP = 8.2, 15.4, 10.0, 0.3   # head ear, moving part, threaded ear
EAR_OUTER_X = 71.0          # outer face of the head ear, from the centre
PAD_OUT, PAD_X = 1.2, 2.0   # thickened wall behind the ears, and how far past them it runs
EAR_FILLET = 1.4
SWING_GAP = 0.4
# --- Latch ---
PIVOT_DZ, CATCH_DZ = -14.0, 6.5     # pivot below, catch screw above the parting plane
PRELOAD = 0.3               # hook seat this much shorter than the screw spacing
CAM_BUMP = 0.2              # extra squeeze just before the seat: what keeps it shut
LATCH_KR = 4.2
ARM_T, ARM_IN = 3.0, 1.65
HOOK_T = 3.6
TAB_OUT = 4.5
OPEN_MAX = 110.0
# ===============================================================================

LANE_D = SYR_ACROSS * SYR_T + LANE_CLEAR
ID = VIAL_D + POCKET_WALL + LANE_D
IN_H = max(V3_H, V10_H, V30_H) + FOAM_T
LID_IN = IN_H - BASE_IN
W, D = IW + 2 * WALL, ID + 2 * WALL
RIM = FLOOR + BASE_IN
LID_H = LID_IN + LID_TOP
TOP = RIM + LID_H
VIAL_TOP = FLOOR + V30_H
HINGE_S = PAD_OUT + SWING_GAP + EAR_R       # hinge axis outboard of the wall
LATCH_S = PAD_OUT + EAR_R                   # pivot and catch axes outboard of the wall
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


def pad(x0, x1, z0, z1, taper, back, depth):
    """The thickened wall behind the ears; the end at `taper` slopes at 45 degrees."""
    pts = [(-0.5, z0), (PAD_OUT, z0), (PAD_OUT, z1), (-0.5, z1 + taper * (PAD_OUT + 0.5))]
    return prism(pts, x0, x1, back, depth)


def drill(side, sp, s, z, back, depth):
    a, _, b = sp
    y = wall_y(back, s, depth)
    outer = a[1]
    return (xcyl(CLEAR_D, a[0] - side, outer + side, y, z)
            + xcyl(CBORE_D, outer - side * CBORE_H, outer + side, y, z)
            + xcyl(THREAD_D, b[0] - side, b[1] + side, y, z))


def fillet_ears(part, faces_x, back, depth):
    """Round the vertical corner where an ear's free side meets the thickened wall."""
    y = wall_y(back, PAD_OUT, depth)
    edges = [e for e in part.edges().filter_by(bd.Axis.Z)
             if abs(e.center().Y - y) < 1e-3 and any(abs(e.center().X - x) < 1e-3 for x in faces_x)]
    assert len(edges) >= len(faces_x), "an ear lost its fillet edge"
    return bd.fillet(edges, EAR_FILLET)


def base_ears(part, sides, outer, depth):
    for side in sides:
        sp = spans(side, outer)
        a, m, b = sp
        x0, x1 = sorted((a[1] + side * PAD_X, b[0] - side * PAD_X))
        low = RIM - (HINGE_S + 0.5 + math.sqrt(2) * EAR_R)
        part += pad(x0, x1, RIM, low, -1, True, depth)
        low = PIVOT_Z - (LATCH_S + 0.5 + math.sqrt(2) * EAR_R)
        part += pad(x0, x1, RIM, low, -1, False, depth)
        for e in (a, b):
            part += ear(*e, HINGE_S, RIM, -1, False, True, depth)
            part += ear(*e, LATCH_S, PIVOT_Z, -1, True, False, depth)
    for side in sides:
        sp = spans(side, outer)
        part = fillet_ears(part, (sp[0][1], sp[2][0]), True, depth)
        part = fillet_ears(part, (sp[0][1], sp[2][0]), False, depth)
        part -= drill(side, sp, HINGE_S, RIM, True, depth)
        part -= drill(side, sp, LATCH_S, PIVOT_Z, False, depth)
    return part


def lid_ears(part, sides, outer, depth):
    for side in sides:
        sp = spans(side, outer)
        a, m, b = sp
        x0, x1 = sorted((a[1] + side * PAD_X, b[0] - side * PAD_X))
        high = TOP - EDGE_C - PAD_OUT - 0.5
        part += pad(x0, x1, RIM, high, 1, True, depth) + pad(x0, x1, RIM, high, 1, False, depth)
        part += ear(*m, HINGE_S, RIM, 1, False, True, depth)
        for e in (a, b):
            part += ear(*e, LATCH_S, CATCH_Z, 1, True, False, depth)
    for side in sides:
        sp = spans(side, outer)
        m = sp[1]
        part = fillet_ears(part, (sp[0][1], sp[2][0]), False, depth)
        part -= drill(side, sp, LATCH_S, CATCH_Z, False, depth)
        part -= xcyl(CLEAR_D, m[0] - side, m[1] + side, wall_y(True, HINGE_S, depth), RIM)
    return part


def base_shell(iw, idp, z0):
    w, d, r = iw + 2 * WALL, idp + 2 * WALL, CORNER_R - WALL
    s = rbox(w, d, RIM - z0, CORNER_R, z0)
    s = bd.chamfer(s.faces().sort_by(bd.Axis.Z)[0].edges(), EDGE_C)
    s += rbox(iw + 2 * LIP_T, idp + 2 * LIP_T, LIP_H + 1, r + LIP_T, RIM - 1)
    return s - rbox(iw, idp, 200, r, z0 + FLOOR)


def lid_shell(iw, idp):
    w, d, r = iw + 2 * WALL, idp + 2 * WALL, CORNER_R - WALL
    s = rbox(w, d, LID_H, CORNER_R, RIM)
    s = bd.chamfer(s.faces().sort_by(bd.Axis.Z)[-1].edges(), EDGE_C)
    k = LIP_T + LIP_GAP
    return s - rbox(iw, idp, LID_IN, r, RIM) - rbox(iw + 2 * k, idp + 2 * k, LIP_H + LIP_GAP, r + k, RIM)


def world(p):
    return p[0] - IW / 2, ID / 2 - p[1]


# --- parts -----------------------------------------------------------------------
def base_body():
    body = base_shell(IW, ID, 0)
    zone = VIAL_D + POCKET_WALL
    # the deck, its inner corners following the walls
    deck = rbox(IW + 0.4, ID + 0.4, DECK_H, CORNER_R - WALL + 0.2, FLOOR)
    deck &= bd.Pos(0, ID / 2 - zone / 2 + 5, FLOOR) * bd.Box(IW + 10, zone + 10, DECK_H, align=MIN_Z)
    top = FLOOR + DECK_H
    for pos, dia, h in ((POS3, V3_D, V3_H), (POS10, V10_D, V10_H), (POS30, V30_D, V30_H)):
        for p in pos:
            deck -= cyl(dia + POCKET_CLEAR, 100, *world(p), VIAL_TOP - h)
    sx = IW / 2 - PAD_SLOT[0] / 2
    deck -= bd.Pos(sx, ID / 2 - PAD_SLOT[1] / 2, VIAL_TOP - PAD_W) * bd.Box(*PAD_SLOT, 100, align=MIN_Z)
    # finger notches: pad slot (its lane side) and syringe lane
    deck -= bd.Pos(sx, ID / 2 - zone, VIAL_TOP - PAD_W) * bd.Box(18, 2 * POCKET_WALL + 1, 100, align=MIN_Z)
    deck -= cyl(2 * NOTCH[1], 100, NOTCH[0] - IW / 2, ID / 2 - zone, FLOOR + 10)
    body = base_ears(body + deck, (1, -1), EAR_OUTER_X, D)
    body.label, body.color = "base", "#eceae4"
    return body


def lid_body():
    body = lid_ears(lid_shell(IW, ID), (1, -1), EAR_OUTER_X, D)
    body.label, body.color = "lid", "#d5dbe0"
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
    prof = poly([(ARM_IN, 0), (out, 0), (out, REACH - 1.5), (out + TAB_OUT, REACH - 1.5 + TAB_OUT),
                 (out + TAB_OUT, head), (-4.0, head), (-4.0, REACH), (ARM_IN, REACH)])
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
    for pos, dia, h, n, c in ((POS3, V3_D, V3_H, "3ml", "#7fb4d6"), (POS10, V10_D, V10_H, "10ml", "#5fa777"),
                              (POS30, V30_D, V30_H, "30ml", "#b86a52")):
        for i, p in enumerate(pos):
            add(cyl(dia, h, *world(p), VIAL_TOP - h), f"vial_{n}_{i + 1}", c)
    add(bd.Pos(IW / 2 - PAD_SLOT[0] / 2, ID / 2 - PAD_SLOT[1] / 2, VIAL_TOP - PAD_W)
        * bd.Box(PAD_N * PAD_T, PAD_W, PAD_W, align=MIN_Z), "alcohol_pads", "#c9c27a")
    y0 = -ID / 2 + LANE_CLEAR / 2
    for t in range(SYR_TIERS):
        for i in range(SYR_ACROSS):
            add(bd.Pos(0, y0 + (i + 0.5) * SYR_T, FLOOR + t * SYR_W) * bd.Box(SYR_L, SYR_T, SYR_W, align=MIN_Z),
                f"syringe_{t * SYR_ACROSS + i + 1}", "#e8b9c4" if (i + t) % 2 else "#dca3b1")
    return items


def foam():
    f = rbox(IW - 1, ID - 1, FOAM_T, CORNER_R - WALL, TOP - LID_TOP - FOAM_T)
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
    return bd.Compound(children=parts + (contents() if filled else []), label="vial_case")


@model
def case_closed():
    return case_at()


@model
def case_open():
    return case_at(OPEN_MAX, 120)


# --- test piece: a small box with one real hinge and one real latch, and a pocket gauge ---
TEST_IW, TEST_ID, TEST_Z0 = 44.0, 34.0, RIM - 30.0
TEST_OUTER = (EAR_A + MID + EAR_B + 2 * SIDE_GAP) / 2


def test_bodies():
    """The test box's base and lid in the case's frame."""
    d = TEST_ID + 2 * WALL
    return (base_ears(base_shell(TEST_IW, TEST_ID, TEST_Z0), (1,), TEST_OUTER, d),
            lid_ears(lid_shell(TEST_IW, TEST_ID), (1,), TEST_OUTER, d))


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


@model
def test_pockets():
    ds = [d + POCKET_CLEAR for d in (V3_D, V10_D, V30_D)]
    length = sum(ds) + 2 * POCKET_WALL + 2 * WALL
    part = rbox(length, max(ds) + 2 * WALL, 17, 3, 0)
    x = -length / 2 + WALL
    for d in ds:
        part -= cyl(d, 20, x + d / 2, 0, 2)
        x += d + POCKET_WALL
    part.label = "test_pockets"
    return part


if __name__ == "__main__":
    for m in (base, lid, lid_print, latch, case_closed, case_open, test_base, test_lid, test_pockets):
        m()
