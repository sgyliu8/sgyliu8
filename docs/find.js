/* Find the fault: open as few gauges as possible, then name the part. */
'use strict'
MODES.find = (() => {
  const WORDS = {
    en: {
      name: 'Find the fault',
      lead: 'One part of this engine has worn. Open a gauge, see which letter the dot lands near, and name the part. Every gauge costs a point.',
      engine: (n, of) => `Engine ${n} of ${of}`, points: n => `${n} points`, load: n => `${n}% load, power and vanes held`,
      open: 'Open', healthy: 'Line: healthy reading', scatter: 'Grey band: normal gauge error', key: 'Letters: where a typical fault would move the gauge',
      fault: { compressor: ['C', 'Compressor fouling'], hp: ['H', 'HP turbine erosion'], lp: ['L', 'LP turbine loss'] },
      sensor: { cdp: 'Compressor exit pressure', cdt: 'Compressor exit temperature', tat: 'Exhaust temperature', fuel: 'Second burner fuel', sevT: 'Second burner inlet temperature', sevP: 'Second burner inlet pressure', flow: 'Air flow' },
      look: 'Open at least one gauge first.', pick: 'Which part is it? Click it on the engine or here.', confirm: name => `It is ${name}`, next: 'Next engine', result: 'See the result', again: 'Five more engines',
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
      lead: '这台机器有一个部件磨损了。打开仪表，看圆点落在哪个字附近，再指出是哪个部件。每看一块表扣一分。',
      engine: (n, of) => `第 ${n} 台，共 ${of} 台`, points: n => `${n} 分`, load: n => `${n}% 负荷，功率和导叶不变`,
      open: '打开', healthy: '竖线：健康时的读数', scatter: '灰带：正常的仪表误差', key: '字：典型故障会让读数移到这里',
      fault: { compressor: ['压', '压气机积垢'], hp: ['高', '高压涡轮磨损'], lp: ['低', '低压涡轮效率低'] },
      sensor: { cdp: '压气机出口压力', cdt: '压气机出口温度', tat: '排气温度', fuel: '第二燃烧室燃料', sevT: '第二燃烧室进口温度', sevP: '第二燃烧室进口压力', flow: '进气流量' },
      look: '先打开至少一块表。', pick: '是哪个部件？在发动机上点它，或在这里选。', confirm: name => `就是${name}`, next: '下一台', result: '看成绩', again: '再来五台',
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
  let round, total, right, trouble, opened, choice, answered, gas

  function game() { round = 0; total = 0; right = 0; next() }
  function next() {
    round++; trouble = Plant.trouble(Math.random, trouble?.fault); opened = new Set(); choice = null; answered = false
    gas = Plant.at('standard', Plant.autopilot('standard', Plant.DATA.faults.cases[trouble.load].load * Plant.full('standard')))
  }
  const node = (tag, look, ...inside) => { const n = Object.assign(document.createElement(tag), look); n.append(...inside); return n }

  function choose(id) {
    if (answered) return
    if (opened.size) choice = id
    settle(); if (choice) $('confirm').focus({ preventScroll: true })
  }
  function answer() {
    if (answered) {
      if (round === ROUNDS) game(); else next()
      settle(); wake(); $('gauges-list').querySelector('button')?.focus({ preventScroll: true })
      return
    }
    answered = true
    const hit = choice === trouble.fault
    trouble.used = opened.size
    if (hit) right++
    total += Plant.points(hit, trouble.used)
    for (const id of Plant.SENSORS) opened.add(id) // show everything once it no longer helps
    settle()
  }

  function row(id, i) {
    const words = say(), { nominal, sigma } = Plant.DATA.faults.cases[trouble.load], z = trouble.readings[i], [unit, digits] = UNITS[id], shown = opened.has(id)
    const strip = node('div', { className: 'strip' }, node('i', { className: 'scatter' }), node('i', { className: 'zero' }))
    strip.firstChild.style.cssText = `left:${left(-2)};right:calc(100% - ${left(2)})`
    strip.children[1].style.left = left(0)
    const placed = []
    for (const [where, fault] of Plant.FAULTS.map(f => [Plant.shift(trouble.load, f, 1)[i], f]).sort((a, b) => a[0] - b[0])) {
      const lane = placed.filter(p => Math.abs(p - where) < 1.3).length
      placed.push(where)
      const mark = node('b', { className: 'mark' + (choice && (answered ? trouble.fault : choice) !== fault ? ' faint' : ''), textContent: words.fault[fault][0] })
      mark.dataset.fault = fault
      mark.style.cssText = `left:${left(where)};top:${5 + lane * 16}px`
      strip.append(mark)
    }
    if (shown) { const dot = node('i', { className: 'dot' }); dot.style.left = left(z); strip.append(dot) }
    const change = z * sigma[i], value = node('span', { className: 'value' })
    if (shown) value.append((nominal[i] + change).toFixed(digits) + ' ' + unit, node('small', { textContent: (change < 0 ? '−' : '+') + Math.abs(change).toFixed(digits) }))
    else {
      const open = node('button', { type: 'button', textContent: words.open })
      open.setAttribute('aria-label', `${words.open}: ${words.sensor[id]}`)
      open.addEventListener('click', () => { opened.add(id); settle(); (document.querySelector(`#gauges-list li:nth-child(${i + 1}) ~ li button`) || $('gauges-list').querySelector('button'))?.focus({ preventScroll: true }) })
      value.append(open)
    }
    const li = node('li', {}, node('span', { className: 'sensor', textContent: words.sensor[id] }), value, strip)
    li.addEventListener('pointerenter', () => pointAt(WHERE[id])); li.addEventListener('pointerleave', () => pointAt(null))
    return li
  }

  function settle() {
    const words = say(), end = answered && round === ROUNDS
    $('round').textContent = words.engine(round, ROUNDS)
    $('load').textContent = words.load(Math.round(Plant.DATA.faults.cases[trouble.load].load * 100))
    $('points').textContent = words.points(total)
    $('gauges-list').replaceChildren(...Plant.SENSORS.map(row))
    $('faults').replaceChildren(...Plant.FAULTS.map(f => {
      const [letter, name] = words.fault[f], b = node('button', { type: 'button', value: f, disabled: answered || !opened.size }, node('b', { textContent: letter }), name)
      b.setAttribute('aria-pressed', choice === f)
      if (answered && f === trouble.fault) b.classList.add('truth')
      return b
    }))
    const name = f => lang === 'en' ? words.fault[f][1].replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase()) : words.fault[f][1]
    const hit = choice === trouble.fault
    $('verdict').textContent = answered ? (hit ? words.right(name(trouble.fault), Plant.points(true, trouble.used)) : words.wrong(name(trouble.fault))) : opened.size ? words.pick : words.look
    $('why').textContent = answered ? words.why[trouble.fault] : ''
    $('confirm').hidden = !choice
    $('confirm').textContent = !answered ? choice && words.confirm(name(choice)) : end ? words.again : words.next
    $('total').textContent = end ? `${words.over(total, ROUNDS * 5, right)} ${words.tip}` : ''
    for (const id in el.spots) {
      el.spots[id].setAttribute('aria-pressed', choice === id)
      el.spots[id].classList.toggle('truth', answered && trouble.fault === id)
      el.spots[id].setAttribute('aria-disabled', answered || !opened.size)
    }
  }
  function build() { paintGas({ t: gas.t, ratio: 35 }) }

  $('faults').addEventListener('click', e => { const b = e.target.closest('button'); if (b) choose(b.value) })
  $('confirm').addEventListener('click', answer)
  game()
  return {
    WORDS, spots: () => Plant.FAULTS.map(id => ({ id, label: say().fault[id][1], press: () => choose(id) })),
    read() {}, write() {}, build, settle, tick() { build(); return false }
  }
})()
