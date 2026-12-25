/* The topics of "How it works". Each one is a view of the 3D engine, one sentence, one control, one drawing and a few numbers.
   The numbers come from details.js; the 3D side is asked for through Stage.scene(). */
'use strict'
const Topics = (() => {
  const WORDS = TOPIC_WORDS
  const D = Details, TOPICS = { flow: [], cycle: [], vanes: ['vanes'], flame: ['swirl', 'mix', 'back', 'hum', 'time'], cooling: ['cost', 'hpvane', 'lpvane', 'wheels'], blades: ['shapes', 'tip', 'hpblade', 'hpvane', 'cold', 'last'], oil: ['journal', 'thrust', 'system'] }
  const say = () => WORDS[lang], number = (v, digits = 0) => v.toFixed(digits).replace('-', '−')
  const GREEN = [22, 140, 100], OIL = [196, 138, 20], RETURN = [150, 84, 10]

  // ---- what each view shows: control (min, max, step, start, demo), numbers, 3D, drawing ----
  const rows = q => /inlet vane|variable vane|lever|unison ring|actuator/.test(q.kind)
  const percent = v => number(v < 10 ? v : Math.round(v)) + ' %'
  // The opened first burner on the stage: its flame (how much, how far along, how blue, does it beat), and the lines that run in it.
  const burner = (flame, lines = {}) => ({
    exhibit: 'burner1', open: true, flame1: flame, through: .15,
    lines: l => { const how = { air: { from: rgb(575), wide: .012, dash: .35 }, fuel: { from: GREEN, wide: .009, dash: .2 }, cooling: { from: rgb(480), wide: .009, dash: .2, speed: .7 }, back: { from: rgb(1500), to: rgb(1250), wide: .012, dash: .2, speed: .5 }, damper: null, ...lines }[l.flow]; return how || null }
  })
  // The states that something is wrong in: their sentence is written in the warning colour.
  const BAD = {
    vanes: ['stall', 'slant'], swirl: ['over'], mix: ['out', 'much', 'rich', 'home'], back: ['core', 'wall', 'vortex', 'pulse'], hum: ['hums'], time: ['early', 'late'], cost: ['none', 'few', 'lost'], shapes: ['off', 'stall'],
    hpvane: ['back', 'hot'], lpvane: ['back'], wheels: ['back'], hpblade: ['hot']
  }
  const VIEWS = {
    vanes: {
      dial: [60, 100, 1, 80, 60], unit: v => v + '%', flip: false,
      work(v, f) { const t = D.triangle(v / 100, f); return { ...t, open: f, flow: v / 100, state: t.over > 9 ? 'stall' : t.over > 4 ? 'slant' : f ? 'open' : 'right' } },
      facts: r => [number(r.angle) + '°', number(Math.abs(r.over) < .5 ? 0 : r.over) + '°', r.open && r.flow < 1 ? '—' : number(D.vaneRatio(r.flow))],
      scene: r => ({ look: [.115, { zoom: .42, y: .50, yaw: -30, pitch: 20 }], keep: rows, clear: q => rows(q) || q.s < .4 && /blade|disc|shaft/.test(q.kind), vanes: r.angle / 44, pace: r.flow })
    },
    swirl: {
      picks: ['weak', 'strong', 'over'], first: 'strong',
      work: name => ({ name, state: name, ...D.SWIRL[name] }), facts: r => [words().places[r.tip > .05 ? 0 : r.tip > -.05 ? 1 : 2], words().back[+!!r.back]],
      scene: r => ({ ...burner([0], { cooling: null, back: null, air: { from: rgb(575), to: rgb(1520), wide: .010, dash: .3, twist: r.twist, show: .8 } }), sheet: Field.ready ? [Field.picture(r.name), 'burner1', [4 * Field.FROM, 4 * Field.TO, 4 * Field.WALL]] : [null] })
    },
    mix: {
      dial: [20, 160, 1, 43, 30], unit: v => `${v} % ${words().unit}`, flip: false,
      work: (v, hydrogen) => D.mix(v / 100, hydrogen),
      facts: r => r.state === 'out' ? ['—', '—'] : [number(Math.round(r.C / 10) * 10) + ' °C', (r.nox < 1 ? '< 1' : number(+r.nox.toPrecision(1))) + ' ppm'],
      scene: r => burner(r.state === 'out' ? [0] : [r.hydrogen ? .55 : 1, r.state === 'home' ? -.5 : (1 - Math.min(r.C, 1900) / 1900) * .25, r.state === 'rich' ? 0 : 1], r.state === 'out' ? { back: null } : {})
    },
    back: {
      picks: ['core', 'wall', 'vortex', 'pulse'], flip: false,
      work: (way, safe) => ({ way, safe, state: way }), facts: r => [words().cure[r.way], words().fact[r.way]],
      scene: r => burner([1, r.safe ? 0 : -.6, 1, r.way === 'pulse' && !r.safe ? 1 : 0], r.safe && r.way === 'pulse' ? { damper: { from: GREEN, wide: .012, dash: .3 } } : {})
    },
    hum: {
      dial: [2, 8, .1, 5, 2.4], unit: v => v.toFixed(1) + ' ms', flip: false,
      work: (v, damper) => D.hum(v, damper), facts: r => [number(r.tone) + ' Hz', r.size ? words().grows : words().fades],
      scene: r => burner([1, 0, 1, r.size], r.damper ? { damper: { from: GREEN, wide: .012, dash: .3 } } : {})
    },
    time: {
      dial: [970, 1130, 5, 1030, 1100], unit: v => v + ' °C',
      work(v) { const r = D.ignition(v); return { ...r, C: v, state: r.where } },
      facts: r => [r.ms.toFixed(1) + ' ms', number(r.metres * 100) + ' cm'],
      scene: r => ({
        look: [.68, { zoom: .20, y: .25, yaw: -14, pitch: 8 }], keep: q => /^(lance|flame|mixer)$/.test(q.kind) && q.angles.length > 1 && q.s > .58, clear: q => /^(lance|flame)$/.test(q.kind), near: true, through: .6,
        flame2: [r.state === 'late' ? Math.max(1.55 - .5 * r.lengths, .35) : 1, r.lengths < 1 ? (r.lengths - 1) * .123 : Math.min((r.lengths - 1) * .5, .6)],
        lines: l => /^vortex [01]/.test(l.name) ? { from: rgb(r.C), wide: .007, dash: .5 } : l.flow === 'fuel 2' ? { from: GREEN, wide: .007, dash: .25, speed: .8 } : null
      })
    }
  }
  const TO = { hpvane: { places: [575, 640], s: .55 }, lpvane: { places: [435, 460], s: .72 }, wheels: { places: [295], s: .81 } }
  const SLOT = { hpvane: 12, lpvane: 9, wheels: 6 }
  const feed = (id, demo) => ({
    words: 'cooling', dial: [3, 12, 1, SLOT[id], demo], unit: v => String(v),
    work(v) { const r = D.feed(id, v); return { ...r, stage: v, state: r.verdict } },
    facts: r => [number(r.bar, 1) + ' bar', number(r.C) + ' °C', r.state === 'back' || r.state === 'between' ? '—' : number(D.each(id, r.stage).power, 1) + ' %'],
    scene: r => ({
      look: { hpvane: [.47, { zoom: .52, y: 0, yaw: -16, pitch: 6 }], lpvane: [.55, { zoom: .60, y: -.62, yaw: -14, pitch: -10 }], wheels: [.57, { zoom: .74, y: -.55, yaw: -14, pitch: -10 }] }[id],
      clear: q => id !== 'hpvane' && q.kind === 'air pipe' || q.kind === 'vane' && Math.abs(q.s - TO[id].s) < .012, through: .9, gas: false, glow: r.stage, tint: q => (id === 'lpvane' ? /^mid.air/ : id === 'wheels' ? /^low.air/ : /^$/).test(q.name) && r.state !== 'between' && [...rgb(r.state === 'back' ? 1250 : r.C), .4],
      lines: l => l.flow !== 'cooling' || !TO[id].places.includes(l.degrees) || r.state === 'between' ? null : r.state === 'back' ? { from: rgb(1500), to: rgb(1250), wide: .026, dash: .4, speed: -.8 } : { from: rgb(r.C), wide: .026, dash: .4, speed: 1 }
    })
  })
  for (const [id, demo] of [['hpvane', 11], ['lpvane', 8], ['wheels', 3]]) VIEWS['to ' + id] = feed(id, demo)
  const cooled = id => ({
    dial: [0, 150, 5, 100, 40], unit: v => v + '%', flip: true,
    work(v, open) { const C = D.metal(id, v / 100); return { share: v / 100, C, open, state: C > 880 ? 'hot' : C < 820 ? 'cold' : 'right' } },
    facts: r => [number(r.C) + ' °C', D.PARTS[id].gas + ' °C', D.PARTS[id].air + ' °C'],
    scene: r => ({ exhibit: id, open: r.open, tint: q => q.set === id && /airfoil|holes|ribs/.test(q.kind) && r.C > 880 && [255, 104, 24, Math.min((r.C - 860) / 300, .85)], lines: l => l.flow === 'cooling' && r.share > .02 ? { from: rgb(D.PARTS[id].air), to: rgb(Math.min(r.C, 1250)), wide: .012, dash: .22, show: Math.min(.35 + r.share, 1), speed: .4 + .6 * r.share } : null, through: r.open ? .35 : .12 })
  })
  VIEWS['to cost'] = {
    words: 'cost', dial: [0, 25, 1, 20, 4], unit: v => v + ' %', flip: false,
    work(v, lost) { const r = D.cost(v / 100, lost); return { ...r, state: !v ? 'none' : lost ? 'lost' : v < 14 ? 'few' : v < 24 ? 'right' : 'much' } },
    facts: r => [number(100 * r.power) + ' %', `${number(r.points, 1)} ${words().points}`, number(r.exhaust) + ' °C'],
    scene: r => ({ look: null, clear: q => /air pipe|vane/.test(q.kind) && q.s > .3, gas: false, through: .8, lines: l => l.flow === 'cooling' && r.share ? { from: rgb(l.degrees || 500), wide: .012 + .05 * r.share, dash: .4, show: Math.min(.3 + 4 * r.share, 1) } : null })
  }
  VIEWS.shapes = {
    dial: [-10, 14, 1, 0, 12], unit: v => (v > 0 ? '+' : '') + number(v) + '°', work: v => D.shapes(v),
    facts: r => [r.compressor, r.turbine].map(v => words().times(v.toFixed(1))),
    scene: r => ({ exhibit: 'rows', through: .3, lines: l => l.flow === (r.state !== 'stall' ? 'air row' : r.off < 0 ? 'air stalled under' : 'air stalled') ? { from: rgb(300), wide: .016, dash: .3 } : l.flow === 'gas row' ? { from: rgb(1250), to: rgb(1050), wide: .012, dash: .3 } : null })
  }
  VIEWS.tip = {
    dial: [0, 60, 1, 40, 9], unit: v => `${v} ${words().minutes}`, flip: false,
    work: (v, hot) => D.tip(v, hot),
    facts: r => r.hot && r.min < 25 ? [words().sizes[r.gap > 1.5 ? 0 : r.gap > .6 ? 1 : 2], '—'] : [r.gap.toFixed(1) + ' mm', percent(r.loss)],
    scene: r => ({ exhibit: 'tip', slide: () => r.gap * GAP, through: .25, lines: l => l.flow === 'leak' ? { from: rgb(1250), to: rgb(1100), wide: .008 + .006 * Math.min(r.gap, 3), dash: .25, show: Math.min(.35 + .3 * r.gap, 1) } : l.flow === 'gas' ? { from: rgb(1250), wide: .012, dash: .35, show: .6 } : l.flow === 'cooling' ? { from: rgb(575), wide: .008, dash: .2 } : null })
  }
  VIEWS.hpblade = cooled('hpblade'); VIEWS['blade hpvane'] = { words: 'hpvane', ...cooled('hpvane') }
  const tall = (id, exhibit) => ({
    dial: [0, 100, 1, 50, 100], unit: v => v === 0 ? say()[id].ends[0] : v === 100 ? say()[id].ends[1] : v + '%',
    work: v => ({ f: v / 100, ...D.section(id, v / 100), state: 'any' }), facts: r => [number(r.stagger) + '°', number(Math.abs(r.in - r.out)) + '°'],
    scene: r => ({ exhibit, slice: r.f })
  })
  VIEWS.cold = tall('cold', 'compressor'); VIEWS.last = tall('last', 'lpblade')
  const GAP = .0328, PLAY = .01                               // one millimetre of gap and half the play of the shaft, as the exhibits show them
  const bearing = q => /bearing|pad|seal|oil line/.test(q.kind) || q.kind === 'shaft'
  Object.assign(VIEWS, {
    journal: {
      dial: [0, 3000, 50, 3000, 100], unit: v => v + (lang === 'zh' ? ' 转/分' : ' rpm'), flip: true,
      work(v, open) { const r = D.film(v), lift = r.thin < D.THIN; return { ...r, open, lift, state: lift ? 'lift' : 'film' } },
      facts: r => [r.lift ? '—' : `${number(r.thin)} µm`, r.lift ? '—' : `${number(Math.round(r.metal / 5) * 5)} °C`, r.kW < 5 ? '< 5 kW' : number(r.kW < 20 ? r.kW : Math.round(r.kW / 10) * 10) + ' kW'],
      scene: r => ({ exhibit: 'journal', open: r.open, roll: r.rpm / 3000, through: .35, tint: q => /pad|white metal/.test(q.kind) && /[34]$/.test(q.name) && [...OIL, r.lift ? .1 : .4], lines: l => l.lid && r.open || l.flow === 'oil lift' && !r.lift || l.flow === 'oil film' && r.lift ? null : { from: l.flow === 'oil return' ? RETURN : OIL, wide: .010, dash: .16 } })
    },
    thrust: {
      dial: [-40, 100, 5, 100, -40], unit: v => say().thrust.levels[v > 3 ? 0 : v > -3 ? 1 : 2], flip: true,
      work: (v, open) => ({ load: -v / 100, open, ...D.thrust(-v / 100), state: v > 3 ? 'rear' : v > -3 ? 'none' : 'front' }),
      facts: r => [say().thrust.sides[r.load < -.03 ? 0 : r.load < .03 ? 1 : 2], say().thrust.films[Math.abs(r.load) < .03 ? 1 : 0]],
      scene: r => ({ exhibit: 'thrust', open: r.open, roll: 1, through: r.open ? .12 : .35, slide: () => (r.near - r.far) / 500 * PLAY, tint: q => Math.abs(r.load) > .03 && (r.load > 0 ? /front/ : /rear/).test(q.name) && /pad/.test(q.kind) && [...OIL, .2 + .35 * Math.abs(r.load)], lines: l => l.lid && r.open ? null : { from: l.flow === 'oil return' ? RETURN : OIL, wide: .010, dash: .16 } })
    },
    system: {
      dial: [0, 3000, 50, 3000, 100], unit: v => v + (lang === 'zh' ? ' 转/分' : ' rpm'), flip: false,
      work: (v, cut) => { const r = D.film(v), warm = 20 * (v / 3000) ** 1.5; return { ...r, warm, hot: 50 + warm, cut, lift: r.thin < D.THIN, state: cut ? 'cut' : r.thin < D.THIN ? 'slow' : 'run' } },
      facts: r => [r.cut ? '65 °C' : '50 °C', number(r.cut ? 65 + 1.6 * r.warm : r.hot) + ' °C', r.cut ? '2000 L/min' : '3500 L/min'],
      scene: r => ({
        sets: ['engine', 'oil'], look: null, clear: q => /oil|pump|mist|lift/.test(q.kind) || bearing(q) && q.kind !== 'shaft', flames: false, gas: false, roll: r.rpm / 3000, through: .75,
        tint: q => q.kind === (r.cut ? 'emergency pump' : 'oil pump') || r.lift && q.kind === 'lift pump' ? [...OIL, .7] : q.kind === 'oil supply' ? [...OIL, .6] : q.kind === 'oil return' ? [...RETURN, .5] : q.kind === 'lift line' && r.lift && [...OIL, .6],
        lines(l) {
          const runs = { 'oil return': true, 'oil lift': r.lift, 'oil emergency': r.cut }[l.flow] ?? (/^oil/.test(l.flow) && !r.cut)
          return runs ? { from: l.flow === 'oil return' ? RETURN : OIL, wide: l.flow === 'oil lift' ? .012 : .02, dash: .3, speed: r.cut ? .7 : 1 } : null
        }
      })
    }
  })
  // The hum as a sound: only after a press of the button, quiet, with overtones that a small loudspeaker can play.
  const Hum = (() => {
    let audio = null, tone = null, loud = null
    const paint = () => { $('listen').textContent = words()[tone ? 'hush' : 'listen']; $('listen').setAttribute('aria-pressed', !!tone) }
    return {
      stop() { if (tone) { tone.stop(); tone = null; audio.suspend() } if (pick === 'hum') paint() },
      play(r) { if (!tone) return; tone.frequency.setTargetAtTime(r.tone, audio.currentTime, .1); loud.gain.setTargetAtTime(.16 * r.size, audio.currentTime, r.size ? .5 : .25) },
      toggle() {
        if (tone) return this.stop()
        audio ||= new AudioContext(); audio.resume(); tone = audio.createOscillator(); loud = audio.createGain(); loud.gain.value = 0
        tone.setPeriodicWave(audio.createPeriodicWave(new Float32Array(7), new Float32Array([0, .8, .7, .45, .35, .2, .12]))); tone.connect(loud).connect(audio.destination); tone.start(); paint(); this.play(view().work(value, flipped))
      }
    }
  })()
  const key = () => topic === 'cooling' ? 'to ' + pick : topic === 'blades' && pick === 'hpvane' ? 'blade hpvane' : pick
  const view = () => VIEWS[key()], words = () => say()[view().words || pick]

  // ---- state ----
  let topic = 'flow', pick = null, value = 0, flipped = false, demo = null, built = '', phase = 0
  const kept = {}                                            // where each control was left
  const plain = () => topic === 'flow' || topic === 'cycle'
  function choose(next, which) {
    if (pick && !demo) kept[key()] = [value, flipped]     // a demonstration that was left keeps nothing, and plays again
    topic = next; pick = TOPICS[next].includes(which) ? which : TOPICS[next][0] || null
    if (!pick) return
    const { dial, picks, first, flip } = view(), old = kept[key()]
    value = old ? old[0] : picks ? first || picks[0] : dial[3]; flipped = old ? old[1] : flip === true
    demo = old || still.matches || picks ? null : { from: dial[3], to: dial[4], at: -700 }
    if (pick === 'swirl' && !Field.ready) Field.load().then(() => { if (pick === 'swirl' && !plain()) update(false) }, () => {})
  }

  // ---- the page ----
  const button = (text, on, press) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.setAttribute('aria-pressed', on); b.addEventListener('click', press); return b }
  function show() {                                          // after a change of topic, language or mode
    const w = say(), here = $('stage')
    $('topics').setAttribute('aria-label', w.topics)
    $('topics').replaceChildren(...Object.keys(TOPICS).map(id => button(topicName(id), id === topic, () => go(id))))
    here.dataset.topic = topic; here.toggleAttribute('data-split', topic !== 'flow')
    $('aside').classList.toggle('off', plain()); $('graph').classList.toggle('off', !plain()); $('now').classList.toggle('off', !plain()); $('cycle').classList.toggle('off', !plain())
    if (plain()) { Hum.stop(); Stage.scene(null); return }
    const { dial, picks } = view(), v = words()
    $('which').hidden = TOPICS[topic].length < 2; $('which').setAttribute('aria-label', v.which || w.which)
    $('which').replaceChildren(...TOPICS[topic].map(id => button(topic === 'cooling' && w.cooling[id] || w[id].name, id === pick, () => go(topic, id))))
    $('dial-row').hidden = !!picks; $('picks').hidden = !picks
    if (picks) { $('picks').setAttribute('aria-label', v.picks.name); $('picks').replaceChildren(...picks.map(id => button(v.picks[id], id === value, () => { set(id); for (const [i, b] of [...$('picks').children].entries()) b.setAttribute('aria-pressed', picks[i] === id) }))) }
    else { $('dial-name').textContent = v.dial; Object.assign($('dial'), { min: dial[0], max: dial[1], step: dial[2] }) }
    $('listen').hidden = !v.listen || !window.AudioContext; Hum.stop()
    $('flip-row').hidden = v.flip === undefined; $('flip-name').textContent = v.flip || ''; $('flip').checked = flipped
    $('facts').replaceChildren(...v.facts.map(name => { const d = document.createElement('div'), t = document.createElement('dt'); t.textContent = name; d.append(t, document.createElement('dd')); return d }))
    $('aside-note').textContent = v.note
    built = ''; update(true)
  }
  const topicName = id => { const w = say(), first = TOPICS[id][0]; return first && w[first].topic || w[id].name }
  function update(moved = false) {                           // after a change of the control; moved: the camera flies to the view
    const v = view(), w = words(), r = v.work(value, flipped)
    if (v.dial) { $('dial').value = value; put('dial-value', v.unit(value)); $('dial').setAttribute('aria-valuetext', v.unit(value)) }
    const line = (r.safe ? w.say.safe : w.say)[r.state]; $('finding').ariaLive = demo ? 'off' : 'polite'
    put('finding', typeof line === 'function' ? line(number(r.extra)) : line)
    $('finding').classList.toggle('bad', !r.safe && !!BAD[pick]?.includes(r.state))
    v.facts(r).forEach((text, i) => { const d = $('facts').children[i].lastElementChild; write(d, text); d.className = /\d|—/.test(text) && text.length < 16 ? '' : 'text' })
    if (pick === 'hum') Hum.play(r); Stage.scene(v.scene(r), moved); draw(r)
  }
  function settle() {                                        // the longest sentence of the view sets the height, so that nothing below it jumps
    const now = $('finding'), test = now.cloneNode(), { safe, ...rest } = words().say; test.removeAttribute('id'); test.className = 'finding'; now.after(test); let high = 0
    for (const line of Object.values({ ...rest, ...Object.fromEntries(Object.entries(safe || {}).map(([k, v]) => ['safe ' + k, v])) })) { test.textContent = typeof line === 'function' ? line('999') : line; high = Math.max(high, test.offsetHeight) }
    test.remove(); now.style.minHeight = high + 'px'
  }
  function draw(r) {
    const svg = $('figure'), W = Math.max(svg.parentNode.clientWidth, 240), H = Figures.height(pick, W), id = `${key()} ${W} ${lang} ${pick === 'system' && [r.cut, r.lift]}`
    if (pick === 'system' && built === id) return              // its names are buttons, which must not change under a finger
    if (built !== id) { if (!pick || !built || built.split(' ')[0] !== id.split(' ')[0] || svg.viewBox.baseVal.width !== W) settle(); built = id; svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('aria-label', `${say().figure}: ${topic === 'cooling' && say().cooling[pick] || words().name}`) }
    svg.replaceChildren(); svg.setAttribute('role', pick === 'system' ? 'group' : 'img'); Figures[view().words === 'cooling' ? 'cooling' : pick](svg, W, H, r, words().drawn, { value, phase, id: pick, go })
  }
  function go(next, which) {
    if (next === topic && (!which || which === pick)) return
    const same = next === topic
    choose(next, which); page.show(); $(same ? 'which' : 'topics').querySelector('[aria-pressed=true]').focus({ preventScroll: true })
  }
  function set(v) { demo = null; value = v; update(); wake() }
  $('listen').addEventListener('click', () => Hum.toggle()); addEventListener('pagehide', () => Hum.stop())
  $('dial').addEventListener('input', e => set(+e.target.value))
  $('flip').addEventListener('change', e => { if (demo) { value = demo.from; demo = null } flipped = e.target.checked; update(); wake() })
  // The drawing for the cooling air can be pulled as well: along it lie the stages.
  // A finger may also just want to scroll the page: only a sideways pull or a tap counts.
  let from = null, pulling = false
  const pull = e => { const b = $('figure').getBoundingClientRect(), [lo, hi, step] = view().dial, k = Figures.along((e.clientX - b.left) / b.width); set(Math.min(Math.max(Math.round((lo + k * (hi - lo)) / step) * step, lo), hi)) }
  $('figure').addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button) return; if (!Figures.pulls.includes(view().words === 'cooling' ? 'cooling' : pick)) return; from = [e.clientX, e.clientY]; pulling = e.pointerType !== 'touch'; $('figure').setPointerCapture(e.pointerId); if (pulling) pull(e) })
  $('figure').addEventListener('pointermove', e => { if (!e.buttons) from = null; if (!from) return; const x = Math.abs(e.clientX - from[0]), y = Math.abs(e.clientY - from[1]); pulling ||= x > 6 && x > y; if (pulling) pull(e) })
  $('figure').addEventListener('pointerup', e => { if (from && Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 6) pull(e); from = null })
  for (const end of ['pointercancel', 'lostpointercapture']) $('figure').addEventListener(end, () => { from = null })

  return {
    WORDS, show, choose, go, VIEWS, TOPICS,
    get id() { return topic }, get pick() { return pick }, get plain() { return plain() },
    lead: () => topic === 'flow' ? null : plain() ? say().cycle.lead : words().lead,
    read(query) { const t = query.get('topic'); if (Object.hasOwn(TOPICS, t)) choose(t, query.get('of')) },
    write(query) { if (topic !== 'flow') query.set('topic', topic); if (pick && pick !== TOPICS[topic][0]) query.set('of', pick) },
    build() { if (!plain()) update(false) }, hush() { Hum.stop() },
    // The control moves once by itself, there and back, to show what it does. Any touch ends that.
    tick(dt) {
      if (plain()) return false
      phase += dt / 1000
      if (demo && demo.at < 0 && Stage.waiting) return true         // first let the model arrive
      if (!demo) { if (Figures.moves.includes(pick) && !still.matches && Stage.playing) { draw(view().work(value, flipped)); return true } return false }
      demo.at += dt
      const [lo, , step] = view().dial, k = Math.min(Math.max(demo.at / 3600, 0), 1), wave = Math.sin(Math.PI * k) ** 1.4
      value = Math.round((demo.from + (demo.to - demo.from) * wave - lo) / step) * step + lo
      if (k === 1) { value = demo.from; demo = null }
      update(); return true
    }
  }
})()
