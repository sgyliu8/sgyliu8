/* Cycle and geometry for the reheat engine page.
   Same assumptions as scripts/cycle.py; tests compare the two. */
(function (root) {
  'use strict'
  const K = 273.15, CP_AIR = 1.005, G_AIR = 1.4, CP_GAS = 1.148, G_GAS = 4 / 3
  const ETA = 0.9, HP_EXPANSION = 2, T_INLET = 15 + K
  const R_AIR = CP_AIR * (G_AIR - 1) / G_AIR, R_GAS = CP_GAS * (G_GAS - 1) / G_GAS
  const COMPRESS = (G_AIR - 1) / G_AIR / ETA, EXPAND = (G_GAS - 1) / G_GAS * ETA

  // ratio: compressor pressure ratio. fire: burner exit, °C.
  // second: 0 (off) to 1 (heats the gas back up to fire).
  function solve({ ratio, fire, second }) {
    const t1 = T_INLET, t2 = t1 * ratio ** COMPRESS, t3 = fire + K
    const t4 = t3 * HP_EXPANSION ** -EXPAND
    const t5 = t4 + (t3 - t4) * second
    const t6 = t5 * (ratio / HP_EXPANSION) ** -EXPAND
    const work = CP_GAS * (t3 - t4 + t5 - t6) - CP_AIR * (t2 - t1)
    const heat = CP_GAS * (t3 - t2 + t5 - t4)
    return { t: [t1, t2, t3, t4, t5, t6], work, heat, efficiency: work / heat, ratio }
  }

  // The same cycle with air taken out of the compressor, per kg of air at the inlet; second as in solve(). Take: [behind which stage, share of the inlet air, the row it cools].
  // The burners still reach `fire`. Air for a row of vanes joins before the row works, air for blades behind it. Any other place means that the air is lost.
  const STAGES = 12, LP_ROWS = 4, MIXING = .07
  const COOLING = [[12, .050, 'hp vane'], [12, .035, 'hp blade'], [9, .040, 'lp vane 1'], [9, .030, 'lp blade 1'], [9, .020, 'lp vane 2'], [6, .012, 'lp blade 2'], [6, .010, 'lp vane 3']]
  function cooled(takes = COOLING, { ratio = 30, fire = 1250, second = 1 } = {}) {
    const rise = T_INLET * (ratio ** COMPRESS - 1) / STAGES, left = stage => takes.reduce((all, [behind, share]) => behind < stage ? all - share : all, 1)
    let work = 0, flow = left(STAGES + 1), p = ratio, t = fire + K
    for (let k = 1; k <= STAGES; k++) work -= CP_AIR * rise * left(k)
    const join = place => { for (const [behind, share, where] of takes) if (where === place) { t = (flow * t + share * (T_INLET + rise * behind)) / (flow + share); flow += share; p *= 1 - MIXING * share / flow } }
    const row = (name, by) => { join(name.replace('*', 'vane')); const drop = by || p, after = t * drop ** -EXPAND; work += flow * CP_GAS * (t - after); p /= drop; t = after; join(name.replace('*', 'blade')) }
    let heat = flow * CP_GAS * (t - T_INLET - rise * STAGES)
    row('hp *', HP_EXPANSION)
    const again = t + (fire + K - t) * second; heat += flow * CP_GAS * (again - t); t = again
    for (let i = 1; i <= LP_ROWS; i++) row(`lp * ${i}`, i < LP_ROWS ? (ratio / HP_EXPANSION) ** (1 / LP_ROWS) : undefined)       // the last row expands to the pressure outside
    return { work, heat, efficiency: work / heat, exhaust: t - K }
  }

  // Axial positions where each part starts, matching the drawing.
  const PARTS = [[0, 'inlet'], [.05, 'compressor'], [.425, 'burner1'], [.54, 'hp'], [.605, 'burner2'], [.715, 'lp'], [.91, 'exhaust']]
  const partAt = x => PARTS.reduce((name, [from, id]) => x >= from ? id : name, 'inlet')

  // How many compressor stages the air has passed at x. The stages get shorter towards the back; each does the same work.
  const FIRST = .058, SHRINK = .052, PITCH = .352 / (STAGES - SHRINK * STAGES * (STAGES - 1) / 2)
  function stage(x) {
    const y = Math.min(Math.max((x - FIRST) / PITCH, 0), .352 / PITCH), b = 1 + SHRINK / 2
    return (b - Math.sqrt(b * b - 2 * SHRINK * y)) / SHRINK
  }

  const stageAt = k => FIRST + PITCH * (k * (1 + SHRINK / 2) - SHRINK * k * k / 2)   // where stage k ends

  // Gas state at axial position x: temperature (K), pressure (bar), entropy (kJ/kg K).
  function state(c, x) {
    const [t1, t2, t3, t4, t5, t6] = c.t, p1 = 1.013, p2 = p1 * c.ratio, p4 = p2 / HP_EXPANSION
    const ramp = (a, b) => Math.min(Math.max((x - a) / (b - a), 0), 1)
    const ease = k => k * k * (3 - 2 * k)
    const ds = (cp, r, ta, tb, pa, pb) => cp * Math.log(tb / ta) - r * Math.log(pb / pa)
    const s2 = ds(CP_AIR, R_AIR, t1, t2, p1, p2), s3 = s2 + ds(CP_GAS, R_GAS, t2, t3, 1, 1)
    const s4 = s3 + ds(CP_GAS, R_GAS, t3, t4, p2, p4), s5 = s4 + ds(CP_GAS, R_GAS, t4, t5, 1, 1)
    let T, p, s
    if (x < .42) {
      T = t1 + (t2 - t1) * stage(x) / STAGES
      p = p1 * (T / t1) ** (1 / COMPRESS)
      s = ds(CP_AIR, R_AIR, t1, T, p1, p)
    } else if (x < .54) {
      T = t2 + (t3 - t2) * ease(ramp(.435, .53)); p = p2
      s = s2 + ds(CP_GAS, R_GAS, t2, T, 1, 1)
    } else if (x < .6) {
      T = t3 + (t4 - t3) * ramp(.55, .585)
      p = p2 * (T / t3) ** (1 / EXPAND)
      s = s3 + ds(CP_GAS, R_GAS, t3, T, p2, p)
    } else if (x < .712) {
      T = t4 + (t5 - t4) * ease(ramp(.61, .705)); p = p4
      s = s4 + ds(CP_GAS, R_GAS, t4, T, 1, 1)
    } else {
      T = t5 + (t6 - t5) * ramp(.72, .905)
      p = p4 * (T / t5) ** (1 / EXPAND)
      s = s5 + ds(CP_GAS, R_GAS, t5, T, p4, p)
    }
    return { T, C: T - K, p, s }
  }

  const CASING = [[0, 1], [.05, .98], [.40, .60], [.425, .58], [.455, .74], [.50, .74], [.53, .58],
    [.575, .60], [.60, .62], [.63, .78], [.68, .78], [.71, .64], [.91, 1], [1, 1.04]]
  const HUB = [[0, .16], [.05, .30], [.40, .46], [.425, .46], [.53, .42], [.60, .42], [.71, .42], [.91, .40], [.96, .22], [1, .10]]

  function pchip(knots) {
    const xs = knots.map(k => k[0]), ys = knots.map(k => k[1]), h = [], d = [], m = []
    for (let i = 0; i < xs.length - 1; i++) { h.push(xs[i + 1] - xs[i]); d.push((ys[i + 1] - ys[i]) / h[i]) }
    m.push(d[0])
    for (let i = 1; i < d.length; i++) {
      if (d[i - 1] * d[i] <= 0) { m.push(0); continue }
      const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]
      m.push((a + b) / (a / d[i - 1] + b / d[i]))
    }
    m.push(d[d.length - 1])
    return x => {
      let i = 0
      while (i < h.length - 1 && x >= xs[i + 1]) i++
      const t = (x - xs[i]) / h[i]
      return (1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] +
        t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    }
  }

  const api = { solve, cooled, COOLING, state, partAt, stageAt, CP_AIR, CP_GAS, R_AIR, R_GAS, pchip, PARTS, CASING, HUB, casing: pchip(CASING), hub: pchip(HUB) }
  if (typeof module !== 'undefined') module.exports = api
  else root.Engine = api
})(this)
