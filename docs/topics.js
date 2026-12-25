/* The views of "How it works", ordered by their place in the engine. Each one is a 3D picture, one sentence, one control, one drawing and one number; the rest is folded away.
   The numbers come from details.js; the 3D side is asked for through Stage.scene(). */
'use strict'
const Topics = (() => {
  const WORDS = TOPIC_WORDS
  const D = Details, PLACES = { engine: ['flow', 'cycle', 'cost'], compressor: ['vanes', 'shapes', 'cold', 'flutter', 'bleed'], burner1: ['swirl', 'mix', 'back', 'hum', 'damp'], hp: ['tip', 'hpblade', 'hpvane'], burner2: ['time'], lp: ['last'], bearings: ['journal', 'thrust', 'system'] }
  const ALL = Object.values(PLACES).flat(), placeOf = id => Object.keys(PLACES).find(p => PLACES[p].includes(id))
  const OLD = { vanes: 'vanes', flame: 'swirl', cooling: 'cost', blades: 'shapes', oil: 'journal', cycle: 'cycle' }      // links from before the views were ordered by place
  const say = () => WORDS[lang], number = (v, digits = 0) => v.toFixed(digits).replace('-', '−')
  const GREEN = [22, 140, 100], OIL = [196, 138, 20], RETURN = [150, 84, 10]

  // ---- what each view shows: control (min, max, step, start, demo), numbers, 3D, drawing ----
  const rows = q => /inlet vane|variable vane|lever|unison ring|actuator/.test(q.kind)
  const percent = v => number(v < 10 ? v : Math.round(v)) + '%'
  // The opened first burner on the stage: its flame (how much, how far along, how blue, does it beat), and the lines that run in it.
  const burner = (flame, lines = {}) => ({
    exhibit: 'burner1', open: true, flame1: flame, through: .15,
    lines: l => { const how = { air: { from: rgb(575), wide: .012, dash: .35 }, fuel: { from: GREEN, wide: .009, dash: .2 }, cooling: { from: rgb(480), wide: .009, dash: .2, speed: .7 }, back: { from: rgb(1500), to: rgb(1250), wide: .012, dash: .2, speed: .5 }, damper: null, ...lines }[l.flow]; return how || null }
  })
  // The states that something is wrong in: their sentence is written in the warning colour.
  const BAD = {
    vanes: ['stall', 'slant'], swirl: ['over'], mix: ['out', 'much', 'rich', 'home'], back: ['core', 'wall', 'vortex', 'pulse'], hum: ['hums'], damp: ['few', 'more', 'hot'], flutter: ['feeds'], time: ['early', 'late'], cost: ['none', 'few', 'lost'], shapes: ['off', 'stall'],
    hpvane: ['hot'], hpblade: ['hot']
  }
  // key: which of the numbers stays in sight. lid: the exhibit can be closed and opened.
  const VIEWS = {
    vanes: { key: 0,
      dial: [60, 100, 1, 80, 60], unit: v => v + '%', flip: false,
      work(v, f) { const t = D.triangle(v / 100, f); return { ...t, open: f, flow: v / 100, state: t.over > 9 ? 'stall' : t.over > 4 ? 'slant' : f ? 'open' : 'right' } },
      facts: r => [number(r.angle) + '°', number(Math.abs(r.over) < .5 ? 0 : r.over) + '°', r.open && r.flow < 1 ? '—' : number(D.vaneRatio(r.flow))],
      scene: r => ({ look: [.115, { zoom: .42, y: .50, yaw: -30, pitch: 20 }], keep: rows, clear: q => rows(q) || q.s < .4 && /blade|disc|shaft/.test(q.kind), vanes: r.angle / 44, pace: r.flow })
    },
    swirl: { deep: true,                                     // the same flow stands in the 3D picture, so the drawing is folded away
      picks: ['weak', 'strong', 'over'], first: 'strong',
      work: name => ({ name, state: name, ...D.SWIRL[name] }), facts: r => [words().places[r.tip > .05 ? 0 : r.tip > -.05 ? 1 : 2], words().back[+!!r.back]],
      scene: r => ({ ...burner([0], { cooling: null, back: null, air: { from: rgb(575), to: rgb(1520), wide: .010, dash: .3, twist: r.twist, show: .8 } }), sheet: Field.ready ? [Field.picture(r.name), 'burner1', [4 * Field.FROM, 4 * Field.TO, 4 * Field.WALL]] : [null] })
    },
    mix: { key: 1,
      dial: [20, 160, 1, 43, 30], unit: v => v + '%', flip: false,
      work: (v, hydrogen) => D.mix(v / 100, hydrogen),
      facts: r => r.state === 'out' ? ['—', '—'] : [number(Math.round(r.C / 10) * 10) + ' °C', (r.nox < 1 ? '< 1' : number(+r.nox.toPrecision(1))) + ' ppm'],
      // Less fuel: a dimmer flame that burns slower and stands further away.
      scene: r => burner(r.state === 'out' ? [0] : [(r.hydrogen ? .6 : 1) * Math.min(.6 + (r.C - 1426) / 700, 1.5), r.state === 'home' ? -.5 : Math.max(1700 - r.C, 0) / 1700 * .9, r.state === 'rich' ? 0 : 1], r.state === 'out' ? { back: null } : {})
    },
    back: {
      picks: ['core', 'wall', 'vortex', 'pulse'], flip: false,
      work: (way, safe) => ({ way, safe, state: way }), facts: r => [words().fact[r.way]],
      scene: r => burner([1, r.safe ? 0 : -.6, 1, r.way === 'pulse' && !r.safe ? 1 : 0], r.safe && r.way === 'pulse' ? { damper: { from: GREEN, wide: .012, dash: .3 } } : {})
    },
    hum: {
      dial: [2, 8, .1, 5, 2.4], unit: v => v.toFixed(1) + ' ms',
      work: v => D.hum(v), facts: r => [number(r.tone) + ' Hz', r.size ? words().grows : words().fades],
      scene: r => burner([1, 0, 1, r.size], { air: { from: rgb(575), wide: .009, dash: .3, speed: 5 / r.ms, show: .5 }, fuel: { from: GREEN, wide: .012, dash: .2, speed: 5 / r.ms }, back: null, cooling: null })      // a longer way from the fuel to the flame: slower
    },
    damp: { key: 0,
      dial: [0, 1600, 50, 400, 1450], unit: v => String(v), flip: false,
      work: (v, second) => D.holes(v, second),
      facts: r => [percent(Math.round(100 * r.share)), (r.n ? '+' : '') + number(Math.round(r.hotter / 10) * 10) + ' °C', '× ' + number(+r.nox.toPrecision(r.nox < 10 ? 2 : 1), r.nox < 10 ? 1 : 0), (r.growth > 0 ? '+' : '') + number(r.growth, 1) + ' /s'],
      // A wall with as many rows of holes as asked for stands in for the ribbed one. The louder the hum, the more it swings the jets, the slow ones most.
      scene(r) { const rows = r.n / 50, base = burner([.8 + r.hotter / 500, 0, 1, r.size]); return {
        ...base, and: 'liner', through: .1, look: [.6, { zoom: .88, y: 0, yaw: 8, pitch: 10 }],
        hide: q => q.set === 'burner1' ? /^(hot wall|cooling ribs|cooling jacket|bolts|damper|igniter|flame monitor)$/.test(q.kind) : q.how.order > rows || !r.second && /^outer/.test(q.kind),
        lines: l => l.set === 'liner' ? l.order <= rows && (l.flow === 'jet' ? !r.second && { from: rgb(500), to: rgb(640), wide: .018, dash: .24, speed: .9, pulse: .3 * r.size } : r.second && (l.flow === 'thrown' ? { from: rgb(500), wide: .013, dash: .16, speed: .9 } : { from: rgb(520), to: rgb(640), wide: .018, dash: .14, speed: .3, pulse: 1.4 * r.size })) || null
          : null                                             // nothing else moves but the flame
      } }
    },
    flutter: { key: 0,
      dial: [-12, 13, 1, 5, -6], unit: v => words().ways(Math.abs(v), v), flip: false,
      work: (v, unlike) => D.flutter(v, unlike ? D.FLUTTER.offset : 0),
      facts: r => [(r.per > 0 ? '+' : '') + number(100 * r.per) + '%', r.twice ? words().swings(number(r.twice)) : '—'],
      scene: r => ({ exhibit: 'flutter', roll: 0, sway: { ...r, colour: { feeds: [226, 74, 24], edge: [130, 136, 142] }[r.state] || GREEN } })
    },
    time: { key: 0,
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
  // The three slots of the compressor: which gas each one can hold back, and the pipes that carry its air there.
  const SLOTS = { 6: { of: 'wheels', places: [295], s: .81, pipe: /^low.air/, look: [.57, { zoom: .74, y: -.55, yaw: -14, pitch: -10 }] }, 9: { of: 'lpvane', places: [435, 460], s: .72, pipe: /^mid.air/, look: [.55, { zoom: .60, y: -.62, yaw: -14, pitch: -10 }] }, 12: { of: 'hpvane', places: [575, 640], s: .55, pipe: /^$/, look: [.47, { zoom: .52, y: 0, yaw: -16, pitch: 6 }] } }
  VIEWS.bleed = {
    key: 2, picks: [6, 9, 12], first: 9,
    work: stage => ({ ...D.feed(SLOTS[stage].of, stage), stage, state: stage }),
    facts: r => [number(r.bar) + ' bar', number(r.C) + ' °C', number(r.work) + ' kJ/kg', number(D.each(SLOTS[r.stage].of, r.stage).power, 1) + '%'],
    scene: r => { const { places, s, pipe, look } = SLOTS[r.stage]; return {
      look, clear: q => r.stage < 12 && q.kind === 'air pipe' || q.kind === 'vane' && Math.abs(q.s - s) < .012, through: .9, gas: false, glow: r.stage, tint: q => pipe.test(q.name) && [...rgb(r.C), .4],
      lines: l => l.flow === 'cooling' && places.includes(l.degrees) ? { from: rgb(r.C), wide: .026, dash: .4, speed: 1 } : null
    } }
  }
  const cooled = id => ({
    key: 0, dial: [0, 150, 5, 100, 40], unit: v => v + '%', lid: true,
    work(v, open) { const C = D.metal(id, v / 100); return { share: v / 100, C, open, state: C > 880 ? 'hot' : C < 820 ? 'cold' : 'right' } },
    facts: r => [number(r.C) + ' °C', D.PARTS[id].gas + ' °C', D.PARTS[id].air + ' °C'],
    scene: r => ({ exhibit: id, open: r.open, tint: q => q.set === id && /airfoil|holes|ribs/.test(q.kind) && r.C > 880 && [255, 104, 24, Math.min((r.C - 860) / 300, .85)], lines: l => l.flow === 'cooling' && r.share > .02 ? { from: rgb(D.PARTS[id].air), to: rgb(Math.min(r.C, 1250)), wide: .012, dash: .22, show: Math.min(.35 + r.share, 1), speed: .4 + .6 * r.share } : null, through: r.open ? .35 : .12 })
  })
  VIEWS.cost = {
    key: 0, dial: [0, 25, 1, 20, 4], unit: v => v + '%', flip: false,
    work(v, lost) { const r = D.cost(v / 100, lost); return { ...r, state: !v ? 'none' : lost ? 'lost' : v < 14 ? 'few' : v < 24 ? 'right' : 'much' } },
    facts: r => [number(100 * r.power) + '%', `${number(r.points, 1)} ${words().points}`, number(r.exhaust) + ' °C'],
    scene: r => ({ look: null, clear: q => /air pipe|vane/.test(q.kind) && q.s > .3, gas: false, through: .8, lines: l => l.flow === 'cooling' && r.share ? { from: rgb(l.degrees || 500), wide: .012 + .05 * r.share, dash: .4, show: Math.min(.3 + 4 * r.share, 1) } : null })
  }
  VIEWS.shapes = {
    key: 0, dial: [-10, 14, 1, 0, 12], unit: v => (v > 0 ? '+' : '') + number(v) + '°', work: v => D.shapes(v),
    facts: r => [r.compressor, r.turbine].map(v => words().times(v.toFixed(1))),
    scene: r => ({ exhibit: 'rows', through: .3, lines: l => l.flow === (r.state !== 'stall' ? 'air row' : r.off < 0 ? 'air stalled under' : 'air stalled') ? { from: rgb(300), wide: .016, dash: .3 } : l.flow === 'gas row' ? { from: rgb(1250), to: rgb(1050), wide: .012, dash: .3 } : null })
  }
  VIEWS.tip = {
    key: 0, dial: [0, 60, 1, 40, 9], unit: v => `${v} ${words().minutes}`, flip: false,
    work: (v, hot) => D.tip(v, hot),
    facts: r => r.hot && r.min < 25 ? [words().sizes[r.gap > 1.5 ? 0 : r.gap > .6 ? 1 : 2], '—'] : [r.gap.toFixed(1) + ' mm', percent(r.loss)],
    scene: r => ({ exhibit: 'tip', slide: () => r.gap * GAP, through: .25, lines: l => l.flow === 'leak' ? { from: rgb(1250), to: rgb(1100), wide: .008 + .006 * Math.min(r.gap, 3), dash: .25, show: Math.min(.35 + .3 * r.gap, 1) } : l.flow === 'gas' ? { from: rgb(1250), wide: .012, dash: .35, show: .6 } : l.flow === 'cooling' ? { from: rgb(575), wide: .008, dash: .2 } : null })
  }
  VIEWS.hpblade = cooled('hpblade'); VIEWS.hpvane = cooled('hpvane')
  const tall = (id, exhibit) => ({
    key: 0, dial: [0, 100, 1, 50, 100], unit: v => v === 0 ? say()[id].ends[0] : v === 100 ? say()[id].ends[1] : v + '%',
    work: v => ({ f: v / 100, ...D.section(id, v / 100), state: 'any' }), facts: r => [number(r.stagger) + '°', number(Math.abs(r.in - r.out)) + '°'],
    scene: r => ({ exhibit, slice: r.f })
  })
  VIEWS.cold = tall('cold', 'compressor'); VIEWS.last = tall('last', 'lpblade')
  const GAP = .0328, PLAY = .01                               // one millimetre of gap and half the play of the shaft, as the exhibits show them
  const bearing = q => /bearing|pad|seal|oil line/.test(q.kind) || q.kind === 'shaft'
  Object.assign(VIEWS, {
    journal: { key: 0,
      dial: [0, 3000, 50, 3000, 100], unit: v => v + (lang === 'zh' ? ' 转/分' : ' rpm'), lid: true,
      work(v, open) { const r = D.film(v), lift = r.thin < D.THIN; return { ...r, open, lift, state: lift ? 'lift' : 'film' } },
      facts: r => [r.lift ? '—' : `${number(r.thin)} µm`, r.lift ? '—' : `${number(Math.round(r.metal / 5) * 5)} °C`, r.kW < 5 ? '< 5 kW' : number(r.kW < 20 ? r.kW : Math.round(r.kW / 10) * 10) + ' kW'],
      scene: r => ({ exhibit: 'journal', open: r.open, roll: r.rpm / 3000, through: .35, tint: q => /pad|white metal/.test(q.kind) && /[34]$/.test(q.name) && [...OIL, r.lift ? .1 : .4], lines: l => l.lid && r.open || l.flow === 'oil lift' && !r.lift || l.flow === 'oil film' && r.lift ? null : { from: l.flow === 'oil return' ? RETURN : OIL, wide: .010, dash: .16 } })
    },
    thrust: {
      dial: [-40, 100, 5, 100, -40], unit: v => say().thrust.levels[v > 3 ? 0 : v > -3 ? 1 : 2], lid: true,
      work: (v, open) => ({ load: -v / 100, open, ...D.thrust(-v / 100), state: v > 3 ? 'rear' : v > -3 ? 'none' : 'front' }),
      facts: r => [say().thrust.sides[r.load < -.03 ? 0 : r.load < .03 ? 1 : 2], say().thrust.films[Math.abs(r.load) < .03 ? 1 : 0]],
      scene: r => ({ exhibit: 'thrust', open: r.open, roll: 1, through: r.open ? .12 : .35, slide: () => (r.near - r.far) / 500 * PLAY, tint: q => Math.abs(r.load) > .03 && (r.load > 0 ? /front/ : /rear/).test(q.name) && /pad/.test(q.kind) && [...OIL, .2 + .35 * Math.abs(r.load)], lines: l => l.lid && r.open ? null : { from: l.flow === 'oil return' ? RETURN : OIL, wide: .010, dash: .16 } })
    },
    system: { key: 2,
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
      stop() { if (tone) { tone.stop(); tone = null; audio.suspend() } if (words().listen) paint() },
      play(r) { if (!tone) return; tone.frequency.setTargetAtTime(r.tone, audio.currentTime, .1); loud.gain.setTargetAtTime(.16 * r.size, audio.currentTime, r.size ? .5 : .25) },
      toggle() {
        if (tone) return this.stop()
        audio ||= new AudioContext(); audio.resume(); tone = audio.createOscillator(); loud = audio.createGain(); loud.gain.value = 0
        tone.setPeriodicWave(audio.createPeriodicWave(new Float32Array(7), new Float32Array([0, .8, .7, .45, .35, .2, .12]))); tone.connect(loud).connect(audio.destination); tone.start(); paint(); this.play(view().work(value, flipped))
      }
    }
  })()
  const view = () => VIEWS[pick], words = () => say()[pick]

  // ---- state ----
  let pick = 'flow', value = 0, flipped = false, demo = null, built = '', phase = 0
  const kept = {}                                            // where each control was left
  const plain = () => pick === 'flow' || pick === 'cycle', begin = ({ dial, picks, first, flip, lid }) => [picks ? first || picks[0] : dial[3], !!lid || flip === true]
  function choose(next) {
    if (!plain() && !demo) kept[pick] = [value, flipped]     // a demonstration that was left keeps nothing, and plays again
    pick = next
    if (plain()) return
    const { dial, picks } = view(), old = kept[pick];
    [value, flipped] = old || begin(view())
    demo = old || still.matches || picks ? null : { from: dial[3], to: dial[4], at: -700 }
    if (pick === 'swirl' && !Field.ready) Field.load().then(() => { if (pick === 'swirl') update(false) }, () => {})
  }

  // ---- the page ----
  const button = (text, on, press) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.setAttribute('aria-pressed', on); b.addEventListener('click', press); return b }
  // The engine as the menu: its section, cut where one place ends and the next begins. Tap a place to go there.
  const CUTS = { engine: [0, 1], compressor: [0, .42], burner1: [.42, .545], hp: [.545, .602], burner2: [.602, .714], lp: [.714, 1] }
  function map(here) {
    const w = say().places, warm = solve({ ratio: 30, fire: 1250, second: 1 })
    $('map').replaceChildren(...Object.keys(PLACES).map(id => {
      const b = button('', id === here, () => go(PLACES[id].includes(pick) ? pick : last[id] || PLACES[id][0])), svg = add(b, 'svg', { viewBox: '0 0 100 40', preserveAspectRatio: 'none', 'aria-hidden': true })
      b.dataset.place = id
      if (CUTS[id]) {
        const [a, c] = CUTS[id], at = Array.from({ length: 25 }, (_, i) => a + (c - a) * i / 24), side = f => at.map((s, i) => [i / .24, 20 - f(s) * 19]), under = pts => pts.map(([x, y]) => [x, 40 - y])
        const grad = add(add(svg, 'defs'), 'linearGradient', { id: 'gas-' + id }); for (let i = 0; i < 13; i++) add(grad, 'stop', { offset: i / 12, 'stop-color': colour(state(warm, a + (c - a) * i / 12).C) })
        const out = side(casing), inn = side(hub)
        add(svg, 'path', { d: [out.concat([...inn].reverse()), under(out).concat(under(inn).reverse())].map(p => path(p) + 'Z').join(''), fill: `url(#gas-${id})` }); add(svg, 'path', { d: path(inn.concat(under(inn).reverse())) + 'Z', class: 'drum' })
      } else { add(svg, 'path', { d: 'M0 15H82V25H0Z', class: 'drum' }); add(svg, 'path', { d: 'M34 5H66V13H34ZM34 27H66V35H34Z', class: 'pads' }) }
      const [long, short] = w[id]; for (const [text, kind] of [[long, 'long'], [short, 'short']]) { const s = document.createElement('span'); s.className = kind; s.textContent = text; b.append(s) }
      return b
    }))
  }
  const last = {}                                            // the view last seen in each place
  function show() {                                          // after a change of view or language
    const w = say(), here = $('stage'), place = placeOf(pick)
    last[place] = pick; $('map').setAttribute('aria-label', w.map); map(place)
    $('which').setAttribute('aria-label', w.places[place][0]); $('which').replaceChildren(...PLACES[place].map(id => button(w[id].name, id === pick, () => go(id))))
    here.dataset.topic = pick; here.toggleAttribute('data-split', pick !== 'flow')
    $('aside').classList.toggle('off', plain()); $('graph').classList.toggle('off', !plain()); $('now').classList.toggle('off', !plain()); $('cycle').classList.toggle('off', !plain())
    if (plain()) { Hum.stop(); $('lid').hidden = true; ahead(); Stage.scene(null); return }
    const { dial, picks, lid } = view(), v = words()
    $('dial-row').hidden = $('dial').hidden = !!picks; $('picks').hidden = !picks
    $('chartlet').classList.toggle('axis', Figures.pulls.includes(pick))                                      // the control is the axis of the drawing
    if (view().deep) $('facts').before($('chartlet')); else $('switches').before($('chartlet'))
    if (picks) { $('picks').setAttribute('aria-label', v.picks.name); $('picks').replaceChildren(...picks.map(id => button(v.picks[id], id === value, () => { set(id); for (const [i, b] of [...$('picks').children].entries()) b.setAttribute('aria-pressed', picks[i] === id) }))) }
    else { $('dial-name').textContent = v.dial; Object.assign($('dial'), { min: dial[0], max: dial[1], step: dial[2] }) }
    $('lid').hidden = !lid; $('lid').setAttribute('aria-label', w.lid.name); for (const b of $('lid').children) b.textContent = w.lid[b.value]
    $('listen').hidden = !v.listen || !window.AudioContext; Hum.stop()
    $('flip-row').hidden = !v.flip; $('switches').hidden = !v.flip && $('listen').hidden; $('flip-name').textContent = v.flip || ''; $('flip').checked = flipped
    const rows = v.facts.map(name => { const d = document.createElement('div'), t = document.createElement('dt'); t.textContent = name; d.append(t, document.createElement('dd')); return d }), { key } = view()
    numbers = rows.map(d => d.lastElementChild); $('key').replaceChildren(...rows.filter((_, i) => i === key), ...pick === 'swirl' ? [scale(v.drawn[0])] : []); $('facts').replaceChildren(...rows.filter((_, i) => i !== key))
    ahead(); $('reason').textContent = v.lead; $('aside-note').textContent = v.note
    built = ''; update(true)
  }
  function scale(name) {                                     // the colours of the flow in the 3D picture
    const d = document.createElement('div'), t = document.createElement('dt'), n = document.createElement('dd'), bar = document.createElement('i')
    t.textContent = name; bar.style.background = `linear-gradient(90deg, ${Array.from({ length: 9 }, (_, i) => `rgb(${rgb(575 + i / 8 * 945).map(Math.round)})`)})`; n.append('575', bar, '1520 °C'); n.className = 'scale'; d.append(t, n); return d
  }
  let numbers = []
  // One button leads through all views, with the gas, and at the end to the levers.
  const after = () => ALL[ALL.indexOf(pick) + 1]
  function ahead() { $('next').textContent = say().next + (after() ? say()[after()].name : say().run); (plain() ? $('compare') : $('key')).after($('next')); const v = VIEWS[after()]; if (v) Stage.ahead(v.scene(v.work(...begin(v)))) }
  $('next').addEventListener('click', () => { if (!after()) return $('mode-run').click(); go(after()); const up = $('map').getBoundingClientRect().top - 8; if (up < 0) scrollBy({ top: up, behavior: still.matches ? 'auto' : 'smooth' }) })
  function update(moved = false) {                           // after a change of the control; moved: the camera flies to the view
    const v = view(), w = words(), r = v.work(value, flipped)
    if (v.dial) { $('dial').value = value; $('dial').style.setProperty('--at', (value - v.dial[0]) / (v.dial[1] - v.dial[0])); put('dial-value', v.unit(value)); $('dial').setAttribute('aria-valuetext', v.unit(value)) }
    const line = (r.safe ? w.say.safe : w.say)[r.state]; $('finding').ariaLive = demo ? 'off' : 'polite'
    put('finding', typeof line === 'function' ? line(number(r.extra)) : line)
    $('finding').classList.toggle('bad', !r.safe && !!BAD[pick]?.includes(r.state))
    if (w.cure) put('flip-name', w.flip + w.cure[r.way])                    // the switch names the remedy
    v.facts(r).forEach((text, i) => { write(numbers[i], text); numbers[i].className = /\d|—/.test(text) && text.length < 16 ? '' : 'text' })
    if (v.lid) for (const b of $('lid').children) b.setAttribute('aria-pressed', (b.value === 'open') === flipped)
    if (w.listen) Hum.play(r); Stage.scene(v.scene(r), moved); draw(r)
  }
  function settle() {                                        // the longest sentence of the view sets the height, so that nothing below it jumps
    const now = $('finding'), test = now.cloneNode(), { safe, ...rest } = words().say; test.removeAttribute('id'); test.className = 'finding'; test.style.minHeight = ''; now.after(test); let high = 0
    for (const line of Object.values({ ...rest, ...Object.fromEntries(Object.entries(safe || {}).map(([k, v]) => ['safe ' + k, v])) })) { test.textContent = typeof line === 'function' ? line('999') : line; high = Math.max(high, test.offsetHeight) }
    test.remove(); now.style.minHeight = high + 'px'
  }
  function draw(r) {
    const svg = $('figure'), W = Math.max(svg.parentNode.clientWidth, 240), H = Figures.height(pick, W), id = `${pick} ${W} ${lang} ${pick === 'system' && [r.cut, r.lift]}`
    if (pick === 'system' && built === id) return              // its names are buttons, which must not change under a finger
    if (built !== id) { if (!built || built.split(' ')[0] !== id.split(' ')[0] || svg.viewBox.baseVal.width !== W) settle(); built = id; svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('aria-label', `${say().figure}: ${words().name}`) }
    svg.replaceChildren(); svg.setAttribute('role', pick === 'system' ? 'group' : 'img'); Figures[pick](svg, W, H, r, words().drawn, { value, phase, id: pick, go })
  }
  function go(next) {
    if (next === pick) return
    leave()
    const same = placeOf(next) === placeOf(pick)
    choose(next); page.show(); $(same ? 'which' : 'map').querySelector('[aria-pressed=true]').focus({ preventScroll: true })
  }
  function set(v) { demo = null; value = v; update(); wake() }
  $('listen').addEventListener('click', () => Hum.toggle()); addEventListener('pagehide', () => Hum.stop())
  $('dial').addEventListener('input', e => set(+e.target.value))
  const flip = on => { if (demo) { value = demo.from; demo = null } flipped = on; update(); wake() }
  $('flip').addEventListener('change', e => flip(e.target.checked))
  for (const b of $('lid').children) b.addEventListener('click', () => flip(b.value === 'open'))
  for (const d of document.querySelectorAll('.deep')) d.addEventListener('toggle', () => { for (const other of document.querySelectorAll('.deep')) other.open = d.open; if (!plain() && mode === 'learn') { built = ''; update() } })      // whoever opens the details once wants them in the next view too
  // The drawing for the cooling air can be pulled as well: along it lie the stages.
  // A finger may also just want to scroll the page: only a sideways pull or a tap counts.
  let from = null, pulling = false
  const pull = e => { const b = $('figure').getBoundingClientRect(), [lo, hi, step] = view().dial, k = Figures.along((e.clientX - b.left) / b.width); set(Math.min(Math.max(Math.round((lo + k * (hi - lo)) / step) * step, lo), hi)) }
  $('figure').addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button) return; if (!Figures.pulls.includes(pick)) return; from = [e.clientX, e.clientY]; pulling = e.pointerType !== 'touch'; $('figure').setPointerCapture(e.pointerId); if (pulling) pull(e) })
  $('figure').addEventListener('pointermove', e => { if (!e.buttons) from = null; if (!from) return; const x = Math.abs(e.clientX - from[0]), y = Math.abs(e.clientY - from[1]); pulling ||= x > 6 && x > y; if (pulling) pull(e) })
  $('figure').addEventListener('pointerup', e => { if (from && Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 6) pull(e); from = null })
  for (const end of ['pointercancel', 'lostpointercapture']) $('figure').addEventListener(end, () => { from = null })

  return {
    WORDS, show, choose, go, VIEWS, PLACES,
    get pick() { return pick }, get plain() { return plain() },
    read(query) { const old = query.get('topic'), part = query.get('of'), of = /^lpvane$|^wheels$/.test(part) || old === 'cooling' && part === 'hpvane' ? 'bleed' : part; choose(ALL.includes(of) ? of : Object.hasOwn(OLD, old) ? OLD[old] : 'flow') },
    write(query) { if (pick !== 'flow') query.set('of', pick) },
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
