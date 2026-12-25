/* Lines along which something moves: cooling air, fuel, gas in the burners, oil. The model file says where they run
   (scripts/blender/air.py, oil.py, exhibits.py); each line shows dashes that travel, and a faint track. */
import * as T from './three.js'

const POINTS = 64, DASH = 14, TRACK = 48, RAD = Math.PI / 180

const VERTEX = `
uniform sampler2D uPath, uState; uniform float uRotor; uniform vec2 uOnly; attribute vec4 seed; varying vec4 vColour;
const float LAST = ${(POINTS - 1).toFixed(1)};
vec3 at(float s, int row, float c, float n) {
  float x = clamp(s, 0., 1.) * LAST; int i = int(x);
  vec3 p = mix(texelFetch(uPath, ivec2(i, row), 0).xyz, texelFetch(uPath, ivec2(min(i + 1, ${POINTS - 1}), row), 0).xyz, fract(x));
  return vec3(p.x, p.y * c - p.z * n, p.y * n + p.z * c);
}
void main() {
  int row = int(seed.x);
  vec4 from = texelFetch(uState, ivec2(0, row), 0), to = texelFetch(uState, ivec2(1, row), 0), how = texelFetch(uState, ivec2(2, row), 0);
  float turn = seed.y + to.a * uRotor, c = cos(turn), n = sin(turn);
  bool track = seed.w > .5;
  float head = how.w < 0. ? 1. - position.x : position.x;                 // running backwards, the other end leads
  float s = track ? position.x : fract(seed.z + how.x) * (1. + how.y) - (1. - position.x) * how.y;
  float fade = track ? .22 : head * smoothstep(0., .03, s) * smoothstep(1., .97, s);     // a dash that reaches past an end of its line shrinks to nothing there
  bool other = uOnly.y > 0. && abs(mod(seed.y - uOnly.x + 9.42477796, 6.28318531) - 3.14159265) > uOnly.y;
  if (other || from.a < .01) { gl_Position = vec4(2., 2., 2., 1.); vColour = vec4(0.); return; }
  vec4 p = modelViewMatrix * vec4(at(s, row, c, n), 1.), q = modelViewMatrix * vec4(at(s + .008, row, c, n), 1.), o = modelViewMatrix * vec4(at(s - .008, row, c, n), 1.);
  vec3 side = cross(q.xyz - o.xyz, p.xyz); side = length(side) > 1e-6 ? normalize(side) : vec3(0.);
  float wide = track ? .35 : sqrt(sin(3.1416 * pow(head, 1.6)));   // a dash is thick at its head and thin at its tail
  p.xyz += side * position.y * how.z * wide;
  vColour = vec4(mix(from.rgb, to.rgb, clamp(s, 0., 1.)), fade * from.a);
  gl_Position = projectionMatrix * p;
}`
const FRAGMENT = `
uniform float uShow; varying vec4 vColour;
void main() { if (vColour.a < .004) discard; gl_FragColor = vec4(vColour.rgb, vColour.a * uShow);
#include <colorspace_fragment>
}`

// A strip of so many steps, once for every place in `seeds`: row of the line, angle around the engine, start, track or dash.
function strip(steps, seeds) {
  const g = new T.InstancedBufferGeometry(), along = [], index = []
  for (let i = 0; i <= steps; i++) along.push(i / steps, -1, 0, i / steps, 1, 0)
  for (let i = 0; i < steps; i++) index.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 2, 2 * i + 1, 2 * i + 3)
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(along), 3)); g.setIndex(index)
  g.setAttribute('seed', new T.InstancedBufferAttribute(new Float32Array(seeds), 4)); g.instanceCount = seeds.length / 4
  return g
}

// Points spread evenly along the line, and its length.
function even(path) {
  const p = [], at = [0], out = []
  for (let i = 0; i < path.length; i += 3) p.push([path[i] / 1000, path[i + 1] / 1000, path[i + 2] / 1000])
  for (let i = 1; i < p.length; i++) at.push(at[i - 1] + Math.hypot(...p[i].map((v, k) => v - p[i - 1][k])))
  const long = at.at(-1) || 1
  for (let i = 0, j = 1; i < POINTS; i++) {
    const d = i / (POINTS - 1) * long
    while (j < p.length - 1 && at[j] < d) j++
    const k = Math.min(Math.max((d - at[j - 1]) / (at[j] - at[j - 1] || 1), 0), 1)
    out.push(...p[j].map((v, n) => p[j - 1][n] + (v - p[j - 1][n]) * k), 1)
  }
  return [out, long]
}

/* lines: [{ flow, path, ring, part, ... }] as the model file has them. Returns
   object: goes into the scene;  set(look): look(line) gives null, or { from, to, show, speed, wide }, colours as [r, g, b] 0..255;
   step(seconds): moves the dashes on;  turn(angle): where the rotor stands. */
