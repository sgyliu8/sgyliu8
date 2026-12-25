/* The small drawing beside each topic. Every function draws into an empty svg: (svg, width, height, result of details.js, words, more). */
'use strict'
const Figures = (() => {
  const OIL = 'rgb(196,138,20)', RAD = Math.PI / 180, P = (...p) => 'M' + p.map(q => q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('L')
  const line = (svg, d, stroke = 'var(--ink)', width = 1.5, more = {}) => add(svg, 'path', { d, fill: 'none', stroke, 'stroke-width': width, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', ...more })
  const text = (svg, x, y, words, anchor = 'start', kind = 'soft') => add(svg, 'text', { x, y, 'text-anchor': anchor, class: kind }, words)
  function arrow(svg, a, b, stroke, width = 2.2, size = 8) {
    const q = Math.atan2(b[1] - a[1], b[0] - a[0]), at = (d, w) => [b[0] - size * d * Math.cos(q) - size * w * Math.sin(q), b[1] - size * d * Math.sin(q) + size * w * Math.cos(q)]
    line(svg, P(a, at(.8, 0)), stroke, width); add(svg, 'path', { d: P(b, at(1.15, .5), at(1.15, -.5)) + 'Z', fill: stroke })
  }
  // An aerofoil: middle line turning from one angle to the other (degrees, down is with the rotor), thickest in front of the middle.
  function foil(x, y, chord, from, to, thick) {
    const n = 24, mid = [[0, 0]], q = i => (from + (to - from) * i / n) * RAD, top = [], low = []
    for (let i = 0; i < n; i++) mid.push([mid[i][0] + chord / n * Math.cos(q(i + .5)), mid[i][1] + chord / n * Math.sin(q(i + .5))])
    const [mx, my] = mid[n >> 1]
    mid.forEach(([a, b], i) => { const u = i / n, h = thick * chord * (1.48 * Math.sqrt(u) - .63 * u - 1.76 * u * u + 1.42 * u ** 3 - .47 * u ** 4) + .012 * chord * u; top.push([x + a - mx + h * Math.sin(q(i)), y + b - my - h * Math.cos(q(i))]); low.unshift([x + a - mx - h * Math.sin(q(i)), y + b - my + h * Math.cos(q(i))]) })
    return P(...top, ...low) + 'Z'
  }
  const metal = (svg, d, more) => add(svg, 'path', { d, fill: 'var(--core)', stroke: 'var(--ink)', 'stroke-width': 1.2, 'stroke-linejoin': 'round', ...more })

  // ---- a plain chart: frame() gives the scales ----
  const LEFT = 40, RIGHT = 12, TOP = 14, FOOT = 26, minus = v => String(v).replace('-', '−')
  function frame(svg, W, H, [x0, x1], [y0, y1], xs, ys, unit) {
    const X = v => LEFT + (W - LEFT - RIGHT) * (v - x0) / (x1 - x0), Y = v => H - FOOT - (H - FOOT - TOP) * (v - y0) / (y1 - y0)
    for (const v of ys) { line(svg, P([LEFT, Y(v)], [W - RIGHT, Y(v)]), 'var(--line)', 1); text(svg, LEFT - 6, Y(v) + 4, minus(v), 'end') }
    for (const v of xs) text(svg, X(v), H - 4, minus(v), v === xs[0] ? 'start' : v === xs.at(-1) ? 'end' : 'middle')
    if (unit) text(svg, 0, 11, unit)
    return { X, Y }
  }
  const curve = (f, lo, hi, X, Y, n = 60) => P(...Array.from({ length: n + 1 }, (_, i) => { const v = lo + (hi - lo) * i / n; return [X(v), Y(f(v))] }))
  const dot = (svg, x, y, fill) => { line(svg, P([x, y], [x, svg.viewBox.baseVal.height - FOOT]), 'var(--soft)', 1, { 'stroke-dasharray': '2 4' }); add(svg, 'circle', { cx: x, cy: y, r: 7, fill, stroke: 'var(--paper)', 'stroke-width': 2 }) }

  function vanes(svg, W, H, r, w, { phase }) {
    const gap = H / 3.1, pitch = H / 4.2, xv = W * .16, xb = W * .74, at = [W * .60, H * .5], s = W * .27
    for (let i = -1; i < 4; i++) metal(svg, foil(xv, H * .5 + (i - 1) * gap, W * .17, r.angle, r.angle + 17, .10))
    const run = still.matches ? .5 : phase * .35 % 1
    for (let i = -1; i < 6; i++) metal(svg, foil(xb, (i + run - .75) * pitch, W * .20, -58, -43, .075), { fill: 'var(--band)' })
    const t = d => Math.tan(d * RAD), C = [r.through * s, r.through * t(r.swirl) * s], V = [r.through * s, -(1 - r.through * t(r.swirl)) * s], from = v => [at[0] - v[0], at[1] - v[1]], good = 56.8 * RAD, long = Math.hypot(...V)
    const wanted = [at[0] - long * Math.cos(good), at[1] + long * Math.sin(good)]
    if (Math.abs(r.over) > 2.5) add(svg, 'path', { d: P(at, wanted, from(V)) + 'Z', fill: 'var(--hot)', opacity: .28 })
    line(svg, P(wanted, at), 'var(--soft)', 1.2, { 'stroke-dasharray': '4 4' })
    line(svg, P(from(C), from(V)), 'var(--soft)', 1.2)
    arrow(svg, from(C), at, 'var(--soft)', 2.4); arrow(svg, from(V), at, r.over > 4 ? 'var(--hot)' : 'var(--ink)', 3)
    text(svg, from(C)[0] - 4, Math.max(from(C)[1] - 6, 13), w[2], 'middle'); text(svg, from(V)[0] + 40, Math.min(from(V)[1] + 17, H - 3), w[3], 'end', '')
    text(svg, xv, 12, w[0], 'middle'); text(svg, W - 4, 12, w[1], 'end'); arrow(svg, [W - 8, H * .40], [W - 8, H * .62], 'var(--soft)', 1.6, 7)
  }

  function swirl(svg, W, H, r, w, { phase }) {
    if (!Field.ready) return
    const s = (W - 4) / (Field.TO - Field.FROM), y = Field.WALL * s + 6, X = x => 2 + (x - Field.FROM) * s, at = ([x, v]) => [X(x), y - v * s], cone = [Field.FROM, -.0001], room = [0, .6, Field.TO]
    add(svg, 'image', { href: (Field.picture(r.name).url ||= Field.picture(r.name).toDataURL()), x: 2, y: 6, width: W - 4, height: 2 * Field.WALL * s, preserveAspectRatio: 'none' })
    for (const p of Field.tracks(r.name)) line(svg, P(...p.filter((_, i) => i % 2 === 0).map(at)), '#fff', 1.5, { 'stroke-dasharray': '10 15', 'stroke-dashoffset': -(still.matches ? 0 : phase * 26 % 25), opacity: .85 })
    for (const side of [1, -1]) line(svg, P(...[...cone, ...room].map(x => at([x, side * Field.edge(x)]))), 'var(--ink)', 2.5)
    // the scale of the temperature
    const foot = H - 6; for (let i = 0; i < 40; i++) add(svg, 'rect', { x: W - 172 + i * 2.6, y: foot - 9, width: 3, height: 9, fill: `rgb(${rgb(575 + i / 39 * 945).map(Math.round)})` })
    text(svg, W - 178, foot, '575', 'end'); text(svg, W - 62, foot, '1520 °C'); text(svg, 2, foot, w[0])
  }

  // Flame temperature against the fuel in the air; the ground shows where the flame holds and where it does not.
  function mix(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [20, 160], [900, 2700], [20, 60, 100, 160], [1000, 1500, 2000, 2500], '°C'), m = v => Details.mix(v / 100, r.hydrogen), low = 100 * r.out, high = 100 * (r.home || r.much)
    const zone = (a, b, fill, opacity) => add(svg, 'rect', { x: X(a), width: Math.max(X(b) - X(a), 0), y: TOP, height: H - FOOT - TOP, fill, opacity })
    zone(20, Math.max(low, 20), 'var(--soft)', .28); zone(Math.max(low, 20), high, 'var(--good)', .30); zone(high, 105, 'var(--hot)', .13); zone(105, 160, 'var(--soft)', .16)
    const nox = v => Math.max(Math.log10(m(v).nox), 0) / 4                                 // no scale of its own: it rises a thousandfold
    line(svg, curve(v => 900 + 1300 * nox(v), 20, 160, X, Y), 'var(--soft)', 1.8, { 'stroke-dasharray': '5 4' }); text(svg, X(134), Y(900 + 1300 * nox(134)) - 8, w[4])
    line(svg, curve(v => m(v).C, 20, 160, X, Y), 'var(--ink)', 3); if (W > 310) text(svg, W - RIGHT, Y(m(114).C) - 9, w[3], 'end', '')
    if (low > 26) text(svg, X(20) + 4, TOP + 13, w[0]); text(svg, X((Math.max(low, 20) + high) / 2) + (r.hydrogen ? 14 : 0), TOP + 13, w[1], r.hydrogen ? 'start' : 'middle', ''); text(svg, W - RIGHT - 4, H - FOOT - 16, w[2], 'end')
    dot(svg, X(100 * r.fuel), Y(r.C), r.state === 'out' ? 'var(--soft)' : colour(r.C))
  }

  // The four ways a flame gets into the burner: its front bulges upstream where the flow is weakest.
  function back(svg, W, H, r, w, { phase }) {
    const y = H * .5, wide = H * .25, room = H * .43, mouth = W * .56, end = W - 6, beat = still.matches ? .8 : phase * .32 % 1, safe = r.safe, neck = r.way === 'core' && safe ? .66 : 1, R = wide * neck
    const creep = r.way === 'pulse' ? .5 - .5 * Math.cos(beat * 2 * Math.PI) : Math.min(beat * 1.5, 1), deep = safe ? .05 * Math.sin(phase * 5) : creep, far = W * .40
    const bulge = { core: u => 1 - u ** 4, wall: u => Math.exp(-(((u - 1) / .20) ** 2)), vortex: u => Math.exp(-((u / .24) ** 2)), pulse: u => 1 - .3 * u * u }[r.way]
    const front = Array.from({ length: 41 }, (_, i) => { const u = i / 20 - 1; return [mouth + 5 - far * deep * bulge(u), y + u * R] })
    add(svg, 'path', { d: P(...front, [mouth + W * .10, y + room * .78], [end, y + room * .94], [end, y - room * .94], [mouth + W * .10, y - room * .78]) + 'Z', fill: 'var(--h3)', opacity: .5 })
    line(svg, P(...front), 'var(--hot)', 3)
    for (const s of [-1, 1]) line(svg, P([4, y + s * wide], [mouth - W * .16, y + s * wide], [mouth, y + s * R], [mouth, y + s * room], [end, y + s * room]), 'var(--ink)', 2.5)
    // how fast the mixture moves, from wall to wall
    const pace = r.way === 'pulse' && !safe ? .25 + .75 * (.5 + .5 * Math.cos(beat * 2 * Math.PI)) : r.way === 'core' && !safe ? .42 : 1
    for (const u of [-.86, -.45, 0, .45, .86]) { const v = pace * (1 - Math.abs(u) ** 5) * (r.way === 'vortex' && u === 0 ? safe ? 1.5 : .3 : 1); arrow(svg, [14, y + u * wide * .94], [14 + Math.max(W * .20 * v, 12), y + u * wide * .94], 'var(--soft)', 1.8, 7) }
    if (r.way === 'vortex' && !safe) for (const s of [-1, 1]) { const x = mouth + 5 - far * deep * .7; line(svg, `M${x + 34} ${y + s * 3}C${x + 34} ${y + s * 24} ${x - 6} ${y + s * 24} ${x - 6} ${y + s * 3}`, 'var(--hot)', 1.6) }
    if (safe && r.way === 'wall') for (const s of [-1, 1]) for (const x of [.36, .43]) arrow(svg, [W * x, y + s * (wide + 26)], [W * (x + .07), y + s * (wide - 4)], 'var(--good)', 2.6, 8)
    if (safe && r.way === 'vortex') arrow(svg, [14, y], [mouth - W * .12, y], 'var(--good)', 3.4, 10)
    if (safe && r.way === 'pulse') { line(svg, P([mouth + W * .19, y - room], [mouth + W * .19, y - room + 1]), 'var(--paper)', 7); add(svg, 'rect', { x: mouth + W * .13, y: y - room + 7, width: W * .12, height: H * .15, rx: 4, fill: 'var(--paper)', stroke: 'var(--good)', 'stroke-width': 2.6 }); line(svg, P([mouth + W * .19, y - room + 6], [mouth + W * .19, y - room]), 'var(--good)', 7) }
    text(svg, 6, 13, w[0]); text(svg, end - 6, y + 5, w[1], 'end', '')
  }

  // Pressure and heat over two beats. Where both are up or both are down, the heat pushes the wave.
  function hum(svg, W, H, r, w, { phase }) {
    const left = 6, y = H * .47, tall = H * .34, run = still.matches ? 0 : phase * .45, X = u => left + (W - 2 * left) * u / 2, size = .34 + .66 * Math.min(r.size / .75, 1), wave = (u, late) => Math.sin(2 * Math.PI * (u - run - late))
    const p = u => size * wave(u, 0), q = u => .8 * size * wave(u, r.late), n = 80
    for (const sign of [1, -1]) add(svg, 'path', { d: P([left, y], ...Array.from({ length: n + 1 }, (_, i) => { const u = 2 * i / n, both = p(u) * q(u) * sign; return [X(u), y - (both > 0 ? 1.15 * sign * both / size * tall : 0)] }), [W - left, y]) + 'Z', fill: sign > 0 ? 'var(--hot)' : 'var(--soft)', opacity: sign > 0 ? .28 : .34 })
    line(svg, P([left, y], [W - left, y]), 'var(--line)', 1)
    line(svg, P(...Array.from({ length: n + 1 }, (_, i) => [X(2 * i / n), y - tall * p(2 * i / n)])), 'var(--ink)', 3); line(svg, P(...Array.from({ length: n + 1 }, (_, i) => [X(2 * i / n), y - tall * q(2 * i / n)])), 'var(--hot)', 2.4)
    const foot = H - 8, key = (x, stroke, label) => { line(svg, P([x, foot - 5], [x + 18, foot - 5]), stroke, 3); text(svg, x + 24, foot, label, 'start', '') }
    key(left, 'var(--ink)', w[0]); key(W * .30, 'var(--hot)', w[1]); text(svg, W - left, foot, r.push > 0 ? w[2] : w[3], 'end', r.push > 0 ? 'back' : 'soft')
  }

  // How fast the hum grows against the number of holes in the wall, for one sheet and for two. The curves never change, so they are kept.
  const grown = {}
  function damp(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [0, 1600], [-13, 34], [0, 400, 800, 1200, 1600], [], ''), f = second => n => (grown[second + ' ' + n] ??= Details.holes(n, second).growth)
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: TOP, height: Y(0) - TOP, fill: 'var(--hot)', opacity: .12 }); add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: Y(0), height: H - FOOT - Y(0), fill: 'var(--good)', opacity: .22 }); line(svg, P([LEFT, Y(0)], [W - RIGHT, Y(0)]), 'var(--ink)', 1)
    for (const second of [!r.second, r.second]) line(svg, curve(f(second), 0, 1600, X, Y, 48), second === r.second ? 'var(--ink)' : 'var(--soft)', second === r.second ? 3 : 1.8)
    text(svg, X(1050), Y(f(false)(1050)) - 10, w[2], 'start', r.second ? 'soft' : ''); text(svg, X(620), Y(0) - 7, w[3], 'start', r.second ? '' : 'soft'); text(svg, W - RIGHT - 6, TOP + 15, w[0], 'end'); text(svg, LEFT + 6, Y(0) + 17, w[1])
    dot(svg, X(r.n), Y(r.growth), r.growth > Details.WALL.quiet ? 'var(--hot)' : 'var(--good)')
  }

  // What each pattern does from one swing to the next: one dot for every number of waves that 26 blades can carry.
  function flutter(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [-12, 13], [-32, 14], [-12, -6, 0, 6, 13], [-30, -20, -10, 0, 10], '%'), all = Array.from({ length: 26 }, (_, i) => i - 12), f = offset => n => 100 * Details.flutter(n, offset).per
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: TOP, height: Y(0) - TOP, fill: 'var(--hot)', opacity: .12 }); line(svg, P([LEFT, Y(0)], [W - RIGHT, Y(0)]), 'var(--ink)', 1)
    for (const offset of [r.offset ? 0 : Details.FLUTTER.offset, r.offset]) {
      const on = offset === r.offset; if (!on && !offset) line(svg, curve(f(0), -12, 13, X, Y, 60), 'var(--soft)', 1.6, { 'stroke-dasharray': '4 4' }); if (!on) continue
      line(svg, curve(f(offset), -12, 13, X, Y, 60), 'var(--ink)', 2.2); for (const n of all) add(svg, 'circle', { cx: X(n), cy: Y(f(offset)(n)), r: 2.6, fill: f(offset)(n) > 1 ? 'var(--hot)' : 'var(--ink)' })
    }
    text(svg, LEFT + 6, TOP + 14, w[0]); text(svg, W - RIGHT - 6, H - FOOT - 10, w[1], 'end')
    dot(svg, X(r.waves), Y(100 * r.per), r.state === 'feeds' ? 'var(--hot)' : 'var(--good)')
  }

  // Power left against the share of the air that cools.
  function cost(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [0, 25], [40, 104], [0, 5, 10, 15, 20, 25], [40, 60, 80, 100], '%'), power = lost => v => 100 * Details.cost(v / 100, lost).power
    add(svg, 'rect', { x: X(14), width: X(23) - X(14), y: TOP, height: H - FOOT - TOP, fill: 'var(--soft)', opacity: .16 })
    for (const lost of [true, false]) line(svg, curve(power(lost), 0, 25, X, Y, 10), lost === r.lost ? 'var(--ink)' : 'var(--soft)', lost === r.lost ? 3 : 1.8)
    text(svg, X(6), Y(power(false)(6)) - 9, w[0], 'start', r.lost ? 'soft' : ''); text(svg, X(9), Y(power(true)(9)) + 17, w[1], 'end', r.lost ? '' : 'soft')
    dot(svg, X(100 * r.share), Y(100 * r.power), 'var(--hot)')
  }

  // Loss of two rows as a multiple of their best value.
  function shapes(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [-10, 14], [0, 6], [-10, 0, 10, 14], [1, 3, 5], '×'), f = row => v => Math.min(Details.loss(row, v), 6)
    line(svg, curve(f('turbine'), -10, 14, X, Y), 'var(--hot)', 3); line(svg, curve(f('compressor'), -10, 12.55, X, Y), 'var(--h0)', 3)
    text(svg, X(9.6), Y(3.6), w[0], 'end', ''); text(svg, X(5.5), Y(1) + 20, w[1], 'middle', '')
    add(svg, 'circle', { cx: X(r.off), cy: Y(Math.min(r.compressor, 6)), r: 6, fill: 'var(--h0)', stroke: 'var(--paper)', 'stroke-width': 2 }); dot(svg, X(r.off), Y(r.turbine), 'var(--hot)')
  }

  // Where the ring and the tip of the blade stand while the engine warms up; the gap lies between them.
  function tip(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [0, 60], [-.6, 13], [0, 20, 40, 60], [0, 5, 10], 'mm'), at = v => Details.tip(v, r.hot), ring = v => 4.4 + at(v).ring, blade = v => at(v).blade
    const pts = Array.from({ length: 61 }, (_, i) => i)
    add(svg, 'path', { d: P(...pts.map(v => [X(v), Y(ring(v))]), ...pts.reverse().map(v => [X(v), Y(blade(v))])) + 'Z', fill: 'var(--hot)', opacity: .24 })
    line(svg, curve(ring, 0, 60, X, Y, 120), 'var(--soft)', 2.6); line(svg, curve(blade, 0, 60, X, Y, 120), 'var(--ink)', 3)
    text(svg, X(34), Y(ring(34)) - 9, w[0], 'end'); text(svg, X(47), Y(blade(47)) + 19, w[1], 'start', '')
    line(svg, P([X(r.min), Y(ring(r.min))], [X(r.min), Y(blade(r.min))]), 'var(--hot)', 3); dot(svg, X(r.min), Y(blade(r.min)), 'var(--hot)'); if (r.min < 40) text(svg, X(r.min) + 12, Y(blade(r.min)) + 18 - 34 * (r.gap > 3), w[2], 'start', '')
  }

  function time(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [970, 1130], [0, 2.5], [970, 1050, 1130], [0, 1, 2], 'ms'), f = C => Details.ignition(C).ms, goal = Details.ignition.DESIGN
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: Y(1.5 * goal), height: Y(.7 * goal) - Y(1.5 * goal), fill: 'var(--h3)', opacity: .22 })
    line(svg, curve(f, 970, 1130, X, Y), 'var(--ink)', 3); text(svg, W - RIGHT - 4, Y(1.5 * goal) - 6, w[0], 'end', '')
    dot(svg, X(r.C), Y(r.ms), colour(r.C))
  }

  function bleed(svg, W, H, r, w) {                        // the pressure of the air along the compressor, and how strong the gas is at the three places that need it
    const { X, Y } = frame(svg, W, H, [0, 12], [0, 34], [0, 3, 6, 9, 12], [0, 10, 20, 30], 'bar'), bar = s => Details.bleed(s).bar
    for (const [i, place] of ['hpvane', 'lpvane', 'wheels'].entries()) {
      const { bar: gas, stage } = Details.PLACES[place], on = stage === r.stage
      line(svg, P([LEFT, Y(gas)], [X(stage), Y(gas)]), on ? colour(r.C) : 'var(--soft)', on ? 5 : 1.5, on ? {} : { 'stroke-dasharray': '3 4' }); text(svg, LEFT + 6, Y(gas) - 7, w[i + 1], 'start', on ? '' : 'soft')
    }
    line(svg, curve(bar, 0, 12, X, Y), 'var(--ink)', 3)
    for (const s of [6, 9, 12]) if (s !== r.stage) add(svg, 'circle', { cx: X(s), cy: Y(bar(s)), r: 4.5, fill: 'var(--paper)', stroke: 'var(--ink)', 'stroke-width': 2 })
    dot(svg, X(r.stage), Y(r.bar), colour(r.C))
  }

  function warm(svg, W, H, r, w, { id }) {
    const { X, Y } = frame(svg, W, H, [0, 150], [500, 1350], [0, 50, 100, 150], [600, 800, 1000, 1200], '°C'), { gas, air } = Details.PARTS[id]
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: Y(880), height: Y(820) - Y(880), fill: 'var(--soft)', opacity: .22 }); text(svg, LEFT + 6, Y(820) + 14, w[3])
    line(svg, P([LEFT, Y(gas)], [W - RIGHT, Y(gas)]), colour(gas), 2); text(svg, W - RIGHT - 4, Y(gas) - 6, w[1], 'end')
    line(svg, P([LEFT, Y(air)], [W - RIGHT, Y(air)]), colour(air), 2); text(svg, W - RIGHT - 4, Y(air) - 6, w[2], 'end')
    line(svg, curve(v => Details.metal(id, v / 100), 0, 150, X, Y), 'var(--ink)', 3); text(svg, X(56), Y(Details.metal(id, .56)) - 9, w[0], 'start', '')
    dot(svg, X(r.share * 100), Y(r.C), colour(r.C))
  }

  function section(svg, W, H, r, w, { id }) {
    const size = Math.min(W * .46, H * .78)
    const cut = f => { const s = Details.section(id, f); return foil(W * .46, H * .52, size * s.chord, -s.in, -s.out, s.thick / 2) }
    const point = (f, i) => cut(f).slice(1).split('L')[i].split(' ').map(Number)      // 0: the nose, 24: the tail
    for (const [f, name] of [[0, w[0]], [1, w[1]]]) { line(svg, cut(f), 'var(--soft)', 1.2, { 'stroke-dasharray': '4 4' }); const [x, y] = point(f, 24); text(svg, x + 9, y + 2, name) }
    metal(svg, cut(r.f)); arrow(svg, [W - 14, H * .30], [W - 14, H * .68], 'var(--soft)', 1.8); text(svg, W - 4, H * .30 - 8, w[3], 'end')
    const q = -r.in * RAD, [nx, ny] = point(r.f, 0), a = [nx - 8 * Math.cos(q), ny - 8 * Math.sin(q)], long = q < 0 ? Math.min(56, (H - 4 - a[1]) / -Math.sin(q)) : 32, b = [a[0] - long * Math.cos(q), a[1] - long * Math.sin(q)]
    arrow(svg, b, a, 'var(--ink)', 2.6); text(svg, Math.max(b[0] - 5, 28), Math.min(b[1] + 4, H - 5), w[2], 'end', '')
  }

  // Five pads that lean, the shaft low between the two lowest, and the oil pressure under it. Gaps 170 times too large.
  function journal(svg, W, H, r, w, { phase }) {
    const c = [W * .44, H * .44], R = H * .235, um = R / 1300, sag = r.lift ? 480 : r.low, s = [c[0], c[1] + sag * um], back = R + 640 * um + H * .085
    const at = (from, r, d) => [from[0] - r * Math.sin(d * RAD), from[1] + r * Math.cos(d * RAD)], arc = (from, r, a, b, n = 24) => Array.from({ length: n + 1 }, (_, i) => at(from, typeof r === 'function' ? r(i / n) : r, a + (b - a) * i / n))      // degrees from the bottom, the way the shaft turns
    add(svg, 'circle', { cx: c[0], cy: c[1], r: back + 1, fill: OIL, opacity: .22 })
    for (let k = 0; k < 5; k++) {
      const a = 2 + 72 * k, loaded = k === 0 || k === 4, face = loaded ? arc(s, u => R + um * (r.lift ? 30 : r.open * (1 - u) ** 1.6 + r.thin), a, a + 56) : arc(c, u => R + um * (640 - 160 * u), a, a + 56)
      metal(svg, P(...face, ...arc(c, back, a + 56, a)) + 'Z', { fill: 'var(--core)' }); const p = at(c, back + 3, a + 34); add(svg, 'circle', { cx: p[0], cy: p[1], r: 4, fill: 'var(--ink)' })
    }
    if (!r.lift) {
      const hill = u => { const x = u * (Details.HILL.length - 1), i = Math.min(Math.floor(x), Details.HILL.length - 2); return H * .13 * (Details.HILL[i] + (Details.HILL[i + 1] - Details.HILL[i]) * (x - i)) }
      for (const a of [-70, 2]) add(svg, 'path', { d: P(...arc(c, u => back + 8 + hill(u), a, a + 56), ...arc(c, back + 8, a + 56, a)) + 'Z', fill: OIL, opacity: .9 })
      const p = at(c, back + 18 + H * .13, -44); text(svg, p[0], p[1] + 6, w[1], 'start', '')
    } else { for (const d of [-36, 36]) arrow(svg, at(c, back + 26, d), at(s, R + 3, d), OIL, 3, 9); const p = at(c, back + 30, -42); text(svg, p[0], p[1] + 4, w[2], 'start', '') }
    add(svg, 'circle', { cx: s[0], cy: s[1], r: R, fill: 'var(--drum)', stroke: 'var(--ink)', 'stroke-width': 1.5 })
    const turn = still.matches ? .6 : phase * Math.min(r.rpm / 3000 * 3 + .1, 3)
    if (r.rpm) for (const k of [0, 1, 2]) line(svg, P(...[.78, .92].map(f => [s[0] + R * f * Math.cos(turn + k * 2.094), s[1] + R * f * Math.sin(turn + k * 2.094)])), 'var(--soft)', 3)
    arrow(svg, [s[0] - 2, s[1] - 14], [s[0] - 2, s[1] + 16], 'var(--ink)', 2.4); text(svg, s[0] + 7, s[1] + 5, '40 t', 'start', '')
    const o = at(c, R + 330 * um, -78); text(svg, c[0] + back + 14, o[1] - 14, w[0], 'start', ''); line(svg, P([c[0] + back + 11, o[1] - 17], o), 'var(--soft)', 1)
  }

  function thrust(svg, W, H, r, w) {
    const x = W / 2, y = H * .5, full = 17, slide = -full * (r.far - r.near) / 500, thick = 13, shaft = H * .13, high = H * .42
    const c = x + slide                                        // pushed forwards (to the left) the collar leans on the front pads
    for (const side of [-1, 1]) for (const up of [-1, 1]) {
      const px = x + side * (thick + full + 6), a = y + up * (shaft + 8), b = y + up * (high - 2)
      add(svg, 'path', { d: P([px, a], [px + side * 2.5, b], [px + side * 22, b], [px + side * 20, a]) + 'Z', fill: Math.abs(r.load) > .03 && side * r.load < 0 ? OIL : 'var(--core)', stroke: 'var(--ink)', 'stroke-width': 1.2 })
      add(svg, 'rect', { x: side < 0 ? px - 34 : px + 20, width: 14, y: (a + b) / 2 - 5, height: 10, fill: 'var(--core)' })
    }
    add(svg, 'path', { d: P([20, y - shaft], [c - thick, y - shaft], [c - thick, y - high], [c + thick, y - high], [c + thick, y - shaft], [W - 20, y - shaft], [W - 20, y + shaft], [c + thick, y + shaft], [c + thick, y + high], [c - thick, y + high], [c - thick, y + shaft], [20, y + shaft]) + 'Z', fill: 'var(--drum)', stroke: 'var(--ink)', 'stroke-width': 1.5 })
    if (Math.abs(r.load) > .02) { const long = 24 + 46 * Math.abs(r.load); arrow(svg, r.load > 0 ? [W - 34, y] : [W - 34 - long, y], r.load > 0 ? [W - 34 - long, y] : [W - 34, y], 'var(--hot)', 5, 13) }
    text(svg, c, 12, w[0], 'middle'); text(svg, x + thick + full + 32, y - high + 12, w[1])
  }

  function system(svg, W, H, r, w, { go }) {
    const oil = OIL, back = 'rgb(150,84,10)', off = 'var(--line)', tank = H - 30, top = 30, main = !r.cut, at = { lift: W * .14, main: W * .43, spare: W * .73, home: W * .955 }
    const pipe = (on, colour, ...p) => line(svg, P(...p), on ? colour : off, on ? 4 : 2)
    pipe(r.cut, oil, [at.spare, tank], [at.spare, top]); pipe(main, oil, [at.main, tank], [at.main, top]); pipe(r.lift, oil, [at.lift, tank], [at.lift, top + 8]); pipe(true, oil, [at.lift - 10, top], [at.spare, top]); pipe(true, back, [at.spare, top], [at.home, top + 12], [at.home, tank]); text(svg, W, 13, w[7], 'end')
    // Each name is a button: the view flies to that machine.
    const button = (label, press) => { const g = add(svg, 'g', { class: 'to', role: 'button', tabindex: 0, 'aria-label': label }); g.addEventListener('click', press); g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); press() } }); return g }
    const box = (x, y, name, on, wide, kind) => { const g = button(name, () => Stage.focus(kind)); add(g, 'rect', { x: x - wide / 2, y: y - 14, width: wide, height: 28, rx: 4, fill: 'var(--paper)', stroke: on ? 'var(--ink)' : 'var(--line)', 'stroke-width': on ? 2 : 1.5 }); text(g, x, y + 5, name, 'middle', 'link') }
    const step = (tank - top) / 4
    box(at.main, tank - step * .75, w[1], main, W * .27, 'oil pump'); box(at.main, tank - step * 1.85, w[4], main, W * .27, 'oil cooler'); box(at.main, tank - step * 2.95, w[5], main, W * .27, 'oil filter')
    box(at.spare, tank - step * .75, w[2], r.cut, W * .27, 'emergency pump'); box(at.lift, tank - step * .75, w[3], r.lift, W * .25, 'lift pump')
    const t = button(w[0], () => Stage.focus('oil tank')); add(t, 'rect', { x: 4, y: tank, width: W - 8, height: 28, rx: 4, fill: oil, opacity: .4 }); text(t, W / 2, tank + 19, w[0], 'middle', 'link')
    for (const x of [at.lift, at.main, at.spare]) add(svg, 'circle', { cx: x, cy: top, r: 9, fill: 'var(--paper)', stroke: 'var(--ink)', 'stroke-width': 2.5 })
    const b = button(w[6], () => go('journal')); add(b, 'rect', { x: 0, y: 0, width: W * .3, height: 40, fill: 'transparent' }); text(b, at.lift - 12, 13, w[6], 'start', 'link')
  }

  return {
    LEFT, RIGHT, FOOT,
    vanes, swirl, mix, back, hum, damp, flutter, time, cost, bleed, shapes, tip, hpvane: warm, hpblade: warm, cold: section, last: section, journal, thrust, system,
    pulls: ['mix', 'damp', 'flutter', 'time', 'cost', 'hpvane', 'hpblade', 'shapes', 'tip'], moves: ['vanes', 'swirl', 'journal', 'back', 'hum'],
    along: (x, W = $('figure').viewBox.baseVal.width) => (x * W - LEFT) / (W - LEFT - RIGHT),
    height: (id, W) => Math.round({ swirl: W * .375 + 32, journal: Math.min(W * .84, 290), system: Math.min(W * .72, 250), hpblade: Math.min(W * .54, 180), hpvane: Math.min(W * .54, 180), cold: Math.min(W * .6, 210), last: Math.min(W * .6, 210) }[id] || Math.min(W * .62, 215))
  }
})()
