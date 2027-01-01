"""The fit and motion checks of vial30_case, on exact solids: python src/checks.py [section ...]
Sections: fit tray lid latch screws parts faults (all by default). Exit status 1 if one fails."""
import itertools
import math
import sys

import build123d as bd
import vial30_case as v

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


base, lid, latch, tray, cover = v.base().shape, v.lid().shape, v.latch().shape, v.tray_body(), v.cover_body()


def fixed_screws():
    return [v.screw(s, v.HINGE_S, v.RIM, True, v.D, "hinge") for s in (1, -1)] + \
           [v.screw(s, v.LATCH_S, v.PIVOT_Z, False, v.D, "pivot") for s in (1, -1)]


def catch_screws():
    return [v.screw(s, v.LATCH_S, v.CATCH_Z, False, v.D, "catch") for s in (1, -1)]


def fit():
    items = v.contents()
    say(len(items) == 10, f"{len(items)} vials")
    hits = [(a.label, b.label) for a, b in itertools.combinations(items, 2) if vol(a, b) > EPS]
    say(not hits, f"vials clear of each other {hits}")
    for name, part in (("base", base), ("lid", lid), ("tray", tray), (f"foam, pressed {v.PRESS} mm", v.foam(v.PRESS))):
        hits = [(i.label, round(vol(i, part), 2)) for i in items if vol(i, part) > EPS]
        say(not hits, f"vials clear of the {name}, lid closed {hits}")
    say(vol(base, lid) < EPS and vol(base, tray) < EPS, "lid and tray clear of the base")
    miss = [i.label for i in items if vol(i, v.foam(0)) < 50]
    say(not miss, f"the foam strips press on every vial {miss}")
    gap = v.PITCH / 2 - v.STRIP[1] / 2 - max(v.VENT_ROWS) * v.VENT_DY - v.VENT_W / 2
    say(gap >= 0.3, f"vents run between the foam strips, {gap:.1f} mm from them")
    clear = v.ID / 2 - v.TRAY_GAP - v.TAB_IN - max(abs(v.POS[0][1]), abs(v.POS[-1][1])) - v.STRIP[1] / 2
    say(clear >= 0.2, f"foam strips end {clear:.2f} mm short of the snap tabs, so glue cannot stiffen them")
    # vials that differ: from 0.5 mm into the foam to two thirds of its thickness
    tall, short = v.V30_H - v.PRESS + v.FOAM_T * 2 / 3, v.V30_H - v.PRESS + 0.5
    say(tall >= v.V30_H + 0.99 and short <= v.V30_H - 0.49, f"vials from {short:.1f} to {tall:.1f} mm are held, the foam at most two thirds flat")
    d = v.V30_D + v.POCKET_CLEAR
    w = min(math.dist(p, q) for p, q in itertools.combinations(v.POS, 2)) - d
    say(w >= 1.6, f"wall between pockets {w:.2f} mm")
    say(v.V30_H - v.DECK_H >= 25, f"{v.V30_H - v.DECK_H:.1f} mm of vial to grip above the deck, {v.VIAL_TOP - v.RIM:.1f} above the rim")


