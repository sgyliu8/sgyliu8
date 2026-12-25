/* The engine in 3D. The page loads this file, three.js and the model only when the 3D view is shown.
   Axes: x along the engine (gas to +x), y up, z towards the visitor. Angles about the axis: 0 is up, 90° towards the visitor. */
import * as T from './three.js'

const TAU = Math.PI * 2, RAD = Math.PI / 180
const LENGTH = 10, RADIUS = 1.62                        // the same scale as scripts/blender/kit.py
const X = s => (s - .5) * LENGTH
const LIFT = 1.75                                       // how far the casing halves move apart
const POSES = { closed: { cut: 0, apart: 0 }, cut: { cut: 1, apart: 0 }, apart: { cut: 0, apart: 1 } }
const HALF_CUT = 54 * RAD
const mix = (a, b, k) => a + (b - a) * k
const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi)
const turn = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI

// Every material gets three things: the cut through the casing, the gas colours, and a glow for the part under the pointer.
// uWhole: the middle of a repeated part, and how it makes way: 0 it is sliced, 1 it shrinks away, 2 a vane: the blade goes, its feet are sliced.
const READ = `uniform sampler2D uWall; vec2 walls(float s) { float i = clamp(s, 0., 1.) * 255.; return mix(texelFetch(uWall, ivec2(int(i), 0), 0).xy, texelFetch(uWall, ivec2(min(int(i) + 1, 255), 0), 0).xy, fract(i)); }
`
const VERTEX_HEAD = READ + `
uniform vec4 uWhole; attribute float shown; varying vec3 vPlace; varying float vShown, vFoot;
`
const VERTEX = `if (uWhole.w == 1.) transformed = mix(uWhole.xyz, transformed, shown);
  vPlace = (instanceMatrix * vec4(transformed, 1.)).xyz; vShown = shown; vFoot = 0.;
  if (uWhole.w == 2.) { vec2 w = walls(vPlace.x / ${LENGTH.toFixed(1)} + .5); float r = length(vPlace.yz); vFoot = r > w.y - .006 || r < w.x + .006 ? 1. : 0.; }`
const FRAGMENT_HEAD = `
uniform vec2 uCut; uniform vec4 uWhole; uniform float uShell; varying vec3 vPlace; varying float vShown, vFoot;
void cutHere() {
  if (uWhole.w == 2. && vFoot < .99 && vShown < .5) discard;
  if (uShell > 0. && uCut.y > 0. && (uWhole.w == 0. || uWhole.w == 2. && vFoot > .99)) {
    float d = abs(mod(atan(vPlace.z, vPlace.y) - uCut.x + 9.42477796, 6.28318531) - 3.14159265);
    if (d < uCut.y) discard;
  }
}
`

function adapt(material, own, shared) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, own, shared)
    shader.vertexShader = VERTEX_HEAD + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VERTEX)
    shader.fragmentShader = `uniform vec3 uFace; uniform float uGlow, uHeat, uFlame; uniform vec2 uLong; uniform sampler2D uGas;` + FRAGMENT_HEAD + shader.fragmentShader
      .replace('void main() {', 'void main() {\ncutHere();')
      .replace('#include <color_fragment>', `
        float shade = 1.;
        #ifdef USE_COLOR
          shade = mix(.42, 1., vColor.r); // the shadows baked in Blender, a little lifted
        #endif
        vec3 heat = vec3(0.);
        if (uHeat > 0.) { heat = texture2D(uGas, vec2(vPlace.x / ${LENGTH.toFixed(1)} + .5, .5)).rgb * shade; diffuseColor.rgb = vec3(0.); }
        else diffuseColor.rgb *= shade;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3(.10, .32, .62) * uGlow;')
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>
        if (uHeat > 0. && gl_FrontFacing) gl_FragColor.rgb = heat * (uHeat + .3 * normal.y) + vec3(.10, .32, .62) * uGlow;
        if (uFlame > 0.) { // brightest where one looks through most of it
          float deep = pow(abs(dot(normalize(vNormal), normalize(vViewPosition))), 1.5) * smoothstep(1., -.4, (vPlace.x - uLong.x) / uLong.y);
          gl_FragColor = vec4(mix(vec3(.9, .2, .01), vec3(1., .62, .2), deep) * deep * .8 * uFlame, 1.);
        } else if (uShell > 0. && !gl_FrontFacing) gl_FragColor.rgb = uFace;`)
  }
  material.customProgramCacheKey = () => 'engine'
  return material
}

