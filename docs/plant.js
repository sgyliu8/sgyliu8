/* Running the reheat engine: a day on the grid, the automatic control and the
   fault cases. The numbers in reheat-data.js are steady-state results of a
   research model; this file only looks them up between the solved points. */
(function (root) {
  'use strict'
  const inNode = typeof module !== 'undefined'
  const DATA = inNode ? require('./reheat-data.js') : root.ReheatData
  const { pchip } = inNode ? require('./engine.js') : root.Engine
  const { vanes: VANES, first: FIRST, second: SECOND, limit: LIMIT, columns: COLUMNS } = DATA.grid
  const RANGE = { vanes: [VANES[0], 1], first: [FIRST[0], FIRST[FIRST.length - 1]], second: [0, 1] }
  const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi)

  // Lagrange weights of the solved points around v.
  const weights = (nodes, v) => nodes.map((a, i) => nodes.reduce((w, b, j) => i === j ? w : w * (v - b) / (a - b), 1))

  // Engine state at one place. vanes: share of the design air flow. first: °C.
  // second: 0 (off) to 1 (its highest temperature).
  function at(place, { vanes, first, second }) {
    const rows = DATA.places[place].rows, a = weights(VANES, vanes), b = weights(FIRST, first), c = weights(SECOND, second)
    const out = COLUMNS.map(() => 0)
    let n = 0
    for (const i of a) for (const j of b) for (const k of c) {
      const w = i * j * k, row = rows[n++]
      for (let m = 0; m < out.length; m++) out[m] += w * row[m]
    }
    const [power, fuel, t2, t4, t5, t6, share] = out
    return { power, fuel, efficiency: power / fuel, share, exhaust: t6, t: [DATA.places[place].air, t2, first, t4, t5, t6].map(c => c + 273.15) }
  }

  function bisect(f, lo, hi) { // f rises; returns the last point where f <= 0
    for (let i = 0; i < 30; i++) { const mid = (lo + hi) / 2; if (f(mid) <= 0) lo = mid; else hi = mid }
    return lo
  }

  /* The study's schedule. Keep the first burner hot and close the vanes, while the
     second burner holds the exhaust at its limit. With the vanes at their stop,
     turn the second burner down, and only then the first. */
  const schedules = {}
  function schedule(place, spare = 0) { // spare: how far below its limit the exhaust is held, °C
    const key = place + spare
    if (schedules[key]) return schedules[key]
    const hot = RANGE.first[1], path = []
    const add = levers => path.push({ levers, power: at(place, levers).power })
    const holding = vanes => {
      const over = second => at(place, { vanes, first: hot, second }).exhaust - (LIMIT - spare)
      return over(1) <= 0 ? 1 : bisect(over, 0, 1)
    }
    for (let i = 0; i <= 32; i++) { const vanes = 1 - (1 - VANES[0]) * i / 32; add({ vanes, first: hot, second: holding(vanes) }) }
    const { vanes, second } = path[path.length - 1].levers
    for (let i = 1; i <= 24; i++) add({ vanes, first: hot, second: second * (1 - i / 24) })
    for (let i = 1; i <= 12; i++) add({ vanes, first: hot + (RANGE.first[0] - hot) * i / 12, second: 0 })
    return schedules[key] = path
  }
  function autopilot(place, power, spare) {
    const path = schedule(place, spare), i = path.findIndex(p => p.power <= power)
    if (i === 0) return { ...path[0].levers }
    if (i < 0) return { ...path[path.length - 1].levers }
    const [a, b] = [path[i - 1], path[i]], f = (a.power - power) / (a.power - b.power), levers = {}
    for (const k in a.levers) levers[k] = a.levers[k] + (b.levers[k] - a.levers[k]) * f
    return levers
  }
  const full = place => schedule(place)[0].power

  // ---- one day in 90 seconds. The demand, lever speed and trip are rules of the game. ----
  const SECONDS = 90, BAND = .03, TRIP = { over: 15, after: 2 }, SPEED = { vanes: .4 / 6, first: 50, second: 1 / 5 }
  const share = pchip([[0, .62], [3.5, .5], [6, .66], [9, .92], [13, .44], [15, .42], [19, .97], [21, .9], [24, .6]])
  const demand = (place, hour) => share(clamp(hour, 0, 24)) * full(place)

  function day(place) {
    const levers = autopilot(place, demand(place, 0))
    return { place, time: 0, levers, want: { ...levers }, now: at(place, levers), followed: 0, over: 0, hot: 0, trips: 0, tripped: false, fuel: 0, energy: 0, done: false }
  }
  function move(d, dt) {
    for (const k in d.want) {
      const gap = d.want[k] - d.levers[k], reach = SPEED[k] * dt * (d.tripped && k === 'second' ? 4 : 1)
      d.levers[k] = Math.abs(gap) <= reach ? d.want[k] : d.levers[k] + Math.sign(gap) * reach
    }
    if (d.tripped && d.levers.second <= d.want.second) d.tripped = false
    d.now = at(d.place, d.levers)
  }
  function step(d, dt) {
    if (d.done) return d
    dt = Math.min(dt, SECONDS - d.time)
    d.time += dt
    move(d, dt)
    const need = demand(d.place, d.time / SECONDS * 24)
    if (Math.abs(d.now.power - need) <= BAND * full(d.place)) d.followed += dt
    if (d.now.exhaust > LIMIT + 1) d.over += dt // an alarm; the protection acts further up
    d.hot = d.now.exhaust > LIMIT + TRIP.over ? d.hot + dt : 0
    if (d.hot >= TRIP.after) { d.trips++; d.hot = 0; d.tripped = true; d.want.second = 0 }
    d.fuel += d.now.fuel * dt; d.energy += d.now.power * dt
    d.done = d.time >= SECONDS - 1e-9
    return d
  }
  const score = d => ({ followed: d.followed / d.time, over: d.over, trips: d.trips, efficiency: d.energy / d.fuel })
  // The levers the automatic control asks for: it looks ahead by the time they need to move.
  const soon = (d, ahead) => demand(d.place, (d.time + ahead) / SECONDS * 24)
  const ask = d => autopilot(d.place, soon(d, .3))
  // Where a person should put the levers: further ahead, and with room for a clumsy hand.
  const hint = d => autopilot(d.place, soon(d, 1.1), 10)
  function automatic(place) {
    const d = day(place)
    while (!d.done) { d.want = ask(d); step(d, .1) }
    return score(d)
  }

  // ---- fault cases: one worn part, or nothing wrong at all ----
  const FAULTS = Object.keys(DATA.faults.cases[0].shifts), CASES = [...FAULTS, 'none'], SENSORS = DATA.faults.sensors
  const SIZES = Array.from({ length: 13 }, (_, i) => .7 + i * .05), ERROR = 2 // a gauge is never further off than twice its scatter
  // Mean shift of every sensor, in units of its normal scatter.
  function shift(load, fault, size) {
    if (fault === 'none') return SENSORS.map(() => 0)
    const s = DATA.faults.cases[load].shifts[fault], i = size <= 1 ? 0 : 1, f = (size - DATA.faults.sizes[i]) / (DATA.faults.sizes[i + 1] - DATA.faults.sizes[i])
    return s[i].map((v, k) => v + (s[i + 1][k] - v) * f)
  }
  // A small random generator, so that a number in the address gives everyone the same engines.
  const today = date => date.getUTCFullYear() % 100 * 1e4 + (date.getUTCMonth() + 1) * 100 + date.getUTCDate() // one number for everyone, all day
  function dice(seed) {
    let a = seed >>> 0
    return () => {
      a = (a + 0x6D2B79F5) | 0
      let t = Math.imul(a ^ (a >>> 15), 1 | a)
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296
    }
  }
  function error(random) {
    for (;;) { const v = Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random()); if (Math.abs(v) <= ERROR) return v }
  }
  function trouble(random = Math.random, last) {
    const others = CASES.filter(f => f !== last || random() < .2)
    const fault = others[Math.floor(random() * others.length)] || CASES[0]
    const load = Math.floor(random() * DATA.faults.cases.length), size = .7 + .6 * random()
    return { load, fault, size, readings: shift(load, fault, size).map(v => v + error(random)) }
  }
  // Where a reading can land if this is the fault (from, to), and where it mostly does (low, high).
  function band(load, fault, sensor) {
    const all = SIZES.map(size => shift(load, fault, size)[sensor]), low = Math.min(...all), high = Math.max(...all)
    return { from: low - ERROR, to: high + ERROR, low: low - 1, high: high + 1 }
  }
  const possible = (t, opened) => CASES.filter(f => opened.every(i => { const b = band(t.load, f, i); return t.readings[i] >= b.from - 1e-9 && t.readings[i] <= b.to + 1e-9 }))
  // Six points less one per gauge for the right answer, at least one.
  const points = (right, opened) => right ? Math.max(1, 6 - opened) : 0

  /* The rival. It weighs every fault and size against the readings it has seen, and
     opens another gauge only while that is worth the point it costs. */
  const bell = v => Math.abs(v) <= ERROR + .3 ? Math.exp(-v * v / 2) : 0 // a little wider, because it tries sizes in steps
  function rival(t) {
    let table = CASES.flatMap(fault => SIZES.map(size => ({ fault, at: shift(t.load, fault, size), p: 1 })))
    const opened = [], best = weigh => Math.max(...CASES.map(f => table.reduce((sum, r) => r.fault === f ? sum + weigh(r) : sum, 0)))
    for (;;) {
      const all = table.reduce((sum, r) => sum + r.p, 0), now = opened.length ? best(r => r.p) / all * points(true, opened.length) : 0
      let next = -1, most = now
      SENSORS.forEach((_, i) => {
        if (opened.includes(i)) return
        let hit = 0, norm = 0
        for (let v = -8; v <= 13; v += .4) { hit += best(r => r.p * bell(v - r.at[i])); norm += table.reduce((sum, r) => sum + r.p * bell(v - r.at[i]), 0) }
        const worth = hit / norm * points(true, opened.length + 1)
        if (worth > most + 1e-9) { most = worth; next = i }
      })
      if (next < 0) break
      opened.push(next)
      table = table.map(r => ({ ...r, p: r.p * bell(t.readings[next] - r.at[next]) }))
    }
    const sum = f => table.reduce((n, r) => r.fault === f ? n + r.p : n, 0), answer = CASES.reduce((a, b) => sum(a) >= sum(b) ? a : b)
    return { opened, answer, points: points(answer === t.fault, opened.length) }
  }

  const api = { DATA, LIMIT, RANGE, SECONDS, BAND, TRIP, at, full, schedule, autopilot, demand, day, move, step, score, ask, hint, automatic,
    FAULTS, CASES, SENSORS, shift, today, dice, trouble, band, possible, points, rival }
  if (inNode) module.exports = api
  else root.Plant = api
})(this)
