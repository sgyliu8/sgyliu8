/* How it works: follow the gas through a textbook cycle. */
'use strict'
MODES.learn = (() => {
  const WORDS = {
    en: {
      name: 'How it works',
      lead: 'Drag to turn it. Tap a part to go closer.', flat: 'Move along the engine to follow the gas. Click the second burner to put it out or light it again.',
      about: {
        inlet: () => 'Air comes in.', compressor: c => `Twelve rows of blades squeeze the air to ${c.bar} bar. That alone heats it to ${c.at(1)} °C.`,
        burner1: () => 'Fuel burns here for the first time.', hp: () => 'One row of blades takes out energy and halves the pressure.',
        burner2: c => c.lit ? `Fuel burns again and brings the gas back to ${c.at(4)} °C.` : `Switched off. The gas passes through at ${c.at(3)} °C.`,
        lp: () => 'Four rows of blades take out most of the remaining energy.', exhaust: c => `Still ${c.at(5)} °C, hot enough to make steam.`
      },
      axis: 'Along the engine', ts: 'T–s diagram', ratio: 'Pressure ratio', fire: 'Burner temperature',
      ghost: 'Dashed line: starting settings', second: 'Second burner', reset: 'Reset', work: 'Work per kg of air', eff: 'Efficiency', exhaust: 'Exhaust',
      note: 'A textbook design-point cycle, not a real engine or a part-load prediction. Cooling air, pressure losses and fuel mass are left out.',
      code: 'See the calculation', probe: 'Position along the engine', chart: 'Gas temperature along the engine',
      tschart: 'Temperature against entropy', entropy: 'Entropy',
      put: 'Put out the second burner', light: 'Light the second burner', out: 'Second burner, off',
      on: (w, e, t) => `The second burner adds ${w}% more work, ${e} and makes the exhaust ${t} °C hotter.`,
      offText: (w, e, t) => `Lighting the second burner would add ${w}% more work, ${e} and make the exhaust ${t} °C hotter.`,
      change: (d, lit) => Math.abs(d) < .1 ? (lit ? 'leaves efficiency unchanged' : 'leave efficiency unchanged')
        : `${d > 0 ? 'raise' : 'lower'}${lit ? 's' : ''} efficiency by ${Math.abs(d).toFixed(1)} points`
    },
    zh: {
      name: '看原理',
      lead: '拖动可以转动，点一个部件可以靠近看。', flat: '沿着发动机移动，跟着气流走。点击第二燃烧室，可以熄火或重新点燃。',
      about: {
        inlet: () => '空气从这里进来。', compressor: c => `十二级叶片把空气压到 ${c.bar} bar，光是压缩就让它升到 ${c.at(1)} °C。`,
        burner1: () => '燃料在这里第一次燃烧。', hp: () => '一级叶片取走能量，压力降到一半。',
        burner2: c => c.lit ? `燃料再烧一次，气流回到 ${c.at(4)} °C。` : `已熄火，气流以 ${c.at(3)} °C 直接通过。`,
        lp: () => '四级叶片取走剩下的大部分能量。', exhaust: c => `还有 ${c.at(5)} °C，足够产生蒸汽。`
      },
      axis: '沿发动机', ts: '温熵图', ratio: '压比', fire: '燃烧室温度', ghost: '虚线：初始设置', second: '第二燃烧室', reset: '重置',
      work: '每千克空气做功', eff: '效率', exhaust: '排气温度',
      note: '教科书式的设计点循环，不是真实机型，也不是部分负荷预测。忽略冷却空气、压力损失和燃料质量。',
      code: '查看计算代码', probe: '在发动机中的位置', chart: '气流温度沿发动机的变化', tschart: '温度与熵', entropy: '熵',
      put: '熄灭第二燃烧室', light: '点燃第二燃烧室', out: '第二燃烧室（熄火）',
      on: (w, e, t) => `第二燃烧室让做功增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
      offText: (w, e, t) => `如果点燃第二燃烧室，做功会增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
      change: d => Math.abs(d) < .1 ? '效率不变' : `效率${d > 0 ? '提高' : '降低'} ${Math.abs(d).toFixed(1)} 个百分点`
    }
  }
  const START = { ratio: 30, fire: 1250, second: 1 }
  const target = { ...START }
  let shown = { ...START }, x = still.matches ? .5 : 0, touring = !still.matches, view = 'axis'
  const say = () => WORDS[lang]

  function read(query) {
    const within = (v, lo, hi, or) => v !== null && v !== '' && isFinite(v) ? Math.min(Math.max(+v, lo), hi) : or
    target.ratio = Math.round(within(query.get('ratio'), 10, 40, START.ratio))
    target.fire = Math.round(within(query.get('fire'), 1000, 1500, START.fire) / 10) * 10
    target.second = query.get('second') === 'off' ? 0 : 1
    Stage.read(query)
    shown = { ...target }
  }
  function write(query) {
    if (target.ratio !== START.ratio) query.set('ratio', target.ratio)
    if (target.fire !== START.fire) query.set('fire', target.fire)
    if (!target.second) query.set('second', 'off')
    Stage.write(query)
  }

  function build() {
    const { wide, cy, X } = geo, svg = $('engine')
    if (el.names.burner2) el.names.burner2.setAttribute('x', X(.658))
    el.line = add(svg, 'path', { d: `M0 0V${cy * 2}`, stroke: 'var(--ink)', opacity: .45, 'pointer-events': 'none' })
    el.dot = add(svg, 'circle', { r: wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2, 'pointer-events': 'none' })
    buildChart()
    render()
  }

  function buildChart() {
    const svg = $('chart'), { W, chartH } = geo
    svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${chartH}`)
    svg.setAttribute('aria-label', say()[view === 'axis' ? 'chart' : 'tschart'])
    el.ghost = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5, 'stroke-dasharray': '3 5' })
    el.close = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5 })
    el.trace = add(svg, 'g', { 'stroke-width': 3.5, 'stroke-linecap': 'round', fill: 'none' })
    el.segments = STEPS.slice(1).map(() => add(el.trace, 'path'))
    el.marks = [0, 1, 2, 3, 4, 5].map(() => add(svg, 'text', { class: 'value' }))
    if (view === 'ts') add(svg, 'text', { class: 'soft', x: W - 6, y: chartH - 6, 'text-anchor': 'end' }, say().entropy)
    // Under the curve: where each part begins, and its name. A narrow screen has room only for the name of the part in view.
    el.parts = {}
    const { PARTS } = Engine, foot = chartH - 25
    if (view === 'axis') PARTS.forEach(([from, id], i) => {
      const to = PARTS[i + 1]?.[0] ?? 1, x = geo.X((from + to) / 2)
      if (i) add(svg, 'path', { d: `M${geo.X(from)} ${foot}v8`, stroke: 'var(--soft)' })
      el.parts[id] = add(svg, 'text', { class: 'part', y: chartH - 4, x: i === 0 ? 2 : i === 6 ? W - 2 : x, 'text-anchor': i === 0 ? 'start' : i === 6 ? 'end' : 'middle' }, TEXT[lang].parts[id])
    })
    if (view === 'axis') add(svg, 'path', { d: `M${geo.X(0)} ${foot}H${geo.X(1)}`, stroke: 'var(--line)' })
    el.line2 = add(svg, 'path', { d: `M0 0V${foot}`, stroke: 'var(--ink)', opacity: view === 'axis' ? .45 : 0 })
    el.dot2 = add(svg, 'circle', { r: geo.wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2 })
  }

  // Chart position of the gas at s. The scales are fixed so that changes are visible.
  function place(c, s) {
    const g = state(c, s), top = 30, bottom = geo.chartH - 38
    const Y = bottom - (bottom - top) * (g.C - 15) / (1500 - 15)
    return [view === 'axis' ? geo.X(s) : 14 + (geo.W - 28) * (g.s + .02) / 1.62, Y]
  }

  function render() {
    const c = solve(shown), { X, cy, R, wide, W } = geo, parts = TEXT[lang].parts
    paintGas(c)
    Stage.probe(x)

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
    $('r-part').textContent = parts[part]
    $('r-temp').textContent = Math.round(here.C) + ' °C'
    $('r-bar').textContent = here.p.toFixed(1) + ' bar'
    const words1 = say().about[part], after = i => Math.round(c.t[i] - 273.15)
    for (const id in el.parts) { el.parts[id].classList.toggle('here', id === part); el.parts[id].style.display = W >= 900 || id === part ? '' : 'none' }
    $('about').ariaLive = touring ? 'off' : 'polite'
    put('about', words1({ at: after, lit, bar: Math.round(1.013 * c.ratio) }))
    $('probe').value = Math.round(x * 1000)
    $('probe').setAttribute('aria-valuetext', `${parts[part]}, ${Math.round(here.C)} °C, ${here.p.toFixed(1)} bar`)
    $('v-work').textContent = Math.round(c.work) + ' kJ'
    $('v-eff').textContent = (c.efficiency * 100).toFixed(1) + '%'
    $('v-exh').textContent = Math.round(c.t[5] - 273.15) + ' °C'
  }

  // Things that change with a setting, not with every frame.
  function settle() {
    const words = say(), on = solve({ ...target, second: 1 }), off = solve({ ...target, second: 0 }), lit = !!target.second
    $('ratio').value = target.ratio; $('o-ratio').textContent = target.ratio
    $('fire').value = target.fire; $('o-fire').textContent = target.fire + ' °C'
    $('second').checked = lit
    $('ghost-note').hidden = Object.keys(START).every(k => target[k] === START[k])
    $('compare').textContent = words[lit ? 'on' : 'offText'](Math.round((on.work / off.work - 1) * 100),
      words.change((on.efficiency - off.efficiency) * 100, lit), Math.round(on.t[5] - off.t[5]))
    $('probe').setAttribute('aria-label', words.probe)
    el.spots.burner2.setAttribute('aria-label', words[lit ? 'put' : 'light'])
    if (el.names.burner2) { el.names.burner2.textContent = lit ? TEXT[lang].parts.burner2 : words.out; el.names.burner2.setAttribute('class', lit ? '' : 'soft') }
  }

  function tick(dt) {
    let busy = false
    for (const k in target) {
      const gap = target[k] - shown[k], done = Math.abs(gap) < (k === 'second' ? .002 : .02)
      shown[k] = still.matches || done ? target[k] : shown[k] + gap * (1 - Math.exp(-dt / 70))
      busy ||= shown[k] !== target[k]
    }
    if (still.matches) touring = false
    if (touring) { x = (x + dt / 24000) % 1; busy = true }
    render()
    return busy
  }

  function set(change) { Object.assign(target, change); settle(); remember(); wake() }
  function moveTo(s) { touring = false; x = s; wake() }
  function rest() { if (touring) moveTo(x) }                     // the stop button also ends the ride along the engine
  const toggle = () => set({ second: target.second ? 0 : 1 })

  for (const id of ['engine', 'chart']) {
    const svg = $(id)
    const follow = e => {
      if (mode !== 'learn' || (e.pointerType === 'touch' && e.type === 'pointermove' && !e.buttons)) return
      const box = svg.getBoundingClientRect(), px = (e.clientX - box.left) * geo.W / box.width, py = (e.clientY - box.top) * geo.W / box.width
      if (id === 'engine' || view === 'axis') return moveTo(geo.inv(px))
      const c = solve(shown)
      const near = STEPS.map(s => { const p = place(c, s); return [Math.hypot(p[0] - px, p[1] - py), s] }).reduce((a, b) => a[0] <= b[0] ? a : b)
      moveTo(near[1])
    }
    svg.addEventListener('pointermove', follow)
    svg.addEventListener('pointerdown', follow)
  }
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

  return { WORDS, touch: moveTo, rest, spots: () => [{ id: 'burner2', label: '', press: toggle }], read, write, build, settle, tick }
})()