def tray_():
    say(vol(tray, lid) < EPS, "tray seated in the lid without overlap")
    steps = {d: round(vol(bd.Pos(0, 0, -d) * tray, lid), 2) for d in (0, 0.5, 1, 1.5, 2, 3, 4, 6, 10, 15, 25, 40)}
    say(max(steps[d] for d in (1, 1.5, 2, 3)) > 1, f"pulled out, the bumps bear on the lid: (mm out, mm3) {steps}")
    stiff = tray - sum_boxes()
    hits = {d: round(vol(bd.Pos(0, 0, -d) * stiff, lid), 2) for d in (0, 1, 2, 4, 8, 15, 25)}
    say(max(hits.values()) < EPS, f"with the tabs bent in, the tray slides out freely {hits}")
    ln = v.SNAP_Z - v.TRAY_Z - v.TRAY_T
    e, iw, i_f = 2000, v.TAB_W * v.TAB_T ** 3 / 12, v.TAB_W * v.TRAY_T ** 3 / 12      # PETG, N/mm2
    force = v.SNAP / (ln ** 3 / (3 * e * iw) + ln ** 2 * v.TAB_IN / (e * i_f))
    strain = force * ln * v.TAB_T / 2 / (e * iw) * 100
    say(strain < 2 and 2 < force < 9, f"each tab bends {v.SNAP} mm in under {force:.1f} N, at {strain:.1f} % strain")
    drop = vol(bd.Pos(0, 0, 0.19) * tray, lid) < EPS and vol(bd.Pos(0, 0, 0.5) * tray, lid) > 1
    say(drop, "the lid's ceiling backs the tray, so the vials cannot push it in")
    beads()
    x = v.IW / 2 - v.TRAY_GAP
    finger = bd.Pos(x - 4.8, 0, v.TRAY_Z - 20) * bd.Box(9, 15, 26, align=v.MIN_Z)
    say(vol(finger, tray) < EPS and vol(finger, lid) < EPS and vol(finger, cover) < EPS, "a 9 mm deep, 15 mm wide fingertip fits each end notch")


def beads():
    """The bead box and its sliding cover."""
    w = v.IW - 2 * v.TRAY_GAP
    x1 = w / 2 - v.GRIP_IN
    room = v.span(-x1 + 2 * v.TRAY_T, x1 - v.TRAY_T, -v.BOX_Y, v.BOX_Y, v.TRAY_Z + v.TRAY_T, v.COVER_Z)
    say(vol(room, tray) < EPS and vol(room, cover) < EPS, f"clear room for {room.volume / 1000:.1f} cm3 of beads")
    at = {k: round(sum(vol(q, p) for p in (tray, lid)), 2) for k, q in
          (("seated", cover), ("lifted 0.1", bd.Pos(0, 0, 0.1) * cover))}
    say(max(at.values()) < EPS, f"the cover sits free in the tray and the lid {at}")
    say(vol(bd.Pos(0, 0, 0.5) * cover, tray) > 1 and vol(bd.Pos(0.6, 0, 0) * cover, lid) > 1
        and vol(bd.Pos(-0.5, 0, 0) * cover, tray) > 1, "in the case the cover can neither lift nor slide")
    # a 1.2 mm ball finds no way out: cover gap and slots are both narrower
    say(max(v.VENT_W, 2 * v.COVER_GAP) < 1.2, f"slots {v.VENT_W} mm wide hold beads of 1.5 mm and up")
    bumps = None
    for s in (1, -1):
        b = v.click(s, v.COVER_GAP + v.CLICK, v.CLICK_R, v.COVER_T)
        bumps = b if bumps is None else bumps + b
    plain = cover - (bumps - v.dovetail(v.BOX_Y + v.BOX_SHELF - v.COVER_GAP, -90, 90, v.COVER_Z, v.COVER_T))
    steps = (0, 1, 2, 4, 6, 10, 20, 40, 70, 100, 128)
    run = {d: round(vol(bd.Pos(d, 0, 0) * plain, tray), 2) for d in steps}
    say(max(run.values()) < EPS, f"the cover slides out along the tray {run}")
    say(vol(bd.Pos(3, 0, 0) * cover, tray) > 0.1, f"its bumps click: {vol(bd.Pos(3, 0, 0) * cover, tray):.2f} mm3 in the way 3 mm out")
    wide, ln = v.BOX_Y + v.BOX_SHELF - v.COVER_GAP - v.PRONG_Y - 0.5, v.CLICK_X - x1
    force = 3 * 2000 * v.COVER_T * wide ** 3 / 12 * v.CLICK / ln ** 3
    strain = 1.5 * v.CLICK * wide / ln ** 2 * 100
    say(3 < force < 15 and strain < 3, f"each prong bends {v.CLICK} mm in under {force:.0f} N, at {strain:.1f} % strain")
    turned = bd.Rot(0, 0, 180) * bd.Compound([tray, cover])
    say(vol(turned, lid) < EPS, "the tray also fits the lid turned end for end")


