"""Writes the print files: `cd models/bronco_console_tray && cad run src/exports.py`.

The tray's 3MF is one object of two parts, each on its own filament, so a slicer keeps the horse in
its place in the floor and prints it in the second colour. cad writes two objects side by side; this
joins them and adds the settings file Bambu Studio and OrcaSlicer read a part's filament from.
"""

import re
import zipfile
from pathlib import Path

import tray
from cad import model

ROOT = Path(__file__).resolve().parent.parent
PARTS = {"tray_black": 1, "horse_white": 2}
IDENTITY = "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"


def join_parts(path):
    with zipfile.ZipFile(path) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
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
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)


if __name__ == "__main__":
    whole, check = tray.bronco_console_tray(), tray.bronco_fit_check()
    printed = ROOT / "3MF" / "bronco_console_tray.3mf"
    model.export(whole, ROOT / "STEP" / "bronco_console_tray.step")
    model.export(whole, printed, tolerance=0.02)
    model.export(check, ROOT / "3MF" / "bronco_fit_check.3mf", tolerance=0.02)
    join_parts(printed)
    print("wrote", printed)
