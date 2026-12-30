"""Measures the case's fits on its own geometry: run it after changing a vial's or a syringe's size.

    cd models/insulin_case && cad run src/check_fit.py
"""

from cad.build123d import closest_points, leaves, overlap_volume, posed

import insulin_case as case


def solid(part):
    return part.solids()[0]


def main():
    faults = []

    def expect(ok, line):
        print(("ok    " if ok else "FAULT ") + line)
        if not ok:
            faults.append(line)

    built = case.insulin_case()
    parts = {leaf.label: leaf for leaf in leaves(built.shape)}
    base, lid, clip = (solid(parts[n]) for n in ("base", "lid", "clip"))
    for name, part in (("base", base), ("lid", lid), ("clip", clip)):
        expect(part.is_valid and len(parts[name].solids()) == 1, f"{name} is one valid solid")

    held = [n for n in parts if n.split("_")[0] in ("lantus", "humalog", "syringe", "alcohol")]
    for name in held:
        for other, shell in (("base", base), ("lid", lid)):
            shared = sum(overlap_volume(s, shell) for s in parts[name].solids())
            expect(shared < 0.01, f"{name} in the {other}, shut: shares {shared:.3f} mm^3")
    for name in (n for n in held if n.startswith(("lantus", "humalog"))):
        play = closest_points(solid(parts[name]), lid).distance
        expect(0.2 < play < 1.6, f"{name} has {play:.2f} mm to rise under the shut lid")

    expect(overlap_volume(base, lid) < 0.01, "the lid shuts on the base without sharing volume")
    expect(overlap_volume(base, clip) < 0.01, "the shut clip shares no volume with the base")
    for angle in (1, 2, 4, 8, 15, 30, 60, 90, 120, 150, 180):
        moved = {leaf.label: leaf for leaf in leaves(posed(built, {"lid": angle}))}
        shared = overlap_volume(solid(moved["lid"]), base)
        expect(shared < 0.01, f"lid at {angle} degrees shares {shared:.3f} mm^3 with the base")
        if angle <= 8:
            print(f"      clip at {angle} degrees shares {overlap_volume(solid(moved['clip']), base):.2f} mm^3 "
                  "with the catch: what its arm bends to pass")

    # The check has to see a fault: a vial pushed 1 mm into its floor
    planted = overlap_volume(solid(parts["lantus_1"]).translate((0, 0, -1)), base)
    expect(planted > 1, f"a vial sunk 1 mm is caught ({planted:.0f} mm^3)")
    print(f"{len(faults)} faults")
    raise SystemExit(bool(faults))


if __name__ == "__main__":
    main()