// Soft light panels to reflect, like a photo studio. Turned into one environment picture.
function studio(renderer) {
  const room = new T.Scene(), box = new T.BoxGeometry()
  const panel = (at, size, power, colour = 0xffffff) => {
    const m = new T.Mesh(box, new T.MeshBasicMaterial({ color: new T.Color(colour).multiplyScalar(power) }))
    m.position.set(...at); m.scale.set(...size); m.lookAt(0, 0, 0); room.add(m)
  }
  const walls = new T.Mesh(box, new T.MeshBasicMaterial({ color: new T.Color(.4, .42, .46), side: T.DoubleSide }))
  walls.scale.setScalar(40); room.add(walls)
  const floor = new T.Mesh(box, new T.MeshBasicMaterial({ color: new T.Color(.27, .275, .29) })); floor.scale.set(38, 1, 38); floor.position.y = -14; room.add(floor)
  panel([-2, 12, 9], [24, 4, .1], 7); panel([-1, -5, 17], [24, 2.4, .1], 5, 0xfff6ea); panel([-17, 3, 8], [6, 7, .1], 4, 0xeaf3ff)
  panel([0, 10, -13], [24, 3, .1], 6, 0xeaf3ff); panel([17, 2, 5], [5, 7, .1], 3)
  const made = new T.PMREMGenerator(renderer).fromScene(room, .015, .1, 60)
  return made.texture
}

/* host: the element the canvas goes into.  casing, hub: gas path radii (0..1) at s.
   room() gives the pixels kept free above, below and to the left of the engine.
   on.pick({ s, kind, count, mesh }) or on.pick(null); on.hover(same, x, y); on.move() after every picture. */
