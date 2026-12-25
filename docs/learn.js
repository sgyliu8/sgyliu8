/* How it works: follow the gas through a textbook cycle. */
'use strict'
MODES.learn = (() => {
  const WORDS = {
    en: {
      name: 'How it works',
      lead: 'Drag to turn it. Tap a part to go closer.', flat: 'Move along the engine to follow the gas. Click the second burner to put it out or light it again.', cycle: 'Squeeze, heat, expand, heat again, expand again. Press a number to see where it happens.',
      about: {
        inlet: () => 'Air comes in.', compressor: c => `Twelve rows of blades squeeze the air to ${c.bar} bar. That alone heats it to ${c.at(1)} °C.`,
        burner1: () => 'Fuel burns here for the first time.', hp: () => 'One row of high-pressure (HP) blades takes out energy and halves the pressure.',
        burner2: c => c.lit ? c.lights === 'late' ? `In a real engine, ${c.at(3)} °C is too cool to light the fuel in time.` : c.lights === 'early' ? `In a real engine, ${c.at(3)} °C lights the fuel too early.` : `Fuel burns again and brings the gas back to ${c.at(4)} °C.` : `Switched off. The gas passes through at ${c.at(3)} °C.`,
        lp: () => 'Four rows of low-pressure (LP) blades take out most of the remaining energy.', exhaust: c => `Still ${c.at(5)} °C, hot enough to make steam.`
      },
      ratio: 'Pressure ratio', fire: 'Burner temperature',
      ghost: 'Dashed line: starting settings', second: 'Second burner', reset: 'Reset', work: 'Work per kg of air', eff: 'Efficiency', exhaust: 'Exhaust',
      note: 'A textbook design-point cycle, not a real engine or a part-load prediction. Cooling air, pressure losses and fuel mass are left out.',
      code: 'See the calculation', probe: 'Position along the engine', chart: 'Gas temperature along the engine',
      tschart: 'Temperature against entropy: the cycle, lines of equal pressure, and the six states between the steps', entropy: 'Entropy, kJ/(kg K)', ideal: 'ideal', added: 'Shaded: heating',
      more: { inlet: 'How the vanes turn', compressor: 'Thin blades, thick blades', burner1: 'How the flame holds', hp: 'Look inside a blade', burner2: 'Why it lights by itself', lp: 'See the longest blade', exhaust: 'What carries the shaft' },
      states: ['Air comes in', 'Compressed', 'After the first burner', 'After the first turbine', 'After the second burner', 'Exhaust'],
      put: 'Put out the second burner', light: 'Light the second burner', out: 'Second burner, off',
      on: (w, e, t) => `The second burner adds ${w}% more work, ${e} and makes the exhaust ${t} °C hotter.`,
      offText: (w, e, t) => `Lighting the second burner would add ${w}% more work, ${e} and make the exhaust ${t} °C hotter.`,
      change: (d, lit) => Math.abs(d) < .1 ? (lit ? 'leaves efficiency unchanged' : 'leave efficiency unchanged')
        : `${d > 0 ? 'raise' : 'lower'}${lit ? 's' : ''} efficiency by ${Math.abs(d).toFixed(1)} points`
    },
    zh: {
      name: '看原理',
      lead: '拖动可以转动，点一个部件可以靠近看。', flat: '沿着发动机移动，跟着气流走。点击第二燃烧室，可以熄火或重新点燃。', cycle: '压缩、加热、膨胀、再加热、再膨胀。点数字，看它发生在哪里。',
      about: {
        inlet: () => '空气从这里进来。', compressor: c => `十二级叶片把空气压到 ${c.bar} bar，光是压缩就让它升到 ${c.at(1)} °C。`,
        burner1: () => '燃料在这里第一次燃烧。', hp: () => '一级叶片取走能量，压力降到一半。',
        burner2: c => c.lit ? c.lights === 'late' ? `真实机组里，${c.at(3)} °C 的气流来不及点燃燃料。` : c.lights === 'early' ? `真实机组里，${c.at(3)} °C 的气流会让燃料过早点燃。` : `燃料再烧一次，气流回到 ${c.at(4)} °C。` : `已熄火，气流以 ${c.at(3)} °C 直接通过。`,
        lp: () => '四级叶片取走剩下的大部分能量。', exhaust: c => `还有 ${c.at(5)} °C，足够产生蒸汽。`
      },
      ratio: '压比', fire: '燃烧室温度', ghost: '虚线：初始设置', second: '第二燃烧室', reset: '重置',
      work: '每千克空气做功', eff: '效率', exhaust: '排气温度',
      note: '教科书式的设计点循环，不是真实机型，也不是部分负荷预测。忽略冷却空气、压力损失和燃料质量。',
      code: '查看计算代码', probe: '在发动机中的位置', chart: '气流温度沿发动机的变化', tschart: '温度与熵：循环、等压线和各步骤之间的六个状态', entropy: '熵，kJ/(kg·K)', ideal: '理想', added: '阴影：加热过程',
      more: { inlet: '导叶怎么转', compressor: '薄叶片和厚叶片', burner1: '火焰怎么稳住', hp: '看叶片内部', burner2: '为什么自己点燃', lp: '看最长的叶片', exhaust: '什么托住转子' },
      states: ['空气进来', '压缩后', '第一燃烧室后', '高压涡轮后', '第二燃烧室后', '排气'],
      put: '熄灭第二燃烧室', light: '点燃第二燃烧室', out: '第二燃烧室（熄火）',
      on: (w, e, t) => `第二燃烧室让做功增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
      offText: (w, e, t) => `如果点燃第二燃烧室，做功会增加 ${w}%，${e}，排气温度升高 ${t} °C。`,
      change: d => Math.abs(d) < .1 ? '效率不变' : `效率${d > 0 ? '提高' : '降低'} ${Math.abs(d).toFixed(1)} 个百分点`
    }
  }
  const START = { ratio: 30, fire: 1250, second: 1 }
  const target = { ...START }
  let shown = { ...START }, x = still.matches ? .5 : 0, touring = !still.matches, fresh = true, cw = 0, ch = 0, pins = null
  const flowing = () => Topics.pick !== 'cycle'             // the chart runs along the engine, or is the T–s diagram
  const AT = [0, .415, .54, .6, .712, 1]                 // where the six states are
  const say = () => WORDS[lang]

  function read(query) {
    const within = (v, lo, hi, or) => v !== null && v !== '' && isFinite(v) ? Math.min(Math.max(+v, lo), hi) : or
    target.ratio = Math.round(within(query.get('ratio'), 10, 40, START.ratio))
    target.fire = Math.round(within(query.get('fire'), 1000, 1500, START.fire) / 10) * 10
    target.second = query.get('second') === 'off' ? 0 : 1
    Stage.read(query); Topics.read(query)
    shown = { ...target }
  }
  function write(query) {
    if (target.ratio !== START.ratio) query.set('ratio', target.ratio)
    if (target.fire !== START.fire) query.set('fire', target.fire)
    if (!target.second) query.set('second', 'off')
    Stage.write(query); Topics.write(query)
  }

  function build() {
    const { wide, cy, X } = geo, svg = $('engine')
    if (el.names.burner2) el.names.burner2.setAttribute('x', X(.658))
    if (!Topics.plain) { Stage.pin([]); paintGas(solve(START)); return Topics.build() }       // the topics show the engine as designed, whatever was set here
    el.line = add(svg, 'path', { d: `M0 0V${cy * 2}`, stroke: 'var(--ink)', opacity: .45, 'pointer-events': 'none' })
    el.dot = add(svg, 'circle', { r: wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2, 'pointer-events': 'none' })
    buildChart()
    pins = null
    if (!flowing()) pins = Stage.pin(AT.map((s, i) => ({ id: i, n: i + 1, s: [.03, .43, .535, .6, .705, .95][i], side: -1, r: [1.5, .8, 1.1, .95, 1.15, 1.5][i], press: () => moveTo(s), near: () => {} }))); else Stage.pin([])
    render()
  }

  // The T–s diagram: fixed axes, so that changes are visible.
  const S = [-.06, 1.62], TOP = 1720, side = { left: 44, right: 14, top: 14, foot: 42 }
  const sx = v => side.left + (cw - side.left - side.right) * (v - S[0]) / (S[1] - S[0]), sy = C => ch - side.foot - (ch - side.foot - side.top) * C / TOP
  const K = 273.15, { CP_AIR, CP_GAS, R_AIR, R_GAS } = Engine
  // Entropy at temperature T and pressure p; the gas has one heat capacity below the compressor exit and another above.
  const entropy = (T, p, from) => T < from.T ? from.s + CP_AIR * Math.log(T / from.T) - R_AIR * Math.log(p / from.p) : from.s + CP_GAS * Math.log(T / from.T) - R_GAS * Math.log(p / from.p)
  const range = (a, b, n, f) => Array.from({ length: n + 1 }, (_, i) => f(a + (b - a) * i / n))
  function isobar(p, from, lo = 0, hi = TOP) { return range(lo, hi, 48, C => [entropy(C + K, p, from), C]).filter(([s]) => s >= S[0] && s <= S[1]).map(([s, C]) => [sx(s), sy(C)]) }

  function buildChart() {
    const svg = $('chart'), wide = geo.wide
    cw = flowing() ? geo.W : Math.max($('graph').clientWidth, 260); ch = flowing() ? geo.chartH : wide ? Math.max(Math.min(cw * .98, 470), 380) : Math.min(cw * .95, 360)
    svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${cw} ${ch}`)
    svg.setAttribute('aria-label', say()[flowing() ? 'chart' : 'tschart'])
    if (!flowing()) return buildDiagram(svg)
    el.ghost = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5, 'stroke-dasharray': '3 5' })
    el.trace = add(svg, 'g', { 'stroke-width': 3.5, 'stroke-linecap': 'round', fill: 'none' })
    el.segments = STEPS.slice(1).map(() => add(el.trace, 'path'))
    el.marks = AT.map(() => add(svg, 'text', { class: 'value' }))
    // Under the curve: where each part begins, and its name. A narrow screen has room only for the name of the part in view.
    el.parts = {}
    const { PARTS } = Engine, foot = ch - 25
    PARTS.forEach(([from, id], i) => {
      const to = PARTS[i + 1]?.[0] ?? 1, x = geo.X((from + to) / 2)
      if (i) add(svg, 'path', { d: `M${geo.X(from)} ${foot}v8`, stroke: 'var(--soft)' })
      el.parts[id] = add(svg, 'text', { class: 'part', y: ch - 4, x: i === 0 ? 2 : i === 6 ? cw - 2 : x, 'text-anchor': i === 0 ? 'start' : i === 6 ? 'end' : 'middle' }, TEXT[lang].parts[id])
    })
    add(svg, 'path', { d: `M${geo.X(0)} ${foot}H${geo.X(1)}`, stroke: 'var(--line)' })
    el.line2 = add(svg, 'path', { d: `M0 0V${foot}`, stroke: 'var(--ink)', opacity: .45 })
    el.dot2 = add(svg, 'circle', { r: geo.wide ? 7 : 6, stroke: 'var(--paper)', 'stroke-width': 2 })
  }

  function buildDiagram(svg) {
    const start = solve(START), from = { T: start.t[1], p: 30.39, s: state(start, .42).s }, w = say()
    for (const C of [0, 400, 800, 1200, 1600]) { add(svg, 'path', { d: `M${side.left} ${sy(C)}H${cw - side.right}`, stroke: 'var(--line)' }); if (C) add(svg, 'text', { class: 'soft', x: side.left - 7, y: sy(C) + 5, 'text-anchor': 'end' }, C) }
    for (const v of [0, .5, 1, 1.5]) add(svg, 'text', { class: 'soft', x: sx(v), y: ch - side.foot + 17, 'text-anchor': 'middle' }, v)
    add(svg, 'text', { class: 'soft', x: side.left - 7, y: sy(0) + 5, 'text-anchor': 'end' }, '°C'); add(svg, 'text', { class: 'soft', x: cw - side.right, y: ch - 5, 'text-anchor': 'end' }, w.entropy)
    for (const p of [2, 4, 8, 60]) add(svg, 'path', { d: path(isobar(p, from)), fill: 'none', stroke: 'var(--line)', 'stroke-width': 1.2 })
    el.heat = [0, 1].map(() => add(svg, 'path', { fill: 'var(--h3)', opacity: .16 }))
    el.isobars = [0, 1, 2].map(() => add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.4 })); el.bars = [0, 1, 2].map(() => add(svg, 'text', { class: 'value bar-name' }))
    el.ideal = [0, 1].map(() => add(svg, 'path', { fill: 'none', stroke: 'var(--ink)', 'stroke-width': 1.5, 'stroke-dasharray': '1 5', 'stroke-linecap': 'round' })); el.idealName = add(svg, 'text', { class: 'soft' }, w.ideal)
    el.ghost = add(svg, 'path', { fill: 'none', stroke: 'var(--soft)', 'stroke-width': 1.5, 'stroke-dasharray': '3 5' })
    el.close = add(svg, 'path', { fill: 'none', stroke: 'var(--ink)', 'stroke-width': 1.8, 'stroke-dasharray': '7 6' })
    el.trace = add(svg, 'g', { 'stroke-width': 4.5, 'stroke-linecap': 'round', fill: 'none' })
    el.segments = STEPS.slice(1).map(() => add(el.trace, 'path'))
    el.dot2 = add(svg, 'circle', { r: 9, stroke: 'var(--paper)', 'stroke-width': 2 })
    el.states = AT.map((s, i) => {
      const g = add(svg, 'g', { class: 'pin state' }); add(g, 'title', {}, w.states[i]); add(g, 'circle', { r: 22, fill: 'transparent' })
      add(g, 'circle', { class: 'face', r: 11 }); add(g, 'text', { y: 4.5, 'text-anchor': 'middle' }, i + 1); g.addEventListener('click', e => { e.stopPropagation(); moveTo(s) }); return g
    })
    el.note = add(svg, 'text', { class: 'soft', x: sx(0) + 14, y: ch - 5 }, w.added)
  }

  // Chart position of the gas at s. The scales are fixed so that changes are visible.
  function place(c, s) {
    const g = state(c, s), top = 30, bottom = ch - 38
    return flowing() ? [geo.X(s), bottom - (bottom - top) * (g.C - 15) / (1500 - 15)] : [sx(g.s), sy(g.C)]
  }

  function diagram(c, lit) {
    const p1 = 1.013, p2 = p1 * c.ratio, from = { T: c.t[1], p: p2, s: state(c, .42).s }, [t1, t2, t3, t4, t5, t6] = c.t, s6 = state(c, 1).s, s5 = state(c, .715).s
    const exhaust = T => T < t6 ? s6 * Math.log(T / t1) / Math.log(t6 / t1) : s6 + CP_GAS * Math.log(T / t6)          // through both 1 and 6
    const low = range(t1 - K, 1150, 48, C => [exhaust(C + K), C]).filter(([s]) => s <= S[1]).map(([s, C]) => [sx(s), sy(C)])
    const lines = [isobar(p2, from, t1 - K, Math.min(t3 - K + 170, TOP)), isobar(p2 / 2, from, t1 - K, Math.min(t3 - K + 170, TOP)), low]
    lines.forEach((d, i) => { el.isobars[i].setAttribute('d', path(d)); const [x, y] = d.at(-1), t = el.bars[i]; t.setAttribute('x', Math.min(x + (i === 0 ? -6 : 4), cw - (i === 1 ? 46 : 4))); t.setAttribute('y', Math.max(y - 5, 12)); t.setAttribute('text-anchor', i === 0 ? 'end' : i === 2 ? 'end' : 'start'); t.textContent = [p2, p2 / 2, p1][i].toFixed(0) + ' bar' })
    const under = (a, b, p) => { const d = range(a - K, b - K, 24, C => [sx(entropy(C + K, p, from)), sy(C)]); return path([[d[0][0], sy(0)], ...d, [d.at(-1)[0], sy(0)]]) + 'Z' }
    el.heat[0].setAttribute('d', under(t2, t3, p2)); el.heat[1].setAttribute('d', lit ? under(t4, t5, p2 / 2) : '')
    // Without losses the steps would be straight up and straight down.
    const up = t1 * c.ratio ** (R_AIR / CP_AIR), down = t5 * (2 / c.ratio) ** (R_GAS / CP_GAS)
    el.ideal[0].setAttribute('d', path([[sx(0), sy(t1 - K)], [sx(0), sy(up - K)]])); el.ideal[1].setAttribute('d', path([[sx(s5), sy(t5 - K)], [sx(s5), sy(down - K)]]))
    el.idealName.setAttribute('x', sx(s5) - 6); el.idealName.setAttribute('y', sy((t5 + down) / 2 - K) + 46); el.idealName.setAttribute('text-anchor', 'end')
    el.close.setAttribute('d', path(range(0, 1, 30, k => { const T = t1 + (t6 - t1) * k; return [sx(exhaust(T)), sy(T - K)] })))
  }

  function about(part, c, lit) {
    const at = i => Math.round(c.t[i] - K)
    return say().about[part]({ at, lights: Details.ignition(at(3)).where, lit, bar: Math.round(1.013 * c.ratio) })
  }
  function render() {
    const c = solve(shown), { X, cy, R, wide, W } = geo, parts = TEXT[lang].parts, lit = shown.second > .5
    paintGas(c)
    if (!Topics.plain) return
    Stage.probe(x)

    const pts = STEPS.map(s => place(c, s))
    el.segments.forEach((n, i) => {
      n.setAttribute('d', path([pts[i], pts[i + 1]]))
      n.setAttribute('stroke', colour(state(c, STEPS[i]).C))
    })
    const start = solve(START), moved = ['ratio', 'fire', 'second'].some(k => Math.abs(shown[k] - START[k]) > .001)
    el.ghost.setAttribute('d', moved ? path(STEPS.map(s => place(start, s))) : '')
    const here = state(c, x), part = partAt(x), tint = colour(here.C), p2 = place(c, x)
    if (flowing()) {
      const at = [0, .41, .54, .598, .712, 1], spots = [[0, -12, 'start'], [-8, -12, 'end'], [0, -12, 'middle'], [0, 24, 'middle'], [0, -12, 'middle'], [0, wide ? -12 : 24, 'end']]
      el.marks.forEach((n, i) => {
        const p = place(c, at[i]), [dx, dy, anchor] = spots[i]
        n.setAttribute('x', Math.min(Math.max(p[0] + dx, 4), W - 4)); n.setAttribute('y', p[1] + dy); n.setAttribute('text-anchor', anchor)
        n.textContent = Math.round(state(c, at[i]).C) + ' °C'
        n.style.display = i === 4 && !lit ? 'none' : ''
      })
      el.line2.setAttribute('transform', `translate(${p2[0]} 0)`)
      for (const id in el.parts) { el.parts[id].classList.toggle('here', id === part); el.parts[id].style.display = id === part ? '' : 'none' }
    } else {
      diagram(c, lit)
      const near = AT.findIndex(s => Math.abs(s - x) < .012)
      el.states.forEach((g, i) => { const p = place(c, AT[i]), d = [[-4, 18], [-18, 0], [0, -19], [-18, 6], [14, -14], [17, 8]][i]; g.setAttribute('transform', `translate(${Math.min(p[0] + d[0], cw - 13)} ${p[1] + d[1]})`); g.classList.toggle('open', i === near); g.style.display = i === 4 && !lit ? 'none' : ''; pins?.[i]?.classList.toggle('open', i === near) })
    }

    el.line.setAttribute('transform', `translate(${X(x)} 0)`)
    el.dot.setAttribute('cx', X(x)); el.dot.setAttribute('cy', cy - R * (hub(x) + casing(x)) / 2); el.dot.setAttribute('fill', tint)
    el.dot2.setAttribute('cx', p2[0]); el.dot2.setAttribute('cy', p2[1]); el.dot2.setAttribute('fill', tint)
    $('now').classList.toggle('fresh', fresh)
    if (fresh) { $('more').hidden = true; put('about', say()[!flowing() ? 'cycle' : Stage.flat ? 'flat' : 'lead']) }
    else { $('more').hidden = !flowing(); $('more').textContent = say().more[part]; $('more').value = part; put('about', about(part, c, lit)) }
    $('r-part').textContent = parts[part]
    $('r-temp').textContent = Math.round(here.C) + ' °C'
    $('r-bar').textContent = here.p.toFixed(1) + ' bar'
    $('probe').value = Math.round(x * 1000)
    $('probe').setAttribute('aria-valuetext', `${parts[part]}, ${Math.round(here.C)} °C, ${here.p.toFixed(1)} bar`)
    $('v-work').textContent = Math.round(c.work) + ' kJ'
    $('v-eff').textContent = (c.efficiency * 100).toFixed(1) + '%'
    $('v-exh').textContent = Math.round(c.t[5] - 273.15) + ' °C'
  }

  // Things that change with a setting, not with every frame.
  function settle() {
    const words = say(), on = solve({ ...target, second: 1 }), off = solve({ ...target, second: 0 }), lit = !!target.second
    for (const [k, lo, hi] of [['ratio', 10, 40], ['fire', 1000, 1500]]) $(k).style.setProperty('--at', (target[k] - lo) / (hi - lo))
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
    if (!Topics.plain) return Topics.tick(dt)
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
  function moveTo(s) { touring = fresh = false; x = s; wake() }
  function rest() { touring = false }                             // the stop button also ends the ride along the engine
  const toggle = () => set({ second: target.second ? 0 : 1 })

  for (const id of ['engine', 'chart']) {
    const svg = $(id)
    const follow = e => {
      if (mode !== 'learn' || (e.pointerType === 'touch' && e.type === 'pointermove' && !e.buttons)) return
      const box = svg.getBoundingClientRect(), wide = id === 'engine' ? geo.W : cw, px = (e.clientX - box.left) * wide / box.width, py = (e.clientY - box.top) * wide / box.width
      if (id === 'engine' || flowing()) return moveTo(geo.inv(px))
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
  const MORE = { inlet: 'vanes', compressor: 'shapes', burner1: 'swirl', hp: 'hpblade', burner2: 'time', lp: 'last', exhaust: 'journal' }
  $('more').addEventListener('click', () => Topics.go(MORE[$('more').value]))

  return { WORDS, touch: moveTo, rest, spots: () => [{ id: 'burner2', label: '', press: toggle }], read, write, build, settle, tick }
})()
