"""Do the parts go together? `python checks/fits.py [NUMBER ...]`.

Takes each model's parts in the pose its picture shows them in use and measures how much any two
overlap. Real clearances leave nothing; a press fit or a facet leaves a sliver. A screw or a lid may
turn until its thread runs. Exits 1 past LIMIT.
"""

import importlib
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

LIMIT = 2.0  # mm3
THREADED = {5, 11, 23, 65, 97, 100}


def solid(shape):
    from lib.form import Form
    from manifold3d import Manifold, Mesh

    if isinstance(shape, Form):
        return shape.m
    whole = Manifold()
    for piece in shape.solids():
        points, faces = piece.tessellate(0.02, 0.15)
        points = np.array([tuple(p) for p in points], dtype=np.float32)
        points, index = np.unique(points.round(5), axis=0, return_inverse=True)
        faces = index.reshape(-1)[np.array(faces, dtype=np.uint32)]
        faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])]
        one = Manifold(Mesh(points, faces.astype(np.uint32)))
        if one.status().name != "NoError":
            raise ValueError(one.status().name)
        whole = whole + one
    return whole


def check(job):
    module, number = job
    importlib.import_module(module)
    from lib.catalog import ITEMS

    it = ITEMS[number]
    scene = it.plate().scene or []
    parts = []
    for k, (shape, role) in enumerate(scene):
        if role not in ("ghost", "ink"):
            try:
                parts.append((k, role, solid(shape)))
            except ValueError as error:
                return it.name, [(0.0, f"piece {k} {role}: {error}")]
    hits = []
    printed = lambda role: role in ("body", "alt") or role.isdigit()  # the rest is what goes in it, drawn roughly
    for (i, a, one), (j, b, two) in combinations(parts, 2):
        if not (printed(a) or printed(b)):
            continue
        x, y = np.array(one.bounding_box()), np.array(two.bounding_box())
        if (x[:3] < y[3:]).all() and (y[:3] < x[3:]).all():
            shared = (one ^ two).volume()
            if shared > 0.05 and number in THREADED:
                x0, y0, _, x1, y1, _ = two.bounding_box()
                middle = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0])
                for turn in range(12, 360, 12):
                    turned = two.translate(-middle).rotate((0, 0, turn)).translate(middle)
                    shared = min(shared, (one ^ turned).volume())
            if shared > 0.05:
                hits.append((shared, f"{i} {a} and {j} {b}"))
    return it.name, sorted(hits, reverse=True)


def main():
    from make import MODULES

    from lib.catalog import ITEMS

    wanted, jobs = {int(n) for n in sys.argv[1:]}, []
    for module in MODULES:
        before = set(ITEMS)
        importlib.import_module(module)
        jobs += [(module, n) for n in sorted(set(ITEMS) - before) if not wanted or n in wanted]
    bad = 0
    with ProcessPoolExecutor(4) as pool:
        for name, hits in pool.map(check, jobs):
            worst = hits[0][0] if hits else 0.0
            miss = worst > LIMIT or any("piece" in text for _, text in hits)
            bad += miss
            if hits:
                print("MISS" if miss else "ok  ", name, "; ".join(f"{text} share {v:.2f} mm3" for v, text in hits[:4]))
    print(f"{len(jobs)} models, {bad} collide")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