export async function openView({ host, model, casing, hub, still, room = () => [0, 0, 0], on = {} }) {
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.outputColorSpace = T.SRGBColorSpace; renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1
  const canvas = renderer.domElement, scene = new T.Scene(), camera = new T.PerspectiveCamera(14, 2, .5, 120)
  scene.environment = studio(renderer)
  const key = new T.DirectionalLight(0xffffff, 1.1); key.position.set(-3, 8, 7); scene.add(key)

  // ---- what every shader reads ----
  const N = 256, gas = new T.DataTexture(new Uint8Array(N * 4), N, 1, T.RGBAFormat); gas.colorSpace = T.SRGBColorSpace; gas.minFilter = gas.magFilter = T.LinearFilter
  const wall = new T.DataTexture(new Float32Array(N * 4), N, 1, T.RGBAFormat, T.FloatType)
  for (let i = 0; i < N; i++) wall.image.data.set([hub(i / (N - 1)) * RADIUS, casing(i / (N - 1)) * RADIUS, 0, 1], i * 4)
  wall.needsUpdate = true
  const shared = { uWall: { value: wall }, uCut: { value: { x: 0, y: 0 } }, uGas: { value: gas }, uFace: { value: new T.Color(.27, .295, .33) } }

  // ---- the model: each part is stored once, with the angles at which it is repeated ----
  const groups = { rotor: new T.Group(), 'casing.top': new T.Group(), 'casing.low': new T.Group() }
  for (const g of Object.values(groups)) scene.add(g)
  const parts = [], flames = [], p = new T.Vector3(), cloud = { rotor: [], 'casing.top': [], 'casing.low': [] }
  const { scene: source } = await new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder).loadAsync(model)
  source.updateMatrixWorld(true)
  source.traverse(node => {
    if (!node.isMesh) return
    let info = node
    while (info && !('part' in info.userData)) info = info.parent
    if (!info) return
    const { ring = [0], part, kind = '' } = info.userData, shell = part !== 'rotor', flame = kind === 'flame'
    const angles = Array.isArray(ring) ? ring : [ring], geometry = new T.BufferGeometry()
    geometry.index = node.geometry.index; Object.assign(geometry.attributes, node.geometry.attributes)   // both halves of the casing share one set of points
    geometry.setAttribute('shown', new T.InstancedBufferAttribute(new Float32Array(angles.length).fill(1), 1).setUsage(T.DynamicDrawUsage))
    geometry.computeBoundingBox(); const middle = geometry.boundingBox.getCenter(new T.Vector3())
    // Vanes, bolts and burners leave the opening as a whole; walls are sliced. rest and wide: where such a part stands, as angles.
    const whole = shell && (angles.length > 1 ? kind !== 'liner' : /support|lifting eye/.test(kind))
    const place = middle.clone().applyMatrix4(node.matrixWorld), rest = Math.atan2(place.z, place.y)
    let wide = 0
    for (let i = 0, a = geometry.attributes.position; i < a.count; i++) {
      p.fromBufferAttribute(a, i).applyMatrix4(node.matrixWorld)
      if (whole) wide = Math.max(wide, Math.abs(turn(Math.atan2(p.z, p.y) - rest)))
      if (i % 3 === 0 || a.count < 900) for (const t of angles) cloud[part].push(p.x, p.y * Math.cos(t * RAD) - p.z * Math.sin(t * RAD), p.y * Math.sin(t * RAD) + p.z * Math.cos(t * RAD))
    }
    const own = { uWhole: { value: { x: middle.x, y: middle.y, z: middle.z, w: whole ? kind === 'vane' ? 2 : 1 : 0 } }, uShell: { value: shell ? 1 : 0 }, uGlow: { value: 0 }, uHeat: { value: 0 }, uFlame: { value: flame ? 1 : 0 }, uLong: { value: { x: place.x, y: Math.abs(geometry.boundingBox.max.clone().applyMatrix4(node.matrixWorld).x - place.x) } } }
    const material = node.material.clone()
    material.side = shell && (!whole || kind === 'vane') ? T.DoubleSide : T.FrontSide
    if (/^gas/.test(material.name)) { own.uHeat.value = .82; material.metalness = 0; material.roughness = .7; }
    if (material.name === 'paint') material.color.multiplyScalar(.86)
    if (flame) { material.transparent = true; material.depthWrite = false; material.blending = T.AdditiveBlending; material.side = T.FrontSide }
    const mesh = new T.InstancedMesh(geometry, adapt(material, own, shared), angles.length)
    const m = new T.Matrix4()
    angles.forEach((a, i) => mesh.setMatrixAt(i, m.makeRotationX(a * RAD).multiply(node.matrixWorld)))
    mesh.frustumCulled = false; mesh.renderOrder = flame ? 2 : 0
    groups[part].add(mesh)
    const pick = new T.ShaderMaterial({
      uniforms: { ...own, uWall: shared.uWall, uCut: shared.uCut, uId: { value: parts.length + 1 } }, side: material.side,
      vertexShader: VERTEX_HEAD + 'void main() { vec3 transformed = position; ' + VERTEX + ' gl_Position = projectionMatrix * modelViewMatrix * vec4(vPlace, 1.); }',
      fragmentShader: `uniform float uId;` + FRAGMENT_HEAD + `void main() { cutHere(); float s = clamp(vPlace.x / ${LENGTH.toFixed(1)} + .5, 0., 1.) * 255.; gl_FragColor = vec4(uId / 255., floor(s) / 255., fract(s), 1.); }`
    })
    parts.push({ mesh, base: node.matrixWorld.clone(), angles, whole, rest, wide: Math.min(wide, .5) + .012, s: place.x / LENGTH + .5, material, pick, own, kind, name: info.name, stem: info.name.replace(/casing(top|low)$/, ''), count: angles.length, part, flame })
    if (flame) flames.push(parts[parts.length - 1])
  })

  for (const q of parts) if (q.part !== 'rotor') q.count = parts.filter(o => o.stem === q.stem).reduce((n, o) => n + o.angles.length, 0)   // both halves of the ring

  // ---- the gas: streaks through the annulus, and one bright slice where the visitor looks ----
  const time = { value: 0 }, strips = new T.InstancedBufferGeometry(), STEPS = 14, COUNT = 300
  const along = [], index = []
  for (let i = 0; i <= STEPS; i++) along.push(i / STEPS, -1, 0, i / STEPS, 1, 0)
  for (let i = 0; i < STEPS; i++) index.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 2, 2 * i + 1, 2 * i + 3)
  strips.setAttribute('position', new T.BufferAttribute(new Float32Array(along), 3)); strips.setIndex(index)
  const golden = i => (i * .61803398875) % 1
  const seeds = new Float32Array(COUNT * 4)
  for (let i = 0; i < COUNT; i++) seeds.set([golden(i), golden(i * 7 + 3) * TAU, mix(.08, .92, golden(i * 13 + 5)), mix(.8, 1.2, golden(i * 5 + 1))], i * 4)
  strips.setAttribute('seed', new T.InstancedBufferAttribute(seeds, 4)); strips.instanceCount = COUNT
  const streaks = new T.Mesh(strips, new T.ShaderMaterial({
    uniforms: { uTime: time, uWall: { value: wall }, uGas: shared.uGas, uCut: shared.uCut, uShow: { value: 1 } }, transparent: true, depthWrite: false, side: T.DoubleSide,
    vertexShader: `uniform float uTime; attribute vec4 seed; varying float vS, vFade; varying vec3 vPlace; ${READ}
      vec3 at(float s) { vec2 w = walls(s); float r = mix(w.x, w.y, seed.z), a = seed.y + 5. * s; return vec3((s - .5) * ${LENGTH.toFixed(1)}, r * cos(a), r * sin(a)); }
      void main() {
        float len = .055, head = fract(seed.x + uTime * .055 * seed.w) * (1. + len), s = head - position.x * len;
        vec4 p = modelViewMatrix * vec4(at(s), 1.), q = modelViewMatrix * vec4(at(s + .004), 1.);
        vec3 side = normalize(cross(q.xyz - p.xyz, p.xyz));
        p.xyz += side * position.y * .024 * sin(3.1416 * sqrt(1. - position.x));
        vS = s; vPlace = at(s); vFade = (1. - position.x) * smoothstep(0., .02, s) * smoothstep(1., .97, s);
        gl_Position = projectionMatrix * p;
      }`,
    fragmentShader: `uniform sampler2D uGas; uniform float uShow; varying float vS, vFade; varying vec3 vPlace;
      void main() { if (vFade <= 0.) discard; vec3 c = texture2D(uGas, vec2(vS, .5)).rgb; gl_FragColor = vec4(mix(c, vec3(1.), .25), vFade * uShow);
      #include <colorspace_fragment>
      }`
  }))
  streaks.frustumCulled = false; streaks.renderOrder = 3; scene.add(streaks)

  const slice = new T.BufferGeometry(), fan = [], faces = [], ROUND = 96
  for (let i = 0; i <= ROUND; i++) fan.push(i / ROUND * TAU, 0, 0, i / ROUND * TAU, 1, 0)
  for (let i = 0; i < ROUND; i++) faces.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 2, 2 * i + 1, 2 * i + 3)
  slice.setAttribute('position', new T.BufferAttribute(new Float32Array(fan), 3)); slice.setIndex(faces)
  const probe = new T.Mesh(slice, new T.ShaderMaterial({
    uniforms: { uS: { value: .5 }, uWall: { value: wall }, uGas: shared.uGas, uShow: { value: 1 } }, transparent: true, depthWrite: false, side: T.DoubleSide,
    vertexShader: `uniform float uS; varying float vR; ${READ}
      void main() { vec2 w = walls(uS); float r = mix(w.x, w.y, position.y); vR = position.y; gl_Position = projectionMatrix * modelViewMatrix * vec4((uS - .5) * ${LENGTH.toFixed(1)}, r * cos(position.x), r * sin(position.x), 1.); }`,
    fragmentShader: `uniform float uS, uShow; uniform sampler2D uGas; varying float vR;
      void main() { vec3 c = texture2D(uGas, vec2(uS, .5)).rgb; float edge = smoothstep(.05, 0., min(vR, 1. - vR)); gl_FragColor = vec4(mix(c, vec3(1.), .3 * edge), uShow * mix(.13, 1., edge));
      #include <colorspace_fragment>
      }`
  }))
  probe.frustumCulled = false; probe.renderOrder = 4; scene.add(probe)

  // ---- camera: turns around a point on the axis and always fits the engine into the frame ----
  // A wide frame sees the engine from the side, a tall one more from the front, so that it always fills the picture.
  const start = () => { const k = clamp(((host.clientWidth || 2) / (host.clientHeight || 1) - 1.3) / 2.3, 0, 1) ** .7; return { yaw: -mix(34, 12, k) * RAD, pitch: mix(17, 9, k) * RAD } }
  let HOME = start()
  const want = { ...HOME, zoom: 1, x: 0, y: 0, cut: 1, apart: 0, lit: 1 }, now = { ...want, centre: 64 * RAD, dx: 0, dy: 0, dist: 0 }
  const spin = { yaw: 0, pitch: 0 }
  let motion = !still, alive = true, seen = true, frame = 0, last = 0, width = 0, height = 0, ratio = Math.min(devicePixelRatio || 1, 2), slow = 0, view = null
  // The outermost points of each group, seen from every side: enough to fit the engine into the frame at any angle.
  const hull = []
  for (const part in cloud) {
    const c = cloud[part], keep = new Set()
    for (let i = 0; i < 160; i++) {
      const y = 1 - (i + .5) / 80, r = Math.sqrt(1 - y * y), x = Math.cos(i * 2.39996) * r, z = Math.sin(i * 2.39996) * r
      let best = -1e9, at = 0
      for (let j = 0; j < c.length; j += 3) { const d = c[j] * x + c[j + 1] * y + c[j + 2] * z; if (d > best) best = d, at = j }
      keep.add(at)
    }
    for (const j of keep) hull.push([c[j], c[j + 1], c[j + 2], part === 'rotor' ? 0 : part === 'casing.top' ? LIFT : -LIFT])
    cloud[part] = null
  }
  const right = new T.Vector3(), up = new T.Vector3(), back = new T.Vector3()

  function aim(k) {
    const { yaw, pitch } = now
    back.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch))
    right.set(Math.cos(yaw), 0, -Math.sin(yaw)); up.crossVectors(back, right)
    const full = Math.tan(camera.fov / 2 * RAD), [above, below, left = 0] = room(), th = full * .97 * (width - left) / height, tv = full * .97 * (height - above - below) / height
    let l = -99, r = -99, t = -99, b = -99
    for (const [x, y, z, lift] of hull) {
      p.set(x, y + lift * now.apart, z)
      const u = p.dot(right), v = p.dot(up), w = p.dot(back)
      r = Math.max(r, u / th + w); l = Math.max(l, -u / th + w); t = Math.max(t, v / tv + w); b = Math.max(b, -v / tv + w)
    }
    const dist = Math.max((l + r) / 2, (t + b) / 2) * now.zoom, near = clamp((1 - now.zoom) * 2.2, 0, 1)
    const cx = (th * (r - l) / 2 - full * dist * left / height) * (1 - near), cy = (tv * (t - b) / 2 + full * dist * (above - below) / height) * (1 - near)
    now.dist = k >= 1 || !now.dist ? dist : mix(now.dist, dist, k); now.dx = k >= 1 ? cx : mix(now.dx, cx, k); now.dy = k >= 1 ? cy : mix(now.dy, cy, k)
    camera.position.set(now.x * near, 0, 0).addScaledVector(right, now.dx).addScaledVector(up, now.dy + now.y * near).addScaledVector(back, now.dist)
    camera.up.copy(up); p.copy(camera.position).sub(back); camera.lookAt(p); camera.near = Math.max(now.dist - 14, .2); camera.far = now.dist + 14; camera.updateProjectionMatrix(); camera.updateMatrixWorld()
  }

  // Each vane, bolt or burner is either there or gone: it shrinks away as the opening reaches it.
  function makeWay(k) {
    let moving = false
    const { x, y } = shared.uCut.value
    for (const q of parts) if (q.whole) {
      const a = q.mesh.geometry.attributes.shown
      let dirty = false
      for (let i = 0; i < a.count; i++) {
        const goal = y && Math.abs(turn(q.rest + q.angles[i] * RAD - x)) < y + q.wide ? 0 : 1, was = a.array[i]
        if (was === goal) continue
        a.array[i] = Math.abs(goal - was) < .02 ? goal : mix(was, goal, k); dirty = true
      }
      if (dirty) { a.needsUpdate = true; moving = true }
    }
    return moving
  }

  let rolling = 0, pace = 1
  function draw(clock) {
    frame = 0
    if (!alive || !seen) return
    const dt = Math.min(clock - last, 100); last = clock
    const k = still ? 1 : 1 - Math.exp(-dt / 130), slowly = still ? 1 : 1 - Math.exp(-dt / 260)
    if (!held) { want.yaw += spin.yaw * dt; want.pitch = clamp(want.pitch + spin.pitch * dt, -1.35, 1.35); const drag = Math.exp(-dt / 320); spin.yaw *= drag; spin.pitch *= drag }
    let moving = Math.abs(spin.yaw) + Math.abs(spin.pitch) > 1e-5
    for (const n of ['yaw', 'pitch']) { now[n] = mix(now[n], want[n], still ? 1 : 1 - Math.exp(-dt / 45)); moving ||= Math.abs(now[n] - want[n]) > 1e-4 }
    for (const n of ['zoom', 'x', 'y', 'cut', 'apart', 'lit']) { now[n] = Math.abs(now[n] - want[n]) < 1e-3 ? want[n] : mix(now[n], want[n], slowly); moving ||= now[n] !== want[n] }
    aim(1)
    // The opening in the casing always turns towards the visitor.
    const facing = Math.atan2(back.z, back.y), gap = turn(facing - 8 * RAD - now.centre)
    now.centre = Math.abs(gap) < 1e-3 ? now.centre + gap : now.centre + gap * k; moving ||= Math.abs(gap) > 1e-3
    shared.uCut.value.x = now.centre; shared.uCut.value.y = now.cut < .004 ? 0 : HALF_CUT * now.cut
    moving = makeWay(still ? 1 : 1 - Math.exp(-dt / 80)) || moving
    groups['casing.top'].position.y = LIFT * now.apart; groups['casing.low'].position.y = -LIFT * now.apart
    if (motion) { rolling = (rolling + dt * .0011) % TAU; time.value += dt / 1000 * pace }
    groups.rotor.rotation.x = rolling
    for (const f of flames) if (/^flame2/.test(f.name)) { f.mesh.visible = now.lit > .02; f.own.uFlame.value = now.lit }
    streaks.visible = motion && view === 'cut'; probe.visible = view === 'cut' && probe.material.uniforms.uShow.value > 0
    renderer.render(scene, camera)
    on.move?.()
    // A machine that cannot keep up gets fewer pixels first, then a picture that stands still between touches.
    slow = dt > 45 ? slow + 1 : Math.max(0, slow - 1)
    if (slow > 12) { slow = 0; if (ratio > 1) { ratio = Math.max(1, ratio * .7); resize(true) } else if (motion) { motion = false; on.slow?.() } }
    if (motion || moving || held) wake()
  }
  function wake() { if (!frame && alive && seen) { if (performance.now() - last > 200) last = performance.now() - 16; frame = requestAnimationFrame(draw) } }
  function resize(force) {
    const w = host.clientWidth, h = host.clientHeight
    if (!w || !h || (!force && w === width && h === height)) return
    width = w; height = h; renderer.setPixelRatio(ratio); renderer.setSize(w, h, false)
    const stay = api.away(); HOME = start(); if (!stay) api.home()   // still at home: follow the new shape
    camera.aspect = w / h; camera.fov = 2 * Math.atan(.3 / camera.aspect) / RAD; wake()   // the same 60 mm lens at every shape
  }
  new ResizeObserver(() => resize()).observe(host)
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake() }).observe(host)
  document.addEventListener('visibilitychange', () => { last = performance.now(); wake() })

  // ---- what is under the pointer: the scene is drawn once more into a single pixel, with a number for each part ----
  const spot = new T.WebGLRenderTarget(1, 1), pixel = new Uint8Array(4)
  function partAt(x, y) {
    for (const q of parts) { q.mesh.material = q.pick; if (q.flame) q.hidden = q.mesh.visible, q.mesh.visible = false }
    const streaky = streaks.visible, probed = probe.visible; streaks.visible = probe.visible = false
    camera.setViewOffset(width, height, Math.floor(x), Math.floor(y), 1, 1)
    const tone = renderer.toneMapping; renderer.toneMapping = T.NoToneMapping
    renderer.setRenderTarget(spot); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, camera)
    renderer.readRenderTargetPixels(spot, 0, 0, 1, 1, pixel); renderer.setRenderTarget(null)
    renderer.toneMapping = tone; camera.clearViewOffset(); streaks.visible = streaky; probe.visible = probed
    for (const q of parts) { q.mesh.material = q.material; if (q.flame) q.mesh.visible = q.hidden }
    const found = parts[pixel[0] - 1]
    return found ? { s: (pixel[1] + pixel[2] / 255) / 255, kind: found.kind, count: found.count, found } : null
  }
  // How far above the axis a point of the screen is, for a close-up of what was pressed there.
  const above = y => clamp((now.dy + now.y * clamp((1 - now.zoom) * 2.2, 0, 1) + (1 - 2 * y / height) * Math.tan(camera.fov / 2 * RAD) * now.dist) * .8, -1.6, 1.6)
  let lit = null
  function glow(found) {
    if (lit === found) return
    if (lit) lit.own.uGlow.value = lit.marked || 0
    lit = found; if (lit) lit.own.uGlow.value = .5
    wake()
  }

  // ---- pointer, wheel, keys ----
  const down = new Map()
  let held = false, moved = 0, spread = 0, lastMove = 0, hoverAt = 0
  const here = e => { const b = canvas.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top] }
  canvas.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' && e.button) return
    down.set(e.pointerId, [e.clientX, e.clientY]); if (down.size === 1) moved = 0
    held = true; spin.yaw = spin.pitch = 0; spread = 0; canvas.setPointerCapture(e.pointerId); on.hover?.(null); wake()
  })
  canvas.addEventListener('pointermove', e => {
    if (!e.buttons && down.has(e.pointerId)) release(e)   // the end of the drag got lost, for example to a menu
    const before = down.get(e.pointerId)
    if (!before) {
      const t = performance.now()
      if (e.pointerType !== 'mouse' || t - hoverAt < 70) return
      hoverAt = t; const [x, y] = here(e), found = partAt(x, y); glow(found?.found || null); canvas.style.cursor = found ? 'pointer' : 'grab'; on.hover?.(found, x, y); return
    }
    const dx = e.clientX - before[0], dy = e.clientY - before[1]; down.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy)
    if (down.size > 1) {
      const [a, b] = [...down.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1])
      if (spread) want.zoom = clamp(want.zoom * spread / d, .22, 1.25); spread = d; moved = 99; return wake()
    }
    if (moved < 5) return
    const t = performance.now(), dt = Math.max(t - lastMove, 8), scale = 3.6 / Math.max(width, 420); lastMove = t
    want.yaw -= dx * scale; want.pitch = clamp(want.pitch + (e.pointerType === 'touch' ? 0 : dy * scale), -1.35, 1.35)
    spin.yaw = mix(spin.yaw, -dx * scale / dt, .5); spin.pitch = e.pointerType === 'touch' ? 0 : mix(spin.pitch, dy * scale / dt, .5)
    canvas.style.cursor = 'grabbing'; wake()
  })
  const release = e => {
    if (!down.delete(e.pointerId)) return
    held = down.size > 0; spread = 0; canvas.style.cursor = 'grab'
    if (performance.now() - lastMove > 80 || still) spin.yaw = spin.pitch = 0
    if (!held && moved < 5 && e.type === 'pointerup') { const [x, y] = here(e), found = partAt(x, y); glow(found?.found || null); on.pick?.(found, x, y, above(y)) }
    wake()
  }
  canvas.addEventListener('pointerup', release); canvas.addEventListener('pointercancel', release); canvas.addEventListener('lostpointercapture', release)
  canvas.addEventListener('pointerleave', () => { if (!down.size) { glow(null); on.hover?.(null) } })
  canvas.addEventListener('wheel', e => { if (e.ctrlKey || e.metaKey || document.fullscreenElement) { e.preventDefault(); want.zoom = clamp(want.zoom * Math.exp(e.deltaY * (e.ctrlKey ? .008 : .0016)), .22, 1.25); wake() } }, { passive: false })
  canvas.tabIndex = 0
  canvas.addEventListener('keydown', e => {
    const step = { ArrowLeft: ['yaw', -.14], ArrowRight: ['yaw', .14], ArrowUp: ['pitch', .1], ArrowDown: ['pitch', -.1] }[e.key]
    if (step) want[step[0]] = step[0] === 'pitch' ? clamp(want.pitch + step[1], -1.35, 1.35) : want.yaw + step[1]
    else if (e.key === '+' || e.key === '=') api.zoom(.8)
    else if (e.key === '-') api.zoom(1.25)
    else if (e.key === '0' || e.key === 'Escape') api.home()
    else return
    e.preventDefault(); wake()
  })
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); alive = false; on.lost?.() })
  canvas.addEventListener('webglcontextrestored', () => { renderer.dispose(); canvas.remove(); on.back?.() })   // a new view is simpler than mending this one

  const api = {
    canvas,
    pose(name) { view = name; Object.assign(want, POSES[name]); wake() },
    // tint(s) gives the gas colour as [r, g, b] 0..255; lit: is the second burner burning?
    paint(tint, burning) { for (let i = 0; i < N; i++) gas.image.data.set([...tint(i / (N - 1)), 255], i * 4); gas.needsUpdate = true; want.lit = burning; wake() },
    probe(s, show = true) { probe.material.uniforms.uS.value = s; probe.material.uniforms.uShow.value = show ? 1 : 0; wake() },
    // Light up the parts between two stations whose kind matches.
    mark(span, kind) { for (const q of parts) { q.marked = span && q.s >= span[0] - .02 && q.s <= span[1] + .02 && kind.test(q.kind) ? .4 : 0; if (q !== lit) q.own.uGlow.value = q.marked } wake() },
    // The inlet vanes turn on their spindles: 1 is fully open. flow: how fast the gas moves.
    vanes(open, flow) {
      pace = flow
      const m = new T.Matrix4(), out = new T.Matrix4(), back = new T.Matrix4(), twist = new T.Matrix4().makeRotationY((1 - open) * 55 * RAD)
      for (const q of parts) if (q.kind === 'inlet vane') {
        const x = X(q.s); out.makeTranslation(x, 0, 0); back.makeTranslation(-x, 0, 0)
        q.angles.forEach((a, i) => q.mesh.setMatrixAt(i, m.makeRotationX(a * RAD).multiply(out).multiply(twist).multiply(back).multiply(q.base)))
        q.mesh.instanceMatrix.needsUpdate = true
      }
      wake()
    },
    // Close-up of station s, y above the axis on the screen; turn and pitch in degrees, or as they are.
    look(s, { zoom = .42, y = 0, yaw, pitch } = {}) {
      want.x = X(s); want.y = y; want.zoom = zoom; spin.yaw = spin.pitch = 0
      if (yaw !== undefined) { want.yaw = now.yaw - turn(now.yaw - yaw * RAD); want.pitch = pitch * RAD }
      wake()
    },
    home() { want.yaw = now.yaw - turn(now.yaw - HOME.yaw); want.pitch = HOME.pitch; want.zoom = 1; want.x = want.y = 0; spin.yaw = spin.pitch = 0; wake() },
    zoom(by) { const z = clamp(want.zoom * by, .22, 1.25); want.zoom = Math.abs(z - 1) < .03 ? 1 : z; if (want.zoom === 1) want.x = want.y = 0; wake() },
    // Screen position of a point above the axis, for the labels.
    screen(s, radius) { p.set(X(s), radius, 0).project(camera); return [(p.x + 1) / 2 * width, (1 - p.y) / 2 * height] },
    away: () => want.zoom !== 1 || Math.abs(turn(want.yaw - HOME.yaw)) > .02 || Math.abs(want.pitch - HOME.pitch) > .02,
    calm(yes) { still = yes; if (yes) motion = false; wake() },
    lift: LIFT,
    play(yes) { motion = yes; last = performance.now(); wake() },
    get playing() { return motion },
    show(yes) { alive = yes; if (yes) resize(true); wake() },
    parts, partAt, settle() { Object.assign(now, want); for (const q of parts) { const a = q.mesh.geometry.attributes.shown; a.array.fill(1); a.needsUpdate = true } now.centre = Math.atan2(Math.sin(want.pitch) ? Math.cos(want.yaw) * Math.cos(want.pitch) : 1, Math.sin(want.pitch)) - 8 * RAD; last = performance.now(); if (frame) cancelAnimationFrame(frame); frame = 0; draw(performance.now()) }
  }
  view = 'cut'
  if (host.clientWidth) resize()
  host.prepend(canvas)
  await renderer.compileAsync(scene, camera)
  return api
}
