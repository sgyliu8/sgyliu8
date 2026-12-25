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
  const LEFT = 40, RIGHT = 12, TOP = 14, FOOT = 26
  function frame(svg, W, H, [x0, x1], [y0, y1], xs, ys, unit) {
    const X = v => LEFT + (W - LEFT - RIGHT) * (v - x0) / (x1 - x0), Y = v => H - FOOT - (H - FOOT - TOP) * (v - y0) / (y1 - y0)
    for (const v of ys) { line(svg, P([LEFT, Y(v)], [W - RIGHT, Y(v)]), 'var(--line)', 1); text(svg, LEFT - 6, Y(v) + 4, v, 'end') }
    for (const v of xs) text(svg, X(v), H - 7, v, v === xs[0] ? 'start' : v === xs.at(-1) ? 'end' : 'middle')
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
    text(svg, from(C)[0] - 4, from(C)[1] - 6, w[2], 'middle'); text(svg, from(V)[0] + 40, Math.min(from(V)[1] + 17, H - 3), w[3], 'end', '')
    text(svg, xv, 12, w[0], 'middle'); text(svg, W - 4, 12, w[1], 'end'); arrow(svg, [W - 8, H * .40], [W - 8, H * .62], 'var(--soft)', 1.6, 7)
  }

  function swirl(svg, W, H, r, w) {
    const y = H * .5, mouth = W * .36, tip = W * .07, wide = H * .20, room = H * .43, b = r.back, end = W - 6
    line(svg, P([tip, y - 9], [mouth, y - wide], [mouth, y - room], [end, y - room]), 'var(--ink)', 2.5); line(svg, P([tip, y + 9], [mouth, y + wide], [mouth, y + room], [end, y + room]), 'var(--ink)', 2.5)
    const cx = mouth + W * (.05 + .10 * b), rx = W * .115 * b, ry = H * .13 * b
    for (const side of [-1, 1]) for (const f of [.35, .7]) {
      const out = side * (wide * f + b * H * (.09 + .10 * f))
      line(svg, `M${tip + 6} ${y + side * 7 * f}L${mouth} ${y + side * wide * f}C${mouth + W * .10} ${y + out * .95} ${mouth + W * .16} ${y + out * 1.25} ${end - 6} ${y + side * room * (.28 + .5 * f)}`, 'var(--soft)', 1.6, { 'stroke-dasharray': '9 6' })
    }
    const front = b > .1 ? mouth + 4 : mouth + W * .40, tall = b > .1 ? ry + 9 : H * .10, deep = b > .1 ? W * .30 : W * .16
    add(svg, 'path', { d: `M${front} ${y}C${front + 4} ${y - tall * 1.35} ${front + deep * .6} ${y - tall * 1.5} ${front + deep} ${y}C${front + deep * .6} ${y + tall * 1.5} ${front + 4} ${y + tall * 1.35} ${front} ${y}Z`, fill: 'var(--h3)', opacity: b > .1 ? .45 : .22 })
    if (b > .1) {
      for (const side of [-1, 1]) line(svg, `M${cx + rx} ${y + side * 3}C${cx + rx} ${y + side * ry * 1.4} ${cx - rx} ${y + side * ry * 1.4} ${cx - rx} ${y + side * 3}`, 'var(--hot)', 1.8)
      arrow(svg, [cx + rx * .8, y], [cx - rx * .75, y], 'var(--hot)', 2.4, 8)
      text(svg, end - 6, y + room - 9, w[1], 'end', 'back')
    } else text(svg, front + deep / 2, y - tall * 1.5 - 4, w[2], 'middle', '')
    text(svg, tip - 4, y - wide - 10, w[0])
  }

  function time(svg, W, H, r, w) {
    const { X, Y } = frame(svg, W, H, [970, 1130], [0, 2.5], [970, 1050, 1130], [0, 1, 2], 'ms'), f = C => Details.ignition(C).ms, goal = Details.ignition.DESIGN
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: Y(1.5 * goal), height: Y(.7 * goal) - Y(1.5 * goal), fill: 'var(--h3)', opacity: .22 })
    line(svg, curve(f, 970, 1130, X, Y), 'var(--ink)', 3); text(svg, W - RIGHT - 4, Y(1.5 * goal) - 6, w[0], 'end', '')
    dot(svg, X(r.C), Y(r.ms), colour(r.C))
  }

  function cooling(svg, W, H, r, w, { id }) {
    const { X, Y } = frame(svg, W, H, [4, 12], [0, 32], [4, 6, 8, 10, 12], [0, 10, 20, 30], 'bar'), bar = s => Details.bleed(s).bar
    add(svg, 'rect', { x: LEFT, width: W - LEFT - RIGHT, y: Y(r.gas), height: Y(0) - Y(r.gas), fill: 'var(--hot)', opacity: .12 })
    line(svg, P([LEFT, Y(r.gas)], [W - RIGHT, Y(r.gas)]), 'var(--hot)', 2); text(svg, r.gas < 8 ? W - RIGHT - 4 : LEFT + 6, Y(r.gas) - 6, w[0] + ' ' + r.gas.toFixed(1), r.gas < 8 ? 'end' : 'start', '')
    line(svg, curve(bar, 4, 12, X, Y), 'var(--ink)', 3)
    for (const s of [6, 9, 12]) add(svg, 'circle', { cx: X(s), cy: Y(bar(s)), r: 4.5, fill: 'var(--paper)', stroke: 'var(--ink)', 'stroke-width': 2 })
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

  function journal(svg, W, H, r, w, { phase }) {
    const hole = H * .375, shaft = hole / 1.75, c = [W * .42, H * .46], s = [c[0], c[1] + (hole - shaft) * (r.lift ? .86 : Math.min(r.off, .97))]
    const ring = (r, d) => [c[0] - r * Math.sin(d * RAD), c[1] + r * Math.cos(d * RAD)], arc = (r, a, b) => Array.from({ length: 25 }, (_, i) => ring(r, a + (b - a) * i / 24))      // degrees from the bottom, the way the shaft turns
    add(svg, 'circle', { cx: c[0], cy: c[1], r: hole, fill: OIL, opacity: .5 })
    for (let k = 0; k < 5; k++) metal(svg, P(...arc(hole, 8 + 72 * k, 64 + 72 * k), ...arc(hole + 13, 64 + 72 * k, 8 + 72 * k)) + 'Z')                     // five pads; the shaft lies between the two lowest
    if (!r.lift) {
      const hill = u => Math.sin(Math.PI * u ** 1.35) * H * .09
      for (const a of [-64, 8]) add(svg, 'path', { d: P(...Array.from({ length: 25 }, (_, i) => ring(hole + 16 + hill(i / 24), a + 56 * i / 24)), ...arc(hole + 16, a + 56, a)) + 'Z', fill: OIL, opacity: .85 })
      const at = ring(hole + 24 + H * .09, -44); text(svg, at[0], at[1] + 4, w[1], 'start', '')
    } else { for (const d of [-36, 36]) arrow(svg, ring(hole + 34, d), ring(hole - 3, d), OIL, 2.6, 8); const at = ring(hole + 38, -42); text(svg, at[0], at[1] + 4, w[2], 'start', '') }
    add(svg, 'circle', { cx: s[0], cy: s[1], r: shaft, fill: 'var(--drum)', stroke: 'var(--ink)', 'stroke-width': 1.5 })
    const turn = still.matches ? .6 : phase * Math.min(r.rpm / 3000 * 3 + .1, 3)
    for (const k of [0, 1, 2]) line(svg, P([s[0] + shaft * .74 * Math.cos(turn + k * 2.094), s[1] + shaft * .74 * Math.sin(turn + k * 2.094)], [s[0] + shaft * .92 * Math.cos(turn + k * 2.094), s[1] + shaft * .92 * Math.sin(turn + k * 2.094)]), 'var(--soft)', 3)
    arrow(svg, [s[0] - 2, s[1] - 14], [s[0] - 2, s[1] + 16], 'var(--ink)', 2.4); text(svg, s[0] + 7, s[1] + 5, '40 t', 'start', '')
    text(svg, c[0] + hole + 24, c[1] - hole * .55, w[0], 'start', ''); line(svg, P([c[0] + hole + 21, c[1] - hole * .55 - 4], [c[0] + hole * .72, c[1] - hole * .42]), 'var(--soft)', 1)
  }

  function thrust(svg, W, H, r, w) {
    const x = W / 2, y = H * .5, full = 17, slide = -full * (r.far - r.near) / 400, thick = 13, shaft = H * .13, high = H * .42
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
    const b = button(w[6], () => go('oil', 'journal')); add(b, 'rect', { x: 0, y: 0, width: W * .3, height: 40, fill: 'transparent' }); text(b, at.lift - 12, 13, w[6], 'start', 'link')
  }

  return {
    vanes, swirl, time, cooling, hpvane: warm, hpblade: warm, cold: section, last: section, journal, thrust, system,
    pulls: ['time', 'cooling', 'hpvane', 'hpblade'], moves: ['vanes', 'journal'],
    along: (x, W = $('figure').viewBox.baseVal.width) => (x * W - LEFT) / (W - LEFT - RIGHT),
    height: (id, W) => Math.round({ journal: Math.min(W * .74, 260), system: Math.min(W * .72, 250), hpblade: Math.min(W * .54, 180), hpvane: Math.min(W * .54, 180), cold: Math.min(W * .6, 210), last: Math.min(W * .6, 210) }[id] || Math.min(W * .62, 215))
  }
})()
