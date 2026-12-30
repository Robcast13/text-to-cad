"""Checks the tray against the estimated console and against what was asked for. Exits 1 on a miss."""

import sys

import build123d as bd
import console as c
import tray as t
from cad.build123d import overlap_volume

failed = []


def check(name, ok, value):
    print(f"{'ok  ' if ok else 'MISS'} {name}: {value}")
    if not ok:
        failed.append(name)


horse, space, plugs = t.horse_body(), c.space_body(), c.plug_bodies()
body, probe = t.tray_body(horse), t.check_body()
outline = t._column(0, t.HEIGHT) + t._rails()


def hits(what, x=0.0, y=0.0, z=0.0):
    """The volume of `what` that is not in the console's room: above its rim there is no console."""
    below = bd.Pos(x, y, z) * what & t._box((-150, 150), (-150, 350), (-20, c.RIM))
    return abs(sum(s.volume for s in (below - space).solids())) if below else 0.0


def reach(what, x=0, y=0, z=0, limit=40.0, step=0.25):
    """How far `what` moves that way before it meets the console."""
    low, high = 0.0, limit
    if hits(what, x * limit, y * limit, z * limit) < 0.01:
        return limit
    while high - low > step:
        middle = (low + high) / 2
        low, high = (middle, high) if hits(what, x * middle, y * middle, z * middle) < 0.01 else (low, middle)
    return low


check("a planted 4 mm sideways shift does collide", hits(outline, x=4) > 1, "yes")
check("a planted plug through the tray does collide", overlap_volume(bd.Pos(0, 60, 0) * body, plugs[0]) > 1, "yes")
ahead, back = reach(outline, y=1), reach(outline, y=-1)
check("slides from the back to the front", 26 <= ahead <= 30, f"{ahead:.1f} mm ahead, {back:.1f} mm of play behind")
worst = max(hits(outline, x=x, y=y) for x in (-0.7, 0, 0.7) for y in (0, 7, 14, 21, 28))
check("nothing touches on the way", worst < 0.01, f"{worst:.3f} mm3")
sides = [reach(outline, x=x, limit=6) for x in (-1, 1)]
check("side play", all(0.5 <= s <= 2 for s in sides), f"{sides[0]:.2f} and {sides[1]:.2f} mm")
up = [z for z in range(0, 110, 10) if hits(outline, z=z) > 0.01]
check("drops in and lifts out", not up, "clear all the way")

front = bd.Pos(0, ahead, 0) * body
room = min(front.distance_to(p) for p in plugs)
check("the plugs keep their room with the tray all the way forward", room >= 1, f"{room:.1f} mm to spare")
port = c._panel_y(c.PORT_DEPTH)
print(f"     in front of the ports: {port - t.FRONT - ahead:.0f} mm forward, {port - t.FRONT + back:.0f} mm back")
opening = t.OPENING_LENGTH - t.FRONT + back
check("back, a hand reaches the ports", opening >= 65, f"{opening:.0f} mm open at the rim")

load = hits(outline, z=-0.1) / 0.1
check("the rails carry the tray", load > 400, f"{load:.0f} mm2 of contact")
hold = (t.RAIL_WIDTH + t.BODY_WIDTH) / 2 - t.OPENING_WIDTH
check("pushed to one side, the far rail keeps its hold", hold >= 1.2, f"{hold:.1f} mm on the shelf")
box = body.bounding_box()
check("all of it is below the rim, clear of the lid", box.max.Z <= c.RIM - 1, f"{c.RIM - box.max.Z:.2f} mm below")
share = c.RIM / t.BIN_DEPTH
check("half of the console's depth", 0.47 <= share <= 0.53, f"{c.RIM:.0f} of about {t.BIN_DEPTH:.0f} mm, {share:.0%}")

check("one tray, one horse", len(body.solids()) == 1 and len(horse.solids()) == 1, "1 and 1")
check("both solids are valid", body.is_valid and horse.is_valid, "valid")
both = overlap_volume(body, horse)
check("black and white share no volume", both < 0.01, f"{both:.3f} mm3")
hb = horse.bounding_box()
check("the horse is flush with the floor", abs(hb.max.Z - t.FLOOR) < 1e-6, f"top at {hb.max.Z:.2f}")
check("black under the horse", hb.min.Z >= 2.0, f"{hb.min.Z:.2f} mm")
check("white is thick enough to be opaque", hb.max.Z - hb.min.Z >= 1.2, f"{hb.max.Z - hb.min.Z:.2f} mm")
cavity = t.cavity_body()
floor = cavity.faces().sort_by(bd.Axis.Z)[0].bounding_box()
off = hb.center().X, hb.center().Y - floor.center().Y
check("the horse is centred on the floor", max(map(abs, off)) < 0.6, f"off by {off[0]:.2f}, {off[1]:.2f} mm")
edge = min(hb.min.Y - floor.min.Y, floor.max.Y - hb.max.Y)
check("the horse lies on the flat floor", edge > 2, f"{edge:.1f} mm from its ends")
lift = overlap_volume(bd.Pos(0, 0, 0.3) * horse, body)
check("the horse cannot lift out", lift > 20, f"{lift:.0f} mm3 of black over its key, 0.3 mm up")

check("the fit check is one piece", len(probe.solids()) == 1 and probe.is_valid, "one")
same = overlap_volume(probe, outline)
check("the fit check stays inside the tray's outline", abs(same - probe.volume) < 1, f"{probe.volume - same:.2f} mm3 outside")
ends = reach(probe, y=1), reach(probe, y=-1)
check("the fit check stops where the tray does", abs(ends[0] - ahead) < 0.3 and abs(ends[1] - back) < 0.3, f"{ends[0]:.1f}, {ends[1]:.1f} mm")

held = sum(s.volume for s in (cavity & t._prism(bd.Rectangle(400, 600), 0, t.HEIGHT)).solids())
print(f"     holds {held / 1e6:.2f} litres to the brim")
print(f"     solid PETG {body.volume * 1.27e-3:.0f} g, white PLA {horse.volume * 1.24e-3:.1f} g, fit check {probe.volume * 1.27e-3:.0f} g")
print(f"     outside {box.size.X:.1f} x {box.size.Y:.1f} x {box.size.Z:.1f} mm; inside {t.BODY_WIDTH - 2 * t.WALL:.0f} x {t.FRONT - t.REAR - 2 * t.WALL:.0f} x {t.HEIGHT - t.FLOOR:.0f} mm")
sys.exit(1 if failed else 0)
