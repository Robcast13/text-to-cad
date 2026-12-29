"""Measures the stand's fits on its own solids: `cad run checks/fit.py`. Exits 1 on a miss."""

import sys
from pathlib import Path

import build123d as bd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import device_stand as d  # noqa: E402

stand = d.stand_print().shape.solids()[0]
stand = bd.Rot(0, 90, 0) * (bd.Pos(0, 0, -d.WIDTH / 2) * stand)
slot = d.slot_plane()
failed = 0


def report(name, ok, value):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'MISS'} {name}: {value}")


def overlap(shape):
    common = stand & shape
    return sum(s.volume for s in common.solids()) if common else 0.0


def clear(name, shape):
    volume = overlap(shape)
    report(name, volume < 1e-3, f"overlap {volume:.3f} mm3, gap {stand.distance_to(shape):.2f} mm")


def slab(width, y0, y1, z0, z1):
    """A box in the slot's frame: y out of the backrest, z up it."""
    return slot * (bd.Pos(0, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(width, y1 - y0, z1 - z0))


ipad = d.device_mock(d.IPAD, "ipad", "#000000")
low = ipad.bounding_box().min.Z
report("shelf top to the case's lowest edge", abs(low + 101.6) < 0.01, f"{-low:.2f} mm")
report("shelf top to the stand's lowest edge", True, f"{-stand.bounding_box().min.Z:.1f} mm")
report("the case's top edge", True, f"{ipad.bounding_box().max.Z:.1f} mm above the shelf, {ipad.bounding_box().max.Y:.1f} mm back over it")
clear("iPad in the slot", ipad)
clear("a case 2.5 mm thicker", slab(205, 0, 16.5, 0, 154))
report("a case 4 mm thicker is caught", overlap(slab(205, 0, 18, 0, 154)) > 1, "planted fault")

for part in d.shelf_mock().children:
    clear(f"shelf {part.label}", part)
clear("shelf and bar 3 mm taller than read", bd.Pos(0, 31.5, -20) * bd.Box(300, 19, 34 + 3 + 3))

# USB-C: the port at mid thickness of the phone in its case; the plug's moulded body 12.5 x 6.5.
middle = d.IPHONE[2] / 2
plug = slab(12.5, middle - 3.25, middle + 3.25, -30, 0)
clear("plug under the phone", plug)
clear("plug slid in from the front", slab(12.5, middle - 3.25, 40, -30, 0))
report("shelf top to the plug's lowest edge", True, f"{-plug.bounding_box().min.Z:.1f} mm")
clear("iPhone in the slot", d.device_mock(d.IPHONE, "iphone", "#000000"))
clear("camera bump, 6 mm out over the top 45 mm", slab(78, -6, 0, d.IPHONE[1] - 45, d.IPHONE[1]))
sys.exit(1 if failed else 0)
