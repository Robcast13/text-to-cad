"""Fetches the lettering: `python src/fonts.py`. Needs fonttools, brotli and npm.

Open-licence (OFL) faces from the Fontsource packages, unpacked into fonts/, which git ignores.
Without them the lettering falls back to a plain bold face.
"""

import io
import subprocess
import tarfile
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont

FACES = {"barlow-condensed": (600, 700), "limelight": (400,), "rajdhani": (700,), "righteous": (400,), "stardos-stencil": (700,)}


def main():
    folder = Path(__file__).resolve().parent.parent / "fonts"
    folder.mkdir(exist_ok=True)
    for name, weights in FACES.items():
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["npm", "pack", "--silent", f"@fontsource/{name}"], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
            with tarfile.open(next(Path(tmp).glob("*.tgz"))) as packed:
                for weight in weights:
                    face = TTFont(io.BytesIO(packed.extractfile(f"package/files/{name}-latin-{weight}-normal.woff2").read()))
                    face.flavor = None
                    face.save(folder / f"{name}-{weight}.ttf")
                    print(name, weight)


if __name__ == "__main__":
    main()
