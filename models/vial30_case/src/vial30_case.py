"""Case for ten 30 ml vials standing in two rows of five, with a box for loose desiccant beads that
snaps into the lid and pulls out by hand. Shell, hinges and latches are those of ../rugged_case: six M3 x 30 socket
cap screws, a pin in each of two hinges, and a pivot and a catch for each of two latches. FDM.

Print `base` open side up, `lid_print` top face down, `tray` floor down, `tray_cover` wide face down, `latch` on its side (twice).
"""
import math

import build123d as bd
from cad import model

# =============================== PARAMETERS (mm) ===============================
# --- Contents ---
V30_D, V30_H = 26.8, 60.5   # by the printed gauge and the tape; cap on
COLS, ROWS = 5, 2
GEL_H = 7.0                 # height over the tray's floor, for the beads and the cover on them
# --- Fits ---
POCKET_CLEAR = 0.6
PITCH = 29.2                # leaves 1.8 mm of wall between pockets
FOAM_T, PRESS = 3.0, 1.0    # foam strips under the tray, and how far the vials stand into them
DECK_H = 30.0               # depth of the pockets
SIDE, BACK, FRONT = 0.9, 0.9, 1.8   # pocket to inside wall; the front is what the lid swings past
# --- Body ---
WALL, FLOOR, LID_TOP = 3.0, 2.4, 2.4
INNER_R = 9.0               # inside vertical corners; outside is this + WALL
EDGE_C = 2.5                # chamfer round the floor and the lid top
BASE_IN = 48.5              # interior height below the parting plane
BAND_OUT, BAND_H = 3.0, 5.0 # rim band, on the base and on the lid
RIB_OUT, RIB_W = 4.6, 7.0
RIBS_Y = (-10.0, 10.0)      # on both ends
RIBS_X = (-9.0, 9.0)        # front and back, between the hinges and the latches
TONGUE_IN, TONGUE_T, TONGUE_H, TONGUE_GAP = 2.0, 1.8, 2.5, 0.3  # tongue: from the inside face
# --- Desiccant tray ---
TRAY_GAP, TRAY_T = 0.3, 1.6         # to the lid's walls; floor and wall thickness
TAB_W, TAB_T, TAB_X = 10.0, 1.0, 38.0       # snap tabs, two in each long wall, at +- TAB_X
TAB_IN = 8.0                # how far their side cuts run in through the floor, which lets them flex
SNAP = 0.4                  # how far each tab bends in on its way past the lid's wall
GRIP_W, GRIP_IN, GRIP_LIP = 24.0, 15.0, 4.0 # finger notch in each end; the floor overhangs it as a lip
VENT_W, VENT_L, VENT_DY = 1.0, 11.0, 2.4    # slots narrower than the beads; rows this far apart
VENT_ROWS = (-3, -2, -1, 0, 1, 2, 3)
# the bead box in the tray, and its cover: a dovetail that slides out at the +X end
BOX_Y, BOX_SHELF, BOX_WALL = 18.2, 1.6, 1.3 # half width inside, ledge under the cover, wall beside the groove
COVER_T, COVER_EDGE, COVER_GAP = 1.6, 0.5, 0.2      # thickness, upright part of the edge, play each side
CLICK = 0.25                # how far each prong of the cover bends in before it clicks home
CLICK_X, CLICK_R = 68.0, 3.0
PRONG_Y = 15.6              # inner edge of the prongs: slim enough to bend by thumb
# --- Screws: M3 x 30 socket cap ---
SCREW_L, SCREW_D, HEAD_D, HEAD_H = 30.0, 3.0, 5.5, 3.0
CLEAR_D, THREAD_D = 3.4, 2.8
CBORE_D, CBORE_H = 6.0, 3.2
# --- Hinge and latch ears ---
EAR_R = 4.6
EAR_A, MID, EAR_B, SIDE_GAP = 8.2, 15.4, 10.0, 0.3   # head ear, moving part, threaded ear
EAR_OUTER_X = 62.0          # outer face of the head ear, from the centre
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

IW = (COLS - 1) * PITCH + V30_D + POCKET_CLEAR + 2 * SIDE
ID = (ROWS - 1) * PITCH + V30_D + POCKET_CLEAR + BACK + FRONT
VIAL_TOP = FLOOR + V30_H
TRAY_Z = VIAL_TOP - PRESS + FOAM_T          # underside of the tray
IN_H = TRAY_Z + TRAY_T + GEL_H - FLOOR
LID_IN = IN_H - BASE_IN
W, D = IW + 2 * WALL, ID + 2 * WALL
RIM = FLOOR + BASE_IN
LID_H = LID_IN + LID_TOP
TOP = RIM + LID_H
POS = [((i - (COLS - 1) / 2) * PITCH, ID / 2 - BACK - (V30_D + POCKET_CLEAR) / 2 - j * PITCH)
       for j in range(ROWS) for i in range(COLS)]
