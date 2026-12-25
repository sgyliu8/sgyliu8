/* The page around the modes: language, address and the animation loop. */
'use strict'
const TEXT = {
  en: {
    back: 'Dr Yang Liu', title: 'An engine that burns fuel twice', page: 'Reheat engine, Dr Yang Liu',
    modes: 'What to do with the engine', deep: 'Details', engine: 'Section through the engine',
    parts: { inlet: 'Inlet', compressor: 'Compressor', burner1: 'First burner', hp: 'First turbine', burner2: 'Second burner', lp: 'Second turbine', exhaust: 'Exhaust' }
  },
  zh: {
    back: '刘杨博士', title: '烧两次燃料的发动机', page: '再热燃气轮机，刘杨博士',
    modes: '选择玩法', deep: '细节', engine: '发动机截面',
    parts: { inlet: '进气', compressor: '压气机', burner1: '第一燃烧室', hp: '高压涡轮', burner2: '第二燃烧室', lp: '低压涡轮', exhaust: '排气' }
  }
}

// ---- what is shown, kept in the address so that it can be shared ----
const first = new URLSearchParams(location.hash.slice(1))
let lang = first.get('lang') || (navigator.language.startsWith('zh') ? 'zh' : 'en')
if (!TEXT[lang]) lang = 'en'
let mode = first.get('mode')
if (!Object.hasOwn(MODES, mode)) mode = 'learn'
MODES[mode].read(first)

function remember() {
  const query = new URLSearchParams({ lang })
  if (mode !== 'learn') query.set('mode', mode)
  MODES[mode].write(query)
  try { history[leaving ? 'pushState' : 'replaceState'](null, '', '#' + query) } catch { /* a sandboxed preview may refuse */ }
  leaving = false
}
let leaving = false
const leave = () => { leaving = true }                       // the next change of the address is a step that the back button undoes

const page = { show: () => show(), lead() { const w = MODES[mode].WORDS[lang]; $('lead').hidden = !w.lead || mode === 'learn'; $('lead').textContent = w.lead } }
function translate() {
  document.documentElement.lang = lang
  document.title = TEXT[lang].page
  document.querySelectorAll('[data-t]').forEach(n => {
    const home = n.closest('[data-in]'), words = home ? MODES[home.dataset.in].WORDS[lang] : TEXT[lang]
    n.textContent = words[n.dataset.t]
  })
  for (const name in MODES) $('mode-' + name).textContent = MODES[name].WORDS[lang].name
  $('modes').setAttribute('aria-label', TEXT[lang].modes)
  for (const d of document.querySelectorAll('.deep')) d.firstElementChild.textContent = TEXT[lang].deep
  page.lead()
  $('back').href = 'https://github.com/sgyliu8' + (lang === 'zh' ? '/sgyliu8/blob/main/README.zh.md' : '')
  $('lang').textContent = lang === 'zh' ? 'English' : '中文'; $('lang').lang = lang === 'zh' ? 'en' : 'zh'
}
function build() {
  drawEngine(MODES[mode].spots(), TEXT[lang], MODES[mode].slim)
  MODES[mode].build(); MODES[mode].settle(); wake()
}
function show() {
  document.querySelectorAll('[data-in]').forEach(n => { n.hidden = n.dataset.in !== mode })
  for (const name in MODES) $('mode-' + name).setAttribute('aria-pressed', name === mode)
  Stage.show(mode); if (mode === 'learn') Topics.show(); else { Topics.hush(); delete $('stage').dataset.split; delete $('stage').dataset.topic; $('lid').hidden = true }
  translate(); build(); remember()
  $('stage').dataset.ready = ''
}

// ---- one loop, running only while something moves ----
let frame = 0, last = 0
function tick(now) {
  const dt = Math.min(now - last, 50); last = now
  frame = 0
  if (MODES[mode].tick(dt) && !frame) frame = requestAnimationFrame(tick)
}
function wake() { if (!frame) { last = performance.now(); frame = requestAnimationFrame(tick) } }

for (const name in MODES) $('mode-' + name).addEventListener('click', () => { if (name !== mode) { leave(); mode = name; show() } })
$('lang').addEventListener('click', () => { lang = lang === 'zh' ? 'en' : 'zh'; show() })
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { readPalette(); build() })
still.addEventListener('change', wake)
addEventListener('popstate', () => {                         // the back button, or a link pasted into the open tab
  const query = new URLSearchParams(location.hash.slice(1)); if (TEXT[query.get('lang')]) lang = query.get('lang')
  mode = Object.hasOwn(MODES, query.get('mode')) ? query.get('mode') : 'learn'; MODES[mode].read(query); show()
})
let width = 0
new ResizeObserver(() => { const w = $('stage').clientWidth; if (w !== width) { width = w; build() } }).observe($('stage'))

readPalette(); width = $('stage').clientWidth; show()
