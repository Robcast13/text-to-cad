"""Measures the case's fits on its own geometry: run it after changing a vial's or a syringe's size.

    cd models/insulin_case && cad run src/check_fit.py            every check, or name some: held swing tip
"""

import sys

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume, posed

import insulin_case as case

FAULTS = []


def expect(ok, line):
    print(("ok    " if ok else "FAULT ") + line)
    if not ok:
        FAULTS.append(line)


def solid(part):
    return part.solids()[0]


def vials(parts):
    """Each vial's label, its solid, the way its cap points and its pocket."""
    for i, pocket in enumerate(case.pockets(), 1):
        label = f"{pocket[0].lower()}_{i}"
        yield label, solid(parts[label]), pocket[2], pocket


def held(built, parts):
    """Shut: everything fits, and no vial can leave its cell."""
    base, lid = solid(parts["base"]), solid(parts["lid"])
    clips = [n for n in parts if n in ("clip_1", "clip_2")]
    for name in ("base", "lid", *clips):
        expect(solid(parts[name]).is_valid and len(parts[name].solids()) == 1, f"{name} is one valid solid")
    expect(overlap_volume(base, lid) < 0.01, "the lid shuts on the base without sharing volume")
    for name in clips:
        expect(overlap_volume(base, solid(parts[name])) < 0.01, f"{name}, shut, shares no volume with the base")

    for name in (n for n in parts if n.split("_")[0] in ("lantus", "humalog", "syringe", "alcohol")):
        for other, shell in (("base", base), ("lid", lid)):
            shared = sum(overlap_volume(s, shell) for s in parts[name].solids())
            expect(shared < 0.01, f"{name} in the {other}, shut: shares {shared:.3f} mm^3")

    for label, vial, way, pocket in vials(parts):
        play = closest_points(vial, lid).distance
        expect(0.1 < play < 0.9, f"{label} is {play:.2f} mm from the shut lid at its nearest")

        def stops(move, what):
            moved = vial.translate(move)
            shared = overlap_volume(moved, base) + overlap_volume(moved, lid)
            expect(shared > 0.2, f"{label} cannot go {what} (would share {shared:.1f} mm^3)")
        stops((way * 1.0, 0, 0), "1 mm toward its cap")
        stops((way * 1.0, 0, 0.5), "1 mm toward its cap while raised")
        stops((0, 1.0, 0), "1 mm back")
        stops((0, -1.0, 0), "1 mm forward")
        stops((0, 0, 1.0), "1 mm up")
        sprung = [s for leaf in case.springs(pocket[1], way, pocket[3], pocket[6], case.SPRING_REACH)
                  for s in leaf.solids()]
        pressed = sum(overlap_volume(vial, s) for s in sprung)
        expect(len(sprung) == 2 and pressed > 0.5, f"{label} bends both its springs ({pressed:.1f} mm^3 of them)")

    # Between two caps that face each other: a wall at every height a cap reaches, but for the lid's gap
    both = list(vials(parts))
    for (one, a, _, left), (two, b, _, right) in ((both[0], both[1]), (both[2], both[3])):
        near = closest_points(a, b)
        low, high = case.FLOOR + 4, case.CEILING - 4
        x, y = (left[5] + right[5]) / 2, (left[3] + right[3]) / 2
        open_at = []
        for step in range(int((high - low) / 0.5)):
            z = low + step * 0.5
            slot = case.box(x - 4, x + 4, y - 8, y + 8, z, z + 0.05)
            if overlap_volume(solid(slot), base) + overlap_volume(solid(slot), lid) < 1.5:
                open_at.append(round(z, 1))
        expect(len(open_at) <= 1, f"{one} and {two}: caps {near.distance:.1f} mm apart, a wall between them at every "
               f"height but {open_at}")

    # The checks have to see a fault: a vial pushed 1 mm into its floor
    planted = overlap_volume(solid(parts["lantus_1"]).translate((0, 0, -1)), base)
    expect(planted > 1, f"a vial sunk 1 mm is caught ({planted:.0f} mm^3)")


def swing(built, parts):
    """Opening: the lid, with the collars it carries, clears the base and the vials."""
    base = solid(parts["base"])
    held_still = [(label, vial) for label, vial, *_ in vials(parts)]
    for angle in (1, 2, 4, 7, 11, 16, 25, 45, 90, 135, 180):
        moved = {leaf.label: leaf for leaf in leaves(posed(built, {"lid": angle}))}
        lid = solid(moved["lid"])
        shared = overlap_volume(lid, base)
        expect(shared < 0.01, f"lid at {angle} degrees shares {shared:.3f} mm^3 with the base")
        for label, vial in held_still:
            touch = overlap_volume(lid, vial)
            expect(touch < 0.01, f"lid at {angle} degrees shares {touch:.3f} mm^3 with {label}")
        if angle <= 7:
            print(f"      a clip at {angle} degrees shares {overlap_volume(solid(moved['clip_1']), base):.2f} mm^3 "
                  "with its catch: what its arm bends to pass")


def tip(built, parts):
    """Taking a vial out: pressed at the cap it tips up over its collar, sliding back against its springs."""
    base = solid(case.base_without_springs())
    for label, vial, way, (name, x, _, y, collar, _, d, floor) in vials(parts):
        for angle in (4, 8):
            best = None
            for back in (0.6, 1.2, 1.7):
                for up in (0.05, 0.4, 0.8):
                    axis = bd.Axis((collar, y, floor + d / 2 - case.COLLAR_D / 2), (0, 1, 0))
                    turned = vial.rotate(axis, way * angle).translate((-way * back, 0, up))
                    shared = overlap_volume(turned, base)
                    best = min(best or (shared, back, up), (shared, back, up))
            expect(best[0] < 0.5, f"{label} tips {angle} degrees: shares {best[0]:.2f} mm^3, {best[1]} mm back and "
                   f"{best[2]} up")


def main():
    built = case.insulin_case()
    parts = {leaf.label: leaf for leaf in leaves(built.shape)}
    chosen = sys.argv[1:] or ["held", "swing", "tip"]
    for check in chosen:
        {"held": held, "swing": swing, "tip": tip}[check](built, parts)
    print(f"{len(FAULTS)} faults in {', '.join(chosen)}")
    raise SystemExit(bool(FAULTS))


if __name__ == "__main__":
    main()
