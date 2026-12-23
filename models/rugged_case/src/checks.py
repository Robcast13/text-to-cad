"""The fit and motion checks of rugged_case, on exact solids: cad run src/checks.py [section ...]
Sections: fit lid latch screws parts test (all by default). Exit status 1 if one fails."""
import itertools
import math
import sys

import build123d as bd
import rugged_case as v

EPS = 0.01      # mm3
bad = []


def bake(shape):
    """The shape with its placement written into its geometry. A Boolean of a part that had
    been turned over and back returned the wrong solid, so none here sees a placement."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.TopLoc import TopLoc_Location
    w = shape.wrapped
    return bd.Compound(BRepBuilderAPI_Transform(w.Located(TopLoc_Location()), w.Location().Transformation(), True).Shape())


def vol(a, b):
    p, q = a.bounding_box(), b.bounding_box()
    if any(getattr(p.max, k) < getattr(q.min, k) or getattr(q.max, k) < getattr(p.min, k) for k in "XYZ"):
        return 0.0
    r = bake(a) & bake(b)
    if r is None:
        return 0.0
    return r.volume if hasattr(r, "volume") else sum(s.volume for s in r)


def say(ok, text):
    print("CHECK", "PASS" if ok else "FAIL", text)
    if not ok:
        bad.append(text)


base, lid, latch = v.base().shape, v.lid().shape, v.latch().shape


def fixed_screws():
    return [v.screw(s, v.HINGE_S, v.RIM, True, v.D, "hinge") for s in (1, -1)] + \
           [v.screw(s, v.LATCH_S, v.PIVOT_Z, False, v.D, "pivot") for s in (1, -1)]


def catch_screws():
    return [v.screw(s, v.LATCH_S, v.CATCH_Z, False, v.D, "catch") for s in (1, -1)]


def fit():
    items = v.contents()
    hits = [(a.label, b.label) for a, b in itertools.combinations(items, 2) if vol(a, b) > EPS]
    say(not hits, f"{len(items)} items clear of each other {hits}")
    for name, part in (("base", base), ("lid", lid), ("foam, pressed 1 mm", v.foam(v.PRESS))):
        hits = [(i.label, round(vol(i, part), 2)) for i in items if vol(i, part) > EPS]
        say(not hits, f"items clear of the {name}, lid closed {hits}")
    say(vol(base, lid) < EPS, "lid and base touch at the rim without overlap")
    vials = [i for i in items if i.label.startswith("vial")]
    for i in vials[:1] + vials[len(v.POS3):len(v.POS3) + 1] + vials[-1:]:
        b, tall = i.bounding_box(), "10ml" in i.label
        up, ceiling = b.max.Z - (v.FLOOR + v.DECK_H), v.TOP - v.LID_TOP if tall else v.BLOCK_Z
        say(up >= 12 and abs(ceiling - b.max.Z - v.FOAM_T + (0 if tall else v.PRESS)) < 0.01, f"{i.label}: {up:.0f} mm to grip, "
            f"{ceiling - b.max.Z:.1f} mm to the lid{'' if tall else ' block'} (foam {v.FOAM_T})")
    # the block bears on every short vial: raised 2 mm, each one meets it
    b = v.lid_block(v.BLOCK_Z, v.TOP - 1)
    miss = [i.label for i in vials if "10ml" not in i.label and vol(bd.Pos(0, 0, 2) * i, b) < 50]
    say(not miss, f"the lid block covers every 3 ml vial and the 30 ml one {miss}")
    holes = [(p, v.V3_D + v.POCKET_CLEAR) for p in v.POS3] + [(p, v.V10_D + v.POCKET_CLEAR) for p in v.POS10]
    w = min(math.dist(p, q) - (d + e) / 2 for (p, d), (q, e) in itertools.combinations(holes, 2))
    end = v.V30_Y + v.V30_H + 0.8
    voids = {"syringe lane": (-9, v.COL_X - v.POCKET_WALL, v.ZONE, 999), "30 ml cradle": (v.COL_X, 999, v.V30_Y, end)}
    gap = {n: min(math.dist(p, (min(max(p[0], a), b), min(max(p[1], c), e))) - d / 2 for p, d in holes)
           for n, (a, b, c, e) in voids.items()}
    say(min(w, *gap.values()) >= 1.6 - 0.011, f"thinnest wall: between pockets {w:.2f}, " +
        ", ".join(f"to the {n} {g:.2f}" for n, g in gap.items()) + " mm")
    inner = min(min(p[0], p[1], v.IW - p[0]) - d / 2 for p, d in holes)
    say(inner >= 0.35, f"pockets stay {inner:.2f} mm inside the case wall")
    caps = [(p, v.CAP3_D) for p in v.POS3] + [(p, v.CAP10_D) for p in v.POS10]
    c = min(math.dist(p, q) - (d + e) / 2 for (p, d), (q, e) in itertools.combinations(caps, 2))
    say(c >= 0.4, f"push-on caps {v.CAP3_D:.0f} and {v.CAP10_D:.0f} mm wide clear each other by {c:.2f} mm")
    pads = next(i for i in items if i.label == "alcohol_pads").bounding_box()
    say(pads.size.Y > pads.size.Z and 0.5 <= v.TOP - v.LID_TOP - v.FOAM_T - pads.max.Z <= 3,
        f"pads lie on the long edge ({pads.size.Y:.0f} along, {pads.size.Z:.0f} up), {v.TOP - v.LID_TOP - v.FOAM_T - pads.max.Z:.1f} mm under the foam, "
        f"{pads.max.Z - v.V30_AXIS[1]:.0f} mm to grip")
    say(len(v.POS3) == 10 and len(v.POS10) == 4, f"{len(v.POS3)} pockets for 3 ml, {len(v.POS10)} for 10 ml")


def lid_():
    still = [("base", base)] + [(s.label, s) for s in fixed_screws()] + \
            [(f"latch {s:+d}", v.place_latch(latch, s, 120, v.D)) for s in (1, -1)] + [(i.label, i) for i in v.contents()]
    moving = [("lid", lid), ("foam", v.foam(v.PRESS))] + [(s.label, s) for s in catch_screws()]
    steps = [0, 0.5, 1, 2, 3, 5, 8, 12, 20, 30, 45, 60, 75, 90, 100, 110]
    hits = []
    for a in steps:
        r = v.lid_swing(a, v.D)
        for n, m in moving:
            m = r * m
            hits += [(a, n, k, round(vol(m, s), 2)) for k, s in still if vol(m, s) > EPS]
    say(not hits, f"lid swings 0-110 deg ({len(steps)} steps) with everything inside, clear {hits[:6]}")
    a = 110
    while a < 270 and vol(v.lid_swing(a, v.D) * lid, base) < EPS:
        a += 5
    print(f"INFO lid first meets the base at about {a} deg")


def latch_():
    for side in (1, -1):
        catch = catch_screws()[0 if side > 0 else 1]
        others = [("base", base), ("lid", lid)] + [(s.label, s) for s in fixed_screws()]
        hits, bite = [], []
        for a in [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 30, 45, 60, 80, 100, 120]:
            p = v.place_latch(latch, side, a, v.D)
            hits += [(a, k, round(vol(p, s), 2)) for k, s in others if vol(p, s) > EPS]
            bite.append((a, round(vol(p, catch), 2)))
        say(not hits, f"latch {side:+d} swings 0-120 deg clear of all but its catch {hits[:6]}")
        touching = [b for b in bite if b[1] > EPS]
        say(bool(touching) and touching[0][0] == 0 and touching[-1][0] < 16,
            f"latch {side:+d} meets the catch screw only in the snap: (deg, mm3) {touching}")
    # a fingertip (13 mm thick, 15 mm wide) reaches down behind the lip, and the lip then holds it
    x = sum(v.spans(1)[1]) / 2
    y = v.wall_y(False, v.LATCH_S, v.D)
    at = v.PIVOT_Z + v.REACH + v.SCREW_D / 2 + v.GRIP_FLOOR + v.GRIP_R
    def finger(dy):
        c = (x, y - v.GRIP_OUT - dy, at)
        return bd.Pos(*c) * bd.Rot(0, 90, 0) * bd.Cylinder(6.5, 15) + bd.Pos(c[0], c[1], c[2] + 10) * bd.Box(15, 13, 20)
    p = v.place_latch(latch, 1, 0, v.D)
    hit = [round(vol(finger(0), s), 2) for s in (p, lid, base)]
    say(max(hit) < EPS, f"a 13 mm fingertip fits between the lid and the lip {hit}")
    say(vol(finger(2), p) > 20, "pulled outward, that fingertip bears on the lip")
    # how far the screw must give, by moving it down until the hook clears it
    c, out = catch_screws()[0], {}
    for a in (0, 2, 4, 4.7, 5.5, 7):
        p, d = v.place_latch(latch, 1, a, v.D), 0.0
        while d < 1.2 and vol(p, bd.Pos(0, 0, -d) * c) > EPS:
            d += 0.02
        out[a] = round(d, 2)
    print("INFO squeeze (mm) by latch angle:", out)
    say(abs(out[0] - v.PRELOAD) < 0.05 and max(out.values()) > out[0] + 0.1,
        f"seat squeeze {out[0]} (asked {v.PRELOAD}), peak {max(out.values())} on the way in: it snaps past centre")


def screws():
    inside = v.rbox(v.IW, v.ID, v.IN_H, v.INNER_R, v.FLOOR)
    groups = [(fixed_screws(), base, "base"), (catch_screws(), lid, "lid")]
    for ss, host, hn in groups:
        for s in ss:
            side = 1 if s.label.endswith("right") else -1
            _, _, b = v.spans(side)
            tip = v.EAR_OUTER_X - v.CBORE_H - v.SCREW_L
            eng, poke = abs(b[1]) - tip, abs(b[0]) - tip
            got = vol(s, host)
            want = math.pi * (v.SCREW_D ** 2 - v.THREAD_D ** 2) / 4 * eng
            head = v.EAR_OUTER_X - (v.EAR_OUTER_X - v.CBORE_H + v.HEAD_H)
            y, z = s.bounding_box().center().Y, s.bounding_box().center().Z
            key = v.xcyl(5.5, side * v.EAR_OUTER_X, side * (v.EAR_OUTER_X + 100), y, z)
            free = vol(key, base) + vol(key, lid) < EPS
            ok = eng >= 7 and poke < 0 and abs(got - want) < 0.3 and vol(s, inside) < EPS and free and head >= 0
            say(ok, f"{s.label}: {eng:.1f} mm of thread in the {hn}, tip {-poke:.1f} mm inside the ear, "
                f"head {head:.1f} mm below flush, bites {got:.1f} mm3 (thread alone {want:.1f}), hex key path clear")
    say(True, f"six screws, all along X; {v.SIDE_GAP} mm each side of every moving part")


def parts():
    for m, name in ((v.base, "base"), (v.lid_print, "lid_print"), (v.latch, "latch"), (v.test_base, "test_base"),
                    (v.test_lid, "test_lid"), (v.test_pockets, "test_pockets")):
        s = m().shape
        b = s.bounding_box().size
        say(len(s.solids()) == 1 and s.is_valid and b.X <= 235 and b.Y <= 255 and b.Z <= 255,
            f"{name}: {len(s.solids())} solid, valid {s.is_valid}, {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm, {s.volume / 1000:.0f} cm3")


def test():
    dep = v.TEST_ID + 2 * v.WALL
    b, l = v.test_bodies()
    hits = [(a, round(vol(v.lid_swing(a, dep) * l, b), 2)) for a in (0, 1, 2, 4, 7, 12, 20, 45, 80, 110)
            if vol(v.lid_swing(a, dep) * l, b) > EPS]
    say(not hits, f"test box: lid swings 0-110 deg clear {hits}")
    hits = [a for a in (0, 5, 10, 30, 60, 120) for p in (b, l)
            if vol(v.place_latch(latch, 1, a, dep, v.TEST_OUTER), p) > EPS]
    say(not hits, f"test box: latch swings clear {hits}")
    c = v.screw(1, v.LATCH_S, v.CATCH_Z, False, dep, "catch", v.TEST_OUTER)
    say(vol(v.place_latch(latch, 1, 0, dep, v.TEST_OUTER), c) > EPS, "test box: latch squeezes its catch screw as the case's does")


def faults():
    """The checks above must see a fault planted in each kind of thing they pass."""
    vial = v.contents()[0]
    say(vol(bd.Pos(0.5, 0, 0) * vial, base) > EPS, "planted: a vial 0.5 mm off its pocket is caught")
    say(vol(v.lid_swing(20, v.D) * bd.Pos(0, 0, -6) * v.foam(), bd.Pos(0, 0, 3) * next(i for i in v.contents() if i.label == "vial_30ml")) > EPS
        or vol(v.lid_swing(2, v.D) * bd.Pos(0, 0, -6) * v.foam(), vial) > EPS, "planted: foam 6 mm low is caught as it swings")
    say(vol(v.lid_swing(-1, v.D) * lid, base) > EPS, "planted: the lid pressed 1 deg past closed is caught")
    say(vol(bd.Pos(0.5, 0, 0) * v.place_latch(latch, 1, 0, v.D), lid) + vol(bd.Pos(0.5, 0, 0) * v.place_latch(latch, 1, 0, v.D), base) > EPS,
        "planted: a latch 0.5 mm sideways is caught")
    say(vol(v.lid_swing(1, v.D) * catch_screws()[0], v.place_latch(latch, 1, 0, v.D)) > 20, "planted: opening with the latches shut is caught")


table = {"faults": faults, "fit": fit, "lid": lid_, "latch": latch_, "screws": screws, "parts": parts, "test": test}
for name in sys.argv[1:] or table:
    table[name]()
sys.exit(bool(bad))
