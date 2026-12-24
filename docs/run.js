/* Run it: three levers, one day on the grid in 90 seconds. */
'use strict'
MODES.run = (() => {
  const WORDS = {
    en: {
      name: 'Run it',
      lead: 'Three levers, one day in 90 seconds. Stay inside the grey band and keep the exhaust under its limit.',
      auto: 'Automatic control', start: 'Start the day', again: 'Start again', places: 'Where the engine runs',
      vanes: 'Inlet vanes', first: 'First burner', second: 'Second burner', off: 'off',
      need: 'Grid needs', making: 'You make', exhaust: 'Exhaust', eff: 'Efficiency', split: 'HP turbine share',
      onTrack: 'on target', short: n => `${n} MW short`, extra: n => `${n} MW too much`, cut: 'cut off, now cooling', limit: n => `limit ${n} °C`, hot: n => `${n} °C over the limit`, design: n => `design ${n}%`,
      day: 'Power through the day against what the grid needs', demand: 'Grid demand', full: n => `Full load ${n} MW`, hour: h => `${h}:00`,
      place: { standard: ['Standard day', '15 °C'], cold: ['Cold snap', '−20 °C'], desert: ['Desert', '40 °C'], lapaz: ['La Paz', '3650 m'] },
      fact: {
        standard: mw => `Standard day at sea level: the engine makes ${mw} MW at full load. Try the levers, then start the day.`,
        cold: (mw, d) => `Cold air is dense. The same engine makes ${mw} MW, ${d}% more than on a standard day.`,
        desert: (mw, d) => `Hot air is thin, and the exhaust reaches its limit first. The same engine makes ${mw} MW, ${d}% less.`,
        lapaz: (mw, d) => `At 3650 m the air pressure is 30% lower. The same engine makes ${mw} MW, ${d}% less.`
      },
      hint: 'Closing the vanes makes the exhaust hotter. Turn the second burner down with them.',
      watch: 'It closes the vanes first and uses the second burner to hold the exhaust at its limit. Move any lever to take over.',
      tripped: 'Too hot for 2 seconds: the protection put out the second burner. Bring it back once the exhaust cools.',
      yours: 'You', helped: 'You, with automatic control', machine: 'Automatic control',
      followed: 'Time on target', over: 'Exhaust over limit', mean: 'Mean efficiency', seconds: n => `${n} s`,
      done: n => `You kept the grid supplied ${n}% of the day.`, record: 'Your best day here so far.', best: n => `Your best here is ${n}%.`,
      note: 'Results of my own research model, built on pyCycle with public ratings and generic component maps. Not a real engine. Every moment is a steady state; the demand curve, lever speeds and trip are rules of this game. With the first burner turned far down, the model extrapolates its component maps.',
      paper: 'The paper on controlling this kind of engine'
    },
    zh: {
      name: '开机',
      lead: '三根拉杆，90 秒过完一天。让功率留在灰色带子里，排气不要超过上限。',
      auto: '自动控制', start: '开始这一天', again: '重新开始', places: '发动机在哪里运行',
      vanes: '进气导叶', first: '第一燃烧室', second: '第二燃烧室', off: '熄火',
      need: '电网需要', making: '你在发', exhaust: '排气温度', eff: '效率', split: '高压涡轮分担',
      onTrack: '跟上了', short: n => `还差 ${n} MW`, extra: n => `多了 ${n} MW`, cut: '保护动作，正在降温', limit: n => `上限 ${n} °C`, hot: n => `超过上限 ${n} °C`, design: n => `设计值 ${n}%`,
      day: '一天里的功率和电网需求', demand: '电网需求', full: n => `满负荷 ${n} MW`, hour: h => `${h} 时`,
      place: { standard: ['标准日', '15 °C'], cold: ['寒潮', '−20 °C'], desert: ['沙漠', '40 °C'], lapaz: ['拉巴斯', '3650 米'] },
      fact: {
        standard: mw => `海平面的标准日，满负荷发 ${mw} MW。先随便试试拉杆，再开始这一天。`,
        cold: (mw, d) => `冷空气更密。同一台机器能发 ${mw} MW，比标准日多 ${d}%。`,
        desert: (mw, d) => `热空气稀薄，排气温度又先到上限。同一台机器只能发 ${mw} MW，少了 ${d}%。`,
        lapaz: (mw, d) => `海拔 3650 米，气压低三成。同一台机器只能发 ${mw} MW，少了 ${d}%。`
      },
      hint: '关小导叶，排气会变热。要同时把第二燃烧室调低。',
      watch: '它先关小导叶，再用第二燃烧室把排气压在上限。拖动任何一根拉杆，就由你接管。',
      tripped: '排气超温满 2 秒，保护系统熄灭了第二燃烧室。等排气降下来，再把它推回去。',
      yours: '你', helped: '你（用过自动控制）', machine: '自动控制',
      followed: '跟上需求的时间', over: '排气超温', mean: '平均效率', seconds: n => `${n} 秒`,
      done: n => `这一天有 ${n}% 的时间，你供上了电网要的电。`, record: '这是你在这里的最好成绩。', best: n => `你在这里的最好成绩是 ${n}%。`,
      note: '数据来自我自己的研究模型，基于 pyCycle，用公开额定参数和通用部件特性，不是真实机型。每一刻都是稳态；需求曲线、拉杆速度和保护动作是游戏规则。第一燃烧室调得很低时，部件特性是外推的。',
      paper: '这类发动机怎么控制，见论文'
    }
  }
  const LEVERS = ['vanes', 'first', 'second'], PART = { vanes: 'vanes', first: 'burner1', second: 'burner2' }
  const KEYS = { q: ['vanes', 1], a: ['vanes', -1], w: ['first', 1], s: ['first', -1], e: ['second', 1], d: ['second', -1] }
  const lever = k => $(k === 'second' ? 'second-lever' : k)
  const say = () => WORDS[lang], held = new Set()
  let place = 'standard', auto = false, helped = false, playing = false, day = Plant.day(place), trace = [], news = '', stage

  function read(query) {
    if (Object.hasOwn(Plant.DATA.places, query.get('place'))) reset(query.get('place'))
  }
  const write = query => { if (place !== 'standard') query.set('place', place) }

  function reset(where) {
    place = where; day = Plant.day(place); trace = []; playing = false; helped = auto; news = 'fact'
  }
  function begin() {
    reset(place); playing = true; news = coach()
    settle(); wake()
    // Bring the engine, the demand and the levers into view together.
    const top = $('engine').getBoundingClientRect().top, bottom = $('playing').getBoundingClientRect().bottom
    if (top < 0 || bottom > innerHeight) scrollBy({ top: Math.min(top - 8, bottom - innerHeight + 8) || top - 8 })
    if (!auto) $('vanes').focus({ preventScroll: true })
  }
  const coach = () => auto ? 'watch' : 'hint'
  function take(lever, value) { // moving a lever by hand takes over from the automatic control
    if (auto) { auto = false; if (playing) news = coach(); settle() }
    day.want = { ...day.want, [lever]: Math.min(Math.max(value, Plant.RANGE[lever][0]), Plant.RANGE[lever][1]) }
    wake()
  }

  // ---- best day per place, kept in this browser only ----
  function best(value) {
    try {
      const all = JSON.parse(localStorage.getItem('reheat-best')) || {}, old = all[place]
      if (value === undefined) return old
      if (!(old >= value)) { all[place] = value; localStorage.setItem('reheat-best', JSON.stringify(all)) }
      return old
    } catch { return undefined }
  }
  function finish() {
    playing = false
    const mine = Plant.score(day), theirs = Plant.automatic(place), percent = v => Math.round(v * 100)
    const old = helped ? undefined : best(percent(mine.followed))
    news = ['done', percent(mine.followed), old === undefined ? '' : old >= percent(mine.followed) ? ['best', old] : ['record']]
    stage = [mine, theirs]
    settle()
  }

  // ---- drawing ----
  function build() {
    const { W, wide, H, X, cy, R } = geo, svg = $('engine')
    if (wide) { // from each part down to its lever
      const drop = [[.057, 1 / 6, casing(.057)], [.478, .5, .74], [.658, 5 / 6, .78]]
      for (const [s, to, wall] of drop) add(svg, 'path', { class: 'lead-line', d: `M${X(s)} ${cy + R * wall + 3}V${H - 20}H${W * to}V${H}` })
      for (const id in el.names) el.names[id].remove()
    }
    buildDay()
    render()
  }
  const top = () => geo.wide ? 1.12 : 1.2, tall = () => geo.wide ? 190 : 150
  const chartX = hour => 8 + (geo.W - 16) * hour / 24
  const chartY = power => (tall() - 24) * (1 - power / (top() * Plant.full(place)))
  function buildDay() {
    const svg = $('day'), { W, wide } = geo, chartH = tall(), words = say(), full = Plant.full(place)
    svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${chartH}`); svg.setAttribute('aria-label', words.day)
    const hours = Array.from({ length: 97 }, (_, i) => i / 4), edge = side => hours.map(h => [chartX(h), chartY(Plant.demand(place, h) + side * Plant.BAND * full)])
    add(svg, 'path', { d: `M8 ${chartY(full)}H${W - 8}`, stroke: 'var(--line)' })
    add(svg, 'path', { d: `M8 ${chartY(0)}H${W - 8}`, stroke: 'var(--line)' })
    add(svg, 'path', { d: path(edge(1).concat(edge(-1).reverse())) + 'Z', fill: 'var(--band)' })
    for (const h of wide ? [0, 3, 6, 9, 12, 15, 18, 21, 24] : [0, 6, 12, 18, 24]) {
      add(svg, 'text', { class: 'soft', x: chartX(h), y: chartH - 6, 'text-anchor': h === 0 ? 'start' : h === 24 ? 'end' : 'middle' }, words.hour(h))
    }
    add(svg, 'text', { class: 'soft', x: 8, y: chartY(full) - 6 }, words.full(Math.round(full)))
    add(svg, 'text', { class: 'soft value', x: chartX(14), y: chartY(Plant.demand(place, 14)) + 30, 'text-anchor': 'middle' }, words.demand)
    el.hot = add(svg, 'path', { fill: 'none', stroke: 'var(--hot)', 'stroke-width': 7, opacity: .5 })
    el.trace = add(svg, 'path', { fill: 'none', stroke: 'var(--ink)', 'stroke-width': 2.5, 'stroke-linejoin': 'round' })
    el.clock = add(svg, 'path', { d: `M0 0V${chartH - 24}`, stroke: 'var(--ink)', opacity: .35 })
    el.need = add(svg, 'circle', { r: 5, fill: 'none', stroke: 'var(--soft)', 'stroke-width': 2 })
    el.dot = add(svg, 'circle', { r: wide ? 7 : 6, fill: 'var(--ink)', stroke: 'var(--paper)', 'stroke-width': 2 })
  }

  const put = (id, text) => { if ($(id).textContent !== text) $(id).textContent = text }
  function render() {
    const words = say(), { now, levers, want } = day, hour = day.time / Plant.SECONDS * 24, need = Plant.demand(place, hour)
    paintGas({ t: now.t, ratio: 35 })
    const [shut, open] = Plant.RANGE.vanes
    openVanes((levers.vanes - shut) / (open - shut), levers.vanes ** 2)

    for (const k of LEVERS) lever(k).value = want[k]
    put('o-vanes', Math.round(levers.vanes * 100) + '%')
    put('o-first', Math.round(levers.first) + ' °C')
    put('o-second', levers.second < .005 ? words.off : Math.round(now.t[4] - 273.15) + ' °C')
    for (const k of LEVERS) lever(k).setAttribute('aria-valuetext', $('o-' + k).textContent)

    const gap = Math.round(now.power - need), near = Math.abs(now.power - need) <= Plant.BAND * Plant.full(place), over = now.exhaust - Plant.LIMIT
    put('v-need', Math.round(need) + ' MW'); put('v-clock', `${String(Math.floor(hour) % 24).padStart(2, '0')}:${String(Math.floor(hour % 1 * 60)).padStart(2, '0')}`)
    put('v-power', Math.round(now.power) + ' MW'); put('s-power', near ? words.onTrack : gap < 0 ? words.short(-gap) : words.extra(gap))
    put('v-tat', Math.round(now.exhaust) + ' °C'); put('s-tat', day.tripped ? words.cut : over > 1 ? words.hot(Math.round(over)) : words.limit(Plant.LIMIT))
    put('v-run', (now.efficiency * 100).toFixed(1) + '%')
    put('v-split', (now.share * 100).toFixed(1) + '%')
    $('g-power').classList.toggle('off', !near); $('g-tat').classList.toggle('alarm', over > 1)

    const at = [chartX(hour), chartY(now.power)]
    el.clock.setAttribute('transform', `translate(${at[0]} 0)`)
    el.dot.setAttribute('cx', at[0]); el.dot.setAttribute('cy', at[1])
    el.need.setAttribute('cx', at[0]); el.need.setAttribute('cy', chartY(need))
    const pts = trace.map(([h, p]) => [chartX(h), chartY(p)])
    el.trace.setAttribute('d', pts.length ? path(playing ? [...pts, at] : pts) : '')
    el.hot.setAttribute('d', trace.map(([, , hot], i) => i && hot ? path([pts[i - 1], pts[i]]) : '').join(''))
  }

  function settle() {
    const words = say(), full = Math.round(Plant.full(place)), base = Plant.full('standard')
    for (const b of $('places').children) {
      const [name, sub] = words.place[b.value]
      b.replaceChildren(name, Object.assign(document.createElement('small'), { textContent: sub }))
      b.setAttribute('aria-pressed', b.value === place)
    }
    $('places').setAttribute('aria-label', words.places)
    $('auto').checked = auto
    $('start').textContent = words[playing || day.done ? 'again' : 'start']
    put('s-split', words.design((Plant.at('standard', Plant.autopilot('standard', base)).share * 100).toFixed(1)))
    $('news').textContent = news === 'fact' ? words.fact[place](full, Math.round(Math.abs(full / base - 1) * 100))
      : Array.isArray(news) ? words[news[0]](news[1]) + (news[2] ? (lang === 'en' ? ' ' : '') + (news[2][1] ? words[news[2][0]](news[2][1]) : words[news[2][0]]) : '')
        : news ? words[news] : ''
    $('result').hidden = !day.done
    if (day.done) {
      const cells = s => [Math.round(s.followed * 100) + '%', words.seconds(Math.round(s.over)), (s.efficiency * 100).toFixed(1) + '%']
      $('result').replaceChildren(...[['', words.followed, words.over, words.mean], [helped ? words.helped : words.yours, ...cells(stage[0])], [words.machine, ...cells(stage[1])]]
        .map((row, i) => {
          const tr = document.createElement('tr')
          tr.append(...row.map((text, j) => Object.assign(document.createElement(i && j ? 'td' : 'th'), { textContent: text, scope: i ? 'row' : 'col' })))
          return tr
        }))
    }
  }

  function tick(dt) {
    const s = dt / 1000
    for (const key of held) { const [k, way] = KEYS[key], [lo, hi] = Plant.RANGE[k]; take(k, day.want[k] + way * (hi - lo) * s / 4) }
    if (auto) day.want = playing ? Plant.ask(day) : Plant.autopilot(place, Plant.demand(place, day.time / Plant.SECONDS * 24))
    if (playing) {
      const trips = day.trips
      Plant.step(day, s)
      if (day.trips > trips) { news = 'tripped'; settle() } else if (news === 'tripped' && !day.tripped && day.levers.second > .1) { news = coach(); settle() }
      const hour = day.time / Plant.SECONDS * 24
      if (!trace.length || hour - trace[trace.length - 1][0] > .06 || day.done) trace.push([hour, day.now.power, day.now.exhaust > Plant.LIMIT + 1])
      if (day.done) finish()
    } else Plant.move(day, s)
    render()
    return playing || held.size > 0 || LEVERS.some(k => day.levers[k] !== day.want[k])
  }

  // ---- input ----
  for (const k of LEVERS) {
    const [lo, hi] = Plant.RANGE[k]
    Object.assign(lever(k), { min: lo, max: hi, step: (hi - lo) / 200 })
    lever(k).addEventListener('input', e => take(k, +e.target.value))
    for (const on of ['focus', 'pointerenter']) lever(k).addEventListener(on, () => pointAt(PART[k]))
    for (const off of ['blur', 'pointerleave']) lever(k).addEventListener(off, () => { const here = LEVERS.find(l => lever(l) === document.activeElement); pointAt(here ? PART[here] : null) })
  }
  for (const name in Plant.DATA.places) $('places').append(Object.assign(document.createElement('button'), { type: 'button', value: name }))
  $('places').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { reset(b.value); buildDay(); settle(); remember(); wake() } })
  $('start').addEventListener('click', begin)
  $('auto').addEventListener('change', e => { auto = e.target.checked; helped ||= auto; if (playing) news = coach(); settle(); wake() })
  $('levers').addEventListener('submit', e => e.preventDefault())
  $('stage').addEventListener('keydown', e => {
    const key = e.key.toLowerCase()
    if (mode !== 'run' || !Object.hasOwn(KEYS, key) || e.ctrlKey || e.metaKey || e.altKey) return
    e.preventDefault(); held.add(key); wake()
  })
  for (const [node, on] of [[document, 'keyup'], [window, 'blur']]) node.addEventListener(on, e => { if (e.key) held.delete(e.key.toLowerCase()); else held.clear() })

  reset(place)
  return { WORDS, spots: () => [], read, write, build, settle, tick }
})()
