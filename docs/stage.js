/* The 3D engine on the page: loads it, and puts the buttons, the part names and the picture that stands in for it around it.
   Without WebGL the drawing stays, and everything else on the page works as before. */
'use strict'
const Stage = (() => {
  const WORDS = {
    en: {
      poses: 'How to show the engine', closed: 'Closed', cut: 'Cut open', apart: 'Apart',
      out: 'Zoom out', in: 'Zoom in', home: 'Show the whole engine', pause: 'Stop the movement', play: 'Start the movement', full: 'Full screen',
      canvas: 'The engine in 3D. Arrow keys turn it, plus and minus zoom, 0 shows all of it.', each: n => `, ${n} in a ring`,
      kinds: {
        blade: 'Rotor blades', vane: 'Fixed vanes', 'inlet vane': 'Vanes that can turn', lever: 'Vane levers', disc: 'Rotor disc', shaft: 'Rotor shaft', bearing: 'Bearing',
        strut: 'Struts', cone: 'Cone', seal: 'Seal ring', burner: 'Burners', lance: 'Fuel lances', pipe: 'Pipe', hood: 'Air hood', liner: 'Burner wall', mixer: 'Mixing wedges',
        flame: 'Flame', casing: 'Casing', flange: 'Flange', bolt: 'Bolts', diffuser: 'Diffuser', port: 'Inspection port', support: 'Support', 'lifting eye': 'Lifting eye'
      }
    },
    zh: {
      poses: '显示方式', closed: '闭合', cut: '剖开', apart: '拆开',
      out: '缩小', in: '放大', home: '显示整机', pause: '停止转动', play: '继续转动', full: '全屏',
      canvas: '发动机的三维模型。方向键转动，加减键缩放，按 0 显示整机。', each: n => `，一圈 ${n} 个`,
      kinds: {
        blade: '动叶', vane: '静叶', 'inlet vane': '可转导叶', lever: '导叶拉杆', disc: '轮盘', shaft: '转轴', bearing: '轴承',
        strut: '支撑', cone: '锥体', seal: '密封环', burner: '燃烧器', lance: '燃料喷枪', pipe: '管道', hood: '进气罩', liner: '燃烧室壁', mixer: '掺混楔块',
        flame: '火焰', casing: '外壳', flange: '法兰', bolt: '螺栓', diffuser: '扩压段', port: '检查孔', support: '支座', 'lifting eye': '吊耳'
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
      view = await openView({ host: $('canvas'), model: 'engine.glb', casing, hub, still: still.matches, room: () => shown === 'run' ? [6, 6] : shown === 'find' ? [24, 22] : host.clientWidth >= 720 ? [54, pose === 'apart' ? 10 : 46] : [4, 4], on: { pick, hover, move: hang, slow: tools, lost, back: load } })
    } catch (e) { console.warn('3D view:', e); return fail() }
    if (last) paint(...last)
    settle(); seen = shown
    if (start && shown === 'learn') visit(start)
    start = null
    view.settle(); view.show(!!shown); translate(); host.dataset.state = 'live'
  }
  function lost() { host.dataset.state = 'loading'; view = null; asked = false }   // the browser took the graphics away, and will say when they are back
  function visit(id) { const [s, , exit, close] = TAGS[id]; view.look(close.s ?? s, close); MODES.learn.touch(exit) }
  function fail() { host.dataset.state = 'none'; flat = true; $('engine').toggleAttribute('hidden', false); host.hidden = true; view?.show(false); view = null; page.lead() }

  // The same engine serves every mode: to look around in, as a small running engine above the levers, and to carry the gauges.
  function settle() {
    if (!view) return
    view.pose(shown === 'learn' ? pose : 'cut'); view.home()
    if (shown !== 'learn') view.probe(0, false); else if (at !== null) view.probe(at)
    if (shown === 'run') view.vanes(...opened); else view.vanes(1, 1)
    mark()
  }

  const KINDS = { run: { vanes: /vane|lever/, burner1: /burner|liner|lance/, burner2: /burner|liner|lance|mixer/ }, find: { compressor: /blade|^vane/, hp: /blade|vane|disc/, lp: /blade|vane/ } }
  function mark() { const kind = KINDS[shown]?.[marked]; view?.mark(kind ? SPANS[marked] : null, kind) }

  // ---- names and numbered gauges ----
  function hang() {
    if (!view || !shown) return
    if (shown === 'find') for (const p of pins) { const [x, y] = view.screen(p.s, -p.side * p.r); p.button.style.transform = `translate(${x.toFixed(1)}px, ${(y + p.side * 14).toFixed(1)}px) translate(-50%, -50%)` }
    const show = shown === 'learn' && host.clientWidth >= 720 && !view.away()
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
  const COUNTED = ['blade', 'vane', 'inlet vane', 'burner', 'lance']
  function name(found) {
    const kind = say().kinds[found.kind], zone = TEXT[lang].parts[partAt(found.s)]
    return zone + (lang === 'zh' ? '，' + kind : ', ' + kind.toLowerCase()) + (COUNTED.includes(found.kind) ? say().each(found.count) : '')
  }
  function hover(found, x, y) {
    tip.hidden = !found
    if (!found) return
    tip.textContent = name(found)
    tip.style.transform = `translate(${Math.min(Math.max(x, 90), host.clientWidth - 90)}px, ${y - 18}px) translate(-50%, -100%)`
  }
  function pick(found, x, y, above) {
    hover(found, x, y)
    if (!found) return view.home()
    if (shown === 'learn') view.look(found.s, { y: above })
    MODES[shown].touch(found.s)
  }

  // ---- buttons ----
  function setPose(next) { pose = next; view?.pose(next); for (const b of $('poses').children) b.setAttribute('aria-pressed', b.value === pose); if (next !== 'cut') view?.home(); remember() }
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
  $('tool-home').addEventListener('click', () => view?.home())
  $('tool-play').addEventListener('click', () => { view?.play(!view.playing); tools() })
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
      host.hidden = !shown; host.classList.toggle('slim', shown !== 'learn'); host.dataset.mode = shown; layer.hidden = shown !== 'find'; $('engine').toggleAttribute('hidden', !!shown)
      if (shown) { translate(); load() }
      if (view && shown !== seen) { settle(); seen = shown }
      view?.show(!!shown)
    },
    vanes(...a) { opened = a; if (shown === 'run') view?.vanes(...a) },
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
    paint, probe(s) { at = s; if (shown === 'learn') view?.probe(s) }, get view() { return view }, get flat() { return flat }
  }
})()
