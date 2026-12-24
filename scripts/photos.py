"""Crop the Second Light photographs used in the README.

Usage: python3 scripts/photos.py PATH/TO/sgyliu8.github.io     Needs: pillow
Part 06 (M2AD Holder/damage_1_scratch_2_024/A270) under lighting 5, 8 and 3.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CROP = (0, 70, 768, 390)

parts = Path(sys.argv[1]) / "public/lab/second-light/parts"
box = next(p["box"] for p in json.loads((parts / "parts.json").read_text())["parts"] if p["id"] == "06")


def save(light, name, outline=False):
    image = Image.open(parts / "06" / f"{light}.webp").convert("RGB")
    if outline:
        x0, y0, x1, y1 = box
        ImageDraw.Draw(image).rounded_rectangle((x0 - 16, y0 - 14, x1 + 16, y1 + 14), 12, outline="#ffc04d", width=3)
    image.crop(CROP).save(ROOT / "assets" / name, quality=88, method=6)


for light in (5, 8, 3):
    save(light, f"part-{light}.webp")
save(3, "part-outlined.webp", outline=True)
