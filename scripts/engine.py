"""Draw the reheat gas turbine: section view on top, gas temperature below.

Writes assets/engine-{en,zh}-{wide,narrow}-{light,dark}.svg. The whole picture is a
link in the README, so it carries a button that says where the link goes.
Text is converted to outlines because GitHub serves README images without
access to web fonts.   Needs: pip install fonttools brotli
"""
import re
from bisect import bisect_right
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from cycle import solve

ROOT = Path(__file__).resolve().parent.parent

THEMES = {
    "light": dict(paper="#ffffff", ink="#1f2328", soft="#59636e", drum="#eef0f2", line="#d1d9e0",
                  link="#0969da", button="#0969da", amber="#c77700",
                  heat=[(15, "#2f6fb3"), (575, "#8a6a9c"), (1030, "#d1552b"), (1250, "#e88a00")]),
    "dark": dict(paper="#0d1117", ink="#e6edf3", soft="#9198a1", drum="#1b212a", line="#3d444d",
                 link="#4493f8", button="#1f6feb", amber="#ffc04d",
                 heat=[(15, "#5b9fe3"), (575, "#a98bbd"), (1030, "#f0703f"), (1250, "#ffc04d")]),
}

TEXT = {
    "en": dict(compressor="Compressor", burner1="First burner", hp="HP turbine", burner2="Second burner",
               lp="LP turbine", name="Reheat gas turbine", about="It burns fuel twice. My PhD subject at Cranfield.",
               action="Run the engine", title="A gas turbine with two burners",
               desc="Section through the engine with gas temperature plotted below it."),
    "zh": dict(compressor="压气机", burner1="第一燃烧室", hp="高压涡轮", burner2="第二燃烧室",
               lp="低压涡轮", name="再热燃气轮机", about="烧两次燃料，我在克兰菲尔德大学的博士课题。",
               action="操作发动机", title="带两个燃烧室的燃气轮机",
               desc="发动机截面，下方为同一位置的燃气温度。"),
}

# Axial station (0 to 1) against radius, both relative to the drawing height.
CASING = [(0, 1.00), (.05, .98), (.40, .60), (.425, .58), (.455, .74), (.50, .74), (.53, .58),
          (.575, .60), (.60, .62), (.63, .78), (.68, .78), (.71, .64), (.91, 1.00), (1, 1.04)]
HUB = [(0, .16), (.05, .30), (.40, .46), (.425, .46), (.53, .42), (.60, .42), (.71, .42),
       (.91, .40), (.96, .22), (1, .10)]
ROTORS = [(.075 + i * .0338, .0135 - i * .0005) for i in range(10)] + [(.565, .016)] + \
         [(.735 + i * .047, .015 + i * .0015) for i in range(4)]
STATORS = [.092 + i * .0338 for i in range(10)] + [.545] + [.7115 + i * .047 for i in range(4)]


