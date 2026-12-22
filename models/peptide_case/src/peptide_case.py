"""Peptide travel case: 1x 30 ml, 2x 10 ml and 8x 3 ml vials, a bay for 1 ml insulin
syringes and a pocket for alcohol prep pads. A base and a lid printed separately (FDM,
PETG or PLA), joined by two hinges whose pins are M3 x 30 socket head screws: the head
sits in a counterbore, the shank runs free through the lid knuckle and self-taps into a
2.6 mm pilot in the far base knuckle. Two printed latch clips close the front, each pivoting
on another M3 x 30 screw in knuckles on the lid's front: four screws in all. A clip's hook
snaps under a bar on the base; its hook sits outboard of the pivot, so pulling the lid only
pulls the clip tighter.

Print the base as modelled (floor down), the lid upside down (`lid_print`) and two clips
lying on their backs (`latch_print`).
Check: cad model dfm "$ID" --process printing --technology fdm --material petg
"""
import math

import build123d as bd
from cad import model

# --- Contents (mm). Hole = vial diameter + clearance. --------------------------
VIAL30_OD = 25.4                  # the 30 ml vial: 1 in diameter, 60 mm long, lying on its side
VIAL30_D, VIAL30_L = 27.0, 63.0   # its cradle
VIAL10_HOLE, VIAL10_H = 25.5, 50.0  # 3x 10 ml vial, ~24 mm OD, ~50 mm tall, stands
VIAL3_HOLE, VIAL3_H = 18.0, 38.0    # 3 ml vial, ~16-17 mm OD, ~35-38 mm tall, stands
VIAL3_PITCH = 22.0
PAD_POCKET = (40.0, 66.0)  # X, Y: prep pads (~60 x 30 mm) stand on their long edge, faces along X
PAD_H = 30.0
HOLD_GAP = 1.5             # lid ceiling / ribs above the vial tops

# --- Shell ---------------------------------------------------------------------
IW, ID = 202.0, 172.0       # interior width (X) and depth (Y); syringes run front to back
VIAL_ZONE_W = 92.0          # left: vial deck; right: open syringe bay
WALL = 2.4
FLOOR = 2.4
VIAL_TOP = 50.0             # every standing vial's top, above the floor
INNER_H = VIAL_TOP + HOLD_GAP
BASE_INNER_H = 34.0
LID_INNER_H = INNER_H - BASE_INNER_H
CORNER_R = 6.0
W, D = IW + 2 * WALL, ID + 2 * WALL
RIM = FLOOR + BASE_INNER_H          # parting plane, from the base's underside
LID_H = LID_INNER_H + FLOOR

BLOCK_H = 28.0                      # vial deck height above the floor
DEPTH10 = BLOCK_H                   # 10 ml vials sit on the floor
DEPTH3 = BLOCK_H - (VIAL_TOP - VIAL3_H)   # 3 ml holes shallower, so their tops meet the lid too

TONGUE_H, TONGUE_T, TONGUE_GAP = 2.5, 1.0, 0.4

# --- Hinge (M3 x 30 socket head screw as the pin) ------------------------------
KR = 5.5                    # knuckle radius
AXIS_GAP = 0.5              # knuckle to opposite wall
AY = D / 2 + KR + AXIS_GAP  # hinge axis, Y
SCREW_L, HEAD_D, HEAD_H = 30.0, 5.5, 3.0
CLEAR_D, PILOT_D = 3.4, 2.6
CBORE_D, CBORE_DEPTH = 6.2, 3.4
KN_A, KN_LID, KN_B, KN_GAP = 13.5, 9.0, 11.0, 0.5
HINGE_OUTER_X = 82.0

# --- Latch clips (each pivots on an M3 x 30 screw in knuckles on the lid's front) ---
LATCH_X = 62.0                  # clip centres, +-X
LKR = 5.0                       # latch knuckle radius
LATCH_AXIS_DZ = 8.5             # pivot above the rim
BAR_DZ = -9.0                   # catch bar centre, below the rim
BAR_R = 2.0
BAR_OUT = 1.5                   # bar centre outboard of the pivot: the over-centre that locks it
CLIP_T = 2.5
CLIP_W = 26.0
HOOK_T = 2.5
SNAP = 0.8                      # height of the snap lip on the hook (about 0.6 mm interference)

