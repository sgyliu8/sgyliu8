/* One burner, calculated: temperature and speed in the section through its axis for three strengths of swirl (scripts/flame).
   at() reads a point, picture() paints the section in the colours of the gas, tracks() gives the paths that the gas takes. Lengths in metres, 0 is the mouth. */
'use strict'
const Field = (() => {
  const CASES = ['weak', 'strong', 'over'], WIDE = 352, HIGH = 66, FROM = -.253, TO = .8, WALL = .196
  let data = null, asked = null
  const pictures = {}, paths = {}
  // The outline of the gas: cone, chamber, narrowing end.
  const edge = x => x < 0 ? .033 + .083 * (x - FROM) / -FROM : x < .6 ? WALL : WALL - .066 * (x - .6) / .2
  function load() {
    return asked ||= new Promise((good, bad) => { const i = new Image(); i.onload = () => good(i); i.onerror = bad; i.src = 'flame.webp' }).then(i => {
      const c = document.createElement('canvas'); c.width = WIDE; c.height = 3 * HIGH
      const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); data = g.getImageData(0, 0, WIDE, 3 * HIGH).data
    })
  }
  // [temperature in °C, speed along the axis, speed away from it in m/s]
  function at(name, x, r) {
    const u = Math.min(Math.max((x - FROM) / (TO - FROM), 0), 1) * (WIDE - 1), v = Math.min(Math.abs(r) / WALL, 1) * (HIGH - 1), i = Math.min(u | 0, WIDE - 2), j = Math.min(v | 0, HIGH - 2), a = u - i, b = v - j
    let whole = 0; const sum = [0, 0, 0]
    for (const [p, q, w] of [[i, j, (1 - a) * (1 - b)], [i + 1, j, a * (1 - b)], [i, j + 1, (1 - a) * b], [i + 1, j + 1, a * b]]) {
      const k = 4 * (p + WIDE * (HIGH * (CASES.indexOf(name) + 1) - 1 - q)); if (!data[k + 1]) continue      // nothing there: metal
      whole += w; for (let n = 0; n < 3; n++) sum[n] += w * data[k + n]
    }
    return whole < .01 ? [575, 0, 0] : [500 + sum[0] / whole / 255 * 1100, sum[1] / whole - 100, (sum[2] / whole / 255 * 128 - 64) * Math.sign(r || 1)]
  }
  // The whole section, above and below the axis: colour is the temperature, the fine grain runs along the flow. Clear where there is no gas.
  function picture(name) {
    if (pictures[name]) return pictures[name]
    const c = document.createElement('canvas'), w = c.width = 2 * WIDE, h = c.height = 4 * HIGH, g = c.getContext('2d', { willReadFrequently: true }), image = g.createImageData(w, h), colours = Array.from({ length: 111 }, (_, i) => rgb(500 + 10 * i))
    const T = new Float32Array(w * h), U = new Float32Array(w * h), V = new Float32Array(w * h), room = new Float32Array(w * h), sand = new Float32Array(w * h)
    let seed = 1; const mm = (TO - FROM) / (w - 1)
    for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k++) {
      const X = FROM + mm * x, R = WALL * (1 - 2 * y / (h - 1)), [t, u, v] = at(name, X, R), speed = Math.hypot(u, v) || 1
      room[k] = (edge(X) - Math.abs(R)) / .0015; T[k] = t; U[k] = u / speed; V[k] = -v / speed; seed = seed * 16807 % 2147483647; sand[k] = seed / 2147483647
    }
    for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k++) {
      if (room[k] <= 0) continue
      let sum = sand[k], n = 1
      for (const way of [1, -1]) for (let i = 0, px = x, py = y, j = k; i < 11; i++) { px += way * U[j]; py += way * V[j]; const qx = Math.round(px), qy = Math.round(py); if (qx < 0 || qy < 0 || qx >= w || qy >= h) break; j = qy * w + qx; if (room[j] <= 0) break; sum += sand[j]; n++ }
      const grain = 1 + (sum / n - .5) * 1.5, colour = colours[Math.min(Math.max(Math.round((T[k] - 500) / 10), 0), 110)]
      for (let i = 0; i < 3; i++) image.data[4 * k + i] = colour[i] * grain
      image.data[4 * k + 3] = 255 * Math.min(room[k], 1)
    }
    g.putImageData(image, 0, 0); return pictures[name] = c
  }
  // Paths from the slots of the burner on, and round the places where the gas turns back. Each is [[x, r], …], one point per millisecond / 4.
  function tracks(name) {
    if (paths[name]) return paths[name]
    const run = (x, r, steps) => { const p = [[x, r]]; for (let n = 0; n < steps; n++) { const dt = .00025, [, u, v] = at(name, x, r), [, U, V] = at(name, x + u * dt / 2, r + v * dt / 2); x += U * dt; r += V * dt; if (x > TO || x < FROM || Math.abs(r) > edge(x) - .001) break; p.push([x, r]) } return p }
    const all = []
    for (const s of [1, -1]) {
      for (const f of [.12, .32, .52, .72, .92]) { const x = FROM * (1 - f); all.push(run(x, s * (edge(x) - .004), 90)) }
      for (const [x, r] of [[.05, .17], [.14, .178]]) all.push(run(x, s * r, 60))
      for (const [x, r] of [[.12, .02], [.2, .03], [.3, .03], [.42, .03]]) if (at(name, x, 0)[1] < 0) all.push(run(x, s * r, 70))
    }
    return paths[name] = all.filter(p => p.length > 8)
  }
  return { CASES, FROM, TO, WALL, load, at, picture, tracks, edge, get ready() { return !!data } }
})()
