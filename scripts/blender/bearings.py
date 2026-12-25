"""The two oil bearings of the rotor: tilting pads around both journals, and pads on both sides of the thrust collar.

A journal rests on two of its five pads. Each pad rocks on a button behind it, so the oil gets a wedge to climb; soft
yellow metal faces the shaft, and oil enters through the bars between the pads. The shaft itself belongs to compressor.py
(front) and turbine.py (rear); here is everything that stands still around it.
"""
import kit
from kit import *
from compressor import Solid, line, shell_turned

JOURNAL, FACE, BACK, BORE = .170, .1735, .2165, .232         # radii: shaft, pad inside and outside, hole of the housing
PADS, WIDE, PIVOT = 5, 56, .60                               # five pads of 56 degrees; the button sits at 60 % of the way
FRONT, REAR = (-4.862, -4.702), (4.172, 4.398)               # where the pads lie along the shaft
COLLAR = (-4.632, -4.584)                                    # thrust collar of the shaft, radius .292
THRUST, SECTOR, INSIDE, OUTSIDE = 8, 36, .198, .284          # eight pads on each side


def block(body, a, b, sides, edge=.004, arc=9):
    """A curved block between two pairs of angles and radii: sides = (angle from, to, radius from, to), running from a to b along the shaft."""
    n = fine(arc, .7)
    lo, hi, r0, r1 = sides

    def loop(x, e):
        q = [lo + e / r1 + (hi - lo - 2 * e / r1) * i / n for i in range(n + 1)]
        return [(x, t, r0 + e) for t in q] + [(x, t, r1 - e) for t in reversed(q)]
    body.loft([loop(a, edge), loop(a + edge, 0), loop(b - edge, 0), loop(b, edge)] if edge and not kit.WEB else [loop(a, 0), loop(b, 0)])


def journal(name, a, b):
    """Five pads around a journal; the load falls between the two lowest."""
    half, lift = radians(WIDE / 2), .0110
    pad, metal, rest = Solid(), Solid(), Solid()
    block(pad, a, b, (-half, half, FACE + lift, BACK), .005, 12)
    block(metal, a, b, (-half, half, FACE, FACE + lift + .001), 0, 12)
    at = radians(WIDE) * (PIVOT - .5)
    block(rest, (a + b) / 2 - .030, (a + b) / 2 + .030, (at - .075, at + .075, BACK - .002, BORE + .002), .002, 4)
    gap = radians(180 / PADS)                                # the oil bar in the gap behind the pad, with its row of holes
    k = fine(14, .6)
    bar = [[(x, gap + .0105 * cos(2 * pi * i / k) / .205, .205 + .0105 * sin(2 * pi * i / k)) for i in range(k)] for x in (a - .004, b + .004)]
    rest.loft(bar)
    from compressor import join
    o = join([pad.done("pad", "steel", "casing", 35), metal.done("pad face", "babbitt", "casing", 35), rest.done("pad rest", "dark", "casing", 35)], name)
    return kind(shell_ring(o, PADS, 0, 2), "bearing pad")


def thrust():
    """Pads on both faces of the collar: the gas pushes one way at full power and the other way while starting."""
    from compressor import join
    pad, metal, rest, half = Solid(), Solid(), Solid(), radians(SECTOR / 2)
    for x, way in ((COLLAR[0] - .0015, -1), (COLLAR[1] + .0015, 1)):
        at = lambda d: x + way * d
        lo, hi = sorted((at(.004), at(.026))); block(pad, lo, hi, (-half, half, INSIDE, OUTSIDE), .003, 7)
        lo, hi = sorted((at(0), at(.005))); block(metal, lo, hi, (-half + .01, half - .01, INSIDE + .003, OUTSIDE - .003), 0, 7)
        lo, hi = sorted((at(.024), at(.034))); block(rest, lo, hi, (radians(SECTOR) * .1 - .06, radians(SECTOR) * .1 + .06, .232, .256), 0, 3)
    o = join([pad.done("thrust", "steel", "casing", 35), metal.done("thrust face", "babbitt", "casing", 35), rest.done("thrust rest", "dark", "casing", 35)], "thrust pad")
    kind(shell_ring(o, THRUST, 36, 2), "thrust pad")
    rings = [[(x, .200), (x, .300), (x + .012, .300), (x + .012, .200)] for x in (COLLAR[0] - .0475, COLLAR[1] + .0355)]
    kind(shell_turned("thrust carrier", rings, "machined", segments=112), "bearing")


