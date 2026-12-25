/* Find the fault: open as few gauges as possible, rule faults out, then answer. */
'use strict'
MODES.find = (() => {
  const WORDS = {
    en: {
      name: 'Find the fault',
      lead: 'One part of this engine may have worn, or nothing is wrong. Open a gauge: every band that the line misses is ruled out.',
      engine: (n, of) => `Engine ${n} of ${of}`, versus: (you, it) => `You ${you}, algorithm ${it}`, load: n => `${n}% load, power and vanes held`,
      open: 'Open', fits: 'Fits', out: 'Ruled out', confirm: 'Confirm', next: 'Next engine', result: 'See the result', again: 'Five more engines',
      legend: 'The line is the reading of this engine. A band is where a fault puts it: most often in the dark part, sometimes in the light part.',
      fault: { compressor: ['C', 'Compressor fouling'], hp: ['H', 'HP turbine erosion'], lp: ['L', 'LP turbine loss'], none: ['N', 'Nothing wrong'] },
      sensor: { cdp: 'Compressor exit pressure', cdt: 'Compressor exit temperature', tat: 'Exhaust temperature', fuel: 'Second burner fuel', sevT: 'Second burner inlet temperature', sevP: 'Second burner inlet pressure', flow: 'Air flow' },
      sent: 'These five were sent to you.', today: 'Today’s five engines, the same for everyone.', begin: 'Open any gauge, or choose a fault to see its bands.',
      left: (n, now, then) => n === 1 ? `Only one is left. Worth ${now}.` : now === then ? `${n} are still possible. A right answer is worth ${now}.` : `${n} are still possible. Answer now for ${now}, or open another gauge and play for ${then}.`,
      right: (is, p) => `Right, ${is}. +${p}.`, wrong: is => `No, ${is}.`,
      is: { compressor: 'it is compressor fouling', hp: 'it is HP turbine erosion', lp: 'it is LP turbine loss', none: 'nothing is wrong' },
      why: {
        compressor: 'Dirty blades pass less air and heat it more: pressure falls while the air leaving the compressor gets hotter.',
        hp: 'A worn turbine lets more gas through, so pressure falls. The compressor then works less, and its air gets cooler.',
        lp: 'The compressor does not notice. Holding the power takes more fuel, and the exhaust gets hotter.',
        none: 'Every reading is within its normal error. Opening up this engine would cost money for nothing.'
      },
      missed: i => `Gauge ${i} tells these two apart best.`, ignored: i => `Gauge ${i} had already ruled your answer out.`, luck: 'Your gauges allowed both. Bad luck this time.',
      rival: (list, p) => `The algorithm opened ${list.length > 1 ? 'gauges' : 'gauge'} ${list.join(' and ')}${p ? ` and got ${p}` : ' and was wrong'}.`,
      win: (a, b) => `You beat the algorithm, ${a} to ${b}.`, draw: a => `A draw with the algorithm, ${a} all.`, lose: (a, b) => `The algorithm wins, ${b} to ${a}.`,
      record: 'Your best round so far.', best: n => `Your best round is ${n}.`,
      tip: 'A good start is gauge 2: it splits fouling from erosion. Gauge 4 then finds the LP turbine.',
      table: ['Engine', 'Fault', 'You', 'Algorithm'], cell: (p, n) => `${p}, ${n} ${n > 1 ? 'gauges' : 'gauge'}`, said: f => `0, said ${f}`, sum: 'Total',
      share: 'Copy a link to these five', copied: 'Link copied', bar: 'The link is in the address bar',
      note: 'Fault sizes and gauge errors come from my own research model, built on pyCycle with generic component maps. Synthetic faults, not data from a real engine. The algorithm weighs every fault against the readings and opens another gauge only while that pays.',
      paper: 'A paper I co-wrote on diagnosis (2020), which uses a different method'
    },
    zh: {
      name: '找故障',
      lead: '这台机器可能有一个部件磨损了，也可能没坏。点开一块表：竖线碰不到的带子，就排除。',
      engine: (n, of) => `第 ${n} 台，共 ${of} 台`, versus: (you, it) => `你 ${you} 分，算法 ${it} 分`, load: n => `${n}% 负荷，功率和导叶不变`,
      open: '打开', fits: '说得通', out: '已排除', confirm: '确认', next: '下一台', result: '看成绩', again: '再来五台',
      legend: '竖线是这台机器的读数。带子是某个故障会让读数落在哪里：深色处最常见，浅色处少见但可能。',
      fault: { compressor: ['压', '压气机积垢'], hp: ['高', '高压涡轮磨损'], lp: ['低', '低压涡轮老化'], none: ['好', '没坏'] },
      sensor: { cdp: '压气机出口压力', cdt: '压气机出口温度', tat: '排气温度', fuel: '第二燃烧室燃料', sevT: '第二燃烧室进口温度', sevP: '第二燃烧室进口压力', flow: '进气流量' },
      sent: '这五台是别人发给你的。', today: '今天的五台，人人都一样。', begin: '点开一块表，或先选一个故障，看它的带子。',
      left: (n, now, then) => n === 1 ? `只剩一种可能。答对得 ${now} 分。` : now === then ? `还剩 ${n} 种可能。答对得 ${now} 分。` : `还剩 ${n} 种可能。现在答对 ${now} 分，再看一块 ${then} 分。`,
      right: (is, p) => `对，${is}。+${p} 分。`, wrong: is => `不对，${is}。`,
      is: { compressor: '是压气机积垢', hp: '是高压涡轮磨损', lp: '是低压涡轮老化', none: '它没坏' },
      why: {
        compressor: '叶片脏了，吸进的空气变少，压缩也更费力：压力下降，压气机出口反而更热。',
        hp: '涡轮磨损后更容易让燃气通过，压力下降。压气机压得少了，出口温度也跟着下降。',
        lp: '压气机毫无察觉。要保住功率就得多烧燃料，排气也更热。',
        none: '每块表都在正常误差以内。把它拆开检修，就是白花钱。'
      },
      missed: i => `最能分清这两种的是 ${i} 号表。`, ignored: i => `${i} 号表其实已经排除了你的答案。`, luck: '你看的表两种都说得通，这次运气不好。',
      rival: (list, p) => `算法看了 ${list.join('、')} 号表，${p ? `得 ${p} 分` : '也会猜错'}。`,
      win: (a, b) => `你赢了算法，${a} 比 ${b}。`, draw: a => `和算法打平，${a} 比 ${a}。`, lose: (a, b) => `算法赢了，${b} 比 ${a}。`,
      record: '这是你的最好成绩。', best: n => `你的最好成绩是 ${n} 分。`,
      tip: '先看 2 号表是个好开头：它能分开积垢和磨损。再看 4 号表，就能查出低压涡轮。',
      table: ['', '实际', '你', '算法'], cell: (p, n) => `${p} 分，${n} 块表`, said: f => `0 分，答了“${f}”`, sum: '合计',
      share: '复制这五台的链接', copied: '链接已复制', bar: '链接就在地址栏里',
      note: '故障大小和仪表误差来自我自己的研究模型，基于 pyCycle，用通用部件特性。这些是模拟的故障，不是真实机组的数据。算法会按读数给每种故障算可能性，再看一块表划算时才继续看。',
      paper: '我参与的故障诊断论文（2020），方法与这里不同'
    }
  }
  const UNITS = { cdp: ['bar', 2], cdt: ['°C', 1], tat: ['°C', 1], fuel: ['kg/s', 2], sevT: ['°C', 1], sevP: ['bar', 2], flow: ['kg/s', 1] }
  // Where each gauge sits: position along the engine, above or below it, and how far out in the 3D model.
  const PINS = { cdp: [.417, -1, 1.25], cdt: [.417, 1, 1.25], tat: [.95, -1, 1.85], fuel: [.695, -1, 1.8], sevT: [.603, 1, 1.75], sevP: [.603, -1, 1.75], flow: [.02, -1, 1.85] }
  const SPREAD = [-8.2, 11.8], ROUNDS = 5, { SENSORS, CASES, FAULTS } = Plant
  const say = () => WORDS[lang], left = z => Math.min(Math.max((z - SPREAD[0]) / (SPREAD[1] - SPREAD[0]) * 100, 0), 100)
  // stage: play, answered or summary. opened: gauges in the order they were opened.
  // linked: false, 'sent' when a link names the engines, 'today' for the daily five.
  let seed, linked = false, dice, stage, card, trouble, opened, choice, over = null, chosenAt = 0, shared, note, gas, pins = {}

  function game(number, from = false) {
    seed = number || 1 + Math.floor(Math.random() * 999999); linked = from
    dice = Plant.dice(seed); card = []; trouble = null; shared = 'share'; note = ''; next()
  }
  function next() {
    trouble = Plant.trouble(dice, trouble?.fault); opened = []; choice = over = null; stage = 'play'
    gas = Plant.at('standard', Plant.autopilot('standard', Plant.DATA.faults.cases[trouble.load].load * Plant.full('standard')))
  }
  function read(query) {
    const asked = query.get('game'), n = Number(asked)
    if (asked === 'today') game(Plant.today(new Date()), 'today')
    else if (Number.isInteger(n) && n > 0 && n < 1e6) game(n, 'sent')
  }
  const address = query => { if (linked) query.set('game', linked === 'today' ? linked : seed) }
  const node = (tag, look, ...inside) => { const n = Object.assign(document.createElement(tag), look); n.append(...inside); return n }
  const total = who => card.reduce((sum, c) => sum + c[who].points, 0)

  function open(id) {
    const i = SENSORS.indexOf(id)
    if (stage !== 'play' || opened.includes(i)) return
    opened.push(i)
    if (!Plant.possible(trouble, opened).includes(choice)) choice = null
    settle()
    if (opened.length > 1) return
    clear('gauges-list')
  }
  function clear(id) { // scroll just far enough to see all of it above the answers
    const hidden = $(id).getBoundingClientRect().bottom - $('answer').getBoundingClientRect().top, top = $('card').getBoundingClientRect().top - 8
    if (hidden > 0 && top > 0) scrollBy({ top: Math.min(hidden, top), behavior: still.matches ? 'auto' : 'smooth' })
  }
  // The first press shows where the readings of a fault would fall, the second one is the answer.
  function choose(id, sure) {
    if (stage !== 'play') return
    if (sure && id === choice && opened.length) { if (performance.now() - chosenAt > 350) answer(); return }
    choice = id === choice && !opened.length ? null : id
    chosenAt = performance.now(); settle()
  }
  function answer() {
    const right = choice === trouble.fault
    card.push({ fault: trouble.fault, you: { points: Plant.points(right, opened.length), opened, answer: choice }, it: Plant.rival(trouble) })
    stage = 'answered'; over = null
    settle(); $('confirm').focus({ preventScroll: true })
  }
  function go() {
    if (stage === 'answered' && card.length === ROUNDS) { stage = 'summary'; note = keep(total('you')) }
    else if (stage === 'summary') { game(); remember() } else next()
    settle(); wake()
    if (stage === 'play') rows[SENSORS[0]].button.focus({ preventScroll: true })
    else if ($('tally').getBoundingClientRect().top < 0) $('card').scrollIntoView(); else clear('tally')
  }
  function keep(points) { // the best round, kept in this browser only
    try {
      const old = Number(localStorage.getItem('reheat-find-best')) || 0
      if (points > old) localStorage.setItem('reheat-find-best', points)
      return points > old ? 'record' : old
    } catch { return '' }
  }
  async function share() {
    linked = 'sent'; remember()
    try { await navigator.clipboard.writeText(location.href); shared = 'copied' } catch { shared = 'bar' }
    settle()
  }
  function compare(id) { if (stage === 'play' && over !== id) { over = id; settle() } } // try a fault against the readings without choosing it

  // One row per gauge, made once, so that the line can move.
  const rows = {}
  SENSORS.forEach((id, i) => {
    const lanes = {}, strip = node('span', { className: 'strip' }), needle = node('i', { className: 'needle' })
    for (const f of CASES) { lanes[f] = node('span', { className: 'lane' }, node('i'), node('i'), node('b')); lanes[f].dataset.fault = f }
    strip.append(...Object.values(lanes), needle)
    const name = node('span'), value = node('span', { className: 'value' }, node('span'), node('small'))
    const button = node('button', { type: 'button' }, node('span', { className: 'sensor' }, node('b', { textContent: i + 1 }), name), value, strip)
    button.setAttribute('aria-keyshortcuts', i + 1)
    button.addEventListener('click', () => open(id))
    for (const on of ['pointerenter', 'focus']) button.addEventListener(on, () => pins[id]?.classList.add('near'))
    for (const off of ['pointerleave', 'blur']) button.addEventListener(off, () => pins[id]?.classList.remove('near'))
    rows[id] = { i, button, name, value, lanes, needle }
    $('gauges-list').append(node('li', {}, button))
  })
  $('gauges-list').append(node('li', { className: 'legend' }))

  function fill(id, possible) {
    const { i, button, name, value, lanes, needle } = rows[id], words = say(), { nominal, sigma } = Plant.DATA.faults.cases[trouble.load]
    const z = trouble.readings[i], [unit, digits] = UNITS[id], mine = opened.includes(i), shown = mine || stage !== 'play', test = stage === 'play' ? over || choice : trouble.fault
    for (const f of CASES) {
      const b = Plant.band(trouble.load, f, i), [light, dark, letter] = lanes[f].children
      light.style.cssText = `left:${left(b.from)}%;right:${100 - left(b.to)}%`
      dark.style.cssText = `left:${left(b.low)}%;right:${100 - left(b.high)}%`
      letter.style.left = left(b.from) + '%'
      write(letter, words.fault[f][0])
      lanes[f].className = 'lane' + (f === test ? ' tested' : '') + (possible.includes(f) ? '' : ' out')
    }
    needle.classList.toggle('shown', shown); needle.style.left = left(shown ? z : 0) + '%'
    const change = z * sigma[i], reading = (nominal[i] + change).toFixed(digits) + ' ' + unit, moved = (change < 0 ? '−' : '+') + Math.abs(change).toFixed(digits)
    write(name, words.sensor[id]); write(value.children[0], shown ? reading : words.open); write(value.children[1], shown ? moved : '')
    button.className = shown ? mine ? 'open' : 'open late' : ''
    button.setAttribute('aria-disabled', shown)
    const fits = Plant.possible(trouble, [i]).map(f => words.fault[f][1]).join(', ')
    button.setAttribute('aria-label', `${i + 1}. ` + (shown ? `${words.sensor[id]}: ${reading}, ${moved}. ${words.fits}: ${fits}` : `${words.open}: ${words.sensor[id]}`))
    pins[id]?.classList.toggle('open', mine)
  }

  // What the player could have done better, or how the algorithm did.
  function lesson() {
    const words = say(), { you, it, fault } = card[card.length - 1]
    if (you.answer === fault) return words.rival(it.opened.map(i => i + 1), it.points)
    const against = you.opened.find(i => !Plant.possible(trouble, [i]).includes(you.answer))
    if (against !== undefined) return words.ignored(against + 1)
    const a = Plant.shift(trouble.load, fault, 1), b = Plant.shift(trouble.load, you.answer, 1), apart = i => Math.abs(a[i] - b[i])
    const best = SENSORS.reduce((k, _, i) => apart(i) > apart(k) ? i : k, 0)
    return you.opened.includes(best) ? words.luck : words.missed(best + 1)
  }

  function settle() {
    const words = say(), n = opened.length, play = stage === 'play', end = stage === 'summary', last = card[card.length - 1]
    const possible = play ? Plant.possible(trouble, opened) : [trouble.fault, last?.you.answer]
    put('round', words.engine(play ? card.length + 1 : card.length, ROUNDS))
    put('load', words.load(Math.round(Plant.DATA.faults.cases[trouble.load].load * 100)))
    put('points', words.versus(total('you'), total('it')))
    $('scores').replaceChildren(...Array.from({ length: ROUNDS }, (_, i) => node('i', { textContent: card[i]?.you.points ?? '', className: card[i] ? card[i].you.points ? 'won' : 'lost' : play && i === card.length ? 'now' : '' })))
    SENSORS.forEach(id => fill(id, possible))
    write($('gauges-list').lastChild, words.legend)
    for (const b of $('faults').children) {
      const f = b.value, out = !possible.includes(f), sure = choice === f && n > 0
      ;[...words.fault[f], sure ? words.confirm : out ? words.out : ''].forEach((text, i) => write(b.children[i], text))
      b.setAttribute('aria-pressed', choice === f); b.className = sure ? 'primary' : out ? 'out' : ''
    }
    $('gauges-list').hidden = end; $('tally').hidden = !end; $('faults').hidden = !play; $('after').hidden = play; $('share').hidden = !end
    if (play) { put('verdict', n ? words.left(possible.length, Plant.points(true, n), Plant.points(true, n + 1)) : ''); put('why', n ? '' : (linked && !card.length ? words[linked] + (lang === 'en' ? ' ' : '') : '') + words.begin) }
    else if (!end) { put('verdict', last.you.answer === last.fault ? words.right(words.is[last.fault], last.you.points) : words.wrong(words.is[last.fault])); put('why', words.why[last.fault] + (lang === 'en' ? ' ' : '') + lesson()) }
    else {
      const [a, b] = [total('you'), total('it')]
      put('verdict', a > b ? words.win(a, b) : a < b ? words.lose(a, b) : words.draw(a))
      put('why', [note === 'record' ? words.record : note ? words.best(note) : '', words.tip].filter(Boolean).join(lang === 'en' ? ' ' : ''))
      const cell = who => who.points || who.answer === undefined ? words.cell(who.points, who.opened.length) : words.said(words.fault[who.answer][0])
      $('tally').replaceChildren(...[words.table, ...card.map((c, i) => [i + 1, words.fault[c.fault][1], cell(c.you), cell(c.it)]), [words.sum, '', a, b]]
        .map((row, i) => node('tr', {}, ...row.map((text, j) => node(i && j ? 'td' : 'th', { textContent: text, scope: i ? 'row' : 'col' })))))
    }
    put('confirm', end ? words.again : card.length === ROUNDS ? words.result : words.next); put('share', words[shared])
    Stage.point(play ? over || choice : stage === 'answered' ? trouble.fault : null)
    for (const id in el.spots) {
      el.spots[id].setAttribute('aria-pressed', play && choice === id)
      el.spots[id].classList.toggle('truth', stage === 'answered' && trouble.fault === id)
      el.spots[id].classList.toggle('out', play && !possible.includes(id))
      el.spots[id].setAttribute('aria-disabled', !play)
    }
  }
  const hover = (target, id) => {
    target.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') compare(id) })
    target.addEventListener('pointerleave', () => compare(null))
  }
  function build() {
    paintGas({ t: gas.t, ratio: 35 })
    for (const id in el.spots) hover(el.spots[id], id)
    const { X, cy, R, wide } = geo, r = wide ? 10 : 8.5
    const near = (id, yes) => rows[id].button.classList.toggle('near', yes)
    pins = {}
    if (!Stage.flat) { pins = Stage.pin(SENSORS.map((id, i) => ({ id, n: i + 1, s: PINS[id][0], side: PINS[id][1], r: PINS[id][2], press: () => open(id), near: yes => near(id, yes) }))); return }
    for (const id of SENSORS) { // the numbered gauges on the engine; the list has the same buttons for the keyboard
      const [s, side] = PINS[id], y = Math.min(Math.max(cy + side * (R * casing(s) + r + 3), r + 1), cy * 2 - r - 1), pin = pins[id] = add($('engine'), 'g', { class: 'pin', 'aria-hidden': true })
      add(pin, 'circle', { cx: X(s), cy: y, r: r + 5, fill: 'transparent' }); add(pin, 'circle', { class: 'face', cx: X(s), cy: y, r })
      add(pin, 'text', { x: X(s), y: y + (wide ? 4.5 : 4), 'text-anchor': 'middle' }, SENSORS.indexOf(id) + 1)
      pin.addEventListener('click', () => open(id))
      pin.addEventListener('pointerenter', () => near(id, true)); pin.addEventListener('pointerleave', () => near(id, false))
    }
  }

  for (const f of CASES) { const b = node('button', { type: 'button', value: f }, node('b'), node('span'), node('small')); hover(b, f); $('faults').append(b) }
  $('faults').addEventListener('click', e => { const b = e.target.closest('button'); if (b) choose(b.value, true) })
  $('confirm').addEventListener('click', go)
  $('share').addEventListener('click', share)
  document.addEventListener('keydown', e => {
    if (mode !== 'find' || e.ctrlKey || e.metaKey || e.altKey || !SENSORS[e.key - 1]) return
    e.preventDefault(); open(SENSORS[e.key - 1])
  })
  game()
  return {
    WORDS, slim: true, spots: () => FAULTS.map(id => ({ id, label: say().fault[id][1], press: () => choose(id) })),
    touch(s) { const id = FAULTS.find(f => s >= SPANS[f][0] && s <= SPANS[f][1]); if (id) choose(id) },
    read, write: address, build, settle, tick() { paintGas({ t: gas.t, ratio: 35 }); return false }
  }
})()
