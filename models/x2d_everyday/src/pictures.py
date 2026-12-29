"""Renders each model as it is used: `python src/pictures.py --out DIR [NUMBER ...]`. Needs build123d and bpy."""

import argparse
import importlib
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make import MODULES  # noqa: E402


def catalogue():
    for module in MODULES:
        if (Path(__file__).parent / f"{module}.py").exists():
            importlib.import_module(module)
    from lib.catalog import ITEMS

    return ITEMS


def mesh(number, folder):
    """Writes the scene of a model as one npz: vertices, triangles and the role of each piece."""
    import build123d as bd
    from lib.form import Form

    it = catalogue()[number]
    plate = it.plate()
    scene = plate.scene
    if scene is None:
        scene, x = [], 0.0
        for part in plate.parts:
            box = part.shape.bounding_box()
            pose = bd.Pos(x - box.min.X, 0, 0)
            scene.append((pose * part.shape, "body"))
            if part.ink is not None:
                scene.append((pose * part.ink, "ink"))
            x += box.size.X + 8
    data = {"view": np.array(plate.view, float), "petg": np.array(it.recipe in ("petg", "petg_strong", "aux_support")), "ground": np.array(plate.ground)}
    for k, (shape, role) in enumerate(scene):
        if isinstance(shape, Form):
            data[f"v{k}"], data[f"f{k}"] = shape.mesh()
        else:
            points, faces = shape.tessellate(0.05, 0.2)
            data[f"v{k}"] = np.array([(p.X, p.Y, p.Z) for p in points], np.float32)
            data[f"f{k}"] = np.array(faces, np.int32)
        data[f"r{k}"] = np.array(it.spools[int(role) - 1][2] if role.isdigit() else role)
    np.savez_compressed(folder / f"{it.name}.npz", **data)
    return it.name


def material(name, colour, rough=0.45, metal=0.0, alpha=1.0, glow=0.0):
    import bpy

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    linear = [((c / 255 + 0.055) / 1.055) ** 2.4 if c / 255 > 0.04045 else c / 255 / 12.92 for c in bytes.fromhex(colour[1:])]
    node.inputs["Base Color"].default_value = (*linear, 1)
    node.inputs["Roughness"].default_value = rough
    node.inputs["Metallic"].default_value = metal
    node.inputs["Alpha"].default_value = alpha
    if glow:
        node.inputs["Emission Color"].default_value = (*linear, 1)
        node.inputs["Emission Strength"].default_value = glow
    return m


def render(names, folder, out, size, samples):
    import bpy
    from mathutils import Vector

    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        data = np.load(folder / f"{name}.npz")
        petg = bool(data["petg"])
        looks = {
            "body": material("body", "#149C8E" if petg else "#1F55E0"),
            "alt": material("alt", "#F0B429" if petg else "#F3EFE6"),
            "ink": material("ink", "#FFFFFF", 0.5),
            "ghost": material("ghost", "#5B6675", 0.6, alpha=0.38),
            "metal": material("metal", "#AEB4BC", 0.35, 0.8),
            "glass": material("glass", "#DCEBF2", 0.12, alpha=0.35),
            "glow": material("glow", "#FFC98A", glow=6.0),
            "lit": material("lit", "#FFCB8C", glow=0.95),
        }
        low, high, cloud = np.full(3, 1e9), np.full(3, -1e9), []
        count = sum(1 for k in data.files if k[0] == "v" and k[1:].isdigit())
        for k in range(count):
            v, f = data[f"v{k}"], data[f"f{k}"]
            role = str(data[f"r{k}"])
            if role[0] == "#" and role not in looks:
                looks[role] = material(role, role, 0.42 if petg else 0.55)
            me = bpy.data.meshes.new(f"m{k}")
            v, index = np.unique(v.round(4), axis=0, return_inverse=True)
            f = index.reshape(-1)[f]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            me.from_pydata((v / 100).tolist(), [], f.tolist())
            me.validate()
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(24))
            ob = bpy.data.objects.new(f"o{k}", me)
            me.materials.append(looks[role])
            scene.collection.objects.link(ob)
            low, high = np.minimum(low, v.min(0)), np.maximum(high, v.max(0))
            cloud.append(v[:: max(1, len(v) // 400)] / 100)
        low, high = low / 100, high / 100
        centre, reach = (low + high) / 2, float(np.linalg.norm(high - low)) / 2
        bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, low[2] - 0.002))
        bpy.context.object.data.materials.append(material("floor", str(data["ground"]), 0.9))
        az, el = np.radians(data["view"][0]), np.radians(data["view"][1])
        towards = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.data.lens = 70
        camera.rotation_euler = towards.to_track_quat("Z", "Y").to_euler()
        # Fit the shapes to the frame.
        right = camera.rotation_euler.to_matrix() @ Vector((1, 0, 0))
        up = camera.rotation_euler.to_matrix() @ Vector((0, 1, 0))
        tan_x = 18 / 70
        tan_y = tan_x * size[1] / size[0]
        cloud = np.vstack(cloud)
        middle = Vector(centre)
        for _ in range(3):
            away = cloud - np.array(middle)
            x, y, near = away @ np.array(right), away @ np.array(up), away @ np.array(towards)
            distance = float((np.maximum(np.abs(x) / tan_x, np.abs(y) / tan_y) + near).max()) * 1.14
            x, y = x / (distance - near), y / (distance - near)
            middle = middle + right * distance * float(x.max() + x.min()) / 2 + up * distance * float(y.max() + y.min()) / 2
        camera.location = middle + towards * distance
        camera.data.clip_end = 1000

        def lamp(direction, power, area):
            light = bpy.data.lights.new("lamp", "AREA")
            light.energy, light.size = power * reach * reach * 10, area * reach
            ob = bpy.data.objects.new("lamp", light)
            way = (right * direction[0] + up * direction[1] + towards * direction[2]).normalized()
            ob.location = middle + way * reach * 5
            ob.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
            scene.collection.objects.link(ob)

        lamp((-0.9, 1.1, 0.8), 26, 2.4)
        lamp((1.2, 0.5, 0.6), 8, 5.0)
        world = bpy.data.worlds.new("world")
        scene.world = world
        world.use_nodes = True
        back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        back.inputs[0].default_value, back.inputs[1].default_value = (0.93, 0.95, 1, 1), 0.42
        scene.render.engine = "CYCLES"
        scene.cycles.samples, scene.cycles.use_denoising = samples, True
        scene.cycles.max_bounces = 5
        scene.cycles.transparent_max_bounces = 12
        scene.view_settings.view_transform = "Standard"
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("picture", name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--size", default="960x720")
    parser.add_argument("--samples", type=int, default=48)
    parser.add_argument("numbers", nargs="*", type=int)
    args = parser.parse_args()
    out = Path(args.out).resolve()
    scenes, pictures = out / "scenes", out / "pictures"
    scenes.mkdir(parents=True, exist_ok=True)
    pictures.mkdir(exist_ok=True)
    numbers = args.numbers or sorted(catalogue())
    with ProcessPoolExecutor(4) as pool:
        names = list(pool.map(mesh, numbers, [scenes] * len(numbers)))
    render(names, scenes, pictures, tuple(int(q) for q in args.size.split("x")), args.samples)


if __name__ == "__main__":
    main()
