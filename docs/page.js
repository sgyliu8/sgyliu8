'use strict'
const $ = id => document.getElementById(id)
const { solve, state, partAt, casing, hub } = Engine
const START = { ratio: 30, fire: 1250, second: 1 }
const COLOURS = [[15, '--h0'], [575, '--h1'], [1030, '--h2'], [1250, '--h3'], [1500, '--h4']]
const STEPS = Array.from({ length: 121 }, (_, i) => i / 120)
const still = matchMedia('(prefers-reduced-motion: reduce)')

const TEXT = {
  en: {
    back: 'Dr Yang Liu on GitHub', title: 'An engine that burns fuel twice',
    lead: 'Move along the engine to follow the gas. Click the second burner to put it out or light it again.',
    axis: 'Along the engine', ts: 'T–s diagram', ratio: 'Pressure ratio', fire: 'Burner temperature',
    ghost: 'Dashed line: starting settings', second: 'Second burner', reset: 'Reset', work: 'Work per kg of air', eff: 'Efficiency', exhaust: 'Exhaust',
    note: 'A textbook design-point cycle, not a real engine or a part-load prediction. Cooling air, pressure losses and fuel mass are left out.',
    code: 'See the calculation', probe: 'Position along the engine', engine: 'Section through the engine', chart: 'Gas temperature along the engine',
    tschart: 'Temperature against entropy', entropy: 'Entropy',
    parts: { inlet: 'Inlet', compressor: 'Compressor', burner1: 'First burner', hp: 'HP turbine', burner2: 'Second burner', lp: 'LP turbine', exhaust: 'Exhaust' },
    put: 'Put out the second burner', light: 'Light the second burner', out: 'Second burner, off',
    on: (w, e, t) => `The second burner adds ${w}% more work, ${e} and makes the exhaust ${t} °C hotter.`,
    offText: (w, e, t) => `Lighting the second burner would add ${w}% more work, ${e} and make the exhaust ${t} °C hotter.`,
    change: (d, lit) => Math.abs(d) < .1 ? (lit ? 'leaves efficiency unchanged' : 'leave efficiency unchanged')
      : `${d > 0 ? 'raise' : 'lower'}${lit ? 's' : ''} efficiency by ${Math.abs(d).toFixed(1)} points`
  },
  zh: {
    back: '刘杨博士的 GitHub', title: '烧两次燃料的发动机',
    lead: '沿着发动机移动，跟着燃气走。点击第二燃烧室，可以熄火或重新点燃。',
    axis: '沿发动机', ts: '温熵图', ratio: '压比', fire: '燃烧室温度', ghost: '虚线：初始设置', second: '第二燃烧室', reset: '重置',
    work: '每千克空气做功', eff: '效率', exhaust: '排气温度',
    note: '教科书式的设计点循环，不是真实机型，也不是部分负荷预测。忽略冷却空气、压力损失和燃料质量。',
    code: '查看计算代码', probe: '在发动机中的位置', engine: '发动机截面', chart: '燃气温度沿发动机的变化', tschart: '温度与熵', entropy: '熵',
    parts: { inlet: '进气', compressor: '压气机', burner1: '第一燃烧室', hp: '高压涡轮', burner2: '第二燃烧室', lp: '低压涡轮', exhaust: '排气' },
    put: '熄灭第二燃烧室', light: '点燃第二燃烧室', out: '第二燃烧室（熄火）',
    on: (w, e, t) => `第二燃烧室让做功增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
    offText: (w, e, t) => `如果点燃第二燃烧室，做功会增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
    change: d => Math.abs(d) < .1 ? '效率不变' : `效率${d > 0 ? '提高' : '降低'} ${Math.abs(d).toFixed(1)} 个百分点`
  }
}

// ---- state, kept in the address so a setting can be shared ----
const query = new URLSearchParams(location.hash.slice(1))
const within = (v, lo, hi, or) => v !== null && v !== '' && isFinite(v) ? Math.min(Math.max(+v, lo), hi) : or
let lang = query.get('lang') || (navigator.language.startsWith('zh') ? 'zh' : 'en')
if (!TEXT[lang]) lang = 'en'
const target = {
  ratio: Math.round(within(query.get('ratio'), 10, 40, START.ratio)),
  fire: Math.round(within(query.get('fire'), 1000, 1500, START.fire) / 10) * 10,
  second: query.get('second') === 'off' ? 0 : 1
}
let shown = { ...target }, x = 0, touring = !still.matches, view = 'axis', geo, palette