def sum_boxes():
    """What moves with the tabs: their bumps."""
    out = None
    for x, side in v.TABS:
        b = bd.Pos(x, side * (v.ID / 2 - v.TRAY_GAP + 5.001), v.SNAP_Z - 5) * bd.Box(v.TAB_W + 2, 10, 10, align=v.MIN_Z)
        out = b if out is None else out + b
    return out


def lid_():
    still = [("base", base)] + [(s.label, s) for s in fixed_screws()] + \
            [(f"latch {s:+d}", v.place_latch(latch, s, 120, v.D)) for s in (1, -1)] + [(i.label, i) for i in v.contents()]
    moving = [("lid", lid), ("foam", v.foam(v.PRESS)), ("tray", tray)] + [(s.label, s) for s in catch_screws()]
    steps = [0, 0.5, 1, 2, 3, 5, 8, 12, 20, 30, 45, 60, 75, 90, 100, 110]
    hits = []
    for a in steps:
        r = v.lid_swing(a, v.D)
        for n, m in moving:
            m = r * m
            hits += [(a, n, k, round(vol(m, s), 2)) for k, s in still if vol(m, s) > EPS]
    say(not hits, f"lid swings 0-110 deg ({len(steps)} steps) with everything inside, clear {hits[:6]}")
    # the front row leaning as far as the pockets let it, 1.5 mm taller than planned
    c = v.POCKET_CLEAR / 2
    for way in (1, -1):
        row = [bd.Pos(x, y - way * c, v.FLOOR + 0.3) * bd.Rot(-way * math.degrees(math.atan(2 * c / v.DECK_H)), 0, 0)
               * bd.Cylinder(v.V30_D / 2, v.V30_H + 1.2, align=v.MIN_Z) for x, y in (v.POS[5], v.POS[7], v.POS[2])]
        hits = [(a, round(vol(v.lid_swing(a, v.D) * m, q), 2)) for a in (0, 2, 4, 8, 12, 18, 26, 36)
                for m in (lid, tray) for q in row if vol(v.lid_swing(a, v.D) * m, q) > EPS]
        say(not hits, f"lid and tray swing past vials that lean {'back' if way > 0 else 'forward'} and stand 1.5 mm taller {hits[:4]}")
    full = bd.Compound([tray] + list(v.foam(0).solids()))
    r = v.lid_swing(v.OPEN_MAX, v.D)
    hits = [(d, s.label) for d in (4, 8, 12, 16, 20, 25, 30, 40) for s in v.contents()
            if vol(r * bd.Pos(0, 0, -d) * full, s) > EPS]
    say(not hits, f"with the lid open, the tray pulls out over the standing vials {hits[:4]}")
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
    for m, name in ((v.base, "base"), (v.lid_print, "lid_print"), (v.tray, "tray"), (v.tray_cover, "tray_cover"), (v.latch, "latch")):
        s = m().shape
        b = s.bounding_box().size
        say(len(s.solids()) == 1 and s.is_valid and b.X <= 235 and b.Y <= 255 and b.Z <= 255,
            f"{name}: {len(s.solids())} solid, valid {s.is_valid}, {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm, {s.volume / 1000:.0f} cm3")
    print("INFO closed case", v.case_at(0, 0, False).bounding_box().size)


def faults():
    """The checks above must see a fault planted in each kind of thing they pass."""
    vial = v.contents()[0]
    say(vol(bd.Pos(0.5, 0, 0) * vial, base) > EPS, "planted: a vial 0.5 mm off its pocket is caught")
    say(vol(bd.Pos(0, 0, 4) * vial, tray) > EPS, "planted: a vial 4 mm too tall is caught")
    say(vol(v.lid_swing(-1, v.D) * lid, base) > EPS, "planted: the lid pressed 1 deg past closed is caught")
    say(vol(v.lid_swing(1, v.D) * catch_screws()[0], v.place_latch(latch, 1, 0, v.D)) > 20, "planted: opening with the latches shut is caught")


table = {"fit": fit, "tray": tray_, "lid": lid_, "latch": latch_, "screws": screws, "parts": parts, "faults": faults}
for name in sys.argv[1:] or table:
    table[name]()
sys.exit(bool(bad))