FO = -D / 2                                # front outer face, Y
LAY = FO - LKR - 0.5                       # latch pivot, Y
LAZ = RIM + LATCH_AXIS_DZ                  # latch pivot, Z
BAR_Y = LAY - BAR_OUT
BAR_Z = RIM + BAR_DZ


MIN_Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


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


def latch_spans(side):
    """X spans of (lid A with counterbore, clip, lid B with pilot) for the clip at side +1 or -1."""
    xc = side * LATCH_X
    m = (xc - KN_LID / 2, xc + KN_LID / 2)
    if side > 0:
        a = (m[1] + KN_GAP, m[1] + KN_GAP + KN_A)
        b = (m[0] - KN_GAP - KN_B, m[0] - KN_GAP)
    else:
        a = (m[0] - KN_GAP - KN_A, m[0] - KN_GAP)
        b = (m[1] + KN_GAP, m[1] + KN_GAP + KN_B)
    return a, m, b


def screw_holes(a, b, mid, side, y, z, mid_is_self):
    """Clearance + counterbore in A (outer end), pilot in B; clearance in the middle knuckle."""
    cuts = x_cyl(CLEAR_D / 2, min(a) - 0.1, max(a) + 0.1, y, z) + x_cyl(PILOT_D / 2, min(b) - 0.1, max(b) + 0.1, y, z)
    outer = a[1] if side > 0 else a[0]
    c0 = outer - CBORE_DEPTH if side > 0 else outer - 0.1
    cuts += x_cyl(CBORE_D / 2, c0, c0 + CBORE_DEPTH + 0.1, y, z)
    return cuts


