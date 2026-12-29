# /// script
# dependencies = ["trimesh", "shapely", "scipy", "networkx", "lxml", "rtree"]
# ///
"""Finds what a printer would lay in mid-air: `cad run checks/layers.py 3MF/stand.3mf`.

Slices the exported file as a printer does and measures, on every layer, how far material reaches
past the layer under it. `cad model dfm` judges a surface's angle, which misses a strip that is
steep along one direction and unsupported along the other. Exits 1 past REACH.
"""

import sys

import numpy as np
import shapely
import trimesh

LAYER, REACH = 0.2, 1.0

bad = 0
for path in sys.argv[1:]:
    scene = trimesh.load(path)
    for mesh in scene.dump() if isinstance(scene, trimesh.Scene) else [scene]:
        low, high = mesh.bounds[:, 2]
        heights = np.arange(LAYER / 2, high - low, LAYER)
        sections = mesh.section_multiplane([0, 0, low], [0, 0, 1], heights)
        below, worst = None, (0.0, 0.0, None)
        places = []
        for height, section in zip(heights, sections):
            layer = shapely.unary_union(section.polygons_full) if section else shapely.Polygon()
            if section:  # each section has its own 2D frame: put it in the plate's
                to_plate = section.metadata["to_3D"]
                layer = shapely.transform(layer, lambda p, m=to_plate: p @ m[:2, :2].T + m[:2, 3])
            if below is not None and not layer.is_empty:
                loose = layer.difference(below.buffer(LAYER * 1.1))
                for piece in shapely.get_parts(loose):
                    if piece.geom_type != "Polygon" or piece.area < 1e-4:
                        continue
                    points = shapely.points(shapely.get_coordinates(shapely.segmentize(piece, 0.5)))
                    reach = float(shapely.distance(points, below).max())
                    if reach > worst[0]:
                        worst = (reach, height, piece.centroid)
                    if reach > REACH:
                        places.append(height)
            below = layer
        name = f"{path} {mesh.metadata.get('name', '')}"
        if places:
            bad += 1
            print(f"MISS {name}: {len(places)} layers reach out, {min(places):.1f}-{max(places):.1f} mm up; "
                  f"worst {worst[0]:.1f} mm at {worst[1]:.1f} mm, plate x {worst[2].x:.0f} y {worst[2].y:.0f}")
        else:
            print(f"ok   {name}: reaches {worst[0]:.2f} mm past the layer below at most ({len(heights)} layers)")
sys.exit(1 if bad else 0)
