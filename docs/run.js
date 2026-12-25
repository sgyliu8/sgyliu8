/* Run it: three levers, one day on the grid in 90 seconds. */
'use strict'
MODES.run = (() => {
  const WORDS = {
    en: {
      name: 'Run it',
      lead: 'Three levers, one day in 90 seconds. Keep the power inside the grey band and the exhaust under its limit.',
      who: 'Who works the levers', me: 'By hand', hint: 'Hints', auto: 'Auto',
      start: 'Start', pause: 'Pause', on: 'Go on', again: 'Another day', restart: 'Restart', space: 'Space', pull: 'Drag up or down', places: 'Where the engine runs',
      vanes: 'Inlet vanes', first: 'First burner', second: 'Second burner', off: 'off',
      power: 'Power', exhaust: 'Exhaust', followed: 'Time on target', eff: 'Efficiency', split: 'HP turbine share',
      onTrack: 'on target', short: n => `${n} MW short`, extra: n => `${n} MW too much`, limit: n => `limit ${n} °C`, hot: n => `${n} °C over the limit`, cut: 'protection acted', design: n => `design ${n}%`,
      day: 'Power through the day against what the grid needs', demand: 'Grid demand', full: n => `Full load ${n} MW`, hour: h => `${h}:00`,
      place: { standard: ['Standard day', '15 °C'], cold: ['Cold snap', '−20 °C'], desert: ['Desert', '40 °C'], lapaz: ['La Paz', '3650 m'] },
      fact: {
        standard: mw => `Standard day at sea level: the engine makes ${mw} MW at full load.`,
        cold: (mw, d) => `Cold air is dense. The same engine makes ${mw} MW, ${d}% more than on a standard day.`,
        desert: (mw, d) => `Hot air is thin, and the exhaust reaches its limit first. The same engine makes ${mw} MW, ${d}% less.`,
        lapaz: (mw, d) => `At 3650 m the air pressure is 30% lower. The same engine makes ${mw} MW, ${d}% less.`
      },
      tryit: 'Try the levers first if you like.',
      tipMe: 'Closing the vanes makes the exhaust hotter. Turn the second burner down with them.',
      tipHint: 'Keep every knob inside its blue ring. The ring that is furthest off comes first.',
      tipAuto: 'Vanes first, while the second burner holds the exhaust at its limit. Move a lever to take over.',
      tripped: 'Exhaust too hot: the protection put out the second burner. Let it cool, then bring it back.',
      paused: 'Paused. The levers still work, so take your time.',
      yours: { me: 'You', hint: 'You, with hints', auto: 'You, with automatic control' }, machine: 'Automatic control',
      time: 'Time on target', over: 'Exhaust over limit', mean: 'Mean efficiency', seconds: n => `${n} s`,
      done: n => `You kept the grid supplied ${n}% of the day.`, record: 'Your best day here so far.', best: n => `Your best here is ${n}%.`, dare: 'Now try it without the hints.', replay: 'Move along the curve to see the day again. The rings show what automatic control would have done.',
      note: 'Results of my own research model, built on pyCycle with public ratings and generic component maps. Not a real engine. Every moment is a steady state; the demand curve, the lever speeds and the protection (15 °C over the limit for 2 seconds) are rules of this game. With the first burner turned far down, the model extrapolates its component maps.',
      paper: 'The paper on controlling this kind of engine'
    },
    zh: {
      name: '开机',
      lead: '三根拉杆，90 秒过完一天。让功率留在灰色带子里，排气不要超过上限。',
      who: '谁来操作', me: '手动', hint: '带提示', auto: '自动',
      start: '开始这一天', pause: '暂停', on: '继续', again: '再来一天', restart: '重来', space: '空格', pull: '上下拖动', places: '发动机在哪里运行',
      vanes: '进气导叶', first: '第一燃烧室', second: '第二燃烧室', off: '熄火',
      power: '功率', exhaust: '排气温度', followed: '跟上需求', eff: '效率', split: '高压涡轮分担',
      onTrack: '跟上了', short: n => `还差 ${n} MW`, extra: n => `多了 ${n} MW`, limit: n => `上限 ${n} °C`, hot: n => `超过上限 ${n} °C`, cut: '保护动作', design: n => `设计值 ${n}%`,
      day: '一天里的功率和电网需求', demand: '电网需求', full: n => `满负荷 ${n} MW`, hour: h => `${h} 时`,
      place: { standard: ['标准日', '15 °C'], cold: ['寒潮', '−20 °C'], desert: ['沙漠', '40 °C'], lapaz: ['拉巴斯', '3650 米'] },
      fact: {
        standard: mw => `海平面的标准日，满负荷发 ${mw} MW。`,
        cold: (mw, d) => `冷空气更密。同一台机器能发 ${mw} MW，比标准日多 ${d}%。`,
        desert: (mw, d) => `热空气稀薄，排气温度又先到上限。同一台机器只能发 ${mw} MW，少了 ${d}%。`,
        lapaz: (mw, d) => `海拔 3650 米，气压低三成。同一台机器只能发 ${mw} MW，少了 ${d}%。`
      },
      tryit: '可以先随便试试拉杆。',
      tipMe: '关小导叶，排气会变热。要同时把第二燃烧室调低。',
      tipHint: '让每个圆钮都留在蓝圈里。先追离得最远的那个圈。',
      tipAuto: '先关小导叶，同时用第二燃烧室把排气压在上限。拖动拉杆就由你接管。',
      tripped: '排气太热，保护系统熄灭了第二燃烧室。等温度降下来，再推回去。',
      paused: '已暂停。拉杆还能动，慢慢来。',
      yours: { me: '你', hint: '你（带提示）', auto: '你（用过自动控制）' }, machine: '自动控制',
      time: '跟上需求的时间', over: '排气超温', mean: '平均效率', seconds: n => `${n} 秒`,
      done: n => `这一天有 ${n}% 的时间，你供上了电网要的电。`, record: '这是你在这里的最好成绩。', best: n => `你在这里的最好成绩是 ${n}%。`, dare: '敢不敢关掉提示再来一次？', replay: '沿着曲线移动，可以回看这一天。蓝圈是自动控制在那一刻的做法。',
      note: '数据来自我自己的研究模型，基于 pyCycle，用公开额定参数和通用部件特性，不是真实机型。每一刻都是稳态；需求曲线、拉杆速度和保护动作（超过上限 15 °C 满 2 秒）是游戏规则。第一燃烧室调得很低时，部件特性是外推的。',
      paper: '这类发动机怎么控制，见论文'
    }
  }
  const LEVERS = ['vanes', 'first', 'second'], PART = { vanes: 'vanes', first: 'burner1', second: 'burner2' }
  const KEYS = { q: ['vanes', 1], a: ['vanes', -1], w: ['first', 1], s: ['first', -1], e: ['second', 1], d: ['second', -1] }
  const lever = k => $(k === 'second' ? 'second-lever' : k)
  const HELP = ['me', 'hint', 'auto'], TIP = { me: 'tipMe', hint: 'tipHint', auto: 'tipAuto' }
  const say = () => WORDS[lang], held = new Set()
  // stage: ready, playing, paused or done. look: the moment shown when a finished day is replayed.
  let place = 'standard', who = 'hint', helped, stage, day, trace, news, said, scores, look

  function read(query) {
    if (Object.hasOwn(Plant.DATA.places, query.get('place'))) reset(query.get('place'))
  }
  const write = query => { if (place !== 'standard') query.set('place', place) }

  function reset(where) {
    place = where; day = Plant.day(place); trace = []; stage = 'ready'; helped = who; news = place === 'standard' ? ['fact', 'tryit'] : ['fact']; said = []; look = null
  }
  function begin() {
    reset(place); stage = 'playing'; news = [TIP[who]]; Stage.view?.home()
    settle(); wake()
    // Bring the engine, the demand and the levers into view together, below the buttons.
    const top = $('news').getBoundingClientRect().top - $('acting').offsetHeight - 8, spill = $('playing').getBoundingClientRect().bottom + 8 - innerHeight
    if (top < 0 || spill > 0) scrollBy({ top: Math.min(top, spill), behavior: still.matches ? 'auto' : 'smooth' })
    if (who !== 'auto') $('vanes').focus({ preventScroll: true })
  }
  function pause() {
    stage = stage === 'playing' ? 'paused' : 'playing'
    news = [stage === 'paused' ? 'paused' : TIP[who]]
    settle(); wake()
  }
  const main = () => stage === 'playing' || stage === 'paused' ? pause() : begin()
  function operate(next) {
    who = next
    if (stage === 'ready') helped = who
    else if (stage !== 'done' && HELP.indexOf(who) > HELP.indexOf(helped)) helped = who
    if (stage === 'playing') news = [TIP[who]]
    settle(); wake()
  }
  function take(k, value) { // moving a lever by hand takes over from the automatic control
    if (stage === 'done') return
    if (who === 'auto') operate('hint')
    const [lo, hi] = Plant.RANGE[k]
    day.want = { ...day.want, [k]: Math.min(Math.max(value, lo), hi) }
    wake()
  }

  // ---- best day per place without help, kept in this browser only ----
  function best(value) {
    try {
      const all = JSON.parse(localStorage.getItem('reheat-best')) || {}, old = all[place]
      if (!(old >= value)) { all[place] = value; localStorage.setItem('reheat-best', JSON.stringify(all)) }
      return old
    } catch { return undefined }
  }
  function finish() {
    stage = 'done'
    const mine = Plant.score(day), percent = Math.round(mine.followed * 100)
    scores = [mine, Plant.automatic(place)]
    news = ['fact']; said = ['done', percent]
    if (helped === 'me') { const old = best(percent); if (old !== undefined) said.push(...old >= percent ? ['best', old] : ['record']) }
    if (helped === 'hint' && percent >= 80) said.push('dare')
    said.push('replay')
    const here = $('levers').contains(document.activeElement)
    held.clear(); settle()
    if (here) $('day').focus({ preventScroll: true })
    $('outcome').scrollIntoView({ block: 'nearest', behavior: still.matches ? 'auto' : 'smooth' })
  }

  // ---- drawing ----
  function build() {
    const { wide, H, X, W, cy, R } = geo, svg = $('engine')
    if (wide) { // from each part down to its lever
      const drop = [[.057, 1 / 6, casing(.057)], [.478, .5, .74], [.658, 5 / 6, .78]]
      for (const [s, to, wall] of drop) add(svg, 'path', { class: 'lead-line', d: `M${X(s)} ${cy + R * wall + 3}V${H - 20}H${W * to}V${H}` })
      for (const id in el.names) el.names[id].remove()
    }
    for (const k of LEVERS) { // with a mouse the parts themselves can be pulled up and down
      const [from, to] = SPANS[PART[k]], grip = add(svg, 'rect', { class: 'grip', x: X(from), y: 4, width: X(to) - X(from), height: cy * 2 - 8 })
      add(grip, 'title', {}, say().pull)
      let start = null
      grip.addEventListener('pointerenter', () => pointAt(PART[k]))
      grip.addEventListener('pointerleave', () => { if (!start) pointAt(null) })
      grip.addEventListener('pointerdown', e => {
        if (e.pointerType === 'touch' || stage === 'done') return
        e.preventDefault(); grip.setPointerCapture(e.pointerId); start = [e.clientY, day.want[k]]
      })
      grip.addEventListener('pointermove', e => { if (start) take(k, start[1] + (start[0] - e.clientY) / 160 * (Plant.RANGE[k][1] - Plant.RANGE[k][0])) })
      for (const end of ['pointerup', 'pointercancel']) grip.addEventListener(end, () => { start = null })
    }
    buildDay()
    render()
  }
  const above = () => geo.wide ? 1.14 : 1.24, tall = () => geo.wide ? 176 : 132
  const chartX = hour => 8 + (geo.W - 16) * hour / 24
  const chartY = power => (tall() - 24) * (1 - power / (above() * Plant.full(place)))
  function buildDay() {
    const svg = $('day'), { W, wide } = geo, chartH = tall(), words = say(), full = Plant.full(place)
    svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${chartH}`)
    const hours = Array.from({ length: 97 }, (_, i) => i / 4), edge = side => hours.map(h => [chartX(h), chartY(Plant.demand(place, h) + side * Plant.BAND * full)])
    add(svg, 'path', { d: `M8 ${chartY(full)}H${W - 8}`, stroke: 'var(--line)' })
    add(svg, 'path', { d: `M8 ${chartY(0)}H${W - 8}`, stroke: 'var(--line)' })
    add(svg, 'path', { d: path(edge(1).concat(edge(-1).reverse())) + 'Z', fill: 'var(--band)' })
    for (const h of wide ? [0, 3, 6, 9, 12, 15, 18, 21, 24] : [0, 6, 12, 18, 24]) {
      add(svg, 'text', { class: 'soft', x: chartX(h), y: chartH - 6, 'text-anchor': h === 0 ? 'start' : h === 24 ? 'end' : 'middle' }, words.hour(h))
    }
    add(svg, 'text', { class: 'soft', x: W - 8, y: chartY(full) - 6, 'text-anchor': 'end' }, words.full(Math.round(full)))
    add(svg, 'text', { class: 'soft value', x: chartX(14), y: chartY(Plant.demand(place, 14)) + (wide ? 28 : 24), 'text-anchor': 'middle' }, words.demand)
    el.hot = add(svg, 'path', { fill: 'none', stroke: 'var(--hot)', 'stroke-width': 7, opacity: .5 })
    el.trace = add(svg, 'path', { fill: 'none', stroke: 'var(--ink)', 'stroke-width': 2.5, 'stroke-linejoin': 'round' })
    el.clock = add(svg, 'path', { d: `M0 ${chartY(full) - 2}V${chartH - 24}`, stroke: 'var(--ink)', opacity: .35 })
    el.time = add(svg, 'text', { y: chartY(full) - 6, class: 'value' })
    el.need = add(svg, 'circle', { r: 5, fill: 'none', stroke: 'var(--soft)', 'stroke-width': 2 })
    el.dot = add(svg, 'circle', { r: wide ? 7 : 6, fill: 'var(--ink)', stroke: 'var(--paper)', 'stroke-width': 2 })
  }

  const clock = hour => ((hour += 1e-6), `${String(Math.floor(hour)).padStart(2, '0')}:${String(Math.floor(hour % 1 * 60)).padStart(2, '0')}`)
  const TAT = [400, 720] // scale of the exhaust gauge, °C
  // What is on the instruments: the present, or a moment of the finished day.
  function moment() {
    if (stage === 'done' && look !== null) {
      const [hour, , , levers] = trace[look]
      return { hour, levers, want: levers, now: Plant.at(place, levers), marks: Plant.autopilot(place, Plant.demand(place, hour)) }
    }
    return { hour: day.time / Plant.SECONDS * 24, levers: day.levers, want: day.want, now: day.now, marks: who === 'hint' && stage !== 'done' ? Plant.hint(day) : null }
  }
  function render() {
    const words = say(), { hour, levers, want, now, marks } = moment(), full = Plant.full(place), need = Plant.demand(place, hour)
    paintGas({ t: now.t, ratio: 35 })
    const [shut, open] = Plant.RANGE.vanes
    openVanes((levers.vanes - shut) / (open - shut), levers.vanes ** 2)

    put('o-vanes', Math.round(levers.vanes * 100) + '%')
    put('o-first', Math.round(levers.first) + ' °C')
    put('o-second', levers.second < .005 ? words.off : Math.round(now.t[4] - 273.15) + ' °C')
    for (const k of LEVERS) {
      const [lo, hi] = Plant.RANGE[k], aim = $('aim-' + k)
      lever(k).value = want[k]; lever(k).style.setProperty('--at', (want[k] - lo) / (hi - lo)); lever(k).setAttribute('aria-valuetext', $('o-' + k).textContent)
      aim.hidden = !marks
      if (marks) {
        const off = (marks[k] - want[k]) / (hi - lo)
        aim.style.setProperty('--at', (marks[k] - lo) / (hi - lo)); aim.classList.toggle('met', Math.abs(off) < .035)
      }
    }

    const gap = Math.round(now.power - need), near = Math.abs(now.power - need) <= Plant.BAND * full, over = now.exhaust - Plant.LIMIT, part = v => Math.min(Math.max(v, 0), 1) * 100 + '%'
    put('v-power', Math.round(now.power) + ' MW'); put('s-power', near ? words.onTrack : gap < 0 ? words.short(-gap) : words.extra(gap))
    put('v-tat', Math.round(now.exhaust) + ' °C'); put('s-tat', day.tripped && stage !== 'done' ? words.cut : over > 1 ? words.hot(Math.round(over)) : words.limit(Plant.LIMIT))
    $('g-power').classList.toggle('off', !near); $('g-tat').classList.toggle('alarm', over > 1)
    $('g-power').style.cssText = `--now:${part(now.power / full / 1.05)};--from:${part((need / full - Plant.BAND) / 1.05)};--width:${2 * Plant.BAND / 1.05 * 100}%`
    $('g-tat').style.cssText = `--now:${part((now.exhaust - TAT[0]) / (TAT[1] - TAT[0]))};--limit:${part((Plant.LIMIT - TAT[0]) / (TAT[1] - TAT[0]))};--tint:${colour(now.exhaust)}`
    put('v-followed', day.time ? Math.round(day.followed / day.time * 100) + '%' : '–')
    put('v-run', (now.efficiency * 100).toFixed(1) + '%')
    put('v-split', (now.share * 100).toFixed(1) + '%')

    const at = [chartX(hour), chartY(now.power)]
    el.clock.setAttribute('transform', `translate(${at[0]} 0)`)
    el.time.textContent = clock(hour); el.time.setAttribute('x', Math.min(Math.max(at[0], 8), geo.W - (geo.wide ? 170 : 160))); el.time.setAttribute('text-anchor', at[0] < 40 ? 'start' : 'middle')
    el.dot.setAttribute('cx', at[0]); el.dot.setAttribute('cy', at[1])
    el.need.setAttribute('cx', at[0]); el.need.setAttribute('cy', chartY(need))
    const pts = trace.map(([h, p]) => [chartX(h), chartY(p)])
    el.trace.setAttribute('d', pts.length ? path(stage === 'done' ? pts : [...pts, at]) : '')
    el.hot.setAttribute('d', trace.map(([, , hot], i) => i && hot ? path([pts[i - 1], pts[i]]) : '').join(''))
    if (stage === 'done') { $('day').setAttribute('aria-valuenow', look ?? trace.length - 1); $('day').setAttribute('aria-valuetext', `${clock(hour)}, ${$('v-power').textContent}, ${$('v-tat').textContent}`) }
  }

  function settle() {
    const words = say(), full = Math.round(Plant.full(place)), base = Plant.full('standard')
    for (const b of $('places').children) {
      const [name, sub] = words.place[b.value]
      b.replaceChildren(name, Object.assign(document.createElement('small'), { textContent: sub }))
      b.setAttribute('aria-pressed', b.value === place)
    }
    $('places').setAttribute('aria-label', words.places)
    for (const b of $('who').children) { b.textContent = words[b.value]; b.setAttribute('aria-pressed', b.value === who) }
    $('who').setAttribute('aria-label', words.who)
    const moving = stage === 'playing' || stage === 'paused'
    $('start').replaceChildren(words[{ ready: 'start', playing: 'pause', paused: 'on', done: 'again' }[stage]])
    if (moving) $('start').append(Object.assign(document.createElement('kbd'), { textContent: words.space }))
    $('playing').classList.toggle('live', stage === 'playing')
    for (const k of LEVERS) lever(k).disabled = stage === 'done'
    $('restart').textContent = words.restart; $('restart').hidden = !moving
    put('s-split', words.design((Plant.at('standard', Plant.autopilot('standard', base)).share * 100).toFixed(1)))
    const tell = items => { // a name of a sentence, followed by its number if it takes one
      const parts = items.map((item, i) => typeof item === 'number' ? '' : item === 'fact' ? words.fact[place](full, Math.round(Math.abs(full / base - 1) * 100)) : typeof words[item] === 'function' ? words[item](items[i + 1]) : words[item])
      return parts.filter(Boolean).join(lang === 'en' ? ' ' : '')
    }
    put('news', tell(news)); put('said', tell(said))
    const done = stage === 'done', svg = $('day')
    svg.classList.toggle('replay', done); svg.setAttribute('aria-label', words.day)
    for (const [k, v] of [['role', 'slider'], ['tabindex', 0], ['aria-valuemin', 0], ['aria-valuemax', trace.length - 1]]) done ? svg.setAttribute(k, v) : k === 'role' ? svg.setAttribute(k, 'img') : svg.removeAttribute(k)
    if (!done) for (const k of ['aria-valuenow', 'aria-valuetext']) svg.removeAttribute(k)
    $('result').hidden = !done
    if (done) {
      const cells = s => [Math.round(s.followed * 100) + '%', words.seconds(Math.round(s.over)), (s.efficiency * 100).toFixed(1) + '%']
      $('result').replaceChildren(...[['', words.time, words.over, words.mean], [words.yours[helped], ...cells(scores[0])], [words.machine, ...cells(scores[1])]]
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
    if (who === 'auto' && stage !== 'done') day.want = stage === 'playing' ? Plant.ask(day) : Plant.autopilot(place, Plant.demand(place, day.time / Plant.SECONDS * 24))
    if (stage === 'playing') {
      const trips = day.trips
      Plant.step(day, s)
      if (day.trips > trips) { news = ['tripped']; settle() } else if (news[0] === 'tripped' && !day.tripped && day.levers.second > .1) { news = [TIP[who]]; settle() }
      const hour = day.time / Plant.SECONDS * 24
      if (!trace.length || hour - trace[trace.length - 1][0] > .06 || day.done) trace.push([hour, day.now.power, day.now.exhaust > Plant.LIMIT + 1, { ...day.levers }])
      if (day.done) finish()
    } else if (stage !== 'done') Plant.move(day, s)
    render()
    return stage === 'playing' || held.size > 0 || (stage !== 'done' && LEVERS.some(k => day.levers[k] !== day.want[k]))
  }

  // ---- input ----
  for (const k of LEVERS) {
    const [lo, hi] = Plant.RANGE[k]
    Object.assign(lever(k), { min: lo, max: hi, step: (hi - lo) / 200 })
    lever(k).addEventListener('input', e => take(k, +e.target.value))
    for (const on of ['focus', 'pointerenter']) lever(k).addEventListener(on, () => pointAt(PART[k]))
    for (const off of ['blur', 'pointerleave']) lever(k).addEventListener(off, () => { const here = LEVERS.find(l => lever(l) === document.activeElement); pointAt(here ? PART[here] : null) })
  }
  const button = value => Object.assign(document.createElement('button'), { type: 'button', value })
  $('places').append(...Object.keys(Plant.DATA.places).map(button))
  $('who').append(...HELP.map(button))
  $('places').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { reset(b.value); buildDay(); settle(); remember(); wake() } })
  $('who').addEventListener('click', e => { const b = e.target.closest('button'); if (b) operate(b.value) })
  $('start').addEventListener('click', main)
  $('restart').addEventListener('click', begin)
  $('levers').addEventListener('submit', e => e.preventDefault())
  $('day').addEventListener('keydown', e => {
    if (stage !== 'done' || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return
    e.preventDefault()
    const last = trace.length - 1, from = look ?? last
    look = Math.min(Math.max({ ArrowLeft: from - 4, ArrowRight: from + 4, Home: 0, End: last }[e.key], 0), last); wake()
  })
  document.addEventListener('keydown', e => { // during a day the keys work wherever the focus is
    const moving = stage === 'playing' || stage === 'paused', key = e.key.toLowerCase()
    if (mode !== 'run' || stage === 'done' || e.ctrlKey || e.metaKey || e.altKey || !(moving || $('stage').contains(e.target))) return
    if (key === ' ' && moving && !e.target.closest('button, a')) { e.preventDefault(); if (!e.repeat) pause() }
    if (Object.hasOwn(KEYS, key)) { e.preventDefault(); held.add(key); wake() }
  })
  for (const [node, on] of [[document, 'keyup'], [window, 'blur']]) node.addEventListener(on, e => { if (e.key) held.delete(e.key.toLowerCase()); else held.clear() })
  for (const on of ['pointermove', 'pointerdown']) $('day').addEventListener(on, e => {
    if (stage !== 'done' || (e.pointerType === 'touch' && on === 'pointermove' && !e.buttons)) return
    const box = $('day').getBoundingClientRect(), hour = ((e.clientX - box.left) * geo.W / box.width - 8) / (geo.W - 16) * 24
    look = trace.reduce((near, row, i) => Math.abs(row[0] - hour) < Math.abs(trace[near][0] - hour) ? i : near, 0); wake()
  })

  reset(place)
  return { WORDS, touch(s) { const k = LEVERS.find(l => s >= SPANS[PART[l]][0] - .02 && s <= SPANS[PART[l]][1] + .02); if (k) { lever(k).focus(); pointAt(PART[k]) } }, spots: () => [], read, write, build, settle, tick }
})()
