"""Writes the ready-to-print Bambu Studio projects and slices each with Bambu Studio itself:

    python src/make.py --out DIR [--studio COMMAND] [--profiles .../profiles/BBL] [--jobs 4] [NUMBER ...]

For a Bambu Lab X2D with 0.4 mm nozzles and the textured PEI plate. DIR gets 3mf/NAME.3mf, the project
with its settings inside, stl/ and report/NAME.json: what the slicer said. Needs build123d and Pillow.
Run `pictures.py` into the same DIR first and each project carries its picture.
"""

import argparse
import html
import io
import json
import re
import shlex
import subprocess
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

FLATPAK = Path("/var/lib/flatpak/app/com.bambulab.BambuStudio/current/active/files")
MODULES = ["printer", "desk", "drawers", "kitchen", "bath", "home", "garage", "travel", "samples"]
ALL = 6  # nozzle variants a per-nozzle setting lists: three of the main nozzle, three of the auxiliary

MACHINE = "Bambu Lab X2D 0.4 nozzle"
STANDARD, DRAFT = "0.20mm Standard @BBL X2D", "0.24mm Standard @BBL X2D"
PLA_PRESET, PETG_PRESET = "Generic PLA @BBL X2D 0.4 nozzle", "Generic PETG @BBL X2D 0.4 nozzle"

# Where both nozzles reach: the auxiliary one cannot print the left 20.5 mm.
LEFT, RIGHT, FRONT, BACK = 23.0, 253.0, 4.0, 252.0
TOWER = 47.0  # depth kept free along the back for the prime tower

STEADY = {  # a calmer first layer than Bambu's 50 and 105 mm/s
    "initial_layer_speed": ["35"] * ALL,
    "initial_layer_infill_speed": ["70"] * ALL,
}
SLOW_PETG = {
    "initial_layer_speed": ["20"] * ALL,
    "initial_layer_infill_speed": ["40"] * ALL,
    "outer_wall_speed": ["100"] + ["50"] * (ALL - 1),
    "inner_wall_speed": ["150"] * ALL,
    "sparse_infill_speed": ["150"] * ALL,
    "internal_solid_infill_speed": ["150"] * ALL,
    "top_surface_speed": ["80"] * ALL,
}
GYROID = {"sparse_infill_pattern": "gyroid", "enable_support": "0", "enable_prime_tower": "0"}
PETG_FILAMENT = {
    "nozzle_temperature": ["250"] * ALL,
    "nozzle_temperature_initial_layer": ["250"] * ALL,
    "textured_plate_temp": ["75"],
    "textured_plate_temp_initial_layer": ["75"],
    "first_x_layer_fan_speed": ["0"],
    "additional_cooling_fan_speed": ["0"],
    "fan_min_speed": ["20"],
    "fan_max_speed": ["50"],
    "filament_max_volumetric_speed": ["8"] * ALL,
}
BLUE, WHITE, CLEAR = "#0A2CA5", "#FFFFFF", "#D9DDE0"
PLA_MAIN, PLA_AUX, PETG_MAIN = (PLA_PRESET, {}, BLUE), (PLA_PRESET, {}, WHITE), (PETG_PRESET, PETG_FILAMENT, CLEAR)