function remember() {
  const q = new URLSearchParams({ lang })
  if (target.ratio !== START.ratio) q.set('ratio', target.ratio)
  if (target.fire !== START.fire) q.set('fire', target.fire)
  if (!target.second) q.set('second', 'off')
  try { history.replaceState(null, '', '#' + q) } catch { /* a sandboxed preview may refuse */ }
}

// ---- drawing ----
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
function colour(c) {
  c = Math.min(Math.max(c, palette[0][0]), palette[palette.length - 1][0])
  const i = Math.max(palette.findIndex(p => c <= p[0]), 1), [t0, a] = palette[i - 1], [t1, b] = palette[i]
  return `rgb(${a.map((v, j) => Math.round(v + (b[j] - v) * (c - t0) / (t1 - t0)))})`
}

let el = {}
function build() {
  const W = Math.max($('stage').clientWidth, 280), wide = W >= 720
  const R = wide ? 92 : Math.max(58, W * .165), pad = wide ? 14 : 10, cy = R * 1.04 + 6
  geo = { W, wide, R, cy, X: s => pad + (W - 2 * pad) * s, inv: px => Math.min(Math.max((px - pad) / (W - 2 * pad), 0), 1), chartH: wide ? 190 : 200 }
  const { X } = geo, H = cy * 2 + (wide ? 26 : 0), svg = $('engine'), words = TEXT[lang]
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

  el.line = add(svg, 'path', { d: `M0 0V${cy * 2}`, stroke: 'var(--ink)', opacity: .45, 'pointer-events': 'none' })
  el.dot = add(svg, 'circle', { r: wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2, 'pointer-events': 'none' })

  const g = el.burner = add(svg, 'g', { class: 'burner', role: 'button', tabindex: 0 })
  add(g, 'rect', { x: X(.604), y: 4, width: X(.712) - X(.604), height: cy * 2 - 8, rx: 6 })
  if (wide) {
    for (const [s, id] of [[.23, 'compressor'], [.478, 'burner1'], [.82, 'lp']]) add(svg, 'text', { x: X(s), y: H - 4, 'text-anchor': 'middle' }, words.parts[id])
    add(svg, 'text', { x: X(.565), y: cy - R * .82, 'text-anchor': 'middle' }, words.parts.hp)
    el.burnerText = add(svg, 'text', { x: X(.658), y: H - 4, 'text-anchor': 'middle' })
  }
  buildChart()
  render()
}

