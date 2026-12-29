"""Finds what a printer would lay in mid-air: `python checks/layers.py DIR/stl [NUMBER ...]`.

Slices each part as a printer does and looks, on every layer, at what lies past the layer under it.
A strip held at both ends is a bridge, reported by its span; one held at one end is a cantilever,
reported by its reach. Parts that print with support are listed and not judged. A part is sound when
its mesh is closed and its lettering lies inside it. Exits 1 past REACH or SPAN.
"""

import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely
import trimesh

LAYER, REACH, SPAN = 0.2, 1.3, 36.0


def layers(mesh):
    low, high = mesh.bounds[:, 2]
    # A hair off round numbers, where a section would run along an edge of the model.
    heights = np.arange(LAYER / 2 + 0.0037, high - low, LAYER)
    for height, section in zip(heights, mesh.section_multiplane([0, 0, low], [0, 0, 1], heights)):
        if section is None:
            yield height, shapely.Polygon()
            continue
        shape = shapely.unary_union([p.buffer(0) for p in section.polygons_full])
        matrix = section.metadata["to_3D"]
        yield height, shapely.transform(shape, lambda p, m=matrix: p @ m[:2, :2].T + m[:2, 3])


def judge(piece, below):
    """(cantilever reach, bridge span) of one loose piece."""
    edge = shapely.points(shapely.get_coordinates(shapely.segmentize(piece, 0.4)))
    reach = float(shapely.distance(edge, below).max())
    if reach <= REACH:
        return reach, 0.0
    x0, y0, x1, y1 = piece.bounds
    step = max(0.5, min(x1 - x0, y1 - y0) / 12)
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    points = np.column_stack([gx.ravel(), gy.ravel()])
    inside = shapely.contains_xy(piece, points[:, 0], points[:, 1])
    points = points[inside]
    if not len(points):
        return reach, 0.0
    best = None
    held_area = below.buffer(0.35)
    for angle in np.linspace(0, np.pi, 12, endpoint=False):
        ray = np.array([np.cos(angle), np.sin(angle)]) * 400
        lines = shapely.linestrings(np.stack([points - ray, points + ray], axis=1))
        spans, loose = [], 0
        for point, cut in zip(shapely.points(points), shapely.intersection(lines, piece)):
            parts = [q for q in shapely.get_parts(cut) if q.geom_type == "LineString"]
            if not parts:
                continue
            chord = min(parts, key=lambda q: q.distance(point))
            ends = shapely.points(shapely.get_coordinates(chord)[[0, -1]])
            if shapely.intersects(held_area, ends).all():
                spans.append(chord.length)
            else:
                loose += 1
        share = loose / max(1, loose + len(spans))
        span = max(spans, default=0.0)
        if best is None or (round(share, 2), span) < best[:2]:
            best = (round(share, 2), span)
    return (reach if best[0] > 0.12 else 0.0), best[1]


def check(path):
    mesh = trimesh.load(path)
    ink = Path(str(path).replace(".stl", "_ink.stl"))
    pieces = [mesh] + ([trimesh.load(ink)] if ink.exists() else [])
    sound = all(m.is_watertight and m.volume > 0 for m in pieces)
    stacks = [dict((round(h, 3), s) for h, s in layers(m)) for m in pieces]
    # Ink that starts above the bed keeps its own height.
    if len(pieces) == 2:
        lift = pieces[1].bounds[0][2] - mesh.bounds[0][2]
        stacks[1] = {round(round((h + lift - 0.0037) / LAYER - 0.5) * LAYER + LAYER / 2 + 0.0037, 3): s for h, s in stacks[1].items()}
    below, first = None, None
    worst_reach, worst_span = (0.0, 0.0), (0.0, 0.0)
    for h in sorted(stacks[0]):
        shape = shapely.unary_union([s[h].buffer(0.02) for s in stacks if h in s])
        if below is None:
            first = shape.area
        elif not shape.is_empty:
            # Shrunk and grown a hair, so a sliver does not join two pieces that a nozzle lays apart.
            loose = shape.difference(below.buffer(LAYER * 1.15)).buffer(-0.1).buffer(0.1)
            for piece in shapely.get_parts(loose):
                if piece.geom_type == "Polygon" and piece.area > 0.05:
                    reach, span = judge(piece, below)
                    worst_reach = max(worst_reach, (reach, h))
                    worst_span = max(worst_span, (span, h))
        below = shape
    # Lettering is laid into the body: its outline must touch the body all the way round.
    loose = 0.0
    if len(pieces) == 2:
        for h, ink_shape in stacks[1].items():
            if h in stacks[0] and not ink_shape.is_empty:
                edge = shapely.points(shapely.get_coordinates(shapely.segmentize(ink_shape.boundary, 0.4)))
                loose = max(loose, float((shapely.distance(edge, stacks[0][h]) > 0.1).mean()))
    size = mesh.extents
    return path.stem, sound and loose < 0.02, first, size, worst_reach, worst_span


def main():
    folder = Path(sys.argv[1])
    wanted = {int(n) for n in sys.argv[2:]}
    paths = [p for p in sorted(folder.glob("*.stl")) if not p.stem.endswith("_ink")]
    paths = [p for p in paths if not wanted or int(p.stem[:3]) in wanted]
    src = Path(__file__).resolve().parent.parent / "src"
    supported = {int(n) for f in src.glob("*.py") for n in re.findall(r"@item\((\d+), [^\n]*, AUX,", f.read_text())}
    bad = 0
    with ProcessPoolExecutor(4) as pool:
        for stem, sound, first, size, reach, span in pool.map(check, paths):
            helped = int(stem[:3]) in supported
            slim = size[2] / max(first, 1e-6) ** 0.5
            miss = not sound or (not helped and (reach[0] > REACH or span[0] > SPAN))
            bad += miss
            word = "MISS" if miss else ("aux " if helped else "ok  ")
            print(f"{word} {stem}: {'' if sound else 'NOT SOUND, '}reach {reach[0]:.1f} at {reach[1]:.1f}, bridge {span[0]:.0f} at {span[1]:.1f}, "
                  f"{size[0]:.0f}x{size[1]:.0f}x{size[2]:.0f}, first layer {first:.0f} mm2, slim {slim:.1f}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