# recipe: Bambu's process preset, what changes in it, the filaments (the first in the main nozzle)
RECIPES = {
    "pla": (STANDARD, {**STEADY, **GYROID, "wall_loops": "3", "sparse_infill_density": "15%"}, [PLA_MAIN]),
    "pla_strong": (STANDARD, {**STEADY, **GYROID, "wall_loops": "5", "sparse_infill_density": "25%"}, [PLA_MAIN]),
    "pla_fast": (DRAFT, {**STEADY, **GYROID, "wall_loops": "2", "sparse_infill_density": "10%"}, [PLA_MAIN]),
    "petg": (STANDARD, {**SLOW_PETG, **GYROID, "wall_loops": "3", "sparse_infill_density": "15%"}, [PETG_MAIN]),
    "petg_strong": (STANDARD, {**SLOW_PETG, **GYROID, "wall_loops": "5", "sparse_infill_density": "25%"}, [PETG_MAIN]),
    "two_colour": (
        STANDARD,
        {**STEADY, **GYROID, "wall_loops": "3", "sparse_infill_density": "15%", "enable_prime_tower": "1"},
        [PLA_MAIN, PLA_AUX],
    ),
    "aux_support": (
        STANDARD,
        {
            **SLOW_PETG,
            **GYROID,
            "wall_loops": "4",
            "sparse_infill_density": "20%",
            "enable_prime_tower": "1",
            "enable_support": "1",
            "support_type": "normal(auto)",
            "support_style": "snug",
            "support_threshold_angle": "35",
            "support_filament": "0",
            "support_interface_filament": "2",
            "support_interface_top_layers": "3",
            "support_interface_bottom_layers": "0",
            "support_interface_spacing": "0",
            "support_interface_pattern": "rectilinear_interlaced",
            "support_top_z_distance": "0",
        },
        # Both filaments' side fan off: the larger setting wins, and PETG warps and splits in that draught.
        [PETG_MAIN, (PLA_PRESET, {"additional_cooling_fan_speed": ["0"]}, WHITE)],
    ),
}


def preset(root, kind, name):
    """A preset with everything it inherits and includes."""
    data = json.loads((root / kind / f"{name}.json").read_text())
    whole = preset(root, kind, data["inherits"]) if data.get("inherits") else {}
    included = data.get("include") or []
    for other in [included] if isinstance(included, str) else included:
        whole.update(preset(root, kind, other))
    whole.update(data)
    whole.pop("include", None)
    return whole


def recipe(it):
    base, process, filaments = RECIPES[it.recipe]
    process = {**process, "curr_bed_type": "Textured PEI Plate"}
    changes = dict(it.changes)
    brim = changes.pop("brim", None)
    if brim:
        process.update(brim_type="outer_only", brim_width="5", brim_object_gap="0.1")
    elif brim is False:
        process.update(brim_type="no_brim")
    if "walls" in changes:
        process["wall_loops"] = str(changes.pop("walls"))
    if "infill" in changes:
        process["sparse_infill_density"] = f"{changes.pop('infill')}%"
    process.update(changes)
    if it.spools:
        filaments = [(PLA_PRESET, {}, colour) if kind == "PLA" else (PETG_PRESET, PETG_FILAMENT, colour) for kind, _, colour in it.spools]
    return base, process, filaments


def nozzles(it, filaments):
    """Which nozzle each spool feeds: 1 main (left), 2 auxiliary (right)."""
    if it.spools:
        return ["1" if side == "main" else "2" for _, side, _ in it.spools]
    return [str(k + 1) for k in range(len(filaments))]


def pack(sizes, width, depth, gap):
    """Rows of rectangles, tallest first. Returns each one's middle, or None if they do not fit."""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0]))
    rows, spots = [], {}
    for i in order:
        w, d = sizes[i]
        for row in rows:
            if row["x"] + gap + w <= width and d <= row["d"] + 0.01:
                spots[i] = (row["x"] + gap + w / 2, row, d)
                row["x"] += gap + w
                break
        else:
            y = sum(r["d"] + gap for r in rows)
            if y + d > depth or w > width:
                return None
            rows.append({"x": w, "d": d, "y": y})
            spots[i] = (w / 2, rows[-1], d)
    total_d = sum(r["d"] + gap for r in rows) - gap
    return [
        (spots[i][0] - spots[i][1]["x"] / 2, spots[i][1]["y"] + spots[i][1]["d"] / 2 - total_d / 2)
        for i in range(len(sizes))
    ], max(r["x"] for r in rows), total_d


