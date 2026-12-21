"""Peptide travel case: 1x 30 ml, 2x 10 ml and 8x 3 ml vials, a bay for 1 ml insulin
syringes and a pocket for alcohol prep pads. A base and a lid printed separately (FDM,
PETG or PLA), joined by two hinges whose pins are M3 x 30 socket head screws: the head
sits in a counterbore, the shank runs free through the lid knuckle and self-taps into a
2.6 mm pilot in the far base knuckle. Two snap latches on the front hold it shut.

Print the base as modelled (floor down) and the lid upside down (`lid_print`).
Check: cad model dfm "$ID" --process printing --technology fdm --material petg
"""
import math

import build123d as bd
from cad import model

# --- Contents (mm). Hole = vial diameter + clearance. --------------------------
VIAL30_HOLE = 37.0      # 30 ml serum vial, ~33-36 mm OD, ~73 mm tall
VIAL10_HOLE = 25.5      # 10 ml serum vial, ~24 mm OD, ~50 mm tall
VIAL3_HOLE = 18.0       # 3 ml serum vial,  ~16-17 mm OD, ~35-38 mm tall
VIAL3_PITCH = 22.0
PAD_POCKET = (72.0, 36.0)   # alcohol prep pads standing on edge
SYRINGE_BAY_DEPTH = 42.0    # front bay, full width, syringes lie flat

# --- Shell ---------------------------------------------------------------------
IW, ID = 186.0, 110.0       # interior width (X) and depth (Y)
WALL = 2.4
FLOOR = 2.4
BASE_INNER_H = 45.0
LID_INNER_H = 35.0
CORNER_R = 6.0
W, D = IW + 2 * WALL, ID + 2 * WALL
RIM = FLOOR + BASE_INNER_H          # parting plane, from the base's underside
LID_H = LID_INNER_H + FLOOR

BLOCK_H = 25.0                      # vial holder deck height above the floor
DEPTH30, DEPTH10, DEPTH3 = BLOCK_H, 22.0, 18.0

TONGUE_H, TONGUE_T, TONGUE_GAP = 2.5, 1.0, 0.4

# --- Hinge (M3 x 30 socket head screw as the pin) ------------------------------
KR = 5.5                    # knuckle radius
AXIS_GAP = 0.5              # knuckle to opposite wall
AY = D / 2 + KR + AXIS_GAP  # hinge axis, Y
SCREW_L, HEAD_D, HEAD_H = 30.0, 5.5, 3.0
CLEAR_D, PILOT_D = 3.4, 2.6
CBORE_D, CBORE_DEPTH = 6.2, 3.4
KN_A, KN_LID, KN_B, KN_GAP = 13.5, 9.0, 11.0, 0.5
HINGE_OUTER_X = 70.0

# --- Latches -------------------------------------------------------------------
LATCH_X = 52.0
TAB_W, TAB_T, TAB_GAP = 22.0, 1.8, 1.9     # tab inner face sits TAB_GAP in front of the wall
TAB_TOP = 12.0                             # tab joins the lid this far above the rim
RIDGE_OUT, RIDGE_DROP = 1.5, 6.0           # catch ridge on the base: protrusion, depth below rim
HOOK_IN = 1.3

FO = -D / 2                                # front outer face, Y


def rounded_box(w, d, h, r, z0=0.0):
    return bd.Pos(0, 0, z0) * bd.extrude(bd.RectangleRounded(w, d, r), h)


def yz_prism(points, x0, x1):
    """A prism of a YZ polygon, from x0 to x1."""
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x0, y, z) for y, z in points], close=True))
    return bd.extrude(face, x1 - x0, dir=(1, 0, 0))


