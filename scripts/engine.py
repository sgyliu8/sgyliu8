"""Draw the reheat gas turbine and the gas temperature along it.

Writes assets/engine-LANG-{wide,narrow}.svg. The gas passage is filled with the colour of its
temperature. On a wide screen the gas flows left to right, on a phone it flows down the page.
"""
from bisect import bisect_right

from cycle import solve
from draw import Type, line, page, save

HEAT = (15, 575, 1030, 1250)        # °C, the anchors of the colour scale

# "|" is where a name breaks in the narrow middle of the drum; `gap` joins it again elsewhere.
TEXT = {
    "en": dict(names=["Compressor", "First|burner", "HP|turbine", "Second|burner", "LP turbine"], gap=" ",
               fuel=["Fuel", "Fuel|again"], ends=["Air", "Exhaust"], to="to ", curve="Gas temperature", way="Gas temperature: hotter to the right",
               note="Textbook cycle, pressure ratio 30.|Not a real engine.",
               title="A gas turbine that burns fuel twice",
               desc="Section through the engine, with the gas temperature plotted along it."),
    "zh": dict(names=["压气机", "第一|燃烧室", "高压|涡轮", "第二|燃烧室", "低压涡轮"], gap="",
               fuel=["燃料", "再加|燃料"], ends=["空气", "排气"], to="到 ", curve="气流温度", way="气流温度：越靠右越热",
               note="教科书循环，压比 30，|不是真实发动机。",
               title="烧两次燃料的燃气轮机",
               desc="发动机截面，沿流程画出气流温度。"),
}

# Axial station (0 to 1) against radius, both relative to the inlet.
CASING = [(0, 1.00), (.05, .98), (.40, .60), (.425, .58), (.455, .74), (.50, .74), (.53, .58),
          (.575, .60), (.60, .62), (.63, .78), (.68, .78), (.71, .64), (.91, 1.00), (1, 1.04)]
HUB = [(0, .16), (.05, .30), (.40, .46), (.425, .46), (.53, .42), (.60, .42), (.71, .42),
       (.91, .40), (.96, .22), (1, .10)]
ROTORS = [(.075 + i * .0338, .0135 - i * .0005) for i in range(10)] + [(.565, .016)] + \
         [(.735 + i * .047, .015 + i * .0015) for i in range(4)]
STATORS = [.092 + i * .0338 for i in range(10)] + [.545] + [.7115 + i * .047 for i in range(4)]
NAMES = [.235, .478, .5655, .655, .825]
OPEN = [(0, .062), (.44, .53), (.61, .70), (.902, 1)]       # stretches without blades, where the flow is drawn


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


def heat_stops(temp):
    """Gradient stops where the gas passes each colour of the scale."""
    stops, last = [(0, HEAT[0])], temp(0)
    for i in range(1, 1001):
        now = temp(i / 1000)
        stops += [(i / 1000, t) for t in HEAT if last != now and min(last, now) <= t <= max(last, now)]
        last = now
    stops.append((1, min(HEAT, key=lambda t: abs(t - last))))
    return "".join(f'<stop offset="{s:.3f}" stop-color="var(--t{t})"/>' for s, t in stops)


