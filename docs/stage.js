/* The 3D engine on the page: loads it, and puts the buttons, the part names and the picture that stands in for it around it.
   Without WebGL the drawing stays, and everything else on the page works as before. */
'use strict'
const Stage = (() => {
  const WORDS = {
    en: {
      poses: 'How to show the engine', closed: 'Closed', cut: 'Cut open', apart: 'Apart',
      out: 'Zoom out', in: 'Zoom in', home: 'Back to the first view', pause: 'Stop the movement', play: 'Start the movement', full: 'Full screen',
      canvas: 'The engine in 3D. Arrow keys turn it, plus and minus zoom, 0 goes back to the first view.', missing: 'This part did not load.', each: n => `, ${n} in a ring`,
      kinds: {
        blade: 'Rotor blades', vane: 'Fixed vanes', 'inlet vane': 'Vanes that can turn', 'variable vane': 'Vanes that can turn', lever: 'Vane levers', 'unison ring': 'Ring that moves the levers', actuator: 'Drive of the vanes', disc: 'Rotor disc', shaft: 'Rotor shaft', bearing: 'Bearing',
        strut: 'Struts', cone: 'Cone', seal: 'Seal ring', burner: 'Burners', lance: 'Fuel lances', pipe: 'Pipe', hood: 'Air hood', liner: 'Burner wall', mixer: 'Mixing wedges',
        flame: 'Flame', casing: 'Casing', flange: 'Flange', bolt: 'Bolts', diffuser: 'Diffuser', port: 'Inspection port', support: 'Support', 'lifting eye': 'Lifting eye',
        'air pipe': 'Cooling air pipe', 'bearing pad': 'Bearing pads', 'thrust pad': 'Thrust pads', 'oil line': 'Oil pipe', 'oil tank': 'Oil tank', oil: 'Oil', 'oil pump': 'Main pump and its spare', 'emergency pump': 'Battery pump',
        'lift pump': 'Lift pumps', 'mist fan': 'Fan for oil mist', 'oil cooler': 'Oil coolers', 'oil filter': 'Oil filters', 'oil valve': 'Valve', 'oil supply': 'Oil to the bearings', 'oil return': 'Oil coming back', 'lift line': 'Lift oil pipe',
        airfoil: 'Blade', 'film holes': 'Cooling holes', 'pins and ribs': 'Pins and ribs', root: 'Root', platform: 'Platform', insert: 'Sleeve with small holes', shroud: 'Shroud', 'squealer tip': 'Rim around the tip',
        'bearing housing': 'Bearing housing', 'dowel pin': 'Dowel pins', 'end plate': 'End plates', 'joint bolt': 'Joint bolts', 'lift oil hose': 'Lift oil hoses', 'oil seal': 'Oil seals', 'oil spray bar': 'Oil spray bars', 'oil supply pipe': 'Oil supply', pivot: 'Pivots', 'pivot seat': 'Pivot seats', 'plate bolt': 'Bolts', 'thermocouple wire': 'Temperature wires', 'white metal': 'White metal', 'wire clamp': 'Clamps', 'wire gland': 'Cable glands', 'abradable coat': 'Soft coat', 'dust holes': 'Dust holes', 'impingement plate': 'Plate with jets', 'locking pin': 'Locking pins', 'ring carrier': 'Ring carrier', 'ring segment': 'Ring segments', 'strip seal': 'Strip seals', 'base plate': 'Base', 'ceramic coat': 'Ceramic coat', 'compressor blade': 'Compressor blades', screw: 'Screws', 'turbine blade': 'Turbine blades', 'carrier ring': 'Carrier ring', 'end cover': 'End cover', housing: 'Housing', 'lower levelling plate': 'Lower levelling plates', 'upper levelling plate': 'Upper levelling plates', 'oil drain': 'Oil drain', 'oil inlet': 'Oil inlet', 'shaft and collar': 'Shaft with its collar', 'shaft seal': 'Shaft seal', 'temperature sensor': 'Temperature sensors', 'gas tube': 'Gas tubes', 'half cone': 'Two half cones', 'burner head': 'Burner head', 'hot wall': 'Chamber wall', damper: 'Damper', 'flame monitor': 'Flame monitor', 'front plate': 'Front plate', 'gas pipe': 'Gas pipe', 'air hood': 'Air hood', igniter: 'Igniter', 'cooling jacket': 'Cooling jacket', bolts: 'Bolts', 'pilot lance': 'Pilot lance', 'perforated plate': 'Plate with holes', 'cooling ribs': 'Cooling ribs', 'impingement sheet': 'Sheet with jets', spacer: 'Spacers'
      }
    },
    zh: {
      poses: '显示方式', closed: '闭合', cut: '剖开', apart: '拆开',
      out: '缩小', in: '放大', home: '回到初始视角', pause: '停止转动', play: '继续转动', full: '全屏',
      canvas: '发动机的三维模型。方向键转动，加减键缩放，按 0 回到初始视角。', missing: '这个部件没有加载成功。', each: n => `，一圈 ${n} 个`,
      kinds: {
        blade: '动叶', vane: '静叶', 'inlet vane': '进口可转导叶', 'variable vane': '可转静叶', lever: '导叶摇臂', 'unison ring': '联动环', actuator: '导叶驱动机构', disc: '轮盘', shaft: '转轴', bearing: '轴承',
        strut: '支撑', cone: '锥体', seal: '密封环', burner: '燃烧器', lance: '燃料喷枪', pipe: '管道', hood: '进气罩', liner: '燃烧室壁', mixer: '掺混楔块',
        flame: '火焰', casing: '外壳', flange: '法兰', bolt: '螺栓', diffuser: '扩压段', port: '检查孔', support: '支座', 'lifting eye': '吊耳',
        'air pipe': '冷却空气管', 'bearing pad': '轴承瓦块', 'thrust pad': '推力瓦块', 'oil line': '油管', 'oil tank': '油箱', oil: '滑油', 'oil pump': '主油泵和备用泵', 'emergency pump': '应急油泵',
        'lift pump': '顶轴油泵', 'mist fan': '油雾风机', 'oil cooler': '冷却器', 'oil filter': '过滤器', 'oil valve': '阀门', 'oil supply': '供油管', 'oil return': '回油管', 'lift line': '顶轴油管',
        airfoil: '叶身', 'film holes': '气膜孔', 'pins and ribs': '扰流柱和肋', root: '叶根', platform: '缘板', insert: '带小孔的薄套', shroud: '叶冠', 'squealer tip': '叶顶凹槽',
        'bearing housing': '轴承座', 'dowel pin': '定位销', 'end plate': '端板', 'joint bolt': '中分面螺栓', 'lift oil hose': '顶轴油软管', 'oil seal': '油封', 'oil spray bar': '喷油杆', 'oil supply pipe': '供油管', pivot: '支点', 'pivot seat': '支点座', 'plate bolt': '螺栓', 'thermocouple wire': '测温线', 'white metal': '巴氏合金', 'wire clamp': '线卡', 'wire gland': '引线密封', 'abradable coat': '可磨涂层', 'dust holes': '排尘孔', 'impingement plate': '冲击冷却板', 'locking pin': '定位销', 'ring carrier': '外环支座', 'ring segment': '外环块', 'strip seal': '密封片', 'base plate': '底板', 'ceramic coat': '陶瓷涂层', 'compressor blade': '压气机叶片', screw: '螺钉', 'turbine blade': '涡轮叶片', 'carrier ring': '承载环', 'end cover': '端盖', housing: '轴承壳', 'lower levelling plate': '下平衡块', 'upper levelling plate': '上平衡块', 'oil drain': '回油口', 'oil inlet': '进油口', 'shaft and collar': '轴和推力盘', 'shaft seal': '轴封', 'temperature sensor': '温度探头', 'gas tube': '燃气管', 'half cone': '两个半锥', 'burner head': '燃烧器头部', 'hot wall': '燃烧室壁', damper: '消声器', 'flame monitor': '火焰监测器', 'front plate': '前面板', 'gas pipe': '燃气总管', 'air hood': '进气罩', igniter: '点火器', 'cooling jacket': '冷却夹套', bolts: '螺栓', 'pilot lance': '值班喷枪', 'perforated plate': '多孔板', 'cooling ribs': '冷却肋', 'impingement sheet': '冲击冷却板', spacer: '定距柱'
      }
    }
  }
  // Where the name of each part hangs, how far out its casing reaches there, where the gas leaves the part, and its close-up.
  const TAGS = {
    inlet: [.025, 1.86, 0, { s: .1, zoom: .45, yaw: -52, pitch: 12 }], compressor: [.23, 1.5, .412, { zoom: .44, y: .1, yaw: -24, pitch: 14 }],
    burner1: [.48, 1.95, .532, { zoom: .22, y: .98, yaw: -22, pitch: 8 }], hp: [.572, 1.8, .59, { zoom: .22, y: .7, yaw: -30, pitch: 12 }],
    burner2: [.66, 1.95, .708, { s: .645, zoom: .22, y: .98, yaw: -16, pitch: 8 }], lp: [.81, 1.72, .906, { zoom: .4, y: .1, yaw: 12, pitch: 12 }],
    exhaust: [.95, 1.9, 1, { s: .87, zoom: .46, yaw: 48, pitch: 12 }]
  }
  const host = $('view'), box = $('tags'), layer = $('pins'), tip = $('tip'), lines = $('tag-lines')
  let view = null, asked = false, flat = false, pose = 'cut', start = null, shown = '', seen = '', last = null, tags = {}, widths = {}, at = null, opened = [1, 1], pins = [], marked = null
  const say = () => WORDS[lang]

  const able = () => { try { return !!document.createElement('canvas').getContext('webgl2') } catch { return false } }
  async function load() {
    if (asked) return
    asked = true
    if (!able()) return fail()
    host.dataset.state = 'loading'
    try {
      const { openView } = await import('./view.js')
      view = await openView({ host: $('canvas'), model: 'engine.glb', casing, hub, still: still.matches, room: () => shown === 'run' ? [6, 6] : shown === 'find' ? [24, 22] : host.clientWidth < 460 ? [4, 4] : scene ? [14, 50] : host.clientWidth >= 720 ? [54, pose === 'apart' ? 10 : 46] : [4, 46], on: { pick, hover, move: hang, slow: tools, lost, back: load, home } })
    } catch (e) { console.warn('3D view:', e); return fail() }
    if (last) paint(...last)
    settle(); seen = shown
    if (start && shown === 'learn' && !scene) visit(start)
    start = null
    view.settle(); view.show(!!shown); translate(); host.dataset.state = 'live'
  }
  function lost() { host.dataset.state = 'loading'; delete host.dataset.busy; view = null; asked = false; ready = {} }   // the browser took the graphics away, and will say when they are back
  function visit(id) { const [s, , exit, close] = TAGS[id]; view.look(close.s ?? s, close); MODES.learn.touch(exit) }
  function fail() { host.dataset.state = 'none'; flat = true; $('engine').toggleAttribute('hidden', false); host.hidden = true; view?.show(false); view = null; page.lead() }

  // The same engine serves every mode: to look around in, as a small running engine above the levers, and to carry the gauges.
  function settle() {
    if (!view) return
    if (shown !== 'learn') view.probe(0, false); else if (at !== null) view.probe(at)
    mark(); dress(true)
  }

  // ---- what a topic asks for: what is on the stage, from where it is seen, what moves in it ----
  const FILES = { oil: 'oil.glb', blades: 'blades.glb', journal: 'journal.glb', thrust: 'thrust.glb', tip: 'tip.glb', rows: 'rows.glb', burner1: 'burner.glb' }
  const WITH = { hpblade: 'blades', hpvane: 'blades', compressor: 'blades', lpblade: 'blades' }      // four exhibits share one file, the others have their own
  const FACE = { hpblade: { yaw: 14, pitch: 12, aside: -1.45 }, hpvane: { yaw: 140, pitch: 12, aside: 2.12 }, compressor: { yaw: -28, pitch: 10 }, lpblade: { yaw: 42, pitch: 8 },
    journal: { yaw: -62, pitch: 10 }, thrust: { yaw: -22, pitch: 30 }, tip: { yaw: -28, pitch: 4, reach: .15 }, rows: { yaw: 0, pitch: 50 }, burner1: { yaw: 8, pitch: 10 } }
  let scene = null, ready = {}
  const home = () => scene ? dress(true) : view?.home()
  const wanted = () => shown !== 'learn' || !scene ? undefined : scene.exhibit ? WITH[scene.exhibit] || scene.exhibit : scene.sets?.[1]
  async function fetchPart(need) {                           // the oil system and the single blades come when they are first wanted
    const by = view
    ready[need] = 'asked'; host.dataset.busy = ''
    const how = await by.more(FILES[need], need).then(() => 'here', e => { console.warn('3D view:', e); return 'failed' })
    if (by !== view) return
    ready[need] = how; if (!Object.values(ready).includes('asked')) delete host.dataset.busy
    if (wanted() === need) dress(how === 'here')
  }
  function dress(moved) {
    if (!view) return
    const c = shown === 'learn' && scene || {}, need = wanted()
    if (need && (!ready[need] || moved && ready[need] === 'failed')) fetchPart(need)      // opening the topic again is the second try
    if (ready[need] === 'failed') host.dataset.missing = say().missing; else delete host.dataset.missing
    if (c.exhibit && ready[need] !== 'here') { view.stage([]); view.currents(); return }
    view.pose(shown === 'learn' && !scene ? pose : 'cut')
    const css = getComputedStyle(document.documentElement).getPropertyValue('--clay').trim()
    view.clay([1, 3, 5].map(i => parseInt(css.slice(i, i + 2), 16)))
    view.stage(c.exhibit ? [c.exhibit] : c.sets || ['engine'], c.exhibit ? FACE[c.exhibit] : c.face)
    view.keep(c.keep); view.dim(c.clear); view.only(c.near ? 9.5 : 0)
    view.gas(shown !== 'learn' || !scene); view.currents(c.lines && (l => l.set === (c.exhibit || (/^oil/.test(l.flow) ? 'oil' : 'engine')) ? c.lines(l) : null), c.through)
    const burn = c.flames === false ? [0, 0] : [1, 0]
    view.flame(1, ...c.flame1 || burn); view.flame(2, ...c.flame2 || burn)
    if (shown === 'run') view.vanes(1 - opened[0], opened[1]); else view.vanes(c.vanes || 0, c.pace || 1)
    view.roll(c.roll ?? 1); view.open(c.open); view.slide(c.slide); view.sheet(...c.sheet || [null])
    view.hide(c.hide); view.tint(c.tint); view.ring(c.exhibit, c.exhibit && c.slice)
    if (c.glow) view.mark([Engine.stageAt(c.glow - 1), Engine.stageAt(c.glow)], /blade/, .04); else if (shown === 'learn') view.mark(null)
    if (shown === 'learn') view.probe(at ?? 0, !scene)
    if (moved) c.look ? view.look(...c.look) : view.home()
  }

  const KINDS = { run: { vanes: /vane|lever/, burner1: /burner|liner|lance/, burner2: /burner|liner|lance|mixer/ }, find: { compressor: /blade|^vane/, hp: /blade|vane|disc/, lp: /blade|vane/ } }
  function mark() { const kind = KINDS[shown]?.[marked]; view?.mark(kind ? SPANS[marked] : null, kind) }

  // ---- names and numbered gauges ----
  function hang() {
    if (!view || !shown) return
    layer.hidden = !pins.length || shown === 'learn' && view.away()
    for (const p of pins) { const [x, y] = view.screen(p.s, -p.side * p.r); p.button.style.transform = `translate(${x.toFixed(1)}px, ${(y + p.side * 14).toFixed(1)}px) translate(-50%, -50%)` }
    const show = shown === 'learn' && !scene && host.clientWidth >= 720 && !view.away()
    box.hidden = !show; lines.style.display = show ? '' : 'none'
    if (!show) return
    // The names stand in one row, each as close to its part as the others allow. Its line goes straight up from the part and
    // then across, in a band where all lines keep their order, so they never meet.
    const names = Object.entries(TAGS).map(([id, [s, r]]) => { const [x, y] = view.screen(s, r + (pose === 'apart' ? view.lift : 0)); return { id, x, y, half: (widths[id] ||= tags[id].offsetWidth) / 2 } })
    const groups = []
    let used = 0
    for (const n of names) {                                       // names that would touch share a group, centred on their parts
      n.from = used + n.half; used += 2 * n.half; groups.push({ sum: n.x - n.from, of: [n] })
      for (let a; (a = groups.at(-2)) && a.sum / a.of.length > groups.at(-1).sum / groups.at(-1).of.length;) { const b = groups.pop(); a.sum += b.sum; a.of.push(...b.of) }
    }
    for (const g of groups) for (const n of g.of) n.to = n.from + Math.min(Math.max(g.sum / g.of.length, -8), host.clientWidth - used + 8)
    for (const { id, to } of names) tags[id].style.transform = `translate(${to.toFixed(1)}px, 0) translate(-50%, 0)`
    lines.firstElementChild.setAttribute('d', names.map(({ x, y, to }) => `M${x.toFixed(1)} ${y.toFixed(1)}V44L${to.toFixed(1)} 28`).join(''))
  }
  const COUNTED = ['blade', 'vane', 'inlet vane', 'variable vane', 'burner', 'lance', 'bearing pad', 'thrust pad']
  function name(found) {
    const kind = say().kinds[found.kind]
    if (found.found.set !== 'engine') return kind
    const zone = TEXT[lang].parts[partAt(found.s)]
    return zone + (lang === 'zh' ? '，' + kind : ', ' + kind.toLowerCase()) + (COUNTED.includes(found.kind) ? say().each(found.count) : '')
  }
  function hover(found, x, y) {
    tip.hidden = !found
    if (!found) return
    tip.textContent = name(found); const why = found.found.set !== 'engine' && PART_WHY[lang][found.kind]; if (why) { const small = document.createElement('small'); small.textContent = why; tip.append(small) }
    tip.style.transform = `translate(${Math.min(Math.max(x, tip.offsetWidth / 2), host.clientWidth - tip.offsetWidth / 2)}px, ${y - 18}px) translate(-50%, -100%)`
  }
  function pick(found, x, y, above) {
    hover(found, x, y)
    if (!found) return home()
    if (shown === 'learn') { if (scene) return found.found.set === 'oil' ? view.focus(q => q === found.found) : undefined; view.look(found.s, { y: above }) }
    MODES[shown].touch(found.s)
  }

  // ---- buttons ----
  function setPose(next) { pose = next; view?.pose(next); for (const b of $('poses').children) b.setAttribute('aria-pressed', b.value === pose); if (next !== 'cut' && !scene) view?.home(); remember() }
  function tools() {
    if (!view) return
    const b = $('tool-play'); b.dataset.on = view.playing; b.setAttribute('aria-label', say()[view.playing ? 'pause' : 'play']); b.title = b.getAttribute('aria-label')
    if (!view.playing) MODES.learn.rest()
  }
  function translate() {
    const w = say()
    $('poses').setAttribute('aria-label', w.poses)
    for (const b of $('poses').children) { b.textContent = w[b.value]; b.setAttribute('aria-pressed', b.value === pose) }
    for (const id of ['out', 'in', 'home', 'full']) { $('tool-' + id).setAttribute('aria-label', w[id]); $('tool-' + id).title = w[id] }
    if (view) view.canvas.setAttribute('aria-label', w.canvas), view.canvas.setAttribute('role', 'application')
    widths = {}
    box.replaceChildren(...Object.keys(TAGS).map(id => {
      const b = tags[id] = document.createElement('button'); b.type = 'button'; b.textContent = TEXT[lang].parts[id]
      b.addEventListener('click', () => { visit(id); view.canvas.focus({ preventScroll: true }) })
      return b
    }))
    tip.hidden = true; tools(); hang()
  }
  for (const b of $('poses').children) b.addEventListener('click', () => setPose(b.value))
  $('tool-in').addEventListener('click', () => view?.zoom(.72))
  $('tool-out').addEventListener('click', () => view?.zoom(1.39))
  $('tool-home').addEventListener('click', home)
  $('tool-play').addEventListener('click', () => { view?.play(!view.playing); tools(); wake() })
  still.addEventListener('change', () => { view?.calm(still.matches); tools() })
  if (!document.fullscreenEnabled) $('tool-full').hidden = true
  $('tool-full').addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : host.requestFullscreen())

  function paint(c, burning) { last = [c, burning]; view?.paint(s => rgb(state(c, s).C), burning) }
  return {
    read(query) {
      const p = query.get('view'), part = query.get('part')
      if (['closed', 'apart'].includes(p)) pose = p
      if (Object.hasOwn(TAGS, part)) start = part
    },
    write(query) { if (pose !== 'cut') query.set('view', pose) },
    show(next) {
      if (next !== shown) marked = null
      shown = flat ? '' : next
      host.hidden = !shown; host.classList.toggle('slim', shown !== 'learn'); host.dataset.mode = shown; $('engine').toggleAttribute('hidden', !!shown)
      if (shown) { translate(); load() }
      if (shown !== seen) { pins = []; layer.replaceChildren(); layer.hidden = true }   // each mode hangs up its own
      if (view && shown !== seen) { settle(); seen = shown }
      view?.show(!!shown)
    },
    vanes(...a) { opened = a; if (shown === 'run') view?.vanes(1 - a[0], a[1]) },
    // Light up the part that a lever or a fault belongs to.
    point(id) { if (id !== marked) { marked = id; mark() } },
    // The numbered gauges: list of { id, n, s, side, r, press, near }. Returns their buttons.
    pin(list) {
      pins = list.map(p => {
        const button = document.createElement('button'); button.type = 'button'; button.className = 'pin'; button.textContent = p.n; button.tabIndex = -1; button.ariaHidden = true
        button.addEventListener('click', p.press); button.addEventListener('pointerenter', () => p.near(true)); button.addEventListener('pointerleave', () => p.near(false))
        return { ...p, button }
      })
      layer.replaceChildren(...pins.map(p => p.button)); hang()
      return Object.fromEntries(pins.map(p => [p.id, p.button]))
    },
    paint, probe(s) { at = s; if (shown === 'learn' && !scene) view?.probe(s) }, get view() { return view }, get flat() { return flat }, get playing() { return !!view?.playing },
    get waiting() { return !flat && (!view || 'busy' in host.dataset) }, focus(kind) { view?.focus(q => q.kind === kind) },
    scene(next, moved = true) { scene = next; host.classList.toggle('scene', !!next); dress(moved) }
  }
})()
