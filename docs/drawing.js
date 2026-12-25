/* The section through the engine, shared by every mode. */
'use strict'
const $ = id => document.getElementById(id)
const write = (n, text) => { if (n.textContent !== text) n.textContent = text } // unchanged text is neither announced nor rebuilt
const put = (id, text) => write($(id), text)
const { solve, state, partAt, casing, hub, pchip } = Engine
const COLOURS = [[15, '--h0'], [575, '--h1'], [1030, '--h2'], [1250, '--h3'], [1500, '--h4']]
const STEPS = Array.from({ length: 121 }, (_, i) => i / 120)
const SPANS = { vanes: [.043, .073], compressor: [.053, .415], burner1: [.425, .542], hp: [.545, .601], burner2: [.604, .712], lp: [.716, .906],
  inlet: [0, .043], exit1: [.402, .432], exit2: [.588, .614], tail: [.915, .985] }
const still = matchMedia('(prefers-reduced-motion: reduce)')
const MODES = {}
let geo, palette, el = {}

const NS = 'http://www.w3.org/2000/svg'
function add(parent, tag, attrs = {}, text) {
  const node = document.createElementNS(NS, tag)
  for (const k in attrs) node.setAttribute(k, attrs[k])
  if (text !== undefined) node.textContent = text
  parent.append(node)
  return node
}
const path = pts => 'M' + pts.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L')

function readPalette() {
  const css = getComputedStyle(document.documentElement)
  palette = COLOURS.map(([t, name]) => {
    const h = css.getPropertyValue(name).trim()
    return [t, [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16))]
  })
}
function rgb(c) {
  c = Math.min(Math.max(c, palette[0][0]), palette[palette.length - 1][0])
  const i = Math.max(palette.findIndex(p => c <= p[0]), 1), [t0, a] = palette[i - 1], [t1, b] = palette[i]
  return a.map((v, j) => Math.round(v + (b[j] - v) * (c - t0) / (t1 - t0)))
}
const colour = c => `rgb(${rgb(c)})`

