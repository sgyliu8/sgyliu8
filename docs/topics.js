/* The topics of "How it works". Each one is a view of the 3D engine, one sentence, one control, one drawing and a few numbers.
   The numbers come from details.js; the 3D side is asked for through Stage.scene(). */
'use strict'
const Topics = (() => {
  const WORDS = {
    en: {
      topics: 'What to look at', which: 'Which one', figure: 'Drawing',
      flow: { name: 'Flow' }, cycle: { name: 'T–s', lead: 'Squeeze, heat, expand, heat again, expand again. Press a number to see where it happens.' },
      vanes: {
        name: 'Vanes', lead: 'Closing the vanes lets in less air, and it still meets the blades at nearly the same angle.',
        dial: 'Air flow', flip: 'Leave the vanes open', facts: ['Vanes closed by', 'Air off the blade angle by', 'Pressure ratio'],
        say: { right: 'The drive shaft on top turns all four rows, the rear ones less.', open: 'Still close to the right angle. Now reduce the air flow.', slant: 'Now the air meets the blades at a slant.', stall: 'The air breaks away from the blades: the compressor can stall.' },
        note: 'How far the vanes turn is only an example; the flow curve is from a published study of another compressor.',
        drawn: ['vane', 'blade', 'air', 'as the blade sees it']
      },
      swirl: {
        topic: 'Flame', name: 'First burner', lead: 'The first burner holds its flame by swirl: hot gas flows back along the middle and keeps lighting new fuel.',
        dial: 'Swirl', levels: ['weak', 'medium', 'strong'], facts: ['Air arrives at', 'Gas leaves at', 'Oxygen used'], lean: 'under half', none: 'none',
        say: { off: 'Too little swirl: nothing flows back, and the flame is blown away.', on: 'The hot gas flows back, and the flame stands at the mouth.' },
        note: 'The drawing shows the principle, not a calculation. Little fuel in much air keeps the flame cool and the exhaust clean.', drawn: ['fuel and air', 'hot gas flows back', 'flame']
      },
      time: {
        topic: 'Flame', name: 'Second burner', lead: 'The second burner needs no spark: the gas is so hot that the fuel lights by itself.',
        dial: 'Gas arriving', facts: ['Lights after about', 'By then it has moved'],
        say: { early: 'Too early: the flame climbs into the mixing duct and overheats its walls.', right: 'The flame sits where the duct suddenly widens.', late: 'Too late: the flame drifts downstream and may not burn out.' },
        note: 'Calculated for natural gas with 5 % ethane at 15 bar and 200 m/s; true within a factor of two.', drawn: ['in the right place', 'time until it lights']
      },
      cooling: {
        topic: 'Cooling', which: 'Where the air goes', hpvane: 'HP vane', lpvane: 'LP vane 1', wheels: 'LP vane 3', lead: 'Cooling air comes from the compressor. It needs a little more pressure than the hot gas it meets.',
        dial: 'Taken after stage', facts: ['Air pressure', 'Air temperature', 'Work spent on it'],
        say: { back: 'Not enough pressure to keep the hot gas out of the vane.', between: 'Enough pressure, but no slot here. The slots are behind stages 6, 9 and 12.', right: 'The first slot with enough pressure.', waste: n => `It works, but the air is hotter and costs ${n} kJ/kg more.` },
        note: 'About a fifth of the air is used for cooling. The cycle on this page leaves it out.', drawn: ['hot gas', 'air']
      },
      cold: {
        topic: 'Blades', name: 'Compressor', lead: 'The tip moves faster than the foot, so the blade is twisted all the way up.',
        dial: 'Height', ends: ['foot', 'tip'], facts: ['Angle to the shaft', 'Air turned by'], note: 'Single blades have true proportions. In the engine they are slimmer, so that all rows fit.', drawn: ['foot', 'tip', 'air', 'blade moves'], say: { any: 'Thin, and hardly curved at the tip.' }
      },
      hpvane: {
        topic: 'Blades', name: 'HP vane', lead: 'Inside the vane, air jets from a thin sleeve onto the wall, then leaves through small holes.',
        dial: 'Cooling air', flip: 'Open it', facts: ['Metal', 'Gas', 'Cooling air'], say: { hot: 'Too hot. About 30 °C more halves the life of the metal.', right: 'Cool enough to last.', cold: 'Cooler than needed: air that could have done work.' },
        note: 'A first estimate with a ceramic coat and an air film. The holes are drawn larger than they are.', drawn: ['metal', 'gas', 'air', 'lasts']
      },
      hpblade: {
        topic: 'Blades', name: 'HP blade', lead: 'The blade is hollow. Cool air winds through it and leaves by small holes, laying a film over the surface.',
        dial: 'Cooling air', flip: 'Open it', facts: ['Metal', 'Gas, as the blade feels it', 'Cooling air'], say: { hot: 'Too hot. About 30 °C more halves the life of the metal.', right: 'Cool enough to last.', cold: 'Cooler than needed: air that could have done work.' },
        note: 'A first estimate with a ceramic coat and an air film. The holes are drawn larger than they are.', drawn: ['metal', 'gas', 'air', 'lasts']
      },
      last: {
        topic: 'Blades', name: 'Last blade', lead: 'The longest blade. It needs no cooling, and its tip locks into its neighbours to prevent flutter.',
        dial: 'Height', ends: ['foot', 'tip'], facts: ['Angle to the shaft', 'Gas turned by'], note: 'Single blades have true proportions. In the engine they are slimmer, so that all rows fit.', drawn: ['foot', 'tip', 'gas', 'blade moves'], say: { any: 'Thick and strongly curved at the foot, thinner and less curved at the tip.' }
      },
      journal: {
        topic: 'Oil', name: 'Bearing', lead: 'The rotor floats on a film of oil about as thin as a hair.',
        dial: 'Speed', facts: ['Oil film, about', 'Heat in the oil, about', 'Oil leaves at'],
        say: { lift: 'Too slow for a film of its own: oil under high pressure lifts the shaft.', film: 'The shaft drags oil into the narrowing gap, and that carries the rotor.' },
        note: 'The bearing is 45 cm across and carries 40 tonnes. A rough estimate; the gap is drawn 500 times larger.', drawn: ['oil', 'pressure', 'lift oil']
      },
      thrust: {
        topic: 'Oil', name: 'Thrust bearing', lead: 'The gas pushes the rotor along its axis. Pads on both sides of a collar hold it.',
        dial: 'Push of the gas', levels: ['to the rear', 'none', 'to the front'], facts: ['Carried by', 'Oil film there'], sides: ['the rear pads', 'both sides', 'the front pads'], films: ['thin', 'thick'],
        say: { any: 'While starting, the push can reverse. That is why there are pads on both sides.' }, note: 'The gaps are drawn far larger than they are.', drawn: ['collar', 'pads']
      },
      system: {
        topic: 'Oil', name: 'Oil system', lead: 'Oil goes from the tank through cooler and filter to the bearings, and runs back by its own weight.',
        dial: 'Speed', flip: 'Power cut', facts: ['Oil to the bearings', 'Oil coming back', 'Flow'],
        say: { run: 'The main pump supplies all bearings.', slow: 'The main pump runs, and a small high-pressure pump lifts the shaft.', cut: 'Pumps on batteries take over, bypassing cooler and filter, until the rotor stands still.' },
        note: 'About 2 MW of heat for engine and generator, around 1 % of the output. Rounded values for a 200 to 300 MW machine.', drawn: ['tank', 'main pump', 'battery pump', 'lift pump', 'cooler', 'filter', 'bearings', 'back']
      }
    },
    zh: {
      topics: '看什么', which: '选择对象', figure: '示意图',
      flow: { name: '气流' }, cycle: { name: '温熵图', lead: '压缩、加热、膨胀、再加热、再膨胀。点数字，看它发生在哪里。' },
      vanes: {
        name: '导叶', lead: '关小导叶，进来的空气变少，却仍以几乎相同的角度迎向叶片。',
        dial: '空气流量', flip: '导叶保持全开', facts: ['导叶关小', '来流偏离叶片角度', '压比'],
        say: { right: '顶上一根驱动轴带动四排导叶，越靠后转得越少。', open: '角度还差不多。再把流量调小试试。', slant: '空气开始斜着撞上叶片。', stall: '气流从叶片上脱开，压气机可能失速。' },
        note: '导叶转多少只是示例；流量曲线取自另一台压气机的公开研究。',
        drawn: ['导叶', '动叶', '气流', '叶片看到的气流']
      },
      swirl: {
        topic: '燃烧', name: '第一燃烧室', lead: '第一燃烧室靠旋转稳住火焰：中间的热气往回流，不断点燃新燃料。',
        dial: '旋流', levels: ['弱', '中', '强'], facts: ['空气进来', '燃气离开', '用掉的氧气'], lean: '不到一半', none: '没有',
        say: { off: '旋转太弱：没有热气回流，火焰被吹走。', on: '热气往回流，火焰稳在出口。' },
        note: '示意原理，不是计算结果。少量燃料配大量空气，火焰不会太热，排放才低。', drawn: ['燃料和空气', '热气回流', '火焰']
      },
      time: {
        topic: '燃烧', name: '第二燃烧室', lead: '第二燃烧室不用点火：气流已经够热，燃料混进去会自己烧起来。',
        dial: '来流温度', facts: ['大约多久点燃', '这时已经走过'],
        say: { early: '太早：火焰窜进混合段，会烧坏壁面。', right: '火焰正好落在流道突然变宽的地方。', late: '太晚：火焰漂向下游，可能烧不完。' },
        note: '按含 5% 乙烷的天然气、15 bar、200 m/s 计算，误差在两倍以内。', drawn: ['位置正好', '点燃所需时间']
      },
      cooling: {
        topic: '冷却', which: '空气送到哪里', hpvane: '高压导叶', lpvane: '低压导叶 1', wheels: '低压导叶 3', lead: '冷却空气取自压气机。压力比它遇到的高温燃气高一点就够。',
        dial: '在第几级后引气', facts: ['空气压力', '空气温度', '压缩耗功'],
        say: { back: '压力不够，挡不住高温燃气倒灌。', between: '压力够，但这里没有引气口。引气口在第 6、9、12 级后。', right: '这是第一个压力够用的引气口。', waste: n => `能用，但空气更热，每千克多花 ${n} kJ。` },
        note: '大约五分之一的空气用于冷却；本页的循环计算没有计入。', drawn: ['高温燃气', '空气']
      },
      cold: {
        topic: '叶片', name: '压气机', lead: '叶尖比叶根走得快，所以叶片从下到上一路拧过去。',
        dial: '高度', ends: ['叶根', '叶尖'], facts: ['与轴线夹角', '气流转折'], note: '单个叶片按真实比例绘制；整机里画得更窄，才放得下所有级。', drawn: ['叶根', '叶尖', '空气', '叶片转动'], say: { any: '叶尖很薄，几乎是平的。' }
      },
      hpvane: {
        topic: '叶片', name: '高压导叶', lead: '导叶里有一层带孔的薄套，空气先喷到内壁上，再从小孔流出。',
        dial: '冷却空气', flip: '打开看里面', facts: ['金属', '燃气', '冷却空气'], say: { hot: '太热。再高约 30 °C，金属寿命就减半。', right: '温度合适，能长期工作。', cold: '冷过头了：这些空气本来可以做功。' },
        note: '初步估算，含陶瓷涂层和气膜。小孔画得比实际大。', drawn: ['金属', '燃气', '空气', '耐用']
      },
      hpblade: {
        topic: '叶片', name: '高压动叶', lead: '叶片是空心的。冷空气在里面来回走，再从小孔流出，在表面盖上一层气膜。',
        dial: '冷却空气', flip: '打开看里面', facts: ['金属', '叶片感受到的燃气', '冷却空气'], say: { hot: '太热。再高约 30 °C，金属寿命就减半。', right: '温度合适，能长期工作。', cold: '冷过头了：这些空气本来可以做功。' },
        note: '初步估算，含陶瓷涂层和气膜。小孔画得比实际大。', drawn: ['金属', '燃气', '空气', '耐用']
      },
      last: {
        topic: '叶片', name: '末级动叶', lead: '最长的叶片，不需要冷却；叶尖和相邻叶片互相扣住，不容易颤振。',
        dial: '高度', ends: ['叶根', '叶尖'], facts: ['与轴线夹角', '气流转折'], note: '单个叶片按真实比例绘制；整机里画得更窄，才放得下所有级。', drawn: ['叶根', '叶尖', '燃气', '叶片转动'], say: { any: '叶根厚、弯得厉害，越往叶尖越薄、越平缓。' }
      },
      journal: {
        topic: '滑油', name: '支撑轴承', lead: '转子浮在一层油膜上，油膜和头发丝差不多薄。',
        dial: '转速', facts: ['油膜厚度，约', '油里的热量，约', '出油温度'],
        say: { lift: '转得太慢，形不成油膜：由高压油把轴顶起来。', film: '轴把油带进越来越窄的缝里，油压托住转子。' },
        note: '轴承直径 45 厘米，承重 40 吨。粗略估算；图中间隙放大 500 倍。', drawn: ['油', '油压', '顶轴油']
      },
      thrust: {
        topic: '滑油', name: '推力轴承', lead: '燃气把转子往一头推，推力盘两侧的瓦块把它顶住。',
        dial: '燃气推力', levels: ['向后', '没有', '向前'], facts: ['受力', '那里的油膜'], sides: ['后侧瓦块', '两侧相同', '前侧瓦块'], films: ['薄', '厚'],
        say: { any: '启动时推力可能反过来，所以两侧都有瓦块。' }, note: '图中间隙远大于实际。', drawn: ['推力盘', '瓦块']
      },
      system: {
        topic: '滑油', name: '滑油系统', lead: '油从油箱出发，经冷却器和过滤器送到各个轴承，再靠自重流回来。',
        dial: '转速', flip: '断电', facts: ['供油温度', '回油温度', '流量'],
        say: { run: '主油泵给所有轴承供油。', slow: '主油泵照常供油，另有一台小高压泵把轴顶起来。', cut: '蓄电池带动的油泵接手，绕过冷却器和过滤器，直到转子停稳。' },
        note: '燃机和发电机合计约 2 MW 热量，占输出的 1% 左右。按 200–300 MW 机组取整。', drawn: ['油箱', '主油泵', '应急油泵', '顶轴油泵', '冷却器', '过滤器', '轴承', '回油']
      }
    }
  }
  const D = Details, TOPICS = { flow: [], cycle: [], vanes: ['vanes'], flame: ['swirl', 'time'], cooling: ['hpvane', 'lpvane', 'wheels'], blades: ['hpblade', 'hpvane', 'cold', 'last'], oil: ['journal', 'thrust', 'system'] }
  const say = () => WORDS[lang], number = (v, digits = 0) => v.toFixed(digits).replace('-', '−')
  const GREEN = [22, 140, 100], OIL = [196, 138, 20], BACK = [226, 92, 24], RETURN = [150, 84, 10]

  // ---- what each view shows: control (min, max, step, start, demo), numbers, 3D, drawing ----
  const rows = q => /inlet vane|variable vane|lever|unison ring|actuator/.test(q.kind)
  const VIEWS = {
    vanes: {
      dial: [60, 100, 1, 80, 60], unit: v => v + '%', flip: false, turned: true,
      work(v, f) { const t = D.triangle(v / 100, f); return { ...t, open: f, flow: v / 100, state: t.over > 9 ? 'stall' : t.over > 4 ? 'slant' : f ? 'open' : 'right' } },
      facts: r => [number(r.angle) + '°', number(Math.abs(r.over) < .5 ? 0 : r.over) + '°', r.open && r.flow < 1 ? '—' : number(D.vaneRatio(r.flow))],
      scene: r => ({ look: [.115, { zoom: .42, y: .50, yaw: -30, pitch: 20 }], keep: rows, clear: q => rows(q) || q.s < .4 && /blade|disc|shaft/.test(q.kind), vanes: r.angle / 44, pace: r.flow })
    },
    swirl: {
      dial: [0, 100, 1, 85, 20], unit: v => say().swirl.levels[v < 45 ? 0 : v < 70 ? 1 : 2],
      work: v => ({ v: v / 100, back: Math.min(Math.max((v - 40) / 35, 0), 1), state: v < 45 ? 'off' : 'on' }),
      facts: r => r.state === 'off' ? ['575 °C', '575 °C', say().swirl.none] : ['575 °C', '1250 °C', say().swirl.lean],
      scene: r => ({
        look: [.515, { zoom: .165, y: .42, yaw: -20, pitch: 10 }], keep: q => /^(burner|flame)$/.test(q.kind) && q.s < .58, near: true, through: .35, flame1: [r.state === 'on' ? 1 : .35, r.state === 'on' ? .10 * (1 - r.back) : .62],
        lines: l => l.flow === 'swirl' ? { from: rgb(575), wide: .0065, dash: .5, speed: .7 + .5 * r.v, twist: r.v } : l.flow === 'back' && r.back > .05 ? { from: rgb(1500), to: rgb(1250), wide: .011, dash: .16, show: r.back, speed: .6 * r.back } : /^gas/.test(l.name) ? { from: GREEN, wide: .007, dash: .3, speed: .8 } : null
      })
    },
    time: {
      dial: [970, 1130, 5, 1030, 1100], unit: v => v + ' °C',
      work(v) { const r = D.ignition(v); return { ...r, C: v, state: r.where } },
      facts: r => [r.ms.toFixed(1) + ' ms', number(r.metres * 100) + ' cm'],
      scene: r => ({
        look: [.68, { zoom: .20, y: .25, yaw: -14, pitch: 8 }], keep: q => /^(lance|flame|mixer)$/.test(q.kind) && q.angles.length > 1 && q.s > .58, clear: q => /^(lance|flame)$/.test(q.kind), near: true, through: .6,
        flame2: [r.state === 'late' ? Math.max(1.55 - .5 * r.lengths, .35) : 1, r.lengths < 1 ? (r.lengths - 1) * .55 : Math.min((r.lengths - 1) * .5, .6)],
        lines: l => /^vortex [01]/.test(l.name) ? { from: rgb(r.C), wide: .007, dash: .5 } : l.flow === 'fuel 2' ? { from: GREEN, wide: .007, dash: .25, speed: .8 } : null
      })
    }
  }
  const TO = { hpvane: { places: [575, 640], s: .55 }, lpvane: { places: [435, 460], s: .72 }, wheels: { places: [295], s: .81 } }
  const SLOT = { hpvane: 12, lpvane: 9, wheels: 6 }
  const feed = (id, demo) => ({
    words: 'cooling', dial: [4, 12, 1, SLOT[id], demo], unit: v => String(v),
    work(v) { const r = D.feed(id, v); return { ...r, stage: v, state: r.verdict } },
    facts: r => [number(r.bar, 1) + ' bar', number(r.C) + ' °C', number(r.work) + ' kJ/kg'],
    scene: r => ({
      look: { hpvane: [.47, { zoom: .52, y: 0, yaw: -16, pitch: 6 }], lpvane: [.55, { zoom: .60, y: -.62, yaw: -14, pitch: -10 }], wheels: [.57, { zoom: .74, y: -.55, yaw: -14, pitch: -10 }] }[id],
      clear: q => id !== 'hpvane' && q.kind === 'air pipe' || q.kind === 'vane' && Math.abs(q.s - TO[id].s) < .012, through: .9, gas: false, glow: r.stage, tint: q => (id === 'lpvane' ? /^mid.air/ : id === 'wheels' ? /^low.air/ : /^$/).test(q.name) && r.state !== 'between' && [...rgb(r.state === 'back' ? 1250 : r.C), .4],
      lines: l => l.flow !== 'cooling' || !TO[id].places.includes(l.degrees) || r.state === 'between' ? null : r.state === 'back' ? { from: rgb(1500), to: rgb(1250), wide: .026, dash: .4, speed: -.8 } : { from: rgb(r.C), wide: .026, dash: .4, speed: 1 }
    })
  })
  for (const [id, demo] of [['hpvane', 11], ['lpvane', 8], ['wheels', 4]]) VIEWS['to ' + id] = feed(id, demo)
  const cooled = id => ({
    dial: [0, 150, 5, 100, 40], unit: v => v + '%', flip: true, turned: true,
    work(v, open) { const C = D.metal(id, v / 100); return { share: v / 100, C, open, state: C > 880 ? 'hot' : C < 820 ? 'cold' : 'right' } },
    facts: r => [number(r.C) + ' °C', D.PARTS[id].gas + ' °C', D.PARTS[id].air + ' °C'],
    scene: r => ({ exhibit: id, open: r.open, tint: q => q.set === id && /airfoil|holes|ribs/.test(q.kind) && r.C > 880 && [255, 104, 24, Math.min((r.C - 860) / 300, .85)], lines: l => l.flow === 'cooling' && r.share > .02 ? { from: rgb(D.PARTS[id].air), to: rgb(Math.min(r.C, 1250)), wide: .012, dash: .22, show: Math.min(.35 + r.share, 1), speed: .4 + .6 * r.share } : null, through: r.open ? .35 : .12 })
  })
  VIEWS.hpblade = cooled('hpblade'); VIEWS['blade hpvane'] = { words: 'hpvane', ...cooled('hpvane') }
  const tall = (id, exhibit) => ({
    dial: [0, 100, 1, 50, 100], unit: v => v === 0 ? say()[id].ends[0] : v === 100 ? say()[id].ends[1] : v + '%',
    work: v => ({ f: v / 100, ...D.section(id, v / 100), state: 'any' }), facts: r => [number(r.stagger) + '°', number(Math.abs(r.in - r.out)) + '°'],
    scene: r => ({ exhibit, slice: r.f })
  })
  VIEWS.cold = tall('cold', 'compressor'); VIEWS.last = tall('last', 'lpblade')
  const bearing = q => /bearing|pad|seal|oil line/.test(q.kind) || q.kind === 'shaft', pads = q => /pad$/.test(q.kind) && q.s < .2, front = q => q.s < .3 && /inlet|vane|blade|disc|lever|unison|actuator|strut/.test(q.kind)
  Object.assign(VIEWS, {
    journal: {
      dial: [0, 3000, 50, 3000, 100], unit: v => v + (lang === 'zh' ? ' 转/分' : ' rpm'),
      work(v) { const r = D.film(v), lift = r.thin < D.THIN; return { ...r, lift, state: lift ? 'lift' : 'film' } },
      facts: r => [r.lift ? '—' : Math.round(r.thin / 10) * 10 + ' µm', r.kW < 1 ? '< 1 kW' : number(r.kW < 10 ? r.kW : Math.round(r.kW / 10) * 10) + ' kW', number(r.hot) + ' °C'],
      scene: r => ({ look: [.024, { zoom: .10, y: -.12, yaw: -34, pitch: -4 }], tint: q => q.kind === 'bearing pad' && [...OIL, r.lift ? .1 : .45], keep: pads, hide: front, clear: bearing, flames: false, roll: r.rpm / 3000, gas: false, sets: ['engine', 'oil'], through: .9, lines: l => /front/.test(l.name) && (l.flow === 'oil lift' ? r.lift : /supply|return/.test(l.flow)) ? { from: l.flow === 'oil return' ? RETURN : OIL, wide: .012, dash: .10 } : null })
    },
    thrust: {
      dial: [-40, 100, 5, 100, -40], unit: v => say().thrust.levels[v < -3 ? 0 : v < 3 ? 1 : 2],
      work: v => ({ load: v / 100, ...D.thrust(v / 100), state: 'any' }),
      facts: r => [say().thrust.sides[r.load < -.03 ? 0 : r.load < .03 ? 1 : 2], say().thrust.films[Math.abs(r.load) < .03 ? 1 : 0]],
      scene: r => ({ tint: q => q.kind === 'thrust pad' && Math.abs(r.load) > .03 && [...OIL, .35 + .4 * Math.abs(r.load), r.load > 0 ? -4.64 : -4.576, .032], look: [.0375, { zoom: .07, y: 0, yaw: -20, pitch: 10 }], keep: q => q.kind === 'thrust pad', hide: front, clear: bearing, flames: false, gas: false })
    },
    system: {
      dial: [0, 3000, 50, 3000, 100], unit: v => v + (lang === 'zh' ? ' 转/分' : ' rpm'), flip: false,
      work: (v, cut) => { const r = D.film(v); return { ...r, cut, lift: r.thin < D.THIN, state: cut ? 'cut' : r.thin < D.THIN ? 'slow' : 'run' } },
      facts: r => [r.cut ? '65 °C' : '50 °C', number(r.cut ? r.hot + 15 : r.hot) + ' °C', r.cut ? '2000 L/min' : '3500 L/min'],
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
    const { dial, turned, flip } = view(), old = kept[key()]
    value = old ? old[0] : dial[3]; flipped = old ? old[1] : flip === true
    demo = old || still.matches ? null : { from: dial[3], to: dial[4], at: -700 }
  }

  // ---- the page ----
  const button = (text, on, press) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.setAttribute('aria-pressed', on); b.addEventListener('click', press); return b }
  function show() {                                          // after a change of topic, language or mode
    const w = say(), here = $('stage')
    $('topics').setAttribute('aria-label', w.topics)
    $('topics').replaceChildren(...Object.keys(TOPICS).map(id => button(topicName(id), id === topic, () => go(id))))
    here.dataset.topic = topic; here.toggleAttribute('data-split', topic !== 'flow')
    $('aside').classList.toggle('off', plain()); $('graph').classList.toggle('off', !plain()); $('now').classList.toggle('off', !plain()); $('cycle').classList.toggle('off', !plain())
    if (plain()) { Stage.scene(null); return }
    const { dial, turned } = view(), v = words()
    $('which').hidden = TOPICS[topic].length < 2; $('which').setAttribute('aria-label', v.which || w.which)
    $('which').replaceChildren(...TOPICS[topic].map(id => button(topic === 'cooling' ? w.cooling[id] : w[id].name, id === pick, () => go(topic, id))))
    $('dial-name').textContent = v.dial; Object.assign($('dial'), { min: dial[0], max: dial[1], step: dial[2] }); $('dial').value = value
    $('flip-row').hidden = v.flip === undefined; $('flip-name').textContent = v.flip || ''; $('flip').checked = flipped
    $('facts').replaceChildren(...v.facts.map(name => { const d = document.createElement('div'), t = document.createElement('dt'); t.textContent = name; d.append(t, document.createElement('dd')); return d }))
    $('aside-note').textContent = v.note
    built = ''; update(true)
  }
  const topicName = id => { const w = say(), first = TOPICS[id][0]; return id === 'cooling' ? w.cooling.topic : first && w[first].topic || w[id].name }
  function update(moved = false) {                           // after a change of the control; moved: the camera flies to the view
    const v = view(), w = words(), r = v.work(value, flipped)
    $('dial').value = value; put('dial-value', v.unit(value)); $('dial').setAttribute('aria-valuetext', v.unit(value))
    const line = w.say[r.state]; $('finding').ariaLive = demo ? 'off' : 'polite'
    put('finding', typeof line === 'function' ? line(number(r.extra)) : line)
    $('finding').classList.toggle('bad', /stall|slant|off|early|late|back|hot/.test(r.state))
    v.facts(r).forEach((text, i) => write($('facts').children[i].lastElementChild, text))
    Stage.scene(v.scene(r), moved); draw(r)
  }
  function draw(r) {
    const svg = $('figure'), W = Math.max(svg.parentNode.clientWidth, 240), H = Figures.height(pick, W), id = `${key()} ${W} ${lang} ${pick === 'system' && [r.cut, r.lift]}`
    if (pick === 'system' && built === id) return              // its names are buttons, which must not change under a finger
    if (built !== id) { built = id; svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('aria-label', `${say().figure}: ${topic === 'cooling' ? say().cooling[pick] : words().name}`) }
    svg.replaceChildren(); svg.setAttribute('role', pick === 'system' ? 'group' : 'img'); Figures[view().words === 'cooling' ? 'cooling' : pick](svg, W, H, r, words().drawn, { value, phase, id: pick, go })
  }
  function go(next, which) {
    if (next === topic && (!which || which === pick)) return
    const same = next === topic
    choose(next, which); page.show(); $(same ? 'which' : 'topics').querySelector('[aria-pressed=true]').focus({ preventScroll: true })
  }
  function set(v) { demo = null; value = v; update(); wake() }
  $('dial').addEventListener('input', e => set(+e.target.value))
  $('flip').addEventListener('change', e => { if (demo) { value = demo.from; demo = null } flipped = e.target.checked; update(); wake() })
  // The drawing for the cooling air can be pulled as well: along it lie the stages.
  // A finger may also just want to scroll the page: only a sideways pull or a tap counts.
  let from = null, pulling = false
  const pull = e => { const b = $('figure').getBoundingClientRect(), [lo, hi, step] = view().dial, k = Figures.along((e.clientX - b.left) / b.width); set(Math.min(Math.max(Math.round((lo + k * (hi - lo)) / step) * step, lo), hi)) }
  $('figure').addEventListener('pointerdown', e => { if (!Figures.pulls.includes(view().words === 'cooling' ? 'cooling' : pick)) return; from = [e.clientX, e.clientY]; pulling = e.pointerType !== 'touch'; $('figure').setPointerCapture(e.pointerId); if (pulling) pull(e) })
  $('figure').addEventListener('pointermove', e => { if (!from) return; const x = Math.abs(e.clientX - from[0]), y = Math.abs(e.clientY - from[1]); pulling ||= x > 6 && x > y; if (pulling) pull(e) })
  $('figure').addEventListener('pointerup', e => { if (from && Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 6) pull(e); from = null })
  $('figure').addEventListener('pointercancel', () => { from = null })

  return {
    WORDS, show, choose, go, VIEWS, TOPICS,
    get id() { return topic }, get pick() { return pick }, get plain() { return plain() },
    lead: () => topic === 'flow' ? null : plain() ? say().cycle.lead : words().lead,
    read(query) { const t = query.get('topic'); if (Object.hasOwn(TOPICS, t)) choose(t, query.get('of')) },
    write(query) { if (topic !== 'flow') query.set('topic', topic); if (pick && pick !== TOPICS[topic][0]) query.set('of', pick) },
    build() { if (!plain()) update(false) },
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
