"""Cut the Chinese font down to the characters the drawings use.

Usage: python3 scripts/fonts.py PATH/TO/sgyliu8.github.io     Run after changing Chinese text.
"""
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from draw import ROOT

sources = sorted((Path(sys.argv[1]) / "public/assets/fonts/noto-sans-sc/files").glob("*.woff2"))
if not sources:
    sys.exit("No fonts under that path")
need = {ch for path in Path(__file__).parent.glob("*.py") for ch in path.read_text(encoding="utf-8") if ord(ch) > 0x2E7F}
for old in (ROOT / "fonts").glob("noto-*.woff2"):
    old.unlink()
for source in sources:
    font = TTFont(source, recalcTimestamp=False)     # the same characters give the same file
    hit = need & {chr(code) for code in font.getBestCmap()}
    if hit:
        cutter = subset.Subsetter()
        cutter.populate(text="".join(hit))
        cutter.subset(font)
        font.flavor = "woff2"
        font.save(ROOT / "fonts" / source.name)
        need -= hit
if need:
    sys.exit(f"No font has: {''.join(sorted(need))}")