function buildChart() {
  const svg = $('chart'), { W, chartH } = geo
  svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${chartH}`)
  svg.setAttribute('aria-label', TEXT[lang][view === 'axis' ? 'chart' : 'tschart'])
  el.ghost = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5, 'stroke-dasharray': '3 5' })
  el.close = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5 })
  el.trace = add(svg, 'g', { 'stroke-width': 3.5, 'stroke-linecap': 'round', fill: 'none' })
  el.segments = STEPS.slice(1).map(() => add(el.trace, 'path'))
  el.marks = [0, 1, 2, 3, 4, 5].map(() => add(svg, 'text', { class: 'value' }))
  if (view === 'ts') add(svg, 'text', { class: 'soft', x: W - 6, y: chartH - 6, 'text-anchor': 'end' }, TEXT[lang].entropy)
  el.line2 = add(svg, 'path', { d: `M0 0V${chartH}`, stroke: 'var(--ink)', opacity: view === 'axis' ? .45 : 0 })
  el.dot2 = add(svg, 'circle', { r: geo.wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2 })
}

// Chart position of the gas at s. The scales are fixed so that changes are visible.
function place(c, s) {
  const g = state(c, s), top = 34, bottom = geo.chartH - (view === 'ts' ? 32 : 14)
  const Y = bottom - (bottom - top) * (g.C - 15) / (1500 - 15)
  return [view === 'axis' ? geo.X(s) : 14 + (geo.W - 28) * (g.s + .02) / 1.62, Y]
}

function render() {
  const c = solve(shown), { X, cy, R, wide, W } = geo, words = TEXT[lang]
  el.stops.forEach((n, i) => n.setAttribute('stop-color', colour(state(c, i / 60).C)))

  const pts = STEPS.map(s => place(c, s))
  el.segments.forEach((n, i) => {
    n.setAttribute('d', path([pts[i], pts[i + 1]]))
    n.setAttribute('stroke', colour(state(c, STEPS[i]).C))
  })
  const start = solve(START), moved = ['ratio', 'fire', 'second'].some(k => Math.abs(shown[k] - START[k]) > .001)
  el.ghost.setAttribute('d', moved ? path(STEPS.map(s => place(start, s))) : '')
  el.close.setAttribute('d', view === 'ts' ? path([pts[pts.length - 1], pts[0]]) : '')

  const lit = shown.second > .5, at = [0, .41, .54, .598, .712, 1]
  const spots = view === 'axis'
    ? [[0, -12, 'start'], [-8, -12, 'end'], [0, -12, 'middle'], [0, 24, 'middle'], [0, -12, 'middle'], [0, -12, 'end']]
    : [[0, 22, 'start'], [-10, -4, 'end'], [-2, -12, 'middle'], [-14, 12, 'end'], [4, -12, 'middle'], [-10, 24, 'end']]
  if (view === 'axis' && !wide) spots[5] = [0, 24, 'end']
  el.marks.forEach((n, i) => {
    const p = place(c, at[i]), [dx, dy, anchor] = spots[i]
    n.setAttribute('x', Math.min(Math.max(p[0] + dx, 4), W - 4)); n.setAttribute('y', p[1] + dy); n.setAttribute('text-anchor', anchor)
    n.textContent = Math.round(state(c, at[i]).C) + ' °C'
    n.style.display = i === 4 && !lit ? 'none' : ''
  })

  const here = state(c, x), part = partAt(x), tint = colour(here.C), p2 = place(c, x)
  el.line.setAttribute('transform', `translate(${X(x)} 0)`)
  el.dot.setAttribute('cx', X(x)); el.dot.setAttribute('cy', cy - R * (hub(x) + casing(x)) / 2); el.dot.setAttribute('fill', tint)
  el.line2.setAttribute('transform', `translate(${p2[0]} 0)`)
  el.dot2.setAttribute('cx', p2[0]); el.dot2.setAttribute('cy', p2[1]); el.dot2.setAttribute('fill', tint)
  $('r-part').textContent = words.parts[part]
  $('r-temp').textContent = Math.round(here.C) + ' °C'
  $('r-bar').textContent = here.p.toFixed(1) + ' bar'
  $('probe').value = Math.round(x * 1000)
  $('probe').setAttribute('aria-valuetext', `${words.parts[part]}, ${Math.round(here.C)} °C, ${here.p.toFixed(1)} bar`)
  $('v-work').textContent = Math.round(c.work) + ' kJ'
  $('v-eff').textContent = (c.efficiency * 100).toFixed(1) + '%'
  $('v-exh').textContent = Math.round(c.t[5] - 273.15) + ' °C'
}

// Things that change with a setting, not with every frame.
function settle() {
  const words = TEXT[lang], on = solve({ ...target, second: 1 }), off = solve({ ...target, second: 0 }), lit = !!target.second
  $('ratio').value = target.ratio; $('o-ratio').textContent = target.ratio
  $('fire').value = target.fire; $('o-fire').textContent = target.fire + ' °C'
  $('second').checked = lit
  $('ghost-note').hidden = Object.keys(START).every(k => target[k] === START[k])
  $('compare').textContent = words[lit ? 'on' : 'offText'](Math.round((on.work / off.work - 1) * 100),
    words.change((on.efficiency - off.efficiency) * 100, lit), Math.round(on.t[5] - off.t[5]))
  el.burner.setAttribute('aria-label', words[lit ? 'put' : 'light'])
  if (el.burnerText) { el.burnerText.textContent = lit ? words.parts.burner2 : words.out; el.burnerText.setAttribute('class', lit ? '' : 'soft') }
}

function translate() {
  document.documentElement.lang = lang
  document.title = lang === 'zh' ? '再热燃气轮机，刘杨博士' : 'Reheat engine, Dr Yang Liu'
  document.querySelectorAll('[data-t]').forEach(n => { n.textContent = TEXT[lang][n.dataset.t] })
  $('lang').textContent = lang === 'zh' ? 'English' : '中文'; $('lang').lang = lang === 'zh' ? 'en' : 'zh'
  $('probe').setAttribute('aria-label', TEXT[lang].probe)
}

// ---- motion: one loop, running only while something moves ----
let frame = 0, last = 0
function tick(now) {
  const dt = Math.min(now - last, 50); last = now
  let busy = false
  for (const k in target) {
    const gap = target[k] - shown[k], done = Math.abs(gap) < (k === 'second' ? .002 : .02)
    shown[k] = still.matches || done ? target[k] : shown[k] + gap * (1 - Math.exp(-dt / 70))
    busy ||= shown[k] !== target[k]
  }
  if (touring) { x = (x + dt / 11000) % 1; busy = true }
  render()
  frame = busy ? requestAnimationFrame(tick) : 0
}
function wake() { if (!frame) { last = performance.now(); frame = requestAnimationFrame(tick) } }

function set(change) { Object.assign(target, change); settle(); remember(); wake() }
function moveTo(s) { touring = false; x = s; wake() }
const toggle = () => set({ second: target.second ? 0 : 1 })

// ---- input ----
for (const id of ['engine', 'chart']) {
  const svg = $(id)
  const follow = e => {
    if (e.pointerType === 'touch' && e.type === 'pointermove' && !e.buttons) return
    const box = svg.getBoundingClientRect(), px = (e.clientX - box.left) * geo.W / box.width, py = (e.clientY - box.top) * geo.W / box.width
    if (id === 'engine' || view === 'axis') return moveTo(geo.inv(px))
    const c = solve(shown)
    const near = STEPS.map(s => { const p = place(c, s); return [Math.hypot(p[0] - px, p[1] - py), s] }).reduce((a, b) => a[0] <= b[0] ? a : b)
    moveTo(near[1])
  }
  svg.addEventListener('pointermove', follow)
  svg.addEventListener('pointerdown', follow)
}
let pressed = 0
$('engine').addEventListener('pointerdown', e => { pressed = e.clientX })
$('engine').addEventListener('click', e => {
  // A drag that happens to end on the burner is not a click on it.
  if (e.target.closest('.burner') && Math.abs(e.clientX - pressed) < 8) toggle()
})
$('engine').addEventListener('keydown', e => {
  if (e.target.closest('.burner') && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); toggle() }
})
$('probe').addEventListener('input', e => moveTo(e.target.value / 1000))
$('ratio').addEventListener('input', e => set({ ratio: +e.target.value }))
$('fire').addEventListener('input', e => set({ fire: +e.target.value }))
$('second').addEventListener('change', toggle)
$('controls').addEventListener('submit', e => e.preventDefault())
$('controls').addEventListener('reset', e => { e.preventDefault(); set({ ...START }) })
for (const [id, name] of [['tab-axis', 'axis'], ['tab-ts', 'ts']]) $(id).addEventListener('click', () => {
  view = name
  $('tab-axis').setAttribute('aria-pressed', view === 'axis'); $('tab-ts').setAttribute('aria-pressed', view === 'ts')
  buildChart(); render()
})
$('lang').addEventListener('click', () => { lang = lang === 'zh' ? 'en' : 'zh'; translate(); build(); settle(); remember() })
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { readPalette(); render() })
still.addEventListener('change', () => { if (still.matches) { touring = false; wake() } })
let width = 0
new ResizeObserver(() => { const w = $('stage').clientWidth; if (w !== width) { width = w; build(); settle() } }).observe($('stage'))

if (still.matches) x = .5
readPalette(); translate(); width = $('stage').clientWidth; build(); settle(); wake()