def pchip(knots):
    """Monotone cubic through the knots, so the walls never overshoot."""
    xs, ys = zip(*knots)
    h = [b - a for a, b in zip(xs, xs[1:])]
    d = [(b - a) / w for a, b, w in zip(ys, ys[1:], h)]
    m = [d[0]]
    for i in range(1, len(d)):
        if d[i - 1] * d[i] <= 0:
            m.append(0)
        else:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m.append((a + b) / (a / d[i - 1] + b / d[i]))
    m.append(d[-1])

    def f(x):
        i = min(max(bisect_right(xs, x) - 1, 0), len(h) - 1)
        t = (x - xs[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
                + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


casing, hub = pchip(CASING), pchip(HUB)


def temperature(cycle):
    """Gas temperature in °C along the axis. Equal work per stage makes the
    blade rows straight lines; heat release is drawn as a smooth rise."""
    c = cycle.celsius()
    pts = [(0, c["inlet"]), (.05, c["inlet"]), (.41, c["compressor"]), (.435, c["compressor"]),
           (.53, c["burner1"]), (.55, c["burner1"]), (.585, c["hp_turbine"]),
           (.61, c["hp_turbine"]), (.705, c["burner2"]), (.72, c["burner2"]),
           (.905, c["lp_turbine"]), (1, c["lp_turbine"])]

    def f(x):
        for (x0, a), (x1, b) in zip(pts, pts[1:]):
            if x <= x1:
                t = (x - x0) / (x1 - x0)
                if b > a and x0 > .42:
                    t = t * t * (3 - 2 * t)
                return a + (b - a) * t
        return pts[-1][1]
    return f


def mix(theme, t):
    stops = THEMES[theme]["heat"]
    t = min(max(t, stops[0][0]), stops[-1][0])
    for (t0, a), (t1, b) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            rgb = [round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k) for i in (1, 3, 5)]
            return "#%02x%02x%02x" % tuple(rgb)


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

    def wrap(self, text, size, room):
        """Break at spaces, or between Chinese characters but never before punctuation."""
        rows = [""]
        for piece in re.findall(r"[^\s\u2e80-\uffef]+\s*|[\u2e80-\uffef][，。、：）]*\s*", text):
            if rows[-1] and self.width((rows[-1] + piece).rstrip(), size) > room:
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
        return "".join(f'<path fill="{fill}" transform="translate({x:.2f} {y:.2f}) scale({size / units:.6f})" d="{"".join(d)}"/>'
                       for units, d in runs.items())


def line(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def svg(lang, shape, theme, type_):
    c, words = THEMES[theme], TEXT[lang]
    wide = shape == "wide"
    W, H = (760, 412) if wide else (340, 462)
    left, right = (12, 748) if wide else (8, 332)
    cy, radius = (164, 82) if wide else (188, 54)
    label_y = 278 if wide else 270
    hot_y, cold_y = (318, 396) if wide else (340, 444)
    span = right - left
    X = lambda s: left + span * s
    temp = temperature(solve())
    Y = lambda t: cold_y - (cold_y - hot_y) * (t - 15) / (1250 - 15)
    steps = [i / 120 for i in range(121)]
    o = []

    # What it is, and the one thing to do with it.
    o.append(type_.draw(words["name"], 0, 24, 21, c["ink"], 650))
    button = type_.width(words["action"], 15, 600) + 32
    if wide:
        o.append(type_.draw(words["about"], 0, 50, 15.5, c["soft"], 400))
        bx, by = W - button, 8
    else:
        for i, row in enumerate(type_.wrap(words["about"], 15, W)):
            o.append(type_.draw(row, 0, 48 + 20 * i, 15, c["soft"], 400))
        bx, by = 0, 66 if i == 0 else 78
    o.append(f'<rect x="{bx:.1f}" y="{by}" width="{button:.1f}" height="38" rx="6" fill="{c["button"]}"/>')
    o.append(type_.draw(words["action"], bx + 16, by + 24.5, 15, "#ffffff", 600))

    # Flow: colour is temperature, dashes carry the motion.
    stops = "".join(f'<stop offset="{s:.3f}" stop-color="{mix(theme, temp(s))}"/>'
                    for s in [i / 50 for i in range(51)])
    o.append(f'<defs><linearGradient id="heat" gradientUnits="userSpaceOnUse" x1="{left}" y1="0" '
             f'x2="{right}" y2="0">{stops}</linearGradient></defs>')
    lanes = [.12, .32, .5, .68, .88] if wide else [.18, .5, .82]
    paths = []
    for side in (-1, 1):
        for lane in lanes:
            paths.append(line([(X(s), cy + side * radius * (hub(s) + lane * (casing(s) - hub(s))))
                               for s in steps[::2]]))
    thick = 2.4 if wide else 2
    o.append(f'<g fill="none" stroke="url(#heat)" stroke-width="{thick}" stroke-linecap="round">')
    for i, d in enumerate(paths):
        o.append(f'<path opacity=".28" d="{d}"/>'
                 f'<path class="flow" style="animation-delay:-{i * 0.37 % 1.6:.2f}s" d="{d}"/>')
    o.append("</g>")

    # Hot gas fills the passage with a faint tint of the same colour.
    for side in (-1, 1):
        wall = [(X(s), cy + side * radius * casing(s)) for s in steps]
        root = [(X(s), cy + side * radius * hub(s)) for s in reversed(steps)]
        o.append(f'<path d="{line(wall + root)}Z" fill="url(#heat)" opacity=".13"/>')

    # Vanes stand still, blades turn. A blade row is one thick dashed line.
    vane, blade = [], []
    for s in STATORS:
        for side in (-1, 1):
            vane.append(f"M{X(s):.1f} {cy + side * radius * hub(s):.1f}V{cy + side * radius * casing(s):.1f}")
    o.append(f'<path d="{"".join(vane)}" stroke="{c["soft"]}" stroke-width="{1.5 if wide else 1}" opacity=".55"/>')
    for s, w in ROTORS:
        a, b = cy - radius * casing(s) * .97, cy + radius * casing(s) * .97
        blade.append(f'<path opacity=".12" stroke-width="{span * w:.1f}" d="M{X(s):.1f} {a:.1f}V{b:.1f}"/>'
                     f'<path class="row" stroke-width="{span * w:.1f}" d="M{X(s):.1f} {a:.1f}V{b:.1f}"/>')
    o.append(f'<g stroke="{c["ink"]}" fill="none">{"".join(blade)}</g>')

    # Drum, casing, centreline.
    top = [(X(s), cy - radius * hub(s)) for s in steps]
    bottom = [(X(s), cy + radius * hub(s)) for s in reversed(steps)]
    o.append(f'<path d="{line(top + bottom)}Z" fill="{c["drum"]}" stroke="{c["ink"]}" stroke-width="1.5" stroke-linejoin="round"/>')
    for side in (-1, 1):
        o.append(f'<path d="{line([(X(s), cy + side * radius * casing(s)) for s in steps])}" '
                 f'fill="none" stroke="{c["ink"]}" stroke-width="{2.5 if wide else 2}" stroke-linecap="round"/>')
    o.append(f'<path d="M0 {cy}H{W}" stroke="{c["soft"]}" stroke-width="1" stroke-dasharray="14 4 2 4"/>')

    # Component names.
    size = 15 if wide else 12.5
    names = [(.24, "compressor"), (.478, "burner1"), (.655, "burner2"), (.82, "lp")]
    if wide:
        o.append(type_.draw(words["hp"], X(.565), cy - radius * .80, size, c["ink"], anchor="middle"))
        for s, key in names:
            o.append(type_.draw(words[key], X(s), label_y, size, c["ink"], anchor="middle"))
    else:
        o.append(type_.draw(words["compressor"], X(.22), label_y, size, c["ink"], anchor="middle"))
        o.append(type_.draw(words["burner1"], X(.478), label_y, size, c["ink"], anchor="middle"))
        o.append(type_.draw(words["burner2"], X(.655), label_y + 18, size, c["ink"], anchor="middle"))
        o.append(type_.draw(words["lp"], X(.85), label_y, size, c["ink"], anchor="middle"))

    # Temperature along the engine.
    o.append(f'<path d="{line([(X(s), Y(temp(s))) for s in steps])}" fill="none" stroke="url(#heat)" '
             f'stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
    marks = [(0, 0, -10, "start"), (.41, -.012, -10, "end"), (.54, 0, -10, "middle"),
             (.598, 0, 22, "middle"), (.712, 0, -10, "middle"), (1, 0, -10, "end")]
    if not wide:
        marks[5] = (1, 0, 20, "end")
    for s, dx, dy, anchor in marks:
        o.append(type_.draw(f"{round(temp(s) / 5) * 5} °C", X(s + dx), Y(temp(s)) + dy, size,
                            c["ink"], 600, anchor))

    # One parcel of air, shown in both views at the same axial position.
    n = 60
    lane = lambda s: cy - radius * (hub(s) + .5 * (casing(s) - hub(s)))
    frames = lambda f, colour: "".join(
        f'{100 * i / n:.2f}%{{transform:translate({X(i / n):.1f}px,{f(i / n):.1f}px)'
        + (f';fill:{mix(theme, temp(i / n))}' if colour else "") + "}" for i in range(n + 1))
    o.append(f'<g class="probe"><path class="pl" d="M0 0V{cold_y - cy + radius:.0f}" stroke="{c["soft"]}" stroke-width="1" opacity=".5"/>'
             f'<circle class="pa" r="{6 if wide else 5}" stroke="{c["paper"]}" stroke-width="2"/>'
             f'<circle class="pb" r="{6 if wide else 5}" stroke="{c["paper"]}" stroke-width="2"/></g>')
    css = (f'.flow{{stroke-dasharray:9 31;animation:f 1.6s linear infinite}}@keyframes f{{to{{stroke-dashoffset:-40}}}}'
           f'.row{{stroke-dasharray:1 5;animation:r .5s linear infinite}}@keyframes r{{to{{stroke-dashoffset:-6}}}}'
           f'.pl{{animation:pl 9s linear infinite}}.pa{{animation:pa 9s linear infinite}}.pb{{animation:pb 9s linear infinite}}'
           f'@keyframes pl{{from{{transform:translate({left}px,{cy - radius}px)}}to{{transform:translate({right}px,{cy - radius}px)}}}}'
           f'@keyframes pa{{{frames(lane, True)}}}@keyframes pb{{{frames(lambda s: Y(temp(s)), True)}}}'
           f'@media (prefers-reduced-motion:reduce){{.flow,.row,.pl,.pa,.pb{{animation:none}}.probe{{display:none}}}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-labelledby="t d"><title id="t">{words["title"]}</title><desc id="d">{words["desc"]}</desc>'
            f'<style>{css}</style><rect width="{W}" height="{H}" fill="{c["paper"]}"/>{"".join(o)}</svg>\n')


def main():
    type_ = Type()
    for lang in TEXT:
        for shape in ("wide", "narrow"):
            for theme in THEMES:
                path = ROOT / "assets" / f"engine-{lang}-{shape}-{theme}.svg"
                path.write_text(svg(lang, shape, theme, type_), encoding="utf-8")


if __name__ == "__main__":
    main()
