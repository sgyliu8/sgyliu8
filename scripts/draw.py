"""What every drawing on the profile page shares: colours, type, buttons and the file itself.

One file serves the light and the dark theme. One unit is one pixel of the README column:
846 wide on a computer, 308 on a phone. Text is converted to outlines because GitHub serves
README images without access to web fonts.   Needs: pip install fonttools brotli
"""
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent

# Ink is structure, blue can be clicked, t15 to t1250 are gas temperatures in °C.
LIGHT = dict(paper="#ffffff", ink="#1f2328", soft="#59636e", drum="#f0f2f4", line="#d1d9e0", link="#0969da",
             button="#0969da", t15="#4a8fd4", t575="#9a72b0", t1030="#e0542c", t1250="#f59a0c")
DARK = dict(paper="#0d1117", ink="#e6edf3", soft="#9198a1", drum="#1b212a", line="#3d444d", link="#4493f8",
            button="#1f6feb", t15="#3f7fc4", t575="#8d68a6", t1030="#e0552d", t1250="#ffa91f")
STATE = {"en": ("Tested: ", "Not yet: "), "zh": ("已验证：", "尚未做到：")}


class Type:
    """Turns strings into outlines from the fonts folder."""

    def __init__(self):
        self.fonts = [TTFont(p) for p in sorted((ROOT / "fonts").glob("*.woff2"))]

    def _find(self, ch):
        for font in self.fonts:
            name = font.getBestCmap().get(ord(ch))
            if name:
                return font, name
        raise ValueError(f"no font in fonts/ has {ch!r}")

    def width(self, text, size, weight=500):
        total = 0
        for ch in text:
            font, name = self._find(ch)
            total += font.getGlyphSet(location={"wght": weight})[name].width * size / font["head"].unitsPerEm
        return total

    def wrap(self, text, size, room, weight=400):
        """Break at spaces, or between Chinese characters but never before punctuation."""
        rows = [""]
        for piece in re.findall(r"[^\s\u2e80-\uffef]+\s*|[\u2e80-\uffef][，。、：）]*\s*", text):
            if rows[-1] and self.width((rows[-1] + piece).rstrip(), size, weight) > room:
                rows.append("")
            rows[-1] += piece
        return [row.rstrip() for row in rows]

    def draw(self, text, x, y, size, fill, weight=500, anchor="start"):
        """Outlines stay in whole font units and are scaled as a group, which keeps files small."""
        runs, at = {}, 0
        for ch in text:
            font, name = self._find(ch)
            units = font["head"].unitsPerEm
            glyphs = font.getGlyphSet(location={"wght": weight})
            pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
            glyphs[name].draw(TransformPen(pen, (1, 0, 0, -1, at * units / size, 0)))
            runs.setdefault(units, []).append(pen.getCommands())
            at += glyphs[name].width * size / units
        x -= {"start": 0, "middle": at / 2, "end": at}[anchor]
        fill = fill if fill.startswith("#") else f"var(--{fill})"
        return "".join(f'<path fill="{fill}" transform="translate({x:.2f} {y:.2f}) scale({size / units:.6f})" d="{"".join(d)}"/>'
                       for units, d in runs.items())


def line(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def page(w, h, title, body, desc="", css="", ground="var(--paper)"):
    """One file for both themes, on a solid ground. Motion only for visitors who have not turned it off."""
    used = set(re.findall(r"var\(--(\w+)\)", body + ground))
    tone = lambda theme: "".join(f"--{k}:{v};" for k, v in theme.items() if k in used)
    css = f"@media (prefers-reduced-motion:no-preference){{{css}}}" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">'
            f'<title id="t">{title}</title>' + (f"<desc>{desc.replace(chr(124), chr(32) if desc.isascii() else str())}</desc>" if desc else "") +
            f'<style>svg{{{tone(LIGHT)}}}@media (prefers-color-scheme:dark){{svg{{{tone(DARK)}}}}}{css}</style>'
            f'<rect width="{w}" height="{h}" fill="{ground}"/>{body}</svg>\n')


def text(pen, words, x, y, room, size=15, fill="ink", weight=400, step=1.4):
    """Wrapped lines; "|" forces a break. Returns the drawing and the baseline after the last one."""
    rows = [row for part in words.split("|") for row in pen.wrap(part, size, room, weight)]
    step = round(size * step)
    return "".join(pen.draw(row, x, y + step * i, size, fill, weight) for i, row in enumerate(rows)), y + step * len(rows)


def button(pen, word, x, y, right=False, edge="var(--link)", ink="link", face="var(--paper)"):
    """Outlined. The whole picture is the link; the button says where it goes. With `right`, x is its right edge."""
    w = pen.width(word, 14.5, 600) + 30
    x -= w if right else 0
    return (f'<rect x="{x + .75:.2f}" y="{y + .75}" width="{w - 1.5:.1f}" height="36" rx="6" fill="{face}" stroke="{edge}" stroke-width="1.5"/>'
            + pen.draw(word, x + 15, y + 24, 14.5, ink, 600))


def fact(pen, lang, done, words, x, y, room):
    """A filled dot is tested, a hollow one is not; the words say the same."""
    drawn, after = text(pen, STATE[lang][not done] + words, x + 15, y, room - 15, 13.5, "soft", 450)
    return (f'<circle cx="{x + 4.5}" cy="{y - 4.5}" r="3.7" fill="var(--{"ink" if done else "paper"})" stroke="var(--ink)" stroke-width="1.6"/>' + drawn), after


def save(name, drawing):
    (ROOT / "assets" / name).write_text(drawing, encoding="utf-8")