SNAP_Z = TOP - LID_TOP - 1.7                # middle of the snap bumps, near the tabs' free ends
HINGE_S = BAND_OUT + SWING_GAP + EAR_R      # hinge axis outboard of the wall
LATCH_S = BAND_OUT + EAR_R                  # pivot and catch axes outboard of the wall
PIVOT_Z, CATCH_Z = RIM + PIVOT_DZ, RIM + CATCH_DZ
REACH = CATCH_Z - PIVOT_Z
MIN_Z = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


# --- shell, hinges and latches, as in rugged_case ------------------------------------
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


# --- parts -----------------------------------------------------------------------
def base_body():
    deck = rbox(IW + 1, ID + 1, DECK_H + 0.5, INNER_R + 0.5, FLOOR - 0.5)
    for p in POS:
        deck -= cyl(V30_D + POCKET_CLEAR, 100, *p, FLOOR)
        hole = bd.Pos(*p, FLOOR + DECK_H) * bd.Cone((V30_D + POCKET_CLEAR) / 2, (V30_D + POCKET_CLEAR) / 2 + 0.8, 0.8,
                                                   align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        deck -= hole                                        # a lead-in round each mouth
    body = base_shell(IW, ID, 0, (1, -1), EAR_OUTER_X, ribs(BASE_RIB, W)) + deck
    body.label, body.color = "base", "#3b4046"
    return body


def ridge(x, side, out, h, w):
    """A 45 degree ridge on a tab: `out` proud of the lid's inside face, `h` high at that face."""
    y = side * ID / 2
    pts = [bd.Vector(x - w / 2, y + side * s, SNAP_Z + z) for s, z in
           ((-TRAY_GAP - 0.4, h / 2 + TRAY_GAP + 0.4), (out, h / 2 - out), (out, -h / 2 + out), (-TRAY_GAP - 0.4, -h / 2 - TRAY_GAP - 0.4))]
    return bd.extrude(bd.Face(bd.Wire.make_polygon(pts, close=True)), w, dir=(1, 0, 0))


TABS = [(x, side) for x in (-TAB_X, TAB_X) for side in (1, -1)]


def lid_body():
    body = lid_shell(IW, ID, (1, -1), EAR_OUTER_X, ribs(LID_RIB, W))
    for x, side in TABS:
        body -= ridge(x, side, SNAP + 0.15, 2 * SNAP + 1.0, TAB_W + 1)
    body.label, body.color = "lid", "#4a5058"
    return body


def tray_body():
    """In its place in the lid: floor down, open towards the lid's ceiling."""
    w, d, r = IW - 2 * TRAY_GAP, ID - 2 * TRAY_GAP, INNER_R - TRAY_GAP
    h = TOP - LID_TOP - 0.2 - TRAY_Z
    t = rbox(w, d, h, r, TRAY_Z)
    cave = rbox(w - 2 * TRAY_T, d - 2 * TRAY_T, 50, r - TRAY_T, TRAY_Z + TRAY_T)
    for s in (1, -1):       # the wall goes round each finger notch
        cave -= bd.Pos(s * w / 2, 0, TRAY_Z) * bd.Box(2 * (GRIP_IN + TRAY_T), GRIP_W + 2 * TRAY_T, 60, align=MIN_Z)
    t -= cave
    for s in (1, -1):
        t -= bd.Pos(s * w / 2, 0, TRAY_Z + TRAY_T) * bd.Box(2 * GRIP_IN, GRIP_W, 60, align=MIN_Z)
        t -= bd.Pos(s * w / 2, 0, TRAY_Z - 1) * bd.extrude(bd.RectangleRounded(2 * (GRIP_IN - GRIP_LIP), GRIP_W, 5), 60)
    for x, side in TABS:    # thinned, cut free at both sides, with a bump that snaps into the lid
        y = side * d / 2
        for e in (1, -1):
            t -= bd.Pos(x + e * (TAB_W / 2 + 0.5), y, TRAY_Z - 1) * bd.Box(1, 2 * TAB_IN, 60, align=MIN_Z)
        t -= bd.Pos(x, y - side * (TAB_T + 1), TRAY_Z + TRAY_T) * bd.Box(TAB_W, 2, 60, align=MIN_Z)
        t += ridge(x, side, SNAP, 2 * SNAP + 0.6, TAB_W - 2)
    # the bead box: walls across the tray, a ledge and a dovetail groove for the cover
    x1, top = w / 2 - GRIP_IN, TRAY_Z + h
    ins = rbox(w - 1, d - 1, h - 0.5, r - 0.5, TRAY_Z + 0.5)
    rail = BOX_Y + BOX_SHELF + BOX_WALL
    box = span(-x1, x1, -rail, rail, TRAY_Z + 0.5, top)
    for s in (1, -1):
        box += span(x1 - 1, w / 2, s * BOX_Y, s * rail, TRAY_Z + 0.5, top)
        box += span(CLICK_X - 5, w / 2, s * BOX_Y, s * (rail + 1.2), TRAY_Z + 0.5, top)
    box -= span(-x1 + 2 * TRAY_T, x1 - TRAY_T, -BOX_Y, BOX_Y, TRAY_Z + TRAY_T, top + 1)
    t += box & ins
    t -= dovetail(BOX_Y + BOX_SHELF, -x1 + TRAY_T, w, COVER_Z, 4)
    for s in (1, -1):
        t -= click(s, COVER_GAP + CLICK + 0.1, CLICK_R + 0.3, 4)
    mid = (POS[0][1] + POS[-1][1]) / 2
    for y in (mid + k * VENT_DY for k in VENT_ROWS):    # vents between the rows, clear of the foam strips
        for i in range(-3, 4):
            t -= bd.Pos(i * (VENT_L + 4), y, TRAY_Z - 1) * bd.extrude(bd.SlotOverall(VENT_L, VENT_W), TRAY_T + 2)
    t.label, t.color = "tray", "#d9dde1"
    return t


COVER_Z = TRAY_Z + TRAY_T + GEL_H - 0.2 - COVER_T - 0.1     # underside of the cover, 0.1 below flush


def span(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * bd.Box(abs(x1 - x0), abs(y1 - y0), z1 - z0, align=MIN_Z)


def dovetail(hw, x0, x1, z0, t):
    """A plate whose long edges and -X end lean in at 45 degrees above COVER_EDGE."""
    e, k = COVER_EDGE, t - COVER_EDGE
    yz = [bd.Vector(x0, y, z0 + z) for y, z in ((-hw, 0), (hw, 0), (hw, e), (hw - k, t), (k - hw, t), (-hw, e))]
    xz = [bd.Vector(x, -hw, z0 + z) for x, z in ((x0, 0), (x1, 0), (x1, t), (x0 + k, t), (x0, e))]
    return bd.extrude(bd.Face(bd.Wire.make_polygon(yz, close=True)), x1 - x0, dir=(1, 0, 0)) \
        & bd.extrude(bd.Face(bd.Wire.make_polygon(xz, close=True)), 2 * hw, dir=(0, 1, 0))


def click(s, out, r, t):
    """The bump on a prong of the cover, or its hollow in the tray: `out` beyond the cover's edge."""
    hw = BOX_Y + BOX_SHELF - COVER_GAP + out
    return dovetail(hw, 0, 100, COVER_Z, t) & cyl(2 * r, t, CLICK_X, s * (hw - r), COVER_Z)


def cover_body():
    """In its place on the bead box. Two prongs run past the finger notch to the lid's end wall, so
    the cover cannot slide open in the case; out of it, their bumps hold it."""
    w = IW - 2 * TRAY_GAP
    x1 = w / 2 - GRIP_IN
    c = dovetail(BOX_Y + BOX_SHELF - COVER_GAP, -x1 + TRAY_T + COVER_GAP, w / 2 - 0.2, COVER_Z, COVER_T)
    c -= span(x1, w, -PRONG_Y, PRONG_Y, COVER_Z - 1, COVER_Z + 9)
    for s in (1, -1):
        c += click(s, COVER_GAP + CLICK, CLICK_R, COVER_T)
    for x in (44, 47, 50, 53):                  # grooves for the thumb that pushes it open
        c -= bd.Pos(x, 0, COVER_Z + COVER_T) * bd.Rot(0, 45, 0) * bd.Box(0.8, 24, 0.8)
    c.label, c.color = "tray_cover", "#f2c14e"
    return c


def contents():
    out = []
    for i, p in enumerate(POS):
        v = cyl(V30_D, V30_H, *p, FLOOR)
        v.label, v.color = f"vial_{i + 1}", "#c96f52"
        out.append(v)
    return out


STRIP = (116.0, 12.0)       # foam strips, one over each row


def foam(squash=0.0):
    f = None
    for y in (POS[0][1], POS[-1][1]):
        s = bd.Pos(0, y, TRAY_Z - FOAM_T + squash) * bd.Box(*STRIP, FOAM_T - squash, align=MIN_Z)
        f = s if f is None else f + s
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
def tray():
    part = bd.Pos(0, 0, -TRAY_Z) * tray_body()
    part.label = "tray"
    return part


@model
def tray_cover():
    part = bd.Pos(0, 0, -COVER_Z) * cover_body()
    part.label = "tray_cover"
    return part


@model
def latch():
    return latch_body()


def case_at(angle=0.0, swing=0.0, filled=True, out=0.0):
    r = lid_swing(angle, D)
    parts = [base().shape]
    top = [lid().shape, bd.Pos(0, 0, -out) * tray_body(), bd.Pos(0, 0, -out) * cover_body()] + ([foam()] if filled else [])
    for side in (1, -1):
        parts += [place_latch(latch().shape, side, swing, D),
                  screw(side, HINGE_S, RIM, True, D, "hinge"), screw(side, LATCH_S, PIVOT_Z, False, D, "pivot")]
        top.append(screw(side, LATCH_S, CATCH_Z, False, D, "catch"))
    for t in top:
        q = r * t
        q.label, q.color = t.label, t.color
        parts.append(q)
    return bd.Compound(children=parts + (contents() if filled else []), label="vial30_case")


@model
def case_closed():
    return case_at()


@model
def case_open():
    return case_at(OPEN_MAX, 120)


if __name__ == "__main__":
    for m in (base, lid, lid_print, tray, tray_cover, latch, case_closed, case_open):
        m()