def seals(name, places, inside, outside):
    """Labyrinth rings: air leaks inwards past the teeth, so the oil stays in."""
    out = []
    for x, way in places:
        p = [(x, outside)]
        for j in range(3):
            y = x + way * (.004 + .009 * j)
            p += [(y - way * .002, inside + .012), (y, inside), (y + way * .002, inside + .012)] if not kit.WEB else [(y, inside + .003 * (j % 2))]
        out.append(p + [(x + way * .028, outside)])
    kind(shell_turned(name, out, "babbitt", segments=112), "seal")


def legs(name, places):
    """Round pipes that carry oil through the wall of the bearing room. (x, angle, from, to, radius)."""
    for i, (x, angle, r0, r1, size) in enumerate(places):
        body = Solid(); body.post(x, r0, r1, size, 24); body.post(x, r0, r0 + .014, size * 1.5, 24)
        kind(shell_ring(body.done(f"{name} {i + 1}", "vane", "casing", 40), 1, angle, 0), "oil line")


def front():
    a, b = FRONT
    t = .034
    under = lambda x: line(x) - t + .004                     # the inner side of the bearing cone
    house = [(a - .024, .180), (a - .024, .262), (a - .004, .275), (-4.790, .280), (-4.775, under(-4.775)), (-4.745, under(-4.745)), (-4.725, .290), (-4.708, .345),
             (-4.520, .345), (-4.520, .200), (-4.537, .200), (-4.537, .310), (-4.680, .310), (-4.680, .180), (b + .007, .180), (b + .007, BORE), (a - .006, BORE), (a - .006, .180)]
    kind(shell_lathe("bearing housing", house, "vane", segments=112), "bearing")
    if not kit.WEB:
        rear = [(-4.554, .340), (-4.554, under(-4.554)), (-4.540, under(-4.540)), (-4.540, .340)]
        kind(shell_lathe("bearing wall", rear, "vane", segments=112), "bearing")
    journal("front pad", a, b); thrust()
    seals("front seals", [(a - .025, -1)], JOURNAL - .020, .195)
    legs("front leg", [(-4.785, 180, .275, under(-4.785) + .01, .040), (-4.640, 180, .335, under(-4.640) + .01, .040), (-4.785, 900 / 7, .275, under(-4.785) + .01, .016)])


def rear():
    from turbine import soft, hub_wall
    a, b = REAR
    under = lambda x: hub(S(x)) - hub_wall - .001            # where the bearing cone is welded to the inner wall
    h = [(4.150, .180), (a - .012, .180), (a - .012, BORE), (b + .012, BORE), (b + .012, .180), (4.440, .180), (4.440, .285), (4.395, .285), (4.395, .300), (4.340, .300), (4.398, under(4.398) - .022),
         (4.450, under(4.45) - .022), (4.450, under(4.45)), (4.374, under(4.374)), (4.306, .300), (4.200, .300), (4.200, .285), (4.118, .285), (4.118, .250), (4.128, .250), (4.128, .262), (4.150, .262)]
    kind(shell_lathe("rear housing", soft(h, .004, 2), "vane", segments=64 if kit.WEB else 160), "bearing")
    journal("rear pad", a, b)
    seals("rear seals", [(4.4405, 1)], .1535, .205)
    legs("rear leg", [(4.36, 195, .290, under(4.36) + .01, .040), (4.36, 135, .290, under(4.36) + .01, .016)])


def build():
    front(); rear()
