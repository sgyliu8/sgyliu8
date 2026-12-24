/* Find the fault: open as few gauges as possible, then name the part. */
'use strict'
MODES.find = (() => {
  const WORDS = {
    en: {
      name: 'Find the fault',
      lead: 'One part of this engine has worn. Open a gauge, see which letter the dot lands near, and name the part. Every further gauge costs a point.',
      engine: (n, of) => `Engine ${n} of ${of}`, points: n => `${n} points`, load: n => `${n}% load, power and vanes held`,
      open: 'Open', healthy: 'Line: healthy reading', scatter: 'Grey band: normal gauge error', key: 'Letters: where a typical fault would move the gauge',
      fault: { compressor: ['C', 'Compressor fouling'], hp: ['H', 'HP turbine erosion'], lp: ['L', 'LP turbine loss'] },
      sensor: { cdp: 'Compressor exit pressure', cdt: 'Compressor exit temperature', tat: 'Exhaust temperature', fuel: 'Second burner fuel', sevT: 'Second burner inlet temperature', sevP: 'Second burner inlet pressure', flow: 'Air flow' },
      pick: n => `Which part? Worth ${n} now.`, fit: 'Short bars fit.', gap: 'Bar: gap between the reading and the chosen fault', confirm: name => `It is ${name}`, next: 'Next engine', result: 'See the result', again: 'Five more engines',
      right: (name, p) => `Right, ${name}. +${p}.`, wrong: name => `No, it was ${name}.`,
      why: {
        compressor: 'Dirty blades pass less air and heat it more: pressure falls while the air leaving the compressor gets hotter.',
        hp: 'A worn turbine lets more gas through, so pressure falls. The compressor then works less, and its air gets cooler.',
        lp: 'The compressor does not notice. Holding the power takes more fuel, and the exhaust gets hotter.'
      },
      over: (p, of, right) => `${p} of ${of} points, ${right} of 5 engines right.`,
      tip: 'The gauge to know: fouling and erosion both lower the compressor exit pressure, but they move its temperature in opposite directions.',
      note: 'Fault sizes and gauge errors come from my own research model, built on pyCycle with generic component maps. Synthetic faults, not data from a real engine.'
    },
    zh: {
      name: '找故障',
      lead: '这台机器有一个部件磨损了。打开仪表，看圆点落在哪个字附近，再指出是哪个部件。每多看一块表，少得一分。',
      engine: (n, of) => `第 ${n} 台，共 ${of} 台`, points: n => `${n} 分`, load: n => `${n}% 负荷，功率和导叶不变`,
      open: '打开', healthy: '竖线：健康时的读数', scatter: '灰带：正常的仪表误差', key: '字：典型故障会让读数移到这里',
      fault: { compressor: ['压', '压气机积垢'], hp: ['高', '高压涡轮磨损'], lp: ['低', '低压涡轮效率低'] },
      sensor: { cdp: '压气机出口压力', cdt: '压气机出口温度', tat: '排气温度', fuel: '第二燃烧室燃料', sevT: '第二燃烧室进口温度', sevP: '第二燃烧室进口压力', flow: '进气流量' },
      pick: n => `是哪个部件？答对得 ${n} 分。`, fit: '横条越短越像。', gap: '横条：读数和所选故障的差距', confirm: name => `就是${name}`, next: '下一台', result: '看成绩', again: '再来五台',
      right: (name, p) => `对，是${name}。+${p} 分。`, wrong: name => `不对，是${name}。`,
      why: {
        compressor: '叶片脏了，吸进的空气变少，压缩也更费力：压力下降，压气机出口反而更热。',
        hp: '涡轮磨损后更容易让燃气通过，压力下降。压气机压得少了，出口温度也跟着下降。',
        lp: '压气机毫无察觉。要保住功率就得多烧燃料，排气也更热。'
      },
      over: (p, of, right) => `${of} 分里拿了 ${p} 分，5 台里找对了 ${right} 台。`,
      tip: '最管用的一块表：积垢和磨损都会让压气机出口压力下降，但出口温度一个升、一个降。',
      note: '故障大小和仪表误差来自我自己的研究模型，基于 pyCycle，用通用部件特性。这些是模拟的故障，不是真实机组的数据。'
    }
  }
  const UNITS = { cdp: ['bar', 2], cdt: ['°C', 1], tat: ['°C', 1], fuel: ['kg/s', 2], sevT: ['°C', 1], sevP: ['bar', 2], flow: ['kg/s', 1] }
  const WHERE = { cdp: 'exit1', cdt: 'exit1', tat: 'tail', fuel: 'burner2', sevT: 'exit2', sevP: 'exit2', flow: 'inlet' }
  const SPREAD = [-7, 11.5], ROUNDS = 5
  const say = () => WORDS[lang], left = z => Math.min(Math.max((z - SPREAD[0]) / (SPREAD[1] - SPREAD[0]) * 100, 1.5), 98.5) + '%'
  let round, total, right, card, trouble, opened, choice, over, answered, gas

  function game() { round = 0; total = 0; right = 0; card = []; next() }
  function next() {
    round++; trouble = Plant.trouble(Math.random, trouble?.fault); opened = new Set(); choice = over = null; answered = false
    gas = Plant.at('standard', Plant.autopilot('standard', Plant.DATA.faults.cases[trouble.load].load * Plant.full('standard')))
  }
  const node = (tag, look, ...inside) => { const n = Object.assign(document.createElement(tag), look); n.append(...inside); return n }

  function open(id) {
    if (answered || opened.has(id)) return
    const fresh = !opened.size
    opened.add(id); settle()
    if (!fresh) return
    // The answers have just appeared at the bottom: keep all gauges in view above them.
    const hidden = $('gauges-list').getBoundingClientRect().bottom - $('answer').getBoundingClientRect().top, top = $('card').getBoundingClientRect().top - 8
    if (hidden > 0 && top > 0) scrollBy({ top: Math.min(hidden, top), behavior: still.matches ? 'auto' : 'smooth' })
  }
  function choose(id) {
    if (answered || !opened.size) return
    choice = id
    settle(); $('confirm').focus({ preventScroll: true })
  }
  function answer() {
    if (answered) {
      if (round === ROUNDS) game(); else next()
      settle(); wake(); rows[Plant.SENSORS[0]].button.focus({ preventScroll: true })
      return
    }
    answered = true; over = null
    const hit = choice === trouble.fault, won = Plant.points(hit, opened.size)
    if (hit) right++
    total += won; card.push(won)
    settle()
  }
  function compare(id) { if (!answered && opened.size && over !== id) { over = id; settle() } } // try a fault against the dots without choosing it

  // One row per gauge, made once, so that the dots can move.
  const rows = {}
  Plant.SENSORS.forEach((id, i) => {
    const marks = {}, strip = node('span', { className: 'strip' }, node('i', { className: 'scatter' }), node('i', { className: 'zero' }))
    strip.firstChild.style.cssText = `left:${left(-2)};right:calc(100% - ${left(2)})`
    strip.children[1].style.left = left(0)
    const gap = node('i', { className: 'gap' }), dot = node('i', { className: 'dot' })
    for (const f of Plant.FAULTS) { marks[f] = node('b', { className: 'mark' }); marks[f].dataset.fault = f }
    strip.append(gap, ...Object.values(marks), dot)
    const name = node('span', { className: 'sensor' }), value = node('span', { className: 'value' }, node('span'), node('small')), button = node('button', { type: 'button' }, name, value, strip)
    button.addEventListener('click', () => open(id))
    for (const on of ['pointerenter', 'focus']) button.addEventListener(on, () => pointAt(WHERE[id]))
    for (const off of ['pointerleave', 'blur']) button.addEventListener(off, () => pointAt(null))
    rows[id] = { i, button, name, value, marks, gap, dot }
    $('gauges-list').append(node('li', {}, button))
  })
  function fill(id) {
    const { i, button, name, value, marks, gap, dot } = rows[id], words = say(), { nominal, sigma } = Plant.DATA.faults.cases[trouble.load]
    const z = trouble.readings[i], [unit, digits] = UNITS[id], mine = opened.has(id), shown = mine || answered, test = answered ? trouble.fault : over || choice
    const placed = [], spot = {}
    for (const [where, fault] of Plant.FAULTS.map(f => [Plant.shift(trouble.load, f, 1)[i], f]).sort((a, b) => a[0] - b[0])) {
      const lane = placed.filter(p => Math.abs(p - where) < 1.3).length
      placed.push(where); spot[fault] = where
      write(marks[fault], words.fault[fault][0])
      marks[fault].className = 'mark' + (test ? test === fault ? ' tested' : ' faint' : '')
      marks[fault].style.cssText = `left:${left(where)};top:${lane * 14}px`
    }
    dot.classList.toggle('shown', shown); dot.style.left = left(shown ? z : 0)
    gap.hidden = !test || !shown
    if (test) gap.style.cssText = `left:${left(Math.min(z, spot[test]))};right:calc(100% - ${left(Math.max(z, spot[test]))})`
    const change = z * sigma[i], reading = (nominal[i] + change).toFixed(digits) + ' ' + unit, moved = (change < 0 ? '−' : '+') + Math.abs(change).toFixed(digits)
    write(name, words.sensor[id]); write(value.children[0], shown ? reading : words.open); write(value.children[1], shown ? moved : '')
    button.className = shown ? mine ? 'open' : 'open late' : ''
    button.setAttribute('aria-disabled', shown)
    button.setAttribute('aria-label', shown ? `${words.sensor[id]}: ${reading}, ${moved}` : `${words.open}: ${words.sensor[id]}`)
  }

  function settle() {
    const words = say(), end = answered && round === ROUNDS, ready = opened.size > 0
    $('round').textContent = words.engine(round, ROUNDS)
    $('load').textContent = words.load(Math.round(Plant.DATA.faults.cases[trouble.load].load * 100))
    $('points').textContent = words.points(total)
    $('scores').replaceChildren(...Array.from({ length: ROUNDS }, (_, i) => node('i', { textContent: card[i] ?? '', className: i < card.length ? card[i] ? 'won' : 'lost' : i === round - 1 ? 'now' : '' })))
    Plant.SENSORS.forEach(fill)
    for (const b of $('faults').children) {
      // Only the text changes: Safari drops a click if the button is rebuilt under the pointer.
      words.fault[b.value].forEach((text, i) => write(b.children[i], text))
      b.disabled = answered
      b.setAttribute('aria-pressed', choice === b.value)
      b.classList.toggle('truth', answered && b.value === trouble.fault)
    }
    const name = f => lang === 'en' ? words.fault[f][1].replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase()) : words.fault[f][1]
    const hit = choice === trouble.fault
    $('answer').hidden = !ready
    put('verdict', !ready ? '' : answered ? (hit ? words.right(name(trouble.fault), card[round - 1]) : words.wrong(name(trouble.fault))) : words.pick(Plant.points(true, opened.size)))
    put('why', answered ? words.why[trouble.fault] : choice ? words.fit : '')
    $('confirm').hidden = !choice
    put('confirm', answered ? end ? words.again : words.next : choice ? words.confirm(name(choice)) : '')
    $('total').textContent = end ? `${words.over(total, ROUNDS * 5, right)} ${words.tip}` : ''
    for (const id in el.spots) {
      el.spots[id].setAttribute('aria-pressed', choice === id)
      el.spots[id].classList.toggle('truth', answered && trouble.fault === id)
      el.spots[id].setAttribute('aria-disabled', answered || !ready)
    }
  }
  const hover = (target, id) => {
    target.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') compare(id) })
    target.addEventListener('pointerleave', () => compare(null))
  }
  function build() {
    paintGas({ t: gas.t, ratio: 35 })
    for (const id in el.spots) hover(el.spots[id], id)
  }

  for (const f of Plant.FAULTS) { const b = node('button', { type: 'button', value: f }, node('b'), node('span')); hover(b, f); $('faults').append(b) }
  $('faults').addEventListener('click', e => { const b = e.target.closest('button'); if (b) choose(b.value) })
  $('confirm').addEventListener('click', answer)
  game()
  return {
    WORDS, spots: () => Plant.FAULTS.map(id => ({ id, label: say().fault[id][1], press: () => choose(id) })),
    read() {}, write() {}, build, settle, tick() { paintGas({ t: gas.t, ratio: 35 }); return false }
  }
})()