def layout(parts, two, brim):
    """(part, x, y, degrees turned) for every copy, centred where both nozzles reach."""
    if parts[0].place:
        return [(p, (LEFT + RIGHT) / 2 + x, (FRONT + BACK) / 2 + y, turn) for p in parts for x, y, turn in p.place]
    copies = [p for p in parts for _ in range(p.n)]
    boxes = {id(p): p.shape.bounding_box().size for p in parts}
    depth = BACK - FRONT - (TOWER if two else 0)
    gap = 12.0 if brim else 6.0
    best = None
    for turns in range(4):
        sizes = []
        for p in copies:
            b = boxes[id(p)]
            turned = bool(turns & 1) if b.X >= b.Y else bool(turns & 2)
            sizes.append((b.Y, b.X) if turned else (b.X, b.Y))
        for g in (gap, gap * 0.8, gap * 0.6):
            found = pack(sizes, RIGHT - LEFT, depth, g)
            if found:
                spots, w, d = found
                score = (-g, max(w, d), w + d)
                if best is None or score < best[0]:
                    best = (score, [(p, *s, size != (boxes[id(p)].X, boxes[id(p)].Y)) for p, s, size in zip(copies, spots, sizes)])
                break
    assert best, "does not fit the plate"
    cx, cy = (LEFT + RIGHT) / 2, FRONT + depth / 2
    return [(p, cx + x, cy + y, 90 * turned) for p, x, y, turned in best[1]]


def write_stl(shape, path, centre, turned, tolerance=0.02):
    import build123d as bd
    from lib.form import Form

    if isinstance(shape, Form):
        points, faces = shape.at(-centre.X, -centre.Y).at(rz=turned).mesh()
        corners = points[faces].astype("<f4")
        rows = np.zeros(len(faces), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("spare", "<u2")])
        rows["corners"], rows["normal"] = corners, np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        Path(path).write_bytes(bytes(80) + len(faces).to_bytes(4, "little") + rows.tobytes())
        return
    shape = bd.Pos(-centre.X, -centre.Y, 0) * shape
    if turned:
        shape = bd.Rot(0, 0, turned) * shape
    bd.export_stl(shape, str(path), tolerance=tolerance, angular_tolerance=0.15)


SPOOLS = {
    1: {"pla": "PLA in the main (left) nozzle.", "petg": "PETG in the main (left) nozzle. Dry it first."},
    2: {"two_colour": "PLA in the main (left) nozzle, a second colour of PLA in the auxiliary (right) one.",
        "aux_support": "PETG in the main (left) nozzle, PLA in the auxiliary (right) one for the support's top layers."},
}


def notes(it):
    """The words Bambu Studio's Project page shows."""
    spool = SPOOLS[2].get(it.recipe) or SPOOLS[1][it.recipe.split("_")[0]]
    lines = [it.why, it.how, it.needs and f"You need: {it.needs}.", it.fits and f"Size: {it.fits}.", spool,
             "Bambu Lab X2D, 0.4 mm nozzles, textured PEI plate. Every setting is in this file: match the filaments, slice, print."]
    return "".join(f"<p>{html.escape(line, quote=False)}</p>" for line in lines if line)