export function makeCurrents(lines) {
  const n = lines.length, path = new Float32Array(n * POINTS * 4), state = new Float32Array(n * 12), seeds = [], tracks = [], now = []
  lines.forEach((line, row) => {
    const [points, long] = even(line.path); path.set(points, row * POINTS * 4)
    const every = { cooling: .5, back: .24, vortex: .3, swirl: .5, jet: .16, 'slow jet': .13, thrown: .14 }[line.flow] ?? .32, count = Math.min(Math.max(Math.round(long / every), 1), 16)
    for (const [r, angle] of (line.ring?.length ? line.ring : [0]).entries()) {
      tracks.push(row, angle * RAD, 0, 1)
      for (let j = 0; j < count; j++) seeds.push(row, angle * RAD, (j + ((r * .618 + row * .382) % 1)) / count, 0)
    }
    now.push({ line, long, phase: 0, speed: 0 }); state[row * 12 + 7] = line.part === 'rotor' ? 1 : 0
  })
  const paths = new T.DataTexture(path, POINTS, n, T.RGBAFormat, T.FloatType), states = new T.DataTexture(state, 3, n, T.RGBAFormat, T.FloatType)
  paths.needsUpdate = states.needsUpdate = true
  const shared = { uPath: { value: paths }, uState: { value: states }, uRotor: { value: 0 }, uOnly: { value: { x: 0, y: 0 } } }, object = new T.Group(), colour = new T.Color()
  for (const [geometry, solid] of [[strip(TRACK, tracks), 1], [strip(DASH, seeds), 1]]) for (const behind of [true, false]) {
    const mesh = new T.Mesh(geometry, new T.ShaderMaterial({ uniforms: { ...shared, uShow: { value: behind ? .2 : solid } }, vertexShader: VERTEX, fragmentShader: FRAGMENT, transparent: true, depthWrite: false, side: T.DoubleSide }))
    if (behind) mesh.material.depthFunc = T.GreaterDepth         // seen through the metal: faint
    mesh.frustumCulled = false; mesh.renderOrder = behind ? 5 : 6; object.add(mesh)
  }
  // The air of the first burner can be unwound: slots 0 and 1 lie opposite each other, so the middle of both is the burner's axis.
  const wound = path.slice(), pairs = lines.map((l, i) => l.flow === 'swirl' ? lines.findIndex(o => o.name === l.name.replace(/(\d)(\d)$/, (_, a, b) => (1 - a) + b)) : -1)
  let twisted = 1
  function twist(k) {
    if (k === twisted) return
    twisted = k
    const at = (row, i) => new T.Vector3().fromArray(wound, (row * POINTS + i) * 4)
    pairs.forEach((other, row) => {
      if (other < 0) return
      const mid = i => at(row, i).add(at(other, i)).multiplyScalar(.5), axis = mid(POINTS - 1).sub(mid(0)).normalize()
      let turned = 0, last = null
      for (let i = 0; i < POINTS; i++) {
        const m = mid(i), off = at(row, i).sub(m), flat = off.clone().addScaledVector(axis, -off.dot(axis))
        if (last) turned += Math.atan2(last.clone().cross(flat).dot(axis), last.dot(flat))
        last = flat; off.applyAxisAngle(axis, -turned * (1 - k)).add(m).toArray(path, (row * POINTS + i) * 4)
      }
    })
    paths.needsUpdate = true
  }
  object.visible = false
  return {
    object, lines,
    set(look) {
      let any = false
      now.forEach((l, row) => {
        const how = look(l.line), k = row * 12
        l.speed = 0; state[k + 3] = 0
        if (!how) return
        any = true; l.speed = how.speed ?? 1; l.pulse = how.pulse || 0; if (how.twist !== undefined) twist(how.twist)
        for (const [c, o] of [[how.from, 0], [how.to || how.from, 4]]) { colour.setRGB(c[0] / 255, c[1] / 255, c[2] / 255, T.SRGBColorSpace); state[k + o] = colour.r; state[k + o + 1] = colour.g; state[k + o + 2] = colour.b }
        state[k + 3] = how.show ?? 1; state[k + 9] = Math.min((how.dash ?? .3) / l.long, .9); state[k + 10] = how.wide ?? .016; state[k + 11] = l.speed
      })
      object.visible = any; states.needsUpdate = true
      return any
    },
    step(seconds, beat = 0) {                                // beat: -1 to 1, the sound that swings some of the lines
      now.forEach((l, row) => { if (l.speed) { l.phase = (l.phase + seconds * l.speed * (1 + l.pulse * beat) * .55 / l.long) % 1; state[row * 12 + 8] = l.phase < 0 ? l.phase + 1 : l.phase } })
      states.needsUpdate = true
    },
    turn(angle, front) { shared.uRotor.value = angle; shared.uOnly.value.x = front },
    only(half) { shared.uOnly.value.y = half },
    xray(show) { for (const m of object.children) if (m.renderOrder === 5) m.material.uniforms.uShow.value = show }   // how strongly lines show through the metal
  }
}
