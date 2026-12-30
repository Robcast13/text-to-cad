"""Writes the print files: `cd models/bronco_console_tray && cad run src/exports.py`.

The tray's 3MF is one object of two parts, each on its own filament, so a slicer keeps the horse in
its place in the floor and prints it in the second colour. cad writes two objects side by side; this
joins them and adds the settings file Bambu Studio and OrcaSlicer read a part's filament from.

The models sit around x = 0, which is a corner of a Bambu plate: a file written there opens half off
the plate and will not slice. Each file is moved to the middle of what both X2D nozzles reach.
"""

import re
import zipfile
from pathlib import Path

import tray
from cad import model

ROOT = Path(__file__).resolve().parent.parent
PARTS = {"tray_black": 1, "horse_white": 2}
PLATE_CENTER = (138.25, 128)  # The auxiliary nozzle starts at x = 20.5 of 256.
IDENTITY = "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"


def read(path):
    with zipfile.ZipFile(path) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def write(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)


def put_on_plate(path):
    """Moves the file's one object to the plate's middle; the tray's own middle is halfway along y."""
    files, name = read(path), "3D/3dmodel.model"
    head, item, tail = re.split(r"(<item [^>]*/>)", files[name].decode())
    found = re.search(r' transform="([^"]*)"', item)
    numbers = [float(n) for n in found[1].split()] if found else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
    numbers[9] += PLATE_CENTER[0]
    numbers[10] += PLATE_CENTER[1] - (tray.FRONT + tray.REAR) / 2
    moved = " ".join(f"{n:.6g}" for n in numbers)
    item = re.sub(r' transform="[^"]*"', "", item).replace("/>", f' transform="{moved}"/>')
    files[name] = (head + item + tail).encode()
    write(path, files)


def join_parts(path):
    files = read(path)
    name = "3D/3dmodel.model"
    xml = files[name].decode()
    ids = {part: re.search(rf'<object id="(\d+)"[^>]*name="{part}"', xml)[1] for part in PARTS}
    whole = max(int(i) for i in ids.values()) + 1
    parts = "".join(f'<component objectid="{i}"/>' for i in ids.values())
    joined = f'<object id="{whole}" type="model" name="bronco_console_tray"><components>{parts}</components></object>'
    xml = xml.replace("</resources>", joined + "</resources>")
    xml = re.sub(r"<build>.*</build>", f'<build><item objectid="{whole}"/></build>', xml, flags=re.S)
    files[name] = xml.encode()
    rows = [f'<object id="{whole}">', '<metadata key="name" value="bronco_console_tray"/>']
    rows += ['<metadata key="extruder" value="1"/>']
    for part, filament in PARTS.items():
        rows += [f'<part id="{ids[part]}" subtype="normal_part">', f'<metadata key="name" value="{part}"/>']
        rows += [f'<metadata key="matrix" value="{IDENTITY}"/>', f'<metadata key="extruder" value="{filament}"/></part>']
    settings = '<?xml version="1.0" encoding="UTF-8"?>\n<config>' + "\n".join(rows) + "</object></config>\n"
    files["Metadata/model_settings.config"] = settings.encode()
    types = files["[Content_Types].xml"].decode()
    if 'Extension="config"' not in types:
        extra = '<Default Extension="config" ContentType="text/xml"/></Types>'
        files["[Content_Types].xml"] = types.replace("</Types>", extra).encode()
    write(path, files)


if __name__ == "__main__":
    whole, check = tray.bronco_console_tray(), tray.bronco_fit_check()
    printed, tested = ROOT / "3MF" / "bronco_console_tray.3mf", ROOT / "3MF" / "bronco_fit_check.3mf"
    model.export(whole, ROOT / "STEP" / "bronco_console_tray.step")
    model.export(whole, printed, tolerance=0.02)
    model.export(check, tested, tolerance=0.02)
    join_parts(printed)
    for path in (printed, tested):
        put_on_plate(path)
        print("wrote", path)
