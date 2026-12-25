/* What the views of "How it works" say, in both languages. In sight: the name, one sentence for the state (say), the control. Folded away: why (lead), the numbers, the note. */
'use strict'
const TOPIC_WORDS = {
  en: {
    map: 'Where to look', next: 'Next: ', run: 'Run it', figure: 'Drawing', lid: { name: 'How to show it', closed: 'Closed', open: 'Open' },
    places: { engine: ['Whole engine', 'Engine'], compressor: ['Compressor', 'Compressor'], burner1: ['First burner', 'Burner 1'], hp: ['First turbine', 'Turbine 1'], burner2: ['Second burner', 'Burner 2'], lp: ['Second turbine', 'Turbine 2'], bearings: ['Bearings', 'Bearings'] },
    flow: { name: 'Flow' }, cycle: { name: 'T–s', lead: 'Squeeze, heat, expand, heat again, expand again. Press a number to see where it happens.' },
    vanes: {
      name: 'Vanes', lead: 'One drive shaft on top turns all four rows, the rear ones less. So the engine can run at part load without the compressor stalling.',
      dial: 'Air flow', flip: 'Leave the vanes open', facts: ['Vanes closed by', 'Air off the blade angle by', 'Pressure ratio'],
      say: { right: 'Closing the vanes lets in less air, and it still meets the blades at the right angle.', open: 'Still close to the right angle. Now reduce the air flow.', slant: 'Now the air meets the blades at a slant.', stall: 'The air breaks away from the blades: the compressor can stall.' },
      note: 'How far the vanes turn is only an example; the flow curve is from a published study of another compressor.',
      drawn: ['vane', 'blade', 'air', 'as the blade sees it']
    },
    swirl: {
      name: 'Flame', lead: 'Air and gas leave the burner spinning. Strong swirl keeps the flame short and close to the mouth.',
      picks: { name: 'Swirl', weak: 'Weak', strong: 'Strong', over: 'Too strong' }, facts: ['Flame in the middle', 'Flows back in the middle'], back: ['no', 'yes'], places: ['far behind the mouth', 'at the mouth', 'inside the burner'],
      say: { weak: 'Nothing flows back in the middle. The flame is long and hangs on the rim.', strong: 'Hot gas flows back in the middle, lights the mixture and holds the flame at the mouth.', over: 'The backflow reaches into the burner and pulls the flame in: flashback.' },
      note: 'Own simplified flow calculation (OpenFOAM), one burner at 30 bar. Against two experiments: without fire the backflow has the right strength, with fire it comes out too weak. Read it as a pattern, not as exact numbers.', drawn: ['temperature']
    },
    mix: {
      name: 'Fuel', lead: 'Little fuel in much air burns cooler and cleaner. Take away a little more fuel, and the flame goes out.',
      dial: 'Fuel', unit: 'of what the air can burn', flip: 'Hydrogen instead of natural gas', facts: ['Flame', 'NOx'],
      say: { out: 'Too lean: the flame goes out.', clean: 'The narrow window: the flame holds, and little NOx forms.', much: 'The flame holds well, but it is so hot that much NOx forms.', rich: 'Too rich: the oxygen runs out, and unburnt fuel is left over.', home: 'Hydrogen burns so fast that the flame can climb back into the burner.' },
      note: 'Own calculation at 30 bar; NOx is true within a factor of two. The limits come from burner tests at low pressure. The turbine works with 1250 °C because cooling air mixes in behind the flame.', drawn: ['goes out', 'clean', 'too rich', 'temperature', 'NOx']
    },
    back: {
      name: 'Flashback', lead: 'Flashback: the flame climbs into the burner, where nothing is built for its heat. There are four ways in.',
      picks: { name: 'Way in', core: 'Middle', wall: 'Wall', vortex: 'Vortex', pulse: 'Pulse' }, flip: 'With the remedy', facts: ['Remedy', 'Note'],
      say: {
        core: 'The flame burns faster than the mixture flows, and walks upstream.', wall: 'Close to the wall the mixture hardly moves. The flame creeps along it.', vortex: 'The backflow jumps upstream and pulls the flame along the axis.', pulse: 'A pressure wave stops the flow for a moment, and the flame slips in.',
        safe: { core: 'The mixture is faster than the flame, and the flame stays outside.', wall: 'Too little fuel is left at the wall, and the flame stays outside.', vortex: 'The straight jet keeps the backflow out of the burner.', pulse: 'The damper swallows the wave, and the flow stays steady.' }
      },
      cure: { core: 'narrow mouth, fast flow', wall: 'a little air along the wall', vortex: 'a straight jet in the middle', pulse: 'a damper' },
      fact: { core: 'hydrogen is 5 to 10 times faster', wall: '5 % of the air already helps', vortex: 'more swirl makes it worse', pulse: 'it works only near its own tone' },
      note: 'The drawing shows the principle, not a calculation. Fuel that lights by itself too early is a fifth way: see Self-ignition in the second burner.', drawn: ['fuel and air', 'flame']
    },
    hum: {
      name: 'Humming', lead: 'A flame answers the flow a little late. If its heat falls in step with the pressure, the burner hums.',
      dial: 'From fuel to flame', facts: ['Tone', 'The wave'], grows: 'grows', fades: 'dies away',
      say: { hums: 'The heat comes in step with the pressure and pushes every wave, like a swing.', quiet: 'Out of step: the heat works against the wave.' },
      listen: 'Listen', hush: 'Stop the sound', note: 'A simplified model with one tone and one delay; the loudness is not to scale. Real burners hum anywhere from 10 to several thousand hertz. The can on top is a damper: a tuned bottle that swallows one tone.', drawn: ['pressure', 'heat of the flame', 'pushes', 'slows']
    },
    damp: {
      name: 'Damping', lead: 'Sound swings the jet of air in every cooling hole. The extra motion ends as small eddies and heat, so the wall swallows sound. At the same pressure drop, what counts is the air that goes through, not the number of holes by itself.',
      dial: 'Cooling holes in the wall', flip: 'Second sheet outside', facts: ['Air the flame loses', 'Flame hotter by', 'NOx'],
      say: {
        few: 'The flame feeds the sound faster than the holes can swallow it.', more: 'More holes swallow more sound, but the hum still grows.', hot: 'The hum dies, but the flame lost air and burns hotter.',
        calm: 'A second sheet with room behind it slows the jets, so little air calms the hum.', full: 'More holes no longer help: the trapped air just follows the sound.'
      },
      listen: 'Listen', hush: 'Stop the sound', note: 'Holes 2 mm wide, drawn three times larger; the second sheet has a third as many and stands 25 mm outside. It needs that room: in a test, 15 mm brought almost nothing. A simplified model with one tone. It shows whether a hum starts; once loud, it can suck hot gas into the slow jets.', drawn: ['hum grows', 'dies away', 'one sheet', 'two sheets']
    },
    time: {
      name: 'Self-ignition', lead: 'The second burner needs no spark. The time until the fuel lights decides where the flame sits, and that time changes quickly with the temperature.',
      dial: 'Gas arriving', facts: ['Lights after about', 'By then it has moved'],
      say: { early: 'Too early: the flame climbs into the mixing duct and overheats its walls.', right: 'The gas is so hot that the fuel lights by itself, right where the duct widens.', late: 'Too late: the flame drifts downstream and may not burn out.' },
      note: 'Calculated for natural gas with 5 % ethane at 15 bar and 200 m/s; true within a factor of two.', drawn: ['in the right place', 'time until it lights']
    },
    cost: {
      name: 'Cooling air', lead: 'Without cooling air the first blades would melt. Every per cent of it costs power.',
      dial: 'Air for cooling', flip: 'Lose the air instead of returning it', facts: ['Power', 'Efficiency', 'Exhaust'], points: 'points',
      say: { none: 'No cooling: the highest power, but no blade would last.', few: 'Too little for gas at 1250 °C.', right: 'A fifth of the air only cools blades. That is usual for a turbine as hot as this.', much: 'More than needed: the engine gives power away.', lost: 'Air that leaks out has cost work in the compressor and gives none back.' },
      note: 'Own calculation, compared with the same engine without cooling. Both burners stay at 1250 °C.', drawn: ['returned to the gas', 'lost']
    },
    bleed: {
      name: 'Bleed air', lead: 'Cooling air must be a little stronger than the hot gas it meets, or the gas flows back into the vane. So each place gets its air from the first slot with enough pressure: further back the air is hotter and has cost more work.',
      picks: { name: 'Taken after stage', 6: 'After stage 6', 9: 'Stage 9', 12: 'Stage 12' }, facts: ['Pressure', 'Temperature', 'Work put into it', '1 % more of it, power'],
      say: { 6: 'The cheapest air. It is only strong enough for the rear of the second turbine.', 9: 'Strong enough for the first vane of the second turbine.', 12: 'Only air from the very end gets into the first vane. It is also the hottest.' },
      note: 'Pressures and temperatures from the cycle on this page. The effect on the power is an own calculation for the cooled engine; it also depends on where the air comes back into the gas.', drawn: ['air', 'first vane', 'second turbine', 'its rear rows']
    },
    shapes: {
      name: 'Shapes', lead: 'Compressor blades are thin and slow the air down. Turbine blades are thick and speed the gas up.',
      dial: 'Flow arrives off by', facts: ['Compressor loss', 'Turbine loss'], times: n => `${n} × its best`,
      say: { right: 'Thin compressor blade, thick turbine blade: both take this angle well.', off: 'The compressor row already loses more. The turbine row hardly notices.', stall: 'The air breaks away from the thin compressor blades. The round nose of the turbine blade forgives it.' },
      note: 'From wind-tunnel tests of two rows, the compressor at 0.6 times the speed of sound; faster air makes it more sensitive still. Both blades are drawn equally long.', drawn: ['compressor', 'turbine']
    },
    tip: {
      name: 'Tip gap', lead: 'The gap must be small, but never zero. The thin blade warms in minutes, the thick ring around it takes much longer.',
      dial: 'After the start', minutes: 'min', flip: 'Start again while still hot', facts: ['Gap', 'This stage loses, up to'], sizes: ['wide', 'narrow', 'almost closed'],
      say: { cold: 'Cold: the gap is wide.', close: 'The blade grows within minutes, the thick ring needs longer: the gap is at its smallest.', steady: 'Gas that slips over the tip does no work. By now the gap is small and steady.', again: 'The ring has cooled and shrunk, but the heart of the disc is still hot: the blade can come very close.' },
      note: 'After a published design example for large turbines, for a blade 110 mm tall. For the hot start only the course is known. The gap is drawn four times larger.', drawn: ['ring', 'blade', 'gap']
    },
    cold: {
      name: 'Twist', lead: 'At the tip the blade is thin and hardly curved, because the air there is fast.',
      dial: 'Height', ends: ['foot', 'tip'], facts: ['Angle to the shaft', 'Air turned by'], note: 'Single blades have true proportions. In the engine they are slimmer, so that all rows fit.', drawn: ['foot', 'tip', 'air', 'blade moves'], say: { any: 'The tip moves faster than the foot, so the blade is twisted all the way up.' }
    },
    flutter: {
      name: 'Flutter', lead: 'Nobody sets this pattern. All start tiny, and the one the air feeds most takes over, until a blade can crack. Stiffer or shorter blades, less load at the tip and unlike neighbours help.',
      dial: 'Waves around the wheel', flip: 'Every other blade stiffer', facts: ['From swing to swing', 'Twice as large after'], ways: (n, v) => n ? `${n} ${v > 0 ? 'with the rotation' : 'against it'}` : 'none', swings: n => n + ' swings',
      say: { feeds: 'In step: the air pushes every swing a little further.', calms: 'Out of step: the air brakes every swing, and it fades.', edge: 'On the edge: the swing hardly grows or fades.', broken: 'The wave falls apart, and the swing fades.' },
      note: 'Air forces from a published calculation of a compressor row in slow air; its lowest damping was about 30 % off in the paper’s own test. The blades are drawn much softer than real ones, so that they flutter, and swing ten times further and a hundred times slower than in a test. Stiffer: 10 % apart in frequency.', drawn: ['grows', 'fades']
    },
    hpvane: {
      name: 'Vane', lead: 'The jets come from a thin sleeve inside the vane. Then the air leaves through small holes and covers the surface.',
      dial: 'Cooling air', facts: ['Metal', 'Gas', 'Cooling air'], say: { hot: 'Too hot. About 30 °C more halves the life of the metal.', right: 'Air blows onto the inside of the wall and keeps the vane cool enough to last.', cold: 'Cooler than needed: air that could have done work.' },
      note: 'A first estimate with a ceramic coat and an air film. The holes are drawn larger than they are.', drawn: ['metal', 'gas', 'air', 'lasts']
    },
    hpblade: {
      name: 'Blade', lead: 'The air leaves through small holes and lays a film over the surface, between the metal and the gas.',
      dial: 'Cooling air', facts: ['Metal', 'Gas, as the blade feels it', 'Cooling air'], say: { hot: 'Too hot. About 30 °C more halves the life of the metal.', right: 'Air winds through the hollow blade and keeps it cool enough to last.', cold: 'Cooler than needed: air that could have done work.' },
      note: 'A first estimate with a ceramic coat and an air film. The holes are drawn larger than they are.', drawn: ['metal', 'gas', 'air', 'lasts']
    },
    last: {
      name: 'Last blade', lead: 'It needs no cooling. At the foot it is thick and strongly curved, at the tip thinner and flatter.',
      dial: 'Height', ends: ['foot', 'tip'], facts: ['Angle to the shaft', 'Gas turned by'], note: 'Single blades have true proportions. In the engine they are slimmer, so that all rows fit.', drawn: ['foot', 'tip', 'gas', 'blade moves'], say: { any: 'The longest blade. Its tip locks into its neighbours, so that it does not flutter.' }
    },
    journal: {
      name: 'Journal bearing', lead: 'Five pads surround the shaft. The two lowest carry it on a film of oil thinner than a hair.',
      dial: 'Speed', facts: ['Thinnest oil', 'Hottest metal', 'Heat into the oil'],
      say: { lift: 'Too slow for a film of its own: oil under high pressure lifts the shaft.', film: 'The shaft drags oil into the narrowing gap, and that carries the rotor.' },
      note: '45 cm across, 40 tonnes. Own calculation, checked against a published test of a 50 cm bearing. The gap is drawn far larger than it is.', drawn: ['oil', 'pressure', 'lift oil']
    },
    thrust: {
      name: 'Thrust bearing', lead: 'Small plates behind the pads rock like seesaws and share out the push, so that every pad carries its part.',
      dial: 'Push of the gas', levels: ['to the rear', 'none', 'to the front'], facts: ['Carried by', 'Oil film there'], sides: ['the rear pads', 'both sides', 'the front pads'], films: ['thin', 'thick'],
      say: { rear: 'The gas pushes the shaft to the rear. The pads behind the collar hold it.', none: 'No push: the collar floats between both rows of pads.', front: 'While starting, the push can reverse. That is why there are pads on both sides.' }, note: 'The shaft can move about half a millimetre in all. The gaps are drawn far larger.', drawn: ['collar', 'pads']
    },
    system: {
      name: 'Oil system', lead: 'On its way from the tank the oil passes the cooler and the filter. Press a name in the drawing to see the machine.',
      dial: 'Speed', flip: 'Power cut', facts: ['Oil to the bearings', 'Oil coming back', 'Flow'],
      say: { run: 'The main pump feeds all bearings, and the oil runs back by its own weight.', slow: 'The main pump runs, and a small high-pressure pump lifts the shaft.', cut: 'Pumps on batteries take over, bypassing cooler and filter, until the rotor stands still.' },
      note: 'About 2 MW of heat for engine and generator, around 1 % of the output. Rounded values for a 200 to 300 MW machine.', drawn: ['tank', 'main pump', 'battery pump', 'lift pump', 'cooler', 'filter', 'bearings', 'back']
    }
  },
  zh: {
    map: '看哪里', next: '下一个：', run: '开机', figure: '示意图', lid: { name: '显示方式', closed: '闭合', open: '打开' },
    places: { engine: ['整机', '整机'], compressor: ['压气机', '压气机'], burner1: ['第一燃烧室', '燃烧室 1'], hp: ['高压涡轮', '高压涡轮'], burner2: ['第二燃烧室', '燃烧室 2'], lp: ['低压涡轮', '低压涡轮'], bearings: ['轴承', '轴承'] },
    flow: { name: '气流' }, cycle: { name: '温熵图', lead: '压缩、加热、膨胀、再加热、再膨胀。点数字，看它发生在哪里。' },
    vanes: {
      name: '导叶', lead: '顶上一根驱动轴带动四排导叶，越靠后转得越少。这样部分负荷时压气机也不会失速。',
      dial: '空气流量', flip: '导叶保持全开', facts: ['导叶关小', '来流偏离叶片角度', '压比'],
      say: { right: '关小导叶，空气变少，却仍以合适的角度迎向叶片。', open: '角度还差不多。再把流量调小试试。', slant: '空气开始斜着撞上叶片。', stall: '气流从叶片上脱开，压气机可能失速。' },
      note: '导叶转多少只是示例；流量曲线取自另一台压气机的公开研究。',
      drawn: ['导叶', '动叶', '气流', '叶片看到的气流']
    },
    swirl: {
      name: '火焰', lead: '空气和燃气旋转着离开燃烧器。旋流强，火焰就短，而且贴近出口。',
      picks: { name: '旋流', weak: '弱', strong: '强', over: '过强' }, facts: ['中间的火焰', '中间的回流'], back: ['没有', '有'], places: ['离出口很远', '正好在出口', '在燃烧器里'],
      say: { weak: '中间没有回流，火焰很长，只挂在出口边缘。', strong: '热气从中间倒流，点燃混合气，稳住火焰。', over: '回流伸进燃烧器，火焰跟着进去：回火。' },
      note: '自己做的简化流场仿真（OpenFOAM），一个燃烧器，30 bar。和两组公开实验比：不点火时回流强度算得对，点火后偏弱。只看规律，不看具体数值。', drawn: ['温度']
    },
    mix: {
      name: '燃料', lead: '燃料少、空气多，火焰不会太热，排放也低。再少一点，火就灭了。',
      dial: '燃料', unit: '空气所能烧掉的量', flip: '用氢气代替天然气', facts: ['火焰', '氮氧化物'],
      say: { out: '太贫：火焰熄灭。', clean: '窄窄的窗口：火焰稳得住，氮氧化物又少。', much: '火焰很稳，但太热，生成大量氮氧化物。', rich: '太富：氧气用完了，剩下没烧完的燃料。', home: '氢气烧得太快，火焰会窜回燃烧器。' },
      note: '按 30 bar 自行计算，氮氧化物误差在两倍以内；界限取自低压燃烧器试验。火焰后面混入冷却空气，所以涡轮按 1250 °C 工作。', drawn: ['熄灭', '干净', '太富', '温度', '氮氧化物']
    },
    back: {
      name: '回火', lead: '回火：火焰窜进燃烧器，那里没有一处为高温而造。它有四条路。',
      picks: { name: '走哪条路', core: '中间', wall: '壁面', vortex: '旋涡', pulse: '脉动' }, flip: '加上对策', facts: ['对策', '要点'],
      say: {
        core: '火焰烧得比气流快，一步步往上游走。', wall: '贴着壁面，气流几乎不动，火焰沿着壁面往上爬。', vortex: '回流区忽然往上游跳，沿中轴把火焰带进来。', pulse: '压力波让气流停顿一下，火焰趁机钻进来。',
        safe: { core: '气流比火焰快，火焰留在外面。', wall: '壁面附近燃料太少，火焰留在外面。', vortex: '中间的直射流把回流区挡在外面。', pulse: '阻尼器吸收压力波，气流保持平稳。' }
      },
      cure: { core: '收窄出口，加快气流', wall: '沿壁面送一点空气', vortex: '中间加一股直吹的空气', pulse: '阻尼器' },
      fact: { core: '氢气火焰快 5 到 10 倍', wall: '氢气试验中，5% 的空气就明显管用', vortex: '旋流越强越危险', pulse: '只在自己的频率附近有效' },
      note: '示意原理，不是计算结果。燃料自己提前着火是第五条路，见第二燃烧室的“自点火”。', drawn: ['燃料和空气', '火焰']
    },
    hum: {
      name: '振荡', lead: '气流一变，火焰总要晚一点才跟上。热量若正好和压力同步，燃烧室就开始嗡鸣。',
      dial: '燃料走到火焰', facts: ['音高', '压力波'], grows: '越来越强', fades: '逐渐消失',
      say: { hums: '热量和压力步调一致，每次都推一把，像推秋千。', quiet: '步调错开：热量反过来压住压力波。' },
      listen: '听一听', hush: '停止声音', note: '简化模型，只有一个音和一个延迟；响度不按比例。真实燃烧室的频率从 10 Hz 到几千 Hz 都有。顶上的罐子是阻尼器：像调好音的瓶子，只吸收一个音。', drawn: ['压力', '火焰放热', '推动', '抑制']
    },
    damp: {
      name: '阻尼', lead: '声音推拉每个冷却孔里的气流，多出来的运动变成小旋涡和热量，所以这层壁能吸声。压降相同时，起作用的是穿过小孔的空气量，而不是孔数本身。',
      dial: '壁上的冷却孔', flip: '外面再加一层板', facts: ['火焰少得的空气', '火焰变热', '氮氧化物'],
      say: {
        few: '孔太少，吞掉的声音赶不上火焰添进去的。', more: '孔多了，吞掉的声音也多了，可嗡鸣还在变大。', hot: '嗡鸣停了，但火焰分到的空气少了，烧得更热。',
        calm: '外面再加一层板、中间留出空间，气流变慢，用很少的空气就能压住嗡鸣。', full: '再加孔也没用了：夹在中间的空气只是跟着声音一起动。'
      },
      listen: '听一听', hush: '停止声音', note: '孔径 2 mm，图中放大三倍；外层板的孔数是内层的三分之一，离内层 25 mm。这段空间不能省：试验里只留 15 mm，几乎没有效果。简化模型，只有一个音，只看嗡鸣会不会开始；真的响起来，热气会被吸进流得慢的小孔。', drawn: ['嗡鸣变大', '逐渐消失', '一层板', '两层板']
    },
    time: {
      name: '自点火', lead: '第二燃烧室不用点火。燃料多久着火决定火焰停在哪里，而这段时间随温度变化很快。',
      dial: '来流温度', facts: ['大约多久点燃', '这时已经走过'],
      say: { early: '太早：火焰窜进混合段，会烧坏壁面。', right: '气流够热，燃料自己着火，正好落在流道变宽的地方。', late: '太晚：火焰漂向下游，可能烧不完。' },
      note: '按含 5% 乙烷的天然气、15 bar、200 m/s 计算，误差在两倍以内。', drawn: ['位置正好', '点燃所需时间']
    },
    cost: {
      name: '冷却空气', lead: '没有冷却空气，前几排叶片会熔化；但每多用 1%，都要少发一些电。',
      dial: '用于冷却的空气', flip: '空气漏掉，不送回燃气', facts: ['功率', '效率', '排气'], points: '个百分点',
      say: { none: '不冷却：功率最高，但叶片撑不住。', few: '对 1250 °C 的燃气来说太少。', right: '约五分之一的空气只用来冷却，这么热的涡轮一般如此。', much: '用得过多，白白丢掉功率。', lost: '漏掉的空气已经花了压缩功，却一点也收不回来。' },
      note: '自行计算，与没有冷却的同一台发动机相比；两个燃烧室都保持 1250 °C。', drawn: ['送回燃气', '漏掉']
    },
    bleed: {
      name: '引气', lead: '冷却空气的压力要比它遇到的燃气高一点，否则热气会倒灌进叶片。所以每个部位都从第一个压力够用的引气口取气：越往后，空气越热，花的功也越多。',
      picks: { name: '在第几级后引气', 6: '第 6 级后', 9: '第 9 级后', 12: '第 12 级后' }, facts: ['压力', '温度', '压缩已花的功', '多用 1%，功率'],
      say: { 6: '最省功的空气，压力只够送到低压涡轮的后几排。', 9: '压力够送到低压涡轮的第一排导叶。', 12: '只有压气机出口的空气进得了高压导叶，但它也最热。' },
      note: '压力和温度取自本页的循环。对功率的影响按带冷却的发动机自行计算，也和空气从哪里回到燃气有关。', drawn: ['空气', '高压导叶', '低压涡轮', '低压后几排']
    },
    shapes: {
      name: '叶型', lead: '压气机叶片薄，让空气减速增压；涡轮叶片厚，让燃气加速做功。',
      dial: '来流偏离', facts: ['压气机损失', '涡轮损失'], times: n => `最小值的 ${n} 倍`,
      say: { right: '压气机叶片薄，涡轮叶片厚，这个角度都能适应。', off: '压气机这排已经多损失了，涡轮这排几乎不受影响。', stall: '气流从薄薄的压气机叶片上脱开；涡轮叶片前缘圆，不怕偏一点。' },
      note: '取自两排叶片的风洞试验，压气机为 0.6 倍音速；气流越快，它越敏感。两种叶片画成同样长。', drawn: ['压气机', '涡轮']
    },
    tip: {
      name: '叶顶间隙', lead: '间隙要小，但不能碰上。薄薄的叶片几分钟就热了，厚厚的外环要慢得多。',
      dial: '启动后', minutes: '分钟', flip: '还热着就再启动', facts: ['间隙', '这一级最多少做'], sizes: ['较宽', '很窄', '几乎贴上'],
      say: { cold: '冷态：间隙很大。', close: '叶片几分钟就变长，厚厚的外环慢一步：这时间隙最小。', steady: '从叶尖溜过去的燃气不做功。这时间隙又小又稳。', again: '外环已经冷却收缩，轮盘中心却还热着：叶片可能离外环非常近。' },
      note: '参照大型燃机公开的设计算例，叶片高按 110 mm；热态启动只知道变化趋势。图中间隙放大四倍。', drawn: ['外环', '叶片', '间隙']
    },
    cold: {
      name: '扭转', lead: '叶尖处气流很快，所以叶片很薄，几乎是平的。',
      dial: '高度', ends: ['叶根', '叶尖'], facts: ['与轴线夹角', '气流转折'], note: '单个叶片按真实比例绘制；整机里画得更窄，才放得下所有级。', drawn: ['叶根', '叶尖', '空气', '叶片转动'], say: { any: '叶尖比叶根走得快，所以叶片从下到上一路拧过去。' }
    },
    flutter: {
      name: '颤振', lead: '没有人设定这个波形。所有波形起初都很微小，气流喂得最多的那个会胜出，叶片可能因此开裂。叶片更硬、更短，叶尖负荷小一些，相邻叶片不一样，都有帮助。',
      dial: '绕轮一圈的波数', flip: '每隔一片加硬', facts: ['每摆一次', '翻倍需要'], ways: (n, v) => n ? `${n} 个，${v > 0 ? '顺着转动' : '逆着转动'}` : '0', swings: n => `${n} 次摆动`,
      say: { feeds: '合拍：气流每次都把叶片再推远一点。', calms: '错拍：气流次次拖住叶片，抖动很快停下。', edge: '临界：抖动几乎不变大，也不变小。', broken: '波连不起来，抖动慢慢停下。' },
      note: '气流力取自公开的低速压气机叶栅计算；在论文自己的对比试验里，最低阻尼差了约 30%。叶片故意画得比真实的软得多，才会颤振；摆幅比试验放大约十倍，速度放慢一百倍。加硬：相邻叶片频率相差 10%。', drawn: ['变大', '变小']
    },
    hpvane: {
      name: '导叶', lead: '导叶里有一层带孔的薄套，空气从这里喷到内壁，再从小孔流出，盖住表面。',
      dial: '冷却空气', facts: ['金属', '燃气', '冷却空气'], say: { hot: '太热。再高约 30 °C，金属寿命就减半。', right: '空气从里面吹冷叶壁，导叶能长期工作。', cold: '冷过头了：这些空气本来可以做功。' },
      note: '初步估算，含陶瓷涂层和气膜。小孔画得比实际大。', drawn: ['金属', '燃气', '空气', '耐用']
    },
    hpblade: {
      name: '动叶', lead: '空气最后从小孔流出，在金属和燃气之间盖上一层气膜。',
      dial: '冷却空气', facts: ['金属', '叶片感受到的燃气', '冷却空气'], say: { hot: '太热。再高约 30 °C，金属寿命就减半。', right: '冷空气在空心叶片里来回走，叶片能长期工作。', cold: '冷过头了：这些空气本来可以做功。' },
      note: '初步估算，含陶瓷涂层和气膜。小孔画得比实际大。', drawn: ['金属', '燃气', '空气', '耐用']
    },
    last: {
      name: '末级动叶', lead: '它不需要冷却。叶根厚、弯得厉害，越往叶尖越薄、越平缓。',
      dial: '高度', ends: ['叶根', '叶尖'], facts: ['与轴线夹角', '气流转折'], note: '单个叶片按真实比例绘制；整机里画得更窄，才放得下所有级。', drawn: ['叶根', '叶尖', '燃气', '叶片转动'], say: { any: '最长的叶片：叶尖和相邻叶片互相扣住，不容易颤振。' }
    },
    journal: {
      name: '支撑轴承', lead: '五块瓦围着轴，最下面两块用比头发丝还薄的油膜托住它。',
      dial: '转速', facts: ['油膜最薄处', '金属最热处', '带走的热量'],
      say: { lift: '转得太慢，形不成油膜：由高压油把轴顶起来。', film: '轴把油带进越来越窄的缝里，油压托住转子。' },
      note: '直径 45 厘米，承重 40 吨。自行计算，并与公开的 50 厘米轴承试验核对过。图中间隙远大于实际。', drawn: ['油', '油压', '顶轴油']
    },
    thrust: {
      name: '推力轴承', lead: '瓦块背后的小垫块像跷跷板，把推力分匀，每块瓦都出一份力。',
      dial: '燃气推力', levels: ['向后', '没有', '向前'], facts: ['受力', '那里的油膜'], sides: ['后侧瓦块', '两侧相同', '前侧瓦块'], films: ['薄', '厚'],
      say: { rear: '燃气把轴往后推，推力盘后侧的瓦块把它顶住。', none: '没有推力：推力盘浮在两排瓦块中间。', front: '启动时推力可能反过来，所以两侧都有瓦块。' }, note: '轴总共只能窜动约半毫米；图中间隙远大于实际。', drawn: ['推力盘', '瓦块']
    },
    system: {
      name: '滑油系统', lead: '油从油箱出来，先经过冷却器和过滤器。点图中的名字，可以看到那台设备。',
      dial: '转速', flip: '断电', facts: ['供油温度', '回油温度', '流量'],
      say: { run: '主油泵给所有轴承供油，油靠自重流回来。', slow: '主油泵照常供油，另有一台小高压泵把轴顶起来。', cut: '蓄电池带动的油泵接手，绕过冷却器和过滤器，直到转子停稳。' },
      note: '燃机和发电机合计约 2 MW 热量，占输出的 1% 左右。按 200–300 MW 机组取整。', drawn: ['油箱', '主油泵', '应急油泵', '顶轴油泵', '冷却器', '过滤器', '轴承', '回油']
    }
  }
}
// What a part of an exhibit is there for; its name is in stage.js.
const PART_WHY = {
  en: { 'bearing pad': 'each tilts by itself', pivot: 'the pad rocks on it', 'white metal': 'soft, so it wears instead of the shaft', 'oil spray bar': 'cool oil straight onto the shaft', 'oil seal': 'keeps the oil inside', 'lift oil hose': 'lifts the shaft before it turns', 'thermocouple wire': 'measures how hot a pad gets', 'oil supply pipe': 'fresh oil at 50 °C', shaft: '40 tonnes rest on it here', 'bearing housing': 'two halves, so it can be opened', 'abradable coat': 'the tip may rub into it', 'ring segment': 'short pieces, free to grow', 'ring carrier': 'thick, so it warms slowly', 'impingement plate': 'jets of air cool the ring', 'strip seal': 'closes the slit between two pieces', 'squealer tip': 'thin rim: a small rub does no harm', 'dust holes': 'let dust out of the blade', 'film holes': 'air covers the metal like a blanket', airfoil: 'hollow, with cooling air inside', 'pins and ribs': 'stir the air, so it takes more heat', 'compressor blade': 'thin and sharp: turns the air a little', 'turbine blade': 'thick and round-nosed: turns the gas a lot', 'ceramic coat': 'keeps heat away from the metal', 'shaft and collar': 'the collar pushes against the pads', 'upper levelling plate': 'share the push between the pads', 'lower levelling plate': 'share the push between the pads', 'carrier ring': 'holds pads and levelling plates', 'temperature sensor': 'warns before a pad gets too hot', 'half cone': 'air enters through the slits and swirls', 'gas tube': 'gas through many small holes into the air', 'pilot lance': 'a small richer flame for low load', flame: 'stands free at the mouth', 'hot wall': 'cooled from behind', 'impingement sheet': 'jets of air cool the front plate', 'front plate': 'cooled by jets from behind', 'burner head': 'brings the gas in and holds both half cones', 'air hood': 'collects the air for the burner', 'cooling jacket': 'air cools the wall, then goes to the burner', 'cooling ribs': 'more surface for the cooling air', damper: 'a bottle that swallows one tone', 'perforated plate': 'evens out the air', 'flame monitor': 'shuts the gas if the flame is gone', igniter: 'a spark, only for the start', 'cooling hole': 'cools the wall and swallows sound', 'outer sheet': 'takes most of the pressure drop, so the jets inside are slow', 'outer hole': 'air hits the hot wall from behind', 'locking plate': 'keeps the blade from sliding out', 'balance weight': 'evens out the wheel, so it runs smoothly' },
  zh: { 'bearing pad': '各自倾斜，形成油膜', pivot: '瓦块在它上面摆动', 'white metal': '软金属，磨它不磨轴', 'oil spray bar': '冷油直接喷到轴上', 'oil seal': '不让油漏出去', 'lift oil hose': '转动前先把轴顶起来', 'thermocouple wire': '量瓦块有多热', 'oil supply pipe': '50 °C 的新油', shaft: '这里承受 40 吨', 'bearing housing': '分成两半，方便打开', 'abradable coat': '叶尖碰上时，磨掉的是它', 'ring segment': '分成小段，可以自由膨胀', 'ring carrier': '很厚，所以热得慢', 'impingement plate': '小股空气吹冷外环', 'strip seal': '堵住两段之间的缝', 'squealer tip': '薄边：轻微碰磨不要紧', 'dust holes': '让灰尘从叶片里出去', 'film holes': '空气像毯子一样盖住金属', airfoil: '空心，里面走冷却空气', 'pins and ribs': '搅动空气，多带走热量', 'compressor blade': '又薄又尖：只让气流小转弯', 'turbine blade': '厚、前缘圆：让气流大转弯', 'ceramic coat': '替金属挡热', 'shaft and collar': '推力盘把推力压在瓦块上', 'upper levelling plate': '让各块瓦受力均匀', 'lower levelling plate': '让各块瓦受力均匀', 'carrier ring': '托住瓦块和平衡块', 'temperature sensor': '瓦块过热前报警', 'half cone': '空气从缝里进来，转起来', 'gas tube': '燃气从许多小孔喷进空气', 'pilot lance': '低负荷时靠它的小火焰稳住', flame: '悬在出口处', 'hot wall': '从背面冷却', 'impingement sheet': '小股空气吹冷前面板', 'front plate': '背面有小股空气冷却', 'burner head': '送入燃气，固定两片半锥', 'air hood': '把空气收拢给燃烧器', 'cooling jacket': '空气先冷却壁面，再去燃烧', 'cooling ribs': '增大散热面积', damper: '像瓶子一样吸掉一个音', 'perforated plate': '让空气均匀', 'flame monitor': '火焰一灭就切断燃气', igniter: '只在启动时打火', 'cooling hole': '既冷却壁面，又吸收声音', 'outer sheet': '承担大部分压降，里面的气流因此变慢', 'outer hole': '空气从背面吹到热壁上', 'locking plate': '不让叶片滑出来', 'balance weight': '让轮子转得平稳' }
}