def base_body():
    shell = rounded_box(W, D, RIM, CORNER_R) - rounded_box(IW, ID, RIM, CORNER_R - WALL, FLOOR)
    # alignment tongue on the inside of the rim
    shell += rounded_box(IW + 2 * TONGUE_T, ID + 2 * TONGUE_T, TONGUE_H, CORNER_R - WALL + TONGUE_T, RIM) - \
        rounded_box(IW, ID, TONGUE_H, CORNER_R - WALL, RIM)

    # vial / pad deck on the left; the syringe bay is the open floor to its right
    x0, x1 = -IW / 2, -IW / 2 + VIAL_ZONE_W
    deck = bd.Pos((x0 + x1) / 2 - 0.05, 0, FLOOR) * bd.Box(x1 - x0 + 0.1, ID + 0.1, BLOCK_H, align=MIN_Z)
    top = FLOOR + BLOCK_H
    cuts = []
    # column 1: 8 x 3 ml in a 2 x 4 grid, then the pad pocket
    c1 = x0 + 3 + VIAL3_HOLE / 2
    for i in range(2):
        for j in range(4):
            cuts.append(bd.Pos(c1 + i * VIAL3_PITCH, -ID / 2 + 3 + VIAL3_HOLE / 2 + j * VIAL3_PITCH, top - DEPTH3)
                        * bd.Cylinder(VIAL3_HOLE / 2, DEPTH3 + 1, align=MIN_Z))
    pw, pd = PAD_POCKET
    pcx, pcy = x0 + 3 + pw / 2, ID / 2 - 8 - pd / 2
    cuts.append(bd.Pos(pcx, pcy, FLOOR) * bd.Box(pw, pd, BLOCK_H + 1, align=MIN_Z))
    cuts.append(bd.Pos(pcx, pcy + pd / 2, FLOOR + 8) * bd.Cylinder(10, BLOCK_H, align=MIN_Z))   # finger notch
    # column 2: the 30 ml cradle (vial lying front to back), then 2 x 10 ml
    c2 = (x0 + 3 + pw + 4 + x1 - 3) / 2
    y30 = -ID / 2 + 3 + VIAL30_L / 2
    r30 = VIAL30_D / 2
    cuts.append(bd.Pos(c2, y30, FLOOR + r30) * bd.Rot(90, 0, 0) * bd.Cylinder(r30, VIAL30_L))
    cuts.append(bd.Pos(c2, y30, FLOOR + r30) * bd.Box(VIAL30_D, VIAL30_L, BLOCK_H, align=MIN_Z))
    cuts.append(bd.Pos(c2 + 10, y30, FLOOR + 12) * bd.Box(VIAL30_D + 10 + 20, 24, BLOCK_H, align=MIN_Z))  # finger notch, open to the bay
    for k in range(3):
        y = -ID / 2 + 3 + VIAL30_L + 6 + VIAL10_HOLE / 2 + k * (VIAL10_HOLE + 4)
        cuts.append(bd.Pos(c2, y, top - DEPTH10) * bd.Cylinder(VIAL10_HOLE / 2, DEPTH10 + 1, align=MIN_Z))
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

    # catch bars for the latch clips: a round bar on a web whose underside rises at 45 degrees
    for side in (1, -1):
        a_, m_, b_ = latch_spans(side)
        x0, x1 = side * LATCH_X - CLIP_W / 2, side * LATCH_X + CLIP_W / 2
        d_v = FO - (BAR_Y + 0.5)                  # a web vertex inside the bar
        web = [(FO + 0.3, BAR_Z + 1.8 - d_v - 0.3), (BAR_Y + 0.5, BAR_Z + 1.8), (BAR_Y + 0.5, BAR_Z + 3.0),
               (FO + 0.3, BAR_Z + 3.0)]
        body += yz_prism(web, x0, x1) + x_cyl(BAR_R, x0, x1, BAR_Y, BAR_Z)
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

    # hold-down ribs: the ceiling keeps the standing vials in their holes; ribs reach the
    # lying 30 ml vial and the pads
    x0 = -IW / 2
    pw, pd = PAD_POCKET
    c2 = (x0 + 3 + pw + 4 + x0 + VIAL_ZONE_W - 3) / 2
    ceil = FLOOR + INNER_H
    y30 = -ID / 2 + 3 + VIAL30_L / 2
    z30 = FLOOR + VIAL30_OD + HOLD_GAP
    lid += bd.Pos(c2, y30, z30) * bd.Box(3, VIAL30_L - 16, ceil - z30 + 0.5, align=MIN_Z)
    zp = FLOOR + PAD_H + HOLD_GAP
    pcy = ID / 2 - 8 - pd / 2
    for dx in (-pw / 4, pw / 4):
        lid += bd.Pos(x0 + 3 + pw / 2 + dx, pcy - 4, zp) * bd.Box(3, pd - 20, ceil - zp + 0.5, align=MIN_Z)

    # latch pivot knuckles (A and B of each clip), braced up to the lid top at 45 degrees
    for side in (1, -1):
        a_, m_, b_ = latch_spans(side)
        for x0, x1 in (a_, b_):
            reach = FO - (LAY - LKR)
            web = [(FO + 0.3, LAZ), (FO + 0.3, RIM + LID_H), (LAY - LKR, RIM + LID_H - reach - 0.3), (LAY - LKR, LAZ)]
            lid += yz_prism(web, x0, x1) + x_cyl(LKR, x0, x1, LAY, LAZ)
        lid -= screw_holes(a_, b_, m_, side, LAY, LAZ, False)
    lid.label = "lid"
    lid.color = "#e8e3d6"
    return lid


