"""The shape of the engine and the gas temperature along it. docs/engine.js holds the same numbers for the page; a test compares them."""
from bisect import bisect_right

# Axial station (0 to 1) against radius, both relative to the inlet.
CASING = [(0, 1.00), (.05, .98), (.40, .60), (.425, .58), (.455, .74), (.50, .74), (.53, .58),
          (.575, .60), (.60, .62), (.63, .78), (.68, .78), (.71, .64), (.91, 1.00), (1, 1.04)]
HUB = [(0, .16), (.05, .30), (.40, .46), (.425, .46), (.53, .42), (.60, .42), (.71, .42),
       (.91, .40), (.96, .22), (1, .10)]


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


STAGES, FIRST, SHRINK = 12, .058, .052                       # compressor: where stage 1 starts, and how much shorter each stage is
PITCH = .352 / (STAGES - SHRINK * STAGES * (STAGES - 1) / 2)


def stage(x):
    """How many compressor stages the air has passed at x: 0 to 12, with fractions."""
    y, b = min(max((x - FIRST) / PITCH, 0), .352 / PITCH), 1 + SHRINK / 2
    return (b - (b * b - 2 * SHRINK * y) ** .5) / SHRINK


def temperature(cycle):
    """Gas temperature in °C along the axis. Every stage does the same work, and the stages get shorter towards the
    back, so the compressor's line gets steeper; heat release is drawn as a smooth rise."""
    c = cycle.celsius()
    pts = [(0, c["inlet"]), (FIRST, c["inlet"]), (.41, c["compressor"]), (.435, c["compressor"]),
           (.53, c["burner1"]), (.55, c["burner1"]), (.585, c["hp_turbine"]),
           (.61, c["hp_turbine"]), (.705, c["burner2"]), (.72, c["burner2"]),
           (.905, c["lp_turbine"]), (1, c["lp_turbine"])]

    def f(x):
        for (x0, a), (x1, b) in zip(pts, pts[1:]):
            if x <= x1:
                t = stage(x) / STAGES if x0 == FIRST else (x - x0) / (x1 - x0)
                if b > a and x0 > .42:
                    t = t * t * (3 - 2 * t)
                return a + (b - a) * t
        return pts[-1][1]
    return f
