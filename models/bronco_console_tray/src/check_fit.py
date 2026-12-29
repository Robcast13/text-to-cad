"""Checks the tray against the estimated console and against what was asked for. Exits 1 on a miss."""

import sys

import build123d as bd
import tray as t
from cad.build123d import overlap_volume
from console import console_body

failed = []


def check(name, ok, value):
    print(f"{'ok  ' if ok else 'MISS'} {name}: {value}")
    if not ok:
        failed.append(name)


horse = t.horse_body()
body = t.tray_body(horse)
console = console_body()

check("a planted 4 mm shift does collide", overlap_volume(bd.Pos(4, 0, 0) * body, console) > 1, "yes")
clash = overlap_volume(body, console)
check("tray and console share no volume", clash < 0.01, f"{clash:.3f} mm3")
for name, step in {"left": (-1, 0), "right": (1, 0), "to the rear": (0, -1), "to the dash": (0, 1)}.items():
    room = 0.0
    while room < 6 and overlap_volume(bd.Pos(*(room + 0.25) * bd.Vector(*step)) * body, console) < 0.01:
        room += 0.25
    check(f"play {name}", 0.5 <= room <= 4, f"{room:.2f} mm")

down = bd.Pos(0, 0, -0.1) * body & console
load = sum(s.volume for s in down.solids()) / 0.1
check("the hangers carry the tray", load > 700, f"{load:.0f} mm2 of contact 0.1 mm down")

box = body.bounding_box()
above = box.max.Z - t.HEIGHT
check("nothing but the 2 mm front tabs is above the rim", abs(above - t.TAB_THICKNESS) < 1e-3, f"{above:.2f} mm")
rails = body & bd.Pos(0, 80, t.HEIGHT + 5) * bd.Box(300, 160, 10 - 0.002)
check("the rails and walls stay below the lid", not rails or sum(s.volume for s in rails.solids()) < 0.01, "flush")

check("one tray, one horse", len(body.solids()) == 1 and len(horse.solids()) == 1, "1 and 1")
check("both solids are valid", body.is_valid and horse.is_valid, "valid")
both = overlap_volume(body, horse)
check("black and white share no volume", both < 0.01, f"{both:.3f} mm3")
hb = horse.bounding_box()
check("the horse is flush with the floor", abs(hb.max.Z - t.FLOOR) < 1e-6, f"top at {hb.max.Z:.2f}")
check("black under the horse", hb.min.Z >= 2.0, f"{hb.min.Z:.2f} mm")
check("white is thick enough to be opaque", hb.max.Z - hb.min.Z >= 1.2, f"{hb.max.Z - hb.min.Z:.2f} mm")
check("the horse is centred across", abs(hb.center().X) < 0.05, f"{hb.center().X:.3f}")
lift = overlap_volume(bd.Pos(0, 0, 0.3) * horse, body)
check("the horse cannot lift out", lift > 20, f"{lift:.0f} mm3 of black over its key, 0.3 mm up")
grams = body.volume * 1.27e-3
print(f"     solid PETG {grams:.0f} g, white PLA {horse.volume * 1.24e-3:.1f} g, size {box.size.X:.1f} x {box.size.Y:.1f} x {box.size.Z:.1f} mm")
inside = 2 * (t.BODY_WIDTH / 2 - t.WALL), t.FRONT - t.REAR - 2 * t.WALL, t.HEIGHT - t.FLOOR
print(f"     inside {inside[0]:.0f} x {inside[1]:.0f} x {inside[2]:.0f} mm")
sys.exit(1 if failed else 0)
