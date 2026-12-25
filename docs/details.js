/* The physics behind the topics of the reheat engine page: turning vanes, self-ignition, cooling air, blades and oil.
   Textbook formulas for a generic engine. Sources and limits: docs/design.md. */
(function (root) {
  'use strict'
  const Engine = root.Engine || require('./engine.js'), RAD = Math.PI / 180, K = 273.15
  const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi)
  const tan = d => Math.tan(d * RAD), atan = v => Math.atan(v) / RAD

  // ---- vanes ----
  // Air flow (1 = all) against how far the inlet vanes are closed, in degrees. A published curve; later rows turn less.
  const vaneFlow = a => 1 - .0056 * a - .00008 * a * a
  const vaneAngle = flow => -35 + Math.sqrt(1225 + 12500 * (1 - flow))
  const ROWS = [44, 27, 20, 13]
  // Velocities before the first rotor blade, in units of the blade speed. The vane turns the air by nine tenths of its own turn.
  const EXIT = 44.5                                          // where the blade sends the air, seen from the blade
  function triangle(flow, left = false) {                    // left: the vanes were left open
    const angle = left ? 0 : vaneAngle(flow), swirl = 16.2 + .9 * angle, through = .55 * flow
    const meets = atan(1 / through - tan(swirl)), work = 1 - through * (tan(swirl) + tan(EXIT))
    return { angle, swirl, through, meets, work, over: meets - triangle.OPEN }
  }
  triangle.OPEN = 0
  triangle.OPEN = triangle(1).meets
  // The first turbine vane is full: less air means less pressure.
  const vaneRatio = flow => 30 * flow

  // ---- the second flame ----
  // Time until the mixture lights by itself, ms. T in K, p in bar. A fit to calculations with GRI-Mech 3.0 for natural gas with 5 % ethane in this engine's gas.
  const delay = (T, p) => 4.39e-7 * Math.exp(20150 / T) * p ** -.49
  const SPEED = 200, PRESSURE = 15.2, COLD_FUEL = 45         // m/s in the mixing duct; bar; the fuel cools the gas a little
  function ignition(C) {
    const ms = delay(C + K - COLD_FUEL, PRESSURE), lengths = ms / ignition.DESIGN
    return { ms, metres: ms / 1000 * SPEED, lengths, where: lengths < .7 ? 'early' : lengths > 1.5 ? 'late' : 'right' }
  }
  ignition.DESIGN = delay(1030 + K - COLD_FUEL, PRESSURE)

  // ---- cooling air ----
  const CP = 1.005, COMPRESS = .4 / 1.4 / .9, STAGES = 12
  function bleed(stage, ratio = 30) {                        // the air behind a compressor stage; every stage adds the same work
    const t1 = 288.15, rise = t1 * (ratio ** COMPRESS - 1) / STAGES * stage
    return { C: t1 + rise - K, bar: 1.013 * ((t1 + rise) / t1) ** (1 / COMPRESS), work: CP * rise }
  }
  const PLACES = {                                           // where the air must get in: the gas pressure there, and the slot that is just strong enough
    hpvane: { bar: 30.39 * .97, stage: 12 }, lpvane: { bar: 15.2, stage: 9 }, wheels: { bar: 5, stage: 6 }
  }
  function feed(place, stage) {
    const air = bleed(stage), { bar, stage: best } = PLACES[place]
    return { ...air, gas: bar, best, extra: Math.max(air.work - bleed(best).work, 0), verdict: air.bar < bar ? 'back' : ![6, 9, 12].includes(stage) ? 'between' : stage > best ? 'waste' : 'right' }
  }
  // Metal temperature of a cooled aerofoil. share: air for this row, 1 = as designed. All in °C.
  const PARTS = { hpvane: { gas: 1250, air: 575, need: .043, film: .4 }, hpblade: { gas: 1170, air: 545, need: .029, film: .4 } }
  function metal(part, share) {
    const { gas, air, need, film } = PARTS[part]
    return cooled(gas, air, need * share, film * Math.min(1, share))
  }
  const cooled = (gas, air, w, film, coat = .15) => air + (gas - air) * (1 - film) / (1 + w * (1 + coat) * .7 / .045 - film * .7)

  // What the cooling air costs the whole engine, against the same engine without any. share: part of the inlet air. lost: blown out instead of led back into the turbine.
  const FULL = Engine.COOLING.reduce((all, [, share]) => all + share, 0), BARE = Engine.cooled([])
  function cost(share, lost = false) {
    const r = Engine.cooled(Engine.COOLING.map(([stage, part, place]) => [stage, part * share / FULL, lost ? 'out' : place]))
    return { share, lost, power: r.work / BARE.work, points: 100 * (r.efficiency - BARE.efficiency), efficiency: r.efficiency, exhaust: r.exhaust, back: share && !lost ? 1 : 0 }
  }
  // One per cent of the air more for one place, taken behind a stage: power in per cent, efficiency in points. In an engine that is cooled already.
  const ROW = { hpvane: 'hp vane', lpvane: 'lp vane 1', wheels: 'lp vane 3' }, AIR = Engine.cooled()
  function each(place, stage) {
    const r = Engine.cooled([...Engine.COOLING, [stage, .01, ROW[place] || 'out']])
    return { power: 100 * (r.work / AIR.work - 1), points: 100 * (r.efficiency - AIR.efficiency) }
  }

  // ---- the flow of one burner, calculated for three strengths of swirl (scripts/flame) ----
  // tip: where the flame crosses the middle, in m behind the mouth. back: the fastest flow back near the middle, in m/s. twist: how much the drawn air turns.
  const SWIRL = { weak: { tip: .45, back: 0, twist: .35 }, strong: { tip: 0, back: 20, twist: 1 }, over: { tip: -.09, back: 20, twist: 1.3 } }

  // ---- the first flame: lean to rich ----
  // Air at 575 °C and 29.5 bar, methane or hydrogen: flame in °C, NOx in ppm (dry, 15 % oxygen) after 3 ms of flame and 15 ms of chamber. Calculated with GRI-Mech 3.0 by scripts/flame/mixture.py.
  const MIX = {
    methane: [[.25, .3, .34, .38, .42, .46, .5, .55, .6, .7, .8, .9, 1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], [1162, 1267, 1348, 1426, 1503, 1577, 1650, 1737, 1821, 1981, 2125, 2249, 2330, 2329, 2268, 2194, 2119, 2045, 1974], [.1, .28, .63, 1.6, 4.7, 14, 39, 130, 400, 1900, 3000, 2500, 1500, 550, 180, 65, 25, 11, 6.2]],
    hydrogen: [[.2, .25, .3, .34, .38, .42, .46, .5, .55, .6, .7, .8, .9, 1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], [1151, 1277, 1397, 1488, 1577, 1661, 1743, 1821, 1914, 2003, 2167, 2313, 2436, 2519, 2537, 2517, 2483, 2447, 2409, 2372], [.23, .68, 2, 6.2, 21, 71, 220, 610, 1700, 3500, 5100, 4600, 3500, 2100, 1000, 520, 300, 180, 110, 75]]
  }
  // A smooth curve through the points of a table that never swings beyond them.
  function smooth(xs, ys, x) {
    const n = xs.length - 1, d = i => (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]), at = i => i === 0 ? d(0) : i === n ? d(n - 1) : d(i - 1) * d(i) <= 0 ? 0 : 2 / (1 / d(i - 1) + 1 / d(i))
    let i = 0; while (i < n - 1 && x > xs[i + 1]) i++
    const h = xs[i + 1] - xs[i], u = clamp((x - xs[i]) / h, 0, 1), v = 1 - u
    return (1 + 2 * u) * v * v * ys[i] + u * v * v * h * at(i) + u * u * (3 - 2 * u) * ys[i + 1] - u * u * v * h * at(i + 1)
  }
  // Fuel is 1 when it could use up all the air. out: below this the flame goes out; home: above this it moves up into the burner; much: from here on too much NOx.
  const LIMITS = { methane: { out: .39, much: .47 }, hydrogen: { out: .20, home: .33 } }
  function mix(fuel, hydrogen = false) {
    const kind = hydrogen ? 'hydrogen' : 'methane', [x, T, N] = MIX[kind], { out, home, much } = LIMITS[kind], C = smooth(x, T, fuel), nox = Math.exp(smooth(x, N.map(Math.log), fuel))
    return { fuel, hydrogen, C, nox, out, home, much, state: fuel < out ? 'out' : fuel > 1.05 ? 'rich' : home && fuel > home ? 'home' : much && fuel > much ? 'much' : 'clean' }
  }

  // ---- a flame that hums ----
  // One wave in the chamber and a flame that answers the air a little later: s2 + 2 a s + w2 = 2 b w exp(-s t). The real part of s is the growth, the other one the tone.
  const HUM = { f: 150, drive: 70.034, loss: 30 }
  // wall(a, b): what holes in the wall add at the growth a and the tone b, both as multiples of w.
  function wave(ms, loss, drive, wall) {
    const w = 2 * Math.PI * HUM.f, t = ms / 1000; let a = -loss, b = w, u = 0, v = 0
    for (let i = 0; i < 40; i++) {
      if (wall) [u, v] = wall(a / w, b / w)                  // u: sound it takes, 1/s; v: how far its trapped air pulls the tone down
      const l = loss + u, k = 2 * drive * w * Math.exp(-a * t), c = k * Math.cos(b * t), d = k * Math.sin(b * t)
      const x = a * a - b * b + 2 * l * a - 2 * v * b + w * w - c, y = 2 * a * b + 2 * l * b + 2 * v * a + d, p = 2 * a + 2 * l + t * c, q = 2 * b + 2 * v - t * d, n = p * p + q * q
      a -= (x * p + y * q) / n; b -= (y * p - x * q) / n
    }
    return { growth: a, tone: b / 2 / Math.PI, taken: u }
  }
  // How loud it gets before the flame can no longer follow, 1 = the flame does not answer at all.
  function loudness(ms, wall) {
    if (wave(ms, HUM.loss, HUM.drive, wall).growth <= 0) return 0
    let lo = 0, hi = 1; for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (wave(ms, HUM.loss, HUM.drive * (1 - m * m), wall).growth > 0) lo = m; else hi = m }
    return lo
  }
  function hum(ms) {
    const start = wave(ms, HUM.loss, HUM.drive), size = loudness(ms)
    // The heat follows the flow, and the flow follows the pressure a quarter of a beat later. late: how much of a beat the heat comes after the pressure.
    const late = (ms * start.tone / 1000 + .25) % 1
    return { ms, ...start, size, late, push: Math.cos(2 * Math.PI * late), state: size ? 'hums' : 'quiet' }
  }

  // ---- the cooling holes in the wall of the chamber ----
  // Sound swings the jet in every hole, and the extra motion ends as eddies and heat: sound taken = pressure squared x air / (4 x density x pressure drop).
  // One burner, 2 mm holes along the first 0.8 m, 3 % pressure drop. one: share of the burner's air through one hole. take: damping in 1/s if all the air went through such holes.
  // space: how much the air in the 25 mm between two sheets gives at 150 Hz. part: share of the pressure drop left for the inner sheet. fuel: the flame without holes. quiet: growth from which on we call it quiet.
  const WALL = { one: 1.328e-4, take: 215.5, space: .5081, part: .1, fuel: .42, quiet: 0 }
  function holes(n, second = false, ms = 5) {                // n: holes in the sheet that faces the flame; a second sheet outside has a third as many
    const { one, take, space, part, fuel, quiet } = WALL, share = n * one * Math.sqrt(second ? part : 1), g = space * (1 - part) / share
    const wall = !n ? undefined : !second ? () => [take * share, 0] : (a, b) => {
      const e = 1 + a * g, f = b * g, m = e * e + f * f, r = part + (1 - part) * e / m, j = (1 - part) * f / m, k = take * share / (r * r + j * j); return [k * r, k * j]
    }
    const start = wave(ms, HUM.loss, HUM.drive, wall), flame = mix(fuel / (1 - share)), clean = mix(fuel)
    const state = start.growth > quiet ? second || n < 1000 ? 'few' : 'more' : flame.fuel > flame.much ? 'hot' : n > 1200 ? 'full' : 'calm'
    return { n, second, ms, share, ...start, size: loudness(ms, wall), hotter: flame.C - clean.C, nox: flame.nox / clean.nox, state }
  }

  // ---- compressor blades that sway by themselves ----
  // 26 blades twist to and fro, each a little later than its neighbour, so that a wave runs around the wheel. The air feeds that wave or brakes it.
  // waves: -12 to 13, plus = with the rotation. offset: every other blade that much above the mean frequency, the rest below it.
  // D: the braking part of the air's push by the lag between neighbours (mean, cos, sin, cos 2, sin 2, cos 3, sin 3), from a published calculation of a compressor row at reduced frequency 0.6, its size matched to a published test.
  // R: its springy part, from flat-plate theory. air: how heavy the air is against the blade.
  const FLUTTER = { N: 26, air: .375, D: [.322, -.076, -.508, -.018, -.069, .005, -.012], R: [0, -.474, .179, -.055, .082, -.015, .042], offset: .05 }
  function flutter(waves, offset = 0) {
    const { N, air, D, R } = FLUTTER
    const sum = (c, n) => { const s = 2 * Math.PI * n / N; return c[0] + c[1] * Math.cos(s) + c[2] * Math.sin(s) + c[3] * Math.cos(2 * s) + c[4] * Math.sin(2 * s) + c[5] * Math.cos(3 * s) + c[6] * Math.sin(3 * s) }
    let fade = air * sum(D, waves)                           // logarithm of (this swing / the next one): above 0 it fades
    if (offset) {                                            // unlike neighbours tie the pattern n to n + 13: of the two mixed patterns the one that fades least
      const f = air / 2 / Math.PI, m = waves + N / 2, x = -f * (sum(R, waves) - sum(R, m)) / 2, y = f * (sum(D, waves) - sum(D, m)) / 2, p = x * x - y * y + offset * offset, q = 2 * x * y
      fade = air * (sum(D, waves) + sum(D, m)) / 2 - 2 * Math.PI * Math.sqrt(Math.max(0, (Math.hypot(p, q) - p) / 2))
    }
    return { waves, offset, fade, per: Math.exp(-fade) - 1, twice: fade < 0 ? Math.LN2 / -fade : 0, state: offset ? (fade > .01 ? 'broken' : 'feeds') : fade < -.01 ? 'feeds' : fade > .01 ? 'calms' : 'edge' }
  }

  // ---- the gap over the first turbine blade ----
  // Minutes after the start and mm, after a design example published for large machines on land. The ring follows its temperature there; the blade is what the gap leaves.
  // hot: started again soon after a stop, when the ring has cooled and the heart of the disc has not. Only the course is known for that, not the millimetres.
  const TALL = 110                                           // mm, a usual height for a first blade; a gap larger by 1 % of it costs the stage up to 2 % of its work
  const GAPS = {
    cold: { min: [0, 1.2, 2.2, 3.7, 5.4, 7, 8.5, 12, 13.6, 15.3, 17.6, 19.7, 24, 30, 60], gap: [4.4, 4, 3, 2, 1.45, 1.1, 1, 1, 1.15, 1.35, 1.65, 1.8, 1.95, 2, 1.95], at: [0, 10, 20, 30, 38, 60], ring: [0, 1.05, 3.65, 6.1, 7.1, 7.4] },
    hot: { min: [0, 1.5, 3, 5, 7, 8.5, 10, 13, 17, 22, 30, 60], gap: [2.8, 2.4, 1.7, .9, .4, .3, .35, .6, 1.1, 1.5, 1.8, 1.95], at: [0, 10, 20, 30, 60], ring: [4.4, 4.7, 6, 6.9, 7.4] }
  }
  function tip(min, hot = false) {
    const g = GAPS[hot ? 'hot' : 'cold'], gap = smooth(g.min, g.gap, min), ring = smooth(g.at, g.ring, min)
    return { min, hot, gap, ring, blade: 4.4 + ring - gap, loss: 200 * gap / TALL, state: hot && min < 22 ? 'again' : gap < 1.5 ? 'close' : min < 8 ? 'cold' : 'steady' }
  }

  // ---- a compressor row and a turbine row when the flow comes in at the wrong angle ----
  // Loss as a multiple of the best value of the same row, from wind-tunnel tests: a compressor row (camber 25 degrees, 0.6 times the speed of sound) and a round-nosed turbine row.
  const TESTED = { compressor: [[-12, -10, -7.1, -5.25, -2.3, 0, 4.25, 7.2, 9.75, 12, 15], [8.5, 6.4, 3.3, 1.04, 1.04, 1.02, 1, 1.11, 1.56, 4.8, 11]], turbine: [[-15, -10, -5, 0, 5, 10, 15], [1.17, 1.12, 1.16, 1, 1.06, 1.13, 1.22]] }
  const loss = (row, off) => smooth(...TESTED[row], off)
  function shapes(off) {
    const compressor = loss('compressor', off), turbine = loss('turbine', off)
    return { off, compressor, turbine, state: compressor > 2 ? 'stall' : compressor > 1.15 ? 'off' : 'right' }
  }

  // Sections of two blades from foot (0) to tip (1): how it is set, where its nose and tail point, how thick and how long it is. Degrees from the axis; the turning is in minus out.
  const SECTIONS = {
    cold: { stagger: [19, 27, 34, 42, 50], in: [40, 43, 46, 50, 55], out: [2, 12, 23, 34, 47], thick: [.09, .07, .055, .043, .037], chord: [1, 1.01, 1.02, 1.03, 1.03] },
    last: { stagger: [11, 20, 29, 38, 46], in: [-32, -22, -12, -1, 9], out: [44, 49, 53, 57, 61], thick: [.142, .12, .10, .085, .074], chord: [1.05, .99, .95, .95, 1] }
  }
  function section(id, f) {
    const out = {}, x = clamp(f, 0, 1) * 4, i = Math.min(Math.floor(x), 3)
    for (const k in SECTIONS[id]) { const v = SECTIONS[id][k]; out[k] = v[i] + (v[i + 1] - v[i]) * (x - i) }
    return out
  }

  // ---- oil ----
  // A bearing 450 mm across and 315 mm wide with five tilting pads that carries 40 tonnes. Results of scripts/bearing/pads.py over the speed (rpm):
  // thinnest film (µm), gap where the oil enters a loaded pad (µm), heat (kW), oil leaving the housing and hottest spot of the metal (°C; the solver was 6 to 14 K
  // below the thermometers of a published test, so 10 K are added), how far the shaft hangs below the middle (µm).
  const PADS = {
    rpm: [0, 350, 500, 700, 1000, 1500, 2000, 2500, 3000], thin: [0, 3.6, 6.1, 10.4, 15.3, 22.1, 27.4, 33.3, 37.9], open: [160, 185, 200, 213, 227, 243, 262, 289, 316],
    kW: [0, 4, 7, 11, 20, 38, 64, 97, 140], hot: [50, 50.5, 50.8, 51.3, 52.3, 54.5, 57.6, 61.5, 66.5], metal: [50, 98.6, 98.6, 97.3, 97.5, 98.2, 99.6, 100.8, 105], low: [410, 397, 389, 379, 369, 357, 347, 334, 321]
  }
  const HILL = [0, .06, .13, .21, .30, .40, .50, .61, .72, .83, .93, .99, .98, .85, .61, .30, 0]      // oil pressure along a loaded pad at full speed, 1 = the peak
  function film(rpm) {
    const at = key => smooth(PADS.rpm, PADS[key], rpm), hot = at('hot')
    return { rpm, thin: at('thin'), open: at('open'), low: at('low'), kW: at('kW'), hot, metal: at('metal'), warm: hot - 50, litres: 310 }
  }
  const THIN = 9                                             // µm: below this, oil under high pressure lifts the shaft
  // Thrust pads: the film gets thinner with the load, as the root. Both sides share a fixed play.
  const PLAY = 500, side = load => 35 / Math.sqrt(Math.max(load, .01))
  function thrust(load) {                                    // load: 1 = full power, below 0 the other way. Film on both sides, µm.
    let lo = 5, hi = PLAY - 5
    for (let i = 0; i < 40; i++) { const h = (lo + hi) / 2; if ((35 / h) ** 2 - (35 / (PLAY - h)) ** 2 > load) lo = h; else hi = h }
    return { near: lo, far: PLAY - lo }
  }

  const api = { cost, each, FULL, mix, MIX, LIMITS, hum, wave, HUM, holes, WALL, flutter, FLUTTER, tip, shapes, loss, smooth, SWIRL, ROWS, vaneFlow, vaneAngle, triangle, vaneRatio, delay, ignition, SPEED, bleed, feed, PLACES, metal, cooled, PARTS, section, film, THIN, HILL, thrust, side }
  if (typeof module !== 'undefined') module.exports = api
  else root.Details = api
})(this)