def latch_body(side):
    """One clip, closed, in the case's frame."""
    _, m, _ = latch_spans(side)
    xc = side * LATCH_X
    x0, x1 = xc - CLIP_W / 2, xc + CLIP_W / 2
    pin = LAY - BAR_Y                                 # = BAR_OUT
    p_in = BAR_Y - BAR_R - 0.5                        # clip inner face
    p_out = p_in - CLIP_T
    hook_top = BAR_Z - BAR_R - 0.2
    hook_bot = hook_top - HOOK_T
    tip = BAR_Y + BAR_R + 1.0                          # hook reaches past the bar's inner side
    top = LAZ - 4.0                                    # plate stops clear of the lid knuckles
    clip = yz_prism([(p_out, hook_bot), (p_in + 0.01, hook_bot), (p_in + 0.01, top), (p_out, top)], x0, x1)
    clip += yz_prism([(p_in - 0.3, hook_bot), (tip, hook_bot), (tip, hook_top), (p_in - 0.3, hook_top)], x0, x1)
    lip0 = BAR_Y + BAR_R + 0.2                         # snap lip, just inboard of the bar
    clip += yz_prism([(lip0, hook_top - 0.3), (tip, hook_top - 0.3), (tip, hook_top + SNAP), (lip0, hook_top + SNAP)], x0, x1)
    # knuckle on the pivot, joined to the plate
    clip += yz_prism([(p_out, top - 0.3), (LAY, top - 0.3), (LAY, LAZ), (p_out, LAZ)], *m)
    clip += x_cyl(LKR, *m, LAY, LAZ)
    clip -= x_cyl(CLEAR_D / 2, m[0] - 0.1, m[1] + 0.1, LAY, LAZ)
    # finger pull at the bottom
    clip += yz_prism([(p_out + 0.3, hook_bot), (p_out - 3.0, hook_bot), (p_out - 3.0, hook_bot + 1.2),
                      (p_out + 0.3, hook_bot + 4.5)], x0, x1)
    clip.label = f"latch_{'right' if side > 0 else 'left'}"
    clip.color = "#d9d2c0"
    return clip


def screw(side, spans=None, y=None, z=None, name="hinge"):
    a = (spans or hinge_spans)(side)[0]
    y = AY if y is None else y
    z = RIM if z is None else z
    if side > 0:
        seat = a[1] - CBORE_DEPTH
        head = x_cyl(HEAD_D / 2, seat, seat + HEAD_H, y, z)
        shank = x_cyl(1.5, seat - SCREW_L, seat, y, z)
    else:
        seat = a[0] + CBORE_DEPTH
        head = x_cyl(HEAD_D / 2, seat - HEAD_H, seat, y, z)
        shank = x_cyl(1.5, seat, seat + SCREW_L, y, z)
    s = head + shank
    s.label = f"m3x30_{name}_{'right' if side > 0 else 'left'}"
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


@model
def latch():
    return latch_body(1)


@model
def latch_print():
    """A clip as it prints: on its back, the plate's outer face on the bed."""
    c = latch().shape
    part = bd.Rot(90, 0, 0) * c
    bb = part.bounding_box()
    part = bd.Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part
    part.label = "latch_print"
    return part


def case_at(angle, latch_angle=0.0):
    """Lid opened by `angle`; clips swung outward on their pivots by `latch_angle`."""
    hinge = bd.Pos(0, AY, RIM) * bd.Rot(-angle, 0, 0) * bd.Pos(0, -AY, -RIM)
    swing = bd.Pos(0, LAY, LAZ) * bd.Rot(latch_angle, 0, 0) * bd.Pos(0, -LAY, -LAZ)
    b = base().shape
    l = hinge * lid().shape
    l.label = "lid"
    parts = [b, l, screw(1), screw(-1)]
    for side in (1, -1):
        c = hinge * swing * (latch().shape if side > 0 else bd.mirror(latch().shape, about=bd.Plane.YZ))
        c.label = f"latch_{'right' if side > 0 else 'left'}"
        c.color = "#d9d2c0"
        sc = hinge * screw(side, latch_spans, LAY, LAZ, "latch")
        parts += [c, sc]
    return bd.Compound(children=parts, label="peptide_case")


@model
def case_closed():
    return case_at(0)


@model
def case_snapping():
    """A clip part way through its snap: the lip rides over the bar."""
    return case_at(0, -3.0)


@model
def case_ajar():
    return case_at(40, -100)


@model
def case_open():
    return case_at(105, -100)


if __name__ == "__main__":
    base()
    lid()
    lid_print()
    latch()
    latch_print()
    case_closed()
    case_snapping()
    case_ajar()
    case_open()
