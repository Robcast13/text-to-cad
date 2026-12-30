"""Makes the ready-to-print Bambu Studio projects and slices them with Bambu Studio itself:

    python3 checks/slice.py --studio "flatpak run com.bambulab.BambuStudio" --profiles .../profiles/BBL \
        --stl DIR --out 3MF [hooks cradle clamps]

For a Bambu Lab X2D, 0.4 mm nozzles, textured PEI plate, PETG in the main nozzle. DIR holds the parts
of flat_stands.PRINTS as STL. Writes NAME.3mf, sliced, and prints what the slicer said.
"""

import argparse
import json
import re
import shlex
import subprocess
import zipfile
from pathlib import Path

MACHINE, PROCESS = "Bambu Lab X2D 0.4 nozzle", "0.20mm Standard @BBL X2D"
FILAMENT = "Generic PETG @BBL X2D 0.4 nozzle"

ALL = 6  # nozzle variants a per-nozzle setting lists; the first is the main nozzle, standard flow
PROCESS_CHANGES = {
    "wall_loops": "5",
    "sparse_infill_density": "10%",
    "sparse_infill_pattern": "gyroid",
    "brim_type": "outer_only",
    "brim_width": "8",
    "brim_object_gap": "0",
    "enable_support": "0",
    "enable_prime_tower": "0",
    "initial_layer_speed": ["20"] * ALL,
    "initial_layer_infill_speed": ["40"] * ALL,
    "outer_wall_speed": ["100"] + ["50"] * (ALL - 1),
    "inner_wall_speed": ["150"] * ALL,
    "sparse_infill_speed": ["150"] * ALL,
    "internal_solid_infill_speed": ["150"] * ALL,
    "top_surface_speed": ["80"] * ALL,
    "curr_bed_type": "Textured PEI Plate",
}
FILAMENT_CHANGES = {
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
CLEAR, BLUE = 1, 2
COLOURS = ["#D9DDE0", "#0A2CA5"]

# part, filament, middle on the 256 mm plate, turn
PLATES = {
    "hooks": [
        ("small parts, blue", [("wedge", BLUE, 128, 115), ("wedge", BLUE, 128, 145)]),
        ("brackets, clear", [("hook_right", CLEAR, 128, 67), ("hook_left", CLEAR, 128, 189)]),
    ],
    "cradle": [
        ("wedge, blue", [("wedge", BLUE, 128, 128)]),
        ("arm and tray, clear", [("arm", CLEAR, 128, 75), ("tray", CLEAR, 128, 175)]),
    ],
    "panel": [
        ("arm and wedge, blue", [("panel_arm", BLUE, 128, 100), ("wedge", BLUE, 128, 185)]),
        ("panel, clear", [("panel", CLEAR, 128, 128)]),
    ],
    "clamps": [
        ("small parts, blue", [("nut", BLUE, 100, 100), ("nut", BLUE, 156, 100), ("thumbscrew", BLUE, 100, 156), ("thumbscrew", BLUE, 156, 156)]),
        ("brackets, clear", [("clamp", CLEAR, 128, 67), ("clamp", CLEAR, 128, 189)]),
    ],
}


def preset(root, kind, name):
    data = json.loads((root / kind / f"{name}.json").read_text())
    whole = preset(root, kind, data["inherits"]) if data.get("inherits") else {}
    included = data.get("include") or []
    for other in [included] if isinstance(included, str) else included:
        whole.update(preset(root, kind, other))
    whole.update(data)
    whole.pop("include", None)
    return whole


def finish(source, target):
    """Names each object after its part, sets its spool on the object, where the app reads it, and lists which settings differ from Bambu's own: on
    opening a project Bambu Studio puts back every setting that is not on that list."""
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as new:
        for item in old.infolist():
            data = old.read(item)
            if item.filename == "Metadata/project_settings.config":
                settings = json.loads(data)
                process = ";".join(sorted(k for k in PROCESS_CHANGES if k != "curr_bed_type"))
                filament = ";".join(sorted(FILAMENT_CHANGES))
                settings["different_settings_to_system"] = [process, *[filament] * len(COLOURS), ""]
                settings["filament_map_mode"] = "Manual"  # both spools feed the main nozzle
                settings["filament_map"] = ["1"] * len(COLOURS)
                data = json.dumps(settings, indent=4).encode()
            elif item.filename == "Metadata/model_settings.config":
                text = data.decode()

                def rename(match):
                    part = re.search(r'value="(\w+)\.stl"', match[0])[1]
                    spool = re.search(r'key="extruder" value="(\d+)"', match[0])[1]
                    named = f'value="{part}"/>\n    <metadata key="extruder" value="{spool}"/>'
                    return re.sub(r'value="assemble_\d+"/>', named, match[0], count=1)

                text = re.sub(r"<object id=.*?</object>", rename, text, flags=re.S)
                text = re.sub(r'(key="filament_map_mode" value=")[^"]*', r"\1Manual", text)
                text = re.sub(r'(key="filament_maps" value=")[^"]*', r"\g<1>1 1", text)
                assert "assemble_" not in text.split("<plate>")[0]
                data = text.encode()
            new.writestr(item, data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--studio", required=True)
    parser.add_argument("--profiles", type=Path, required=True)
    parser.add_argument("--stl", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("names", nargs="*", default=list(PLATES))
    args = parser.parse_args()
    out = args.out.resolve()
    for name in args.names or list(PLATES):
        work = out / f"{name}_work"
        work.mkdir(parents=True, exist_ok=True)
        machine = preset(args.profiles, "machine", MACHINE)
        process = {**preset(args.profiles, "process", PROCESS), **PROCESS_CHANGES}
        filament = {**preset(args.profiles, "filament", FILAMENT), **FILAMENT_CHANGES}
        for file, data, inherits in (("machine", machine, None), ("process", process, PROCESS), ("filament", filament, FILAMENT)):
            data = dict(data)
            if inherits:
                data["inherits"] = inherits
                data["name"] = f"{inherits.split(' @')[0]} - stand"
                data["from"] = "User"
            (work / f"{file}.json").write_text(json.dumps(data, indent=1))
        plates = []
        for title, parts in PLATES[name]:
            objects = [
                {"path": str((args.stl / f"{part}.stl").resolve()), "count": 1, "filaments": [colour], "assemble_index": [i + 1], "pos_x": [x], "pos_y": [y], "pos_z": [0]}
                for i, (part, colour, x, y) in enumerate(parts)
            ]
            plates.append({"plate_name": title, "need_arrange": False, "objects": objects})
        (work / "plates.json").write_text(json.dumps({"plates": plates}, indent=1))
        command = [
            *shlex.split(args.studio),
            "--debug", "2",
            "--load-settings", f"{work}/machine.json;{work}/process.json",
            "--load-filaments", f"{work}/filament.json;{work}/filament.json",
            "--filament-colour", ";".join(COLOURS),
            "--load-assemble-list", f"{work}/plates.json",
            "--slice", "0",
            "--outputdir", str(work),
            "--export-3mf", f"{name}.3mf",
        ]
        done = subprocess.run(command, capture_output=True, text=True, cwd=work)
        (work / "log.txt").write_text(done.stdout + done.stderr)
        print(name, "exit", done.returncode)
        result = work / "result.json"
        if done.returncode == 0:
            finish(work / f"{name}.3mf", out / f"{name}.3mf")
            for plate in json.loads(result.read_text())["sliced_plates"]:
                grams = sum(q["total_used_g"] for q in plate["filaments"])
                print(f"  plate {plate['id']}: {plate['total_predication'] / 3600:.2f} h, {grams:.0f} g, {plate['filament_change_times']} filament changes")
        else:
            print((done.stdout + done.stderr)[-2500:])


if __name__ == "__main__":
    main()