def x_cyl(r, x0, x1, y, z):
    return bd.Pos(x0, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, x1 - x0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def knuckle(x0, x1, below):
    """A knuckle on the hinge axis at z=RIM, braced to the back wall by a 45 degree web."""
    bo = D / 2
    s = -1 if below else 1
    reach = AY + KR - bo
    web = [(bo - 0.01, RIM), (bo - 0.01, RIM + s * (reach + 3.0)), (AY + KR, RIM + s * 3.0), (AY + KR, RIM)]
    return yz_prism(web, x0, x1) + x_cyl(KR, x0, x1, AY, RIM)


def hinge_spans(side):
    """X spans of (base A with counterbore, lid, base B with pilot) for hinge side +1 or -1."""
    o = HINGE_OUTER_X
    a = (o - KN_A, o)
    l = (a[0] - KN_GAP - KN_LID, a[0] - KN_GAP)
    b = (l[0] - KN_GAP - KN_B, l[0] - KN_GAP)
    if side < 0:
        a, l, b = [(-x1, -x0) for x0, x1 in (a, l, b)]
    return a, l, b


def base_body():
    shell = rounded_box(W, D, RIM, CORNER_R) - rounded_box(IW, ID, RIM, CORNER_R - WALL, FLOOR)
    # alignment tongue on the inside of the rim
    shell += rounded_box(IW + 2 * TONGUE_T, ID + 2 * TONGUE_T, TONGUE_H, CORNER_R - WALL + TONGUE_T, RIM) - \
        rounded_box(IW, ID, TONGUE_H, CORNER_R - WALL, RIM)

    # vial / pad deck behind the syringe bay
    y_front = -ID / 2 + SYRINGE_BAY_DEPTH
    deck = bd.Pos(0, (y_front + ID / 2) / 2, FLOOR) * bd.Box(IW + 0.2, ID / 2 - y_front + 0.1, BLOCK_H,
                                                            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    top = FLOOR + BLOCK_H
    cuts = []
    y3 = y_front + 3 + VIAL3_HOLE / 2
    for i in range(8):
        x = (i - 3.5) * VIAL3_PITCH
        cuts.append(bd.Pos(x, y3, top - DEPTH3) * bd.Cylinder(VIAL3_HOLE / 2, DEPTH3 + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    yb = ID / 2 - 3 - VIAL30_HOLE / 2
    x30 = -IW / 2 + 3 + VIAL30_HOLE / 2
    cuts.append(bd.Pos(x30, yb, top - DEPTH30) * bd.Cylinder(VIAL30_HOLE / 2, DEPTH30 + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    x10a = x30 + VIAL30_HOLE / 2 + 4 + VIAL10_HOLE / 2
    x10b = x10a + VIAL10_HOLE + 4
    for x in (x10a, x10b):
        cuts.append(bd.Pos(x, yb, top - DEPTH10) * bd.Cylinder(VIAL10_HOLE / 2, DEPTH10 + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    pw, pd = PAD_POCKET
    cuts.append(bd.Pos(IW / 2 - 3 - pw / 2, ID / 2 - 3 - pd / 2, FLOOR) *
                bd.Box(pw, pd, BLOCK_H + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    for c in cuts:
        deck -= c
    body = shell + deck

    # hinges
    for side in (1, -1):
        a, _, b = hinge_spans(side)
        body += knuckle(*a, below=True) + knuckle(*b, below=True)
        outer = a[1] if side > 0 else a[0]
        inner_b = b[0] if side > 0 else b[1]
        body -= x_cyl(CLEAR_D / 2, min(a) - 0.1, max(a) + 0.1, AY, RIM)
        body -= x_cyl(PILOT_D / 2, min(b) - 0.1, max(b) + 0.1, AY, RIM)
        cb0 = outer - CBORE_DEPTH if side > 0 else outer
        body -= x_cyl(CBORE_D / 2, cb0 - 0.1 * (side < 0), cb0 + CBORE_DEPTH + 0.1 * (side > 0), AY, RIM)

    # latch catch ridges: flat underside, sloped top for the hook to ride over
    zc = RIM - RIDGE_DROP
    for x in (-LATCH_X, LATCH_X):
        body += yz_prism([(FO + 0.01, zc), (FO - RIDGE_OUT, zc), (FO - RIDGE_OUT, zc + 0.6), (FO + 0.01, zc + 2.6)],
                         x - TAB_W / 2 - 2, x + TAB_W / 2 + 2)
    body.label = "base"
    body.color = "#f2efe6"
    return body


def lid_body():
    lid = rounded_box(W, D, LID_H, CORNER_R, RIM) - rounded_box(IW, ID, LID_INNER_H, CORNER_R - WALL, RIM)
    # rebate for the base's tongue
    lid -= rounded_box(IW + 2 * (TONGUE_T + TONGUE_GAP), ID + 2 * (TONGUE_T + TONGUE_GAP),
                       TONGUE_H + 0.3, CORNER_R - WALL + TONGUE_T + TONGUE_GAP, RIM)
    for side in (1, -1):
        _, l, _ = hinge_spans(side)
        lid += knuckle(*l, below=False)
        lid -= x_cyl(CLEAR_D / 2, min(l) - 0.1, max(l) + 0.1, AY, RIM)

    zc = RIM - RIDGE_DROP
    ti, to = FO - TAB_GAP, FO - TAB_GAP - TAB_T       # tab inner / outer faces (Y)
    hook_top = zc - 0.15
    for x in (-LATCH_X, LATCH_X):
        x0, x1 = x - TAB_W / 2, x + TAB_W / 2
        zt = RIM + TAB_TOP
        # 45 degree web joining the tab's top to the wall (prints unsupported with the lid upside down)
        web = [(FO + 0.5, zt + (FO - to) + 1.5), (to, zt + 1.0), (to, zt), (FO + 0.5, zt)]
        lid += yz_prism(web, x0, x1)
        lid += yz_prism([(to, zt + 0.5), (ti, zt + 0.5), (ti, hook_top - 2.2), (to, hook_top - 2.2)], x0, x1)
        # hook: flat top under the ridge, ramped underside
        lid += yz_prism([(ti - 0.3, hook_top), (ti + HOOK_IN, hook_top), (ti + HOOK_IN, hook_top - 1.0),
                         (ti - 0.3, hook_top - 2.2)], x0, x1)
        # pull lip
        lid += yz_prism([(to + 0.3, hook_top - 2.2), (to - 2.0, hook_top - 2.2), (to - 2.0, hook_top - 1.2),
                         (to + 0.3, hook_top + 0.8)], x0, x1)
    lid.label = "lid"
    lid.color = "#e8e3d6"
    return lid


def screw(side):
    a, _, _ = hinge_spans(side)
    if side > 0:
        seat = a[1] - CBORE_DEPTH
        head = x_cyl(HEAD_D / 2, seat, seat + HEAD_H, AY, RIM)
        shank = x_cyl(1.5, seat - SCREW_L, seat, AY, RIM)
    else:
        seat = a[0] + CBORE_DEPTH
        head = x_cyl(HEAD_D / 2, seat - HEAD_H, seat, AY, RIM)
        shank = x_cyl(1.5, seat, seat + SCREW_L, AY, RIM)
    s = head + shank
    s.label = f"m3x30_{'right' if side > 0 else 'left'}"
    s.color = "#3a3a3a"
    return s


@model
def base():
    return base_body()


@model
def lid():
    return lid_body()


@model
def lid_print():
    """The lid as it prints: upside down, its top on the bed."""
    part = bd.Pos(0, 0, RIM + LID_H) * bd.Rot(180, 0, 0) * lid().shape
    part.label = "lid_print"
    return part


def case_at(angle):
    hinge = bd.Pos(0, AY, RIM) * bd.Rot(-angle, 0, 0) * bd.Pos(0, -AY, -RIM)
    b = base().shape
    l = hinge * lid().shape
    l.label = "lid"
    return bd.Compound(children=[b, l, screw(1), screw(-1)], label="peptide_case")


@model
def case_closed():
    return case_at(0)


@model
def case_ajar():
    return case_at(40)


@model
def case_open():
    return case_at(105)


if __name__ == "__main__":
    base()
    lid()
    lid_print()
    case_closed()
    case_ajar()
    case_open()
