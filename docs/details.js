/* The physics behind the topics of the reheat engine page: turning vanes, self-ignition, cooling air, blades and oil.
   Textbook formulas for a generic engine. Sources and limits: docs/design.md. */
(function (root) {
  'use strict'
  const RAD = Math.PI / 180, K = 273.15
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
    hpvane: { bar: 30.39 * .97, stage: 12 }, lpvane: { bar: 15.2, stage: 9 }, wheels: { bar: 4.8, stage: 6 }
  }
  function feed(place, stage) {
    const air = bleed(stage), { bar, stage: best } = PLACES[place]
    return { ...air, gas: bar, best, extra: Math.max(air.work - bleed(best).work, 0), verdict: air.bar < bar * (place === 'hpvane' ? 1 : 1.05) ? 'back' : stage > best ? 'waste' : stage < best ? 'between' : 'right' }
  }
  // Metal temperature of a cooled aerofoil. share: air for this row, 1 = as designed. All in °C.
  const PARTS = { hpvane: { gas: 1250, air: 575, need: .043, film: .4 }, hpblade: { gas: 1170, air: 545, need: .029, film: .4 } }
  function metal(part, share) {
    const { gas, air, need, film } = PARTS[part]
    return cooled(gas, air, need * share, film * Math.min(1, share))
  }
  const cooled = (gas, air, w, film, coat = .15) => air + (gas - air) * (1 - film) / (1 + w * (1 + coat) * .7 / .045 - film * .7)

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
  const nu = T => 10 ** (10 ** (9.5308 - 3.7466 * Math.log10(T + K))) - .7             // ISO VG 32, cSt
  const rho = T => 865 * (1 - .00074 * (T - 15)), mu = T => nu(T) * 1e-6 * rho(T)
  const D = .45, WIDTH = .7 * D, GAP = .0015 * D / 2, LOAD = 400e3
  function film(rpm) {                                       // a journal bearing 450 mm across that carries 40 tonnes
    const n = Math.max(rpm, 1) / 60, inside = 50, warm = 20 * (rpm / 3000) ** 1.5, T = inside + warm, u = Math.PI * D * n
    const S = mu(T) * n * D * WIDTH / LOAD * (D / 2 / GAP) ** 2, x = Math.log(S), low = Math.log(.0085)
    const open = x < low ? Math.exp(-.0339 * low * low + .4448 * low - .1285) * (S / .0085) ** (-.0678 * low + .4448) : Math.min(Math.exp(-.0339 * x * x + .4448 * x - .1285), 1)
    const off = 1 - open, still = 2 * Math.PI * mu(T) * u * u * (D / 2) * WIDTH / GAP, re = rho(T) * u * GAP / mu(T)
    const watt = still * (1 + (.56 * .7 + 1.93) * off ** 4) * (1 + .0012 * re ** .94)
    return { rpm, thin: GAP * open * 1e6, off, warm, hot: T, kW: watt / 1000, litres: 60 * watt / 1.70e6 / Math.max(warm, .5) * 1000 }
  }
  const THIN = 20                                            // µm: below this, oil under high pressure lifts the shaft
  // Thrust pads: the film gets thinner with the load, as the root. Both sides share a fixed play.
  const PLAY = 400, side = load => 35 / Math.sqrt(Math.max(load, .01))
  function thrust(load) {                                    // load: 1 = full power, below 0 the other way. Film on both sides, µm.
    let lo = 5, hi = PLAY - 5
    for (let i = 0; i < 40; i++) { const h = (lo + hi) / 2; if ((35 / h) ** 2 - (35 / (PLAY - h)) ** 2 > load) lo = h; else hi = h }
    return { near: lo, far: PLAY - lo }
  }

  const api = { ROWS, vaneFlow, vaneAngle, triangle, vaneRatio, delay, ignition, SPEED, bleed, feed, PLACES, metal, cooled, PARTS, section, film, THIN, thrust, side, nu }
  if (typeof module !== 'undefined') module.exports = api
  else root.Details = api
})(this)