THUMBNAILS = ((2, "", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"),
              (4, "", "http://schemas.bambulab.com/package/2021/cover-thumbnail-middle"),
              (5, "_small", "http://schemas.bambulab.com/package/2021/cover-thumbnail-small"))


def finish(source, target, it, process, filaments, picture):
    """Names each object, sets its spool on the object, where the app reads it, and lists which settings
    differ from Bambu's own: on opening a project the app puts back every setting not on that list.
    Adds the model's title, its notes and, once `pictures.py` has drawn it, its picture."""
    maps = nozzles(it, filaments)
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as new:
        for info in old.infolist():
            name = info.filename
            if re.search(r"plate_\d+\.(gcode|gcode\.md5|json)$|slice_info|model_settings\.config\.rels", name):
                continue  # the project stays unsliced: its settings are what matters, and it stays small
            data = old.read(info)
            if name == "Metadata/project_settings.config":
                settings = json.loads(data)
                changed = ";".join(sorted(k for k in process if k != "curr_bed_type"))
                settings["different_settings_to_system"] = [changed, *[";".join(sorted(f[1])) for f in filaments], ""]
                settings["filament_map_mode"] = "Manual"
                settings["filament_map"] = maps
                data = json.dumps(settings, indent=4).encode()
            elif name == "Metadata/model_settings.config":
                text = data.decode()

                def rename(match):
                    whole = match[0]
                    label = re.search(r'key="source_file" value="[^"]*?__(\w+?)(?:_t\d+)?\.stl"', whole)[1]
                    whole = re.sub(r'(<metadata key="name" value=")assemble_\d+("/>)', rf"\g<1>{label}\g<2>", whole, count=1)
                    if 'key="extruder"' not in whole.split("<part")[0]:
                        whole = re.sub(r'(<metadata key="name" value="[^"]*"/>)', r'\1\n    <metadata key="extruder" value="1"/>', whole, count=1)
                    return whole

                text = re.sub(r"<object id=.*?</object>", rename, text, flags=re.S)
                text = re.sub(r'(key="filament_map_mode" value=")[^"]*', r"\1Manual", text)
                text = re.sub(r'(key="filament_maps" value=")[^"]*', r"\g<1>" + " ".join(maps), text)
                text = re.sub(r'\s*<metadata key="gcode_file" value="[^"]*"/>', "", text)
                data = text.encode()
                plates = re.findall(r'key="plater_id" value="(\d+)"', text)
            elif name == "3D/3dmodel.model":
                text = data.decode()
                for key, words in (("Title", it.title), ("Description", notes(it))):
                    text = text.replace(f'<metadata name="{key}"></metadata>', f'<metadata name="{key}">{html.escape(words)}</metadata>', 1)
                data = text.encode()
            elif name == "_rels/.rels":
                data = re.sub(rb'\s*<Relationship Target="/Metadata/plate[^>]*/>', b"", data)
                if picture.exists():
                    more = "".join(f' <Relationship Target="/Metadata/plate_1{size}.png" Id="rel-{k}" Type="{kind}"/>\n' for k, size, kind in THUMBNAILS)
                    data = data.replace(b"</Relationships>", more.encode() + b"</Relationships>")
            new.writestr(name, data)
        if picture.exists():
            from PIL import Image

            image = Image.open(picture).convert("RGB")
            side = min(image.size)
            image = image.crop(((image.width - side) // 2, (image.height - side) // 2, (image.width + side) // 2, (image.height + side) // 2))
            for plate in plates:
                for size, end in ((512, ""), (128, "_small")):
                    stream = io.BytesIO()
                    image.resize((size, size), Image.LANCZOS).save(stream, "PNG", optimize=True)
                    new.writestr(f"Metadata/plate_{plate}{end}.png", stream.getvalue())


def make(number, args):
    import importlib

    for module in MODULES:
        if (Path(__file__).parent / f"{module}.py").exists():
            importlib.import_module(module)
    from lib.catalog import ITEMS

    it = ITEMS[number]
    out = Path(args.out).resolve()
    work = out / "work" / it.name
    work.mkdir(parents=True, exist_ok=True)
    for folder in ("3mf", "stl", "report"):
        (out / folder).mkdir(exist_ok=True)
    base, process, filaments = recipe(it)
    two = len(filaments) >= 2
    plate = it.plate()
    numbers = sorted({p.plate for p in plate.parts})
    plates, placed = [], []
    index = 0
    for k in numbers:
        objects = []
        here = [p for p in plate.parts if p.plate == k]
        mixed = two if not it.spools else len({s for p in here for s in ([p.spool, 2] if p.ink is not None else [p.spool])}) > 1
        spots = layout(here, mixed, process.get("brim_type") == "outer_only")
        for p, x, y, turned in spots:
            index += 1
            centre = p.shape.bounding_box().center()
            stem = out / "stl" / f"{it.name}__{p.name}{f'_t{turned}' if turned else ''}"
            pieces = [(f"{stem}.stl", p.shape, p.spool)] + ([(f"{stem}_ink.stl", p.ink, 2)] if p.ink is not None else [])
            for path, shape, spool in pieces:
                if path not in {q[0] for q in placed}:
                    write_stl(shape, path, centre, turned)
                placed.append((path, k, x, y))
                objects.append({"path": path, "count": 1, "filaments": [spool], "assemble_index": [index], "pos_x": [x], "pos_y": [y], "pos_z": [0]})
        plates.append({"plate_name": it.title if len(numbers) == 1 else f"{it.title} {k}", "need_arrange": False, "objects": objects})
    (work / "plates.json").write_text(json.dumps({"plates": plates}, indent=1))

    root = Path(args.profiles)
    machine = preset(root, "machine", MACHINE)
    whole = {**preset(root, "process", base), **process, "inherits": base, "name": f"{base.split(' @')[0]} - {it.slug}", "from": "User"}
    if two:
        whole["wipe_tower_x"], whole["wipe_tower_y"] = ["120"] * len(numbers), [str(BACK - TOWER + 6)] * len(numbers)
    (work / "machine.json").write_text(json.dumps(machine, indent=1))
    (work / "process.json").write_text(json.dumps(whole, indent=1))
    spools = []
    for k, (name, changes, colour) in enumerate(filaments):
        data = {**preset(root, "filament", name), **changes, "inherits": name, "from": "User"}
        data["name"] = f"{name.split(' @')[0]} - tuned" if changes else name
        if not changes:
            data["from"] = "system"
        path = work / f"filament{k + 1}.json"
        path.write_text(json.dumps(data, indent=1))
        spools.append(str(path))
    command = [
        *shlex.split(args.studio),
        "--debug", "2",
        "--load-settings", f"{work}/machine.json;{work}/process.json",
        "--load-filaments", ";".join(spools),
        "--filament-colour", ";".join(f[2] for f in filaments),
        "--load-assemble-list", f"{work}/plates.json",
        *(["--filament-map-mode", "Manual", "--filament-map", ",".join(nozzles(it, filaments))]),
        *(["--allow-mix-temp"] if it.recipe == "aux_support" else []),
        "--slice", "0",
        "--outputdir", str(work),
        "--export-3mf", "sliced.3mf",
    ]
    done = subprocess.run(command, capture_output=True, text=True, cwd=work)
    (work / "log.txt").write_text(done.stdout + done.stderr)
    report = {"name": it.name, "exit": done.returncode, "plates": []}
    result = work / "result.json"
    if result.exists():
        said = json.loads(result.read_text())
        report["error"] = said.get("error_string")
        report["plates"] = said.get("sliced_plates", [])
    if done.returncode == 0:
        finish(work / "sliced.3mf", out / "3mf" / f"{it.name}.3mf", it, process, filaments, out / "pictures" / f"{it.name}.png")
    report["placed"] = [(Path(a).name, b, round(c, 2), round(d, 2)) for a, b, c, d in placed]
    (out / "report" / f"{it.name}.json").write_text(json.dumps(report, indent=1))
    line = f"{it.name} exit {done.returncode}"
    for p in report["plates"]:
        grams = "+".join(f"{q['total_used_g']:.0f}" for q in p.get("filaments", []))
        line += f" | {p.get('total_predication', 0) / 3600:.2f} h {grams} g, {p.get('filament_change_times')} changes {p.get('warning_message') or ''}"
    if done.returncode:
        line += " " + str(report.get("error")) + " " + (done.stdout + done.stderr)[-600:]
    return line


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--studio", default="flatpak run --filesystem=host com.bambulab.BambuStudio")
    parser.add_argument("--profiles", default=str(FLATPAK / "share/BambuStudio/profiles/BBL"))
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("numbers", nargs="*", type=int)
    args = parser.parse_args()
    import importlib

    for module in MODULES:
        if (Path(__file__).parent / f"{module}.py").exists():
            importlib.import_module(module)
    from lib.catalog import ITEMS

    numbers = args.numbers or sorted(ITEMS)
    with ProcessPoolExecutor(args.jobs) as pool:
        futures = {n: pool.submit(make, n, args) for n in numbers}
        for n, future in futures.items():
            try:
                print(future.result(), flush=True)
            except Exception as error:  # one bad model must not hide the others' results
                print(f"{ITEMS[n].name} FAILED {type(error).__name__}: {error}", flush=True)


if __name__ == "__main__":
    main()