def svg(words, wide, pen):
    W, H = (846, 338) if wide else (308, 450)
    span, start = (842, 2) if wide else (380, 22)
    axis, R = (106, 90) if wide else (80, 58)
    cold, hot = (318, 234) if wide else (153, 201)          # where 15 °C and 1250 °C sit on the curve
    temp = temperature(solve())
    along = lambda s: start + span * s
    at = lambda s, r: (along(s), axis + r * R) if wide else (axis + r * R, along(s))
    curve = lambda s: cold + (hot - cold) * (temp(s) - 15) / (1250 - 15)
    graph = lambda s: (along(s), curve(s)) if wide else (curve(s), along(s))
    steps = [i / 320 for i in range(321)]
    x2, y2 = (along(1), 0) if wide else (0, along(1))
    o = [f'<defs><linearGradient id="heat" gradientUnits="userSpaceOnUse" x1="{start if wide else 0}" y1="{0 if wide else start}" '
         f'x2="{x2}" y2="{y2}">{heat_stops(temp)}</linearGradient></defs>']

    # The gas: its colour is its temperature, the streaks carry the motion where no blade stands.
    for side in (-1, 1):
        wall = [at(s, side * casing(s)) for s in steps] + [at(s, side * hub(s)) for s in reversed(steps)]
        o.append(f'<path d="{line(wall)}Z" fill="url(#heat)"/>')
    lanes = (.16, .33, .5, .67, .84) if wide else (.25, .5, .75)
    streaks = []
    for side in (-1, 1):
        for lane in lanes:
            for a, b in OPEN:
                n = round((b - a) * 180)
                streaks.append(line([at(s, side * (hub(s) + lane * (casing(s) - hub(s)))) for s in (a + (b - a) * i / n for i in range(n + 1))]))
    o.append('<g fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="9 27" opacity=".7">'
             + "".join(f'<path class="flow" stroke-dashoffset="{i * 13 % 36}" style="animation-delay:-{i * 13 % 36 / 22.5:.2f}s" d="{d}"/>'
                       for i, d in enumerate(streaks)) + "</g>")

    # Vanes stand still and are light; blades turn and are dark, and a shimmer runs down the shaft.
    def blade(s, foot, tip, reach, side):
        inner, outer = hub(s), hub(s) + reach * (casing(s) - hub(s))
        return line([at(s - foot / 2, side * inner), at(s - tip / 2, side * outer), at(s + tip / 2, side * outer), at(s + foot / 2, side * inner)]) + "Z"
    vanes = "".join(blade(s, .0035, .006, 1, side) for s in STATORS for side in (-1, 1))
    o.append(f'<path d="{vanes}" fill="#ffffff" opacity=".5"/>')
    for i, (s, w) in enumerate(ROTORS):
        o.append(f'<path class="row" style="animation-delay:{i * .12 - 1.92:.2f}s" d="{"".join(blade(s, w * .8, w * .55, .95, side) for side in (-1, 1))}" fill="#0d1117" opacity=".5"/>')

    # Drum and casing.
    drum = [at(s, -hub(s)) for s in steps] + [at(s, hub(s)) for s in reversed(steps)]
    o.append(f'<path d="{line(drum)}Z" fill="var(--drum)" stroke="var(--ink)" stroke-width="1.5" stroke-linejoin="round"/>')
    for side in (-1, 1):
        o.append(f'<path d="{line([at(s, side * casing(s)) for s in steps])}" fill="none" stroke="var(--ink)" '
                 f'stroke-width="{3 if wide else 2.5}" stroke-linecap="round"/>')

    # The temperature curve, on the same axis.
    o.append(f'<path d="{line([graph(s) for s in steps])}" fill="none" stroke="url(#heat)" stroke-width="5" '
             f'stroke-linejoin="round" stroke-linecap="round"/>')
    c = [f"{t} °C" for t in solve().celsius().values()]
    if wide:
        for s, name in zip(NAMES, words["names"]):
            rows = name.split("|")
            for i, row in enumerate(rows):
                o.append(pen.draw(row, along(s), axis + 5 + (i - (len(rows) - 1) / 2) * 17, 14, "ink", 550, "middle"))
        for s, word in zip((.4775, .655), words["fuel"]):
            x, y, top = along(s), axis - casing(s) * R - 3, axis - casing(.655) * R - 18
            o.append(f'<path d="M{x:.1f} {top:.1f}V{y - 8:.1f}" stroke="var(--ink)" stroke-width="2"/><path d="M{x - 5:.1f} {y - 9:.1f}h10l-5 9z" fill="var(--ink)"/>'
                     + pen.draw(word.replace("|", words["gap"]), x, top - 5, 14, "ink", 600, "middle"))
        o.append(pen.draw(words["curve"], 0, 230, 14, "ink", 600))
        o.append(pen.draw(words["note"].replace("|", words["gap"]), 0, 250, 14, "soft", 400))
        marks = [(0, 0, -13, "start", words["ends"][0] + " "), (.424, 6, 23, "middle", ""), (.54, 0, -11, "middle", ""),
                 (.598, 0, 23, "middle", ""), (.712, 0, -11, "middle", ""), (1, -1, 23, "end", words["ends"][1] + " ")]
        for (s, dx, dy, anchor, word), t in zip(marks, c):
            o.append(pen.draw(word + t, along(s) + dx, curve(s) + dy, 14, "ink", 600, anchor))
    else:
        o.append(pen.draw(words["way"], W, 11, 12.5, "soft", 400, "end"))
        rows = [(.03, words["ends"][0], c[0])] + list(zip(NAMES, words["names"], c[1:]))
        for s, name, t in rows:
            o.append(pen.draw(name.replace("|", words["gap"]), 212, along(s) - 1, 13, "ink", 600)
                     + pen.draw(t if s < .1 else words["to"] + t, 212, along(s) + 14.5, 13, "ink", 400))
        for s, word in zip((.4775, .655), words["fuel"]):
            y, wall = along(s), axis - casing(s) * R - 2.5
            o.append(f'<path d="M1 {y:.1f}H{wall - 8:.1f}" stroke="var(--ink)" stroke-width="2"/><path d="M{wall - 9:.1f} {y - 5:.1f}v10l9-5z" fill="var(--ink)"/>')
            for i, row in enumerate(reversed(word.split("|"))):
                o.append(pen.draw(row, 0, y - 14 - 14 * i, 12.5, "ink", 600))
        o += [pen.draw(row, 0, H - 29 + 17 * i, 12.5, "soft", 400) for i, row in enumerate(words["note"].split("|"))]

    # One parcel of gas, shown at the same station in the engine and on the curve.
    n = 60
    lane = lambda s: at(s, -(hub(s) + .5 * (casing(s) - hub(s))))
    frames = lambda f: "".join(f"{100 * i / n:.1f}%{{transform:translate({f(.01 + .98 * i / n)[0]:.1f}px,{f(.01 + .98 * i / n)[1]:.1f}px)}}" for i in range(n + 1))
    css = (f".flow{{animation:flow 1.6s linear infinite}}@keyframes flow{{from{{stroke-dashoffset:36}}to{{stroke-dashoffset:0}}}}"
           f".row{{animation:row .96s ease-in-out infinite alternate}}@keyframes row{{to{{opacity:.28}}}}"
           f".gas{{animation:gas 9s linear infinite}}@keyframes gas{{{frames(lane)}}}"
           f".dot{{animation:dot 9s linear infinite}}@keyframes dot{{{frames(graph)}}}")
    for name, f in (("gas", lane), ("dot", graph)):
        x, y = f(.24)
        r, edge = (4.5 if wide else 3, 2) if name == "gas" else (6.5 if wide else 5.5, 2.5)        # the passage is narrow
        o.append(f'<circle class="{name}" r="{r}" transform="translate({x:.1f} {y:.1f})" fill="var(--paper)" stroke="var(--ink)" stroke-width="{edge}"/>')
    return page(W, H, words["title"], "".join(o), words["desc"], css)


if __name__ == "__main__":
    pen = Type()
    for lang, words in TEXT.items():
        for shape in ("wide", "narrow"):
            save(f"engine-{lang}-{shape}.svg", svg(words, shape == "wide", pen))