// spots: parts that can be clicked in this mode, as { id, label, press }.
function drawEngine(spots, words, slim) {
  const W = Math.max($('stage').clientWidth, 280), wide = W >= 720
  const R = (wide ? 92 : Math.max(58, W * .165)) * (slim ? .82 : 1), pad = wide ? 14 : 10, cy = R * 1.04 + 6
  geo = { W, wide, R, cy, X: s => pad + (W - 2 * pad) * s, inv: px => Math.min(Math.max((px - pad) / (W - 2 * pad), 0), 1), chartH: wide ? 200 : 210 }
  const { X } = geo, H = geo.H = cy * 2 + (wide ? 26 : 0), svg = $('engine')
  const y = (s, side, f) => cy + side * R * (hub(s) + f * (casing(s) - hub(s)))
  svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('aria-label', words.engine)

  const grad = add(add(svg, 'defs'), 'linearGradient', { id: 'heat', gradientUnits: 'userSpaceOnUse', x1: X(0), x2: X(1), y1: 0, y2: 0 })
  el = { stops: Array.from({ length: 61 }, (_, i) => add(grad, 'stop', { offset: i / 60 })) }
  for (const side of [-1, 1]) {
    const wall = STEPS.map(s => [X(s), y(s, side, 1)]), root = STEPS.map(s => [X(s), y(s, side, 0)]).reverse()
    add(svg, 'path', { d: path(wall.concat(root)) + 'Z', fill: 'url(#heat)', opacity: .2 })
    const lanes = wide ? [.12, .32, .5, .68, .88] : [.2, .5, .8]
    lanes.forEach((f, i) => {
      const d = path(STEPS.filter((_, j) => j % 2 === 0).map(s => [X(s), y(s, side, f)]))
      const look = { d, fill: 'none', stroke: 'url(#heat)', 'stroke-width': wide ? 2.5 : 2, 'stroke-linecap': 'round' }
      add(svg, 'path', { ...look, opacity: .28 })
      add(svg, 'path', { ...look, class: 'flow', style: `animation-delay:-${(i * .37 + (side > 0 ? .8 : 0)) % 1.6}s` })
    })
  }
  const vanes = [...Array.from({ length: 10 }, (_, i) => .092 + i * .0338), .545, ...Array.from({ length: 4 }, (_, i) => .7115 + i * .047)]
  const blades = [...Array.from({ length: 10 }, (_, i) => [.075 + i * .0338, .0135 - i * .0005]), [.565, .016], ...Array.from({ length: 4 }, (_, i) => [.735 + i * .047, .015 + i * .0015])]
  add(svg, 'path', { d: vanes.map(s => [-1, 1].map(q => `M${X(s)} ${y(s, q, 0)}V${y(s, q, 1)}`).join('')).join(''), stroke: 'var(--soft)', 'stroke-width': wide ? 1.5 : 1, opacity: .55 })
  for (const [s, w] of blades) {
    const look = { d: `M${X(s)} ${cy - R * casing(s) * .97}V${cy + R * casing(s) * .97}`, stroke: 'var(--ink)', 'stroke-width': W * w }
    add(svg, 'path', { ...look, opacity: .12 }); add(svg, 'path', { ...look, class: 'row-blade' })
  }
  const drum = STEPS.map(s => [X(s), y(s, -1, 0)]).concat(STEPS.map(s => [X(s), y(s, 1, 0)]).reverse())
  add(svg, 'path', { d: path(drum) + 'Z', fill: 'var(--drum)', stroke: 'var(--ink)', 'stroke-width': 1.5, 'stroke-linejoin': 'round' })
  for (const side of [-1, 1]) add(svg, 'path', { d: path(STEPS.map(s => [X(s), y(s, side, 1)])), fill: 'none', stroke: 'var(--ink)', 'stroke-width': wide ? 2.5 : 2, 'stroke-linecap': 'round' })
  add(svg, 'path', { d: `M0 ${cy}H${W}`, stroke: 'var(--soft)', 'stroke-dasharray': '14 4 2 4' })

  const box = ([from, to], attrs) => ({ x: X(from), y: 4, width: X(to) - X(from), height: cy * 2 - 8, rx: 6, ...attrs })
  const blade = wide ? 9 : 6
  el.vanes = [-1, 1].flatMap(side => [.14, .38, .62, .86].map(f => {
    const at = [X(.057), y(.057, side, f)]
    return [add(svg, 'path', { d: `M${at[0] - blade} ${at[1]}h${2 * blade}`, stroke: 'var(--ink)', 'stroke-width': wide ? 3 : 2, 'stroke-linecap': 'round' }), side, at]
  }))
  el.focus = add(svg, 'rect', { ...box(SPANS.burner1), class: 'focus' })
  el.spots = {}
  for (const { id, label, press } of spots) {
    const g = el.spots[id] = add(svg, 'g', { class: 'spot', role: 'button', tabindex: 0, 'aria-label': label })
    add(g, 'rect', box(SPANS[id]))
    g.addEventListener('click', e => { if (Math.abs(e.clientX - pressed) < 8 || !e.detail) press() }) // the end of a drag is not a click
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); press() } })
  }
  el.names = {}
  if (wide) {
    for (const [s, id] of [[.23, 'compressor'], [.478, 'burner1'], [.658, 'burner2'], [.82, 'lp']]) el.names[id] = add(svg, 'text', { x: X(s), y: H - 4, 'text-anchor': 'middle' }, words.parts[id])
    add(svg, 'text', { x: X(.565) - (slim ? 14 : 0), y: cy - R * .82, 'text-anchor': 'middle' }, words.parts.hp)
  }
}
let pressed = 0
$('engine').addEventListener('pointerdown', e => { pressed = e.clientX })

// c.t: temperature (K) at the inlet and after each part.
function paintGas(c) {
  Stage.paint(c, Math.min(Math.max((c.t[4] - c.t[3]) / 150, 0), 1))
  el.stops.forEach((n, i) => n.setAttribute('stop-color', colour(state(c, i / 60).C)))
}
// Turn the inlet vanes and slow the gas: 1 is fully open.
function openVanes(open, flow = 1) {
  Stage.vanes(open, flow)
  for (const [n, side, at] of el.vanes) n.setAttribute('transform', `rotate(${side * 58 * (1 - open)} ${at[0]} ${at[1]})`)
  for (const n of $('engine').querySelectorAll('.flow')) for (const a of n.getAnimations()) a.playbackRate = flow
}
// Outline the part that a control belongs to.
function pointAt(id) {
  Stage.point(id)
  el.focus.classList.toggle('shown', !!id)
  if (id) { el.focus.setAttribute('x', geo.X(SPANS[id][0])); el.focus.setAttribute('width', geo.X(SPANS[id][1]) - geo.X(SPANS[id][0])) }
}
