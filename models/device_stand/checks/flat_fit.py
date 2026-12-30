"""Measures the flat-printing stands in place: `cad run checks/flat_fit.py`. Exits 1 on a miss."""

import itertools
import sys
from pathlib import Path

import build123d as bd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import device_stand as d  # noqa: E402
import flat_stands as f  # noqa: E402

failed = 0


def report(name, ok, value):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'MISS'} {name}: {value}")


def overlap(a, b):
    common = a & b
    return sum(s.volume for s in common.solids()) if common else 0.0


def touching(a, b, room=2.0):
    a, b = a.bounding_box(), b.bounding_box()
    return all(
        getattr(a.min, k) < getattr(b.max, k) + room and getattr(b.min, k) < getattr(a.max, k) + room for k in "XYZ"
    )


def slab(width, y0, y1, z0, z1):
    return d.slot_plane() * (bd.Pos(0, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(width, y1 - y0, z1 - z0))


iphone = d.device_mock(d.IPHONE, "iphone", "#000000")
middle = d.IPHONE[2] / 2
plug = slab(12.5, middle - 3.25, middle + 3.25, -30, 0)
cord = slab(12.5, middle - 3.25, 40, -30, 0)
thick = slab(205, 0, 16.5, 0, 154)
bump = slab(78, -6, 0, d.IPHONE[1] - 45, d.IPHONE[1])
shelf = d.shelf_mock().children

SETS = {
    "hooks, iPad": (lambda: f.hooks_parts(f.IPAD_SPREAD), {"ipad": f.ipad(), "case 2.5 thicker": thick}),
    "hooks, iPhone": (lambda: f.hooks_parts(f.IPHONE_SPREAD), {"iphone": iphone, "plug": plug, "cord from the front": cord, "camera bump": bump}),
    "cradle": (f.cradle_parts, {"ipad": f.ipad(), "case 2.5 thicker": thick, "iphone": iphone, "plug": plug, "cord from the front": cord, "camera bump": bump}),
    "panel": (f.panel_parts, {"ipad": f.ipad(), "case 2.5 thicker": thick, "iphone": iphone, "plug": plug, "cord from the front": cord, "camera bump": bump}),
    "clamps, iPad": (lambda: f.clamps_parts(f.CLAMP_IPAD_SPREAD), {"ipad": f.ipad(), "case 2.5 thicker": thick}),
    "clamps, iPhone": (lambda: f.clamps_parts(f.CLAMP_IPHONE_SPREAD), {"iphone": iphone, "plug": plug, "cord from the front": cord, "camera bump": bump}),
}
low = f.ipad().bounding_box().min.Z
report("shelf top to the case's lowest edge", abs(low + 101.6) < 0.01, f"{-low:.2f} mm")
wanted = sys.argv[1:]
for name, (build, guests) in SETS.items():
    if wanted and not any(name.startswith(w) for w in wanted):
        continue
    parts = build()
    print(f"-- {name}: lowest {-min(q.bounding_box().min.Z for q in parts):.1f} mm below the shelf's top")
    # Both clamps are the same three parts: the threads are slow, so one set is measured.
    near = parts[:3] if name.startswith("clamps") else parts
    for a, b in itertools.combinations(near, 2):
        volume = overlap(a, b)
        if volume > 0.05 or a.distance_to(b) < 0.5:
            report(f"{a.label} / {b.label}", volume < 0.05, f"overlap {volume:.3f} mm3, gap {a.distance_to(b):.2f}")
    others = {**{f"shelf {c.label} {i}": c for i, c in enumerate(shelf)}, **guests}
    for label, shape in others.items():
        close = [q for q in parts if touching(q, shape)]
        volume = sum(overlap(q, shape) for q in close)
        report(label, volume < 0.05, f"overlap {volume:.3f} mm3, {len(close)} parts near it")
report("a case 4 mm thicker is caught", overlap(f.hook_body(1), slab(205, 0, 18, 0, 154)) > 1, "planted fault")

for name, make in f.PRINTS.items():
    part = make()
    box = part.bounding_box().size
    foot = sum(q.area for q in part.faces() if abs(q.center().Z) < 1e-3 and abs(q.normal_at().Z) > 0.99)
    report(f"{name} as printed", part.is_valid, f"{box.X:.0f} x {box.Y:.0f} x {box.Z:.1f} mm tall, {foot:.0f} mm2 on the plate")
sys.exit(1 if failed else 0)
