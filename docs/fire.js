/*! © 2026–2027 刘杨 Yang Liu · github.com/sgyliu8 · All rights reserved, terms: https://github.com/sgyliu8/sgyliu8/blob/main/LICENSE.md */import*as o from"./three.js";const u=`
float ragged(vec3 q) {
  float sum = 0., size = .5; mat3 turn = mat3(.00, .80, .60, -.80, .36, -.48, -.60, -.48, .64);
  for (int i = 0; i < WAVES; i++) { q += .55 * sin(q.yzx * 1.3 + 1.7 * float(i)); sum += size * dot(sin(q), cos(q.zxy)) * .667; q = turn * q * 1.93; size *= .42; }
  return sum;
}
`,d=`
uniform vec4 uFire; uniform vec3 uMix; uniform vec2 uCreep, uBeat; uniform float uClock;
float fresh(vec3 p) {
  p.x -= uFire.w;
  float r = length(p.yz), start = -.012 - uFire.z, end = .096 * uFire.y * (1. - 2. * uFire.z) * (1. + .28 * uBeat.x * sin(uBeat.y)), rim = RIM + .01 * max(uFire.y - 1., 0.);
  float u = max((p.x - start) / (end - start), 1e-3), inner = rim * pow(u, .62), lean = .62 * inner / (u * (end - start));
  float roll = p.x > 0. ? .022 * uBeat.x * sin(33. * p.x - uBeat.y) * min(p.x / .05, 1.) : 0.;
  float a = p.x > start ? (inner + .5 * roll - r) / sqrt(1. + lean * lean) : -length(vec2(p.x - start, r));
  float b = p.x > 0. ? r - mix(.113, rim, p.x / end) - roll : -.02;
  if (uCreep.y > 0.) a = max(a, .029 - length(vec2(max(.029 - p.x - uCreep.y, 0.), r)));
  if (uCreep.x > 0.) { float skin = p.x < 0. ? .115 + .328 * p.x : .115, on = clamp((p.x + uCreep.x) / uCreep.x, 0., 1.); b = max(b, min(min(r - skin + .017 * sqrt(on), (.62 - abs(atan(p.z, -p.y))) * r), .6 * (p.x + uCreep.x)) - 2. * max(p.x, 0.)); }
  return max(max(a, b), (p.x - end - .008) * .34);
}
vec2 burning(vec3 p, float size) {
  float r = length(p.yz), far = clamp((p.x - uFire.w + .02) / (.112 * uFire.y), 0., 1.), f = fresh(p), near = mix(.0020, WILD, far * far) * (1. - .3 * uMix.y);
  if (abs(f) > near + .012) return vec2(0., f);
  float c = cos(uClock * .93), s = sin(uClock * .93); vec3 q = vec3(p.x * 150. - uClock * 14., mat2(c, s, -s, c) * p.yz * 150.);
  float thick = max(.0030 + .0032 * far, size), light; f += near * ragged(q); light = exp(-f * f / (thick * thick)) * .0030 / thick * (1. + .6 * far);
  if (f > 0. && r > .113 && p.x > uFire.w) light *= .55;
  if (uMix.z > 0.) light *= smoothstep(-.16, .10, ragged(q * vec3(.40, .55, .55) + 4.) + .55 - 1.05 * uMix.z);
  return vec2(light, f);
}
vec3 apart(vec3 p) {
  if (MANY < 2.) return p;
  float a = floor(atan(p.z, p.y) * MANY / 6.28318531 + .5) * 6.28318531 / MANY, c = cos(a), s = sin(a); return vec3(p.x, c * p.y + s * p.z - RING, c * p.z - s * p.y);
}
vec4 fire(vec3 from, vec3 way, float long_, float grain, float size) {
  vec3 light = vec3(0.), edge = mix(vec3(.03, .13, 1.), vec3(.02, .17, .85), uMix.x), core = mix(vec3(.42, .72, 1.), vec3(.24, .66, .94), uMix.x);
  edge = mix(edge, vec3(.09, .12, .75), uMix.y); core = mix(core, vec3(.60, .64, 1.), uMix.y);
  float clear_ = 1., t = .002 + .004 * grain, least = max(.0016, size * .7);
  for (int i = 0; i < STEPS; i++) {
    if (t > long_ || clear_ < .03) break;
    vec3 p = apart(from + way * t); float r = length(p.yz); vec2 e = r < (p.x < 0. ? .114 + .328 * p.x : 1.) ? burning(p, size) : vec2(0., .02);
    float d = clamp(abs(e.y) * .38, least, .03);
    if (e.x > .01) { float k = e.x * uFire.x * 100. * d; light += clear_ * mix(edge, core, min(e.x * e.x * 1.2, 1.)) * (1. - exp(-k)); clear_ *= exp(-.72 * k); }
    t += d;
  }
  return vec4(light, 1. - clear_);
}
float leaves(vec3 p, vec3 d) {
  float t = d.x > 0. ? (ROOM.y - p.x) / d.x : (ROOM.x - p.x) / min(d.x, -1e-6); vec2 q = p.yz / ROOM.zw, w = d.yz / ROOM.zw; float a = max(dot(w, w), 1e-6), b = dot(q, w), c = dot(q, q) - 1.;
  t = min(t, (-b + sqrt(max(b * b - a * c, 0.))) / a); return HALF && d.z > 0. ? min(t, max(-p.z / d.z, 0.)) : t;
}
`,p=`
uniform vec4 uFire; uniform float uClock; uniform vec2 uDuct, uCut; uniform float uShell;
vec2 burning(vec3 p, float size, out float haze) {
  float r = length(p.yz), s = p.x - STEP, y = r - uDuct.x, round_ = atan(p.z, p.y), away = max(-s, 0.); haze = 0.;
  float edge = uDuct.y + (s > 0. ? .16 * s : -.002) - abs(y); if (edge < 0.) return vec2(0., -edge + .004);
  vec3 q = vec3(p.x * 60. - uClock * 5., p.yz * 150.);
  float n = ragged(q), streak = .6 * cos(round_ * 80. + 2. * n) * cos(y / uDuct.y * 1.6) + .8 * ragged(vec3(p.x * 6. - uClock, p.yz * 30.)), front = uFire.y + .040 * n + .034 * streak, core = s - front;
  float lip = s > 0. ? mix(-.05, abs(y) - (uDuct.y - .09 * s) + .010 * n * min(s / .03, 1.), smoothstep(.07, .02, -core)) : -.05, f = max(core, lip), thick = max(.0046, size), patch_ = .75 + .45 * ragged(vec3(p.x * 22. - uClock * 2., p.yz * 40.));
  float light = exp(-f * f / (thick * thick)) * .0046 / thick * patch_ * smoothstep(.34, .20, s);

  float ahead = -core; if (ahead > 0. && ahead < .12) {
    vec3 g = vec3((p.x - uClock * .083) / .062, y / .040, round_ * uDuct.x / .058), cell = floor(g), lot = fract(sin(vec3(dot(cell, vec3(127.1, 311.7, 74.7)), dot(cell, vec3(269.5, 183.3, 246.1)), dot(cell, vec3(113.5, 271.9, 124.6)))) * 43758.5);
    vec3 off = (g - cell - .5 - .22 * (lot - .5)) * vec3(.062, .040, .058); float big = .017 * smoothstep(.11, .02, ahead) * (.5 + lot.x), d = length(off) - big + .004 * n;
    if (lot.y > 1. - uFire.z && big > .003) { light += .8 * exp(-pow(d / max(.0042, size), 2.)) * .0042 / max(.0042, size); if (d < 0.) haze += .35; f = min(abs(f), abs(d)); }
  }
  if (f > 0. && core > 0.) haze += min(f / .012, 1.) * exp(-f / .07) * max(patch_, 0.) * smoothstep(0., .02, edge);
  return vec2(light, min(abs(f), .06));
}


bool fed(float n) { float i = mod(floor((vAround + 2. * HALF_STEP * n + 12.56637061) / (2. * HALF_STEP) + 16.25), floor(3.14159265 / HALF_STEP + .5)); return floor((i + 1.) * uFire.w + .001) > floor(i * uFire.w + .001); }
bool lit(float n) { return fed(n) && (uShell * uCut.y == 0. || abs(mod(vAround + 2. * HALF_STEP * n - uCut.x + 9.42477796, 6.28318531) - 3.14159265) > uCut.y + HALF_STEP + .012); }
vec4 fire(vec3 from, vec3 way, float grain, float size) {
  vec3 face = cross(dFdx(from), dFdy(from)); vec2 around_ = vec2(-from.z, from.y) / length(from.yz);
  if (abs(dot(face.yz, around_)) > .7 * length(face) && lit(sign(dot(from.yz, vec2(-sin(vAround), cos(vAround)))))) discard;
  if (dot(face.yz, from.yz) * sign(dot(face, way)) > .7 * length(face) * length(from.yz)) discard;
  vec3 light = vec3(0.); float clear_ = 1., least = max(.0024, size * .7), t = least * grain;
  for (int i = 0; i < STEPS; i++) {
    vec3 p = from + way * t; float r = length(p.yz), a = atan(p.z, p.y) - vAround; vec2 w = walls(max(p.x, p.x < STEP ? 0. : 1.80) / LONG + .5); 
    if (r < w.x - .01 || r > w.y + .01 || !lit(floor(a / (2. * HALF_STEP) + .5)) || p.x < ROOM.x || p.x > ROOM.y || clear_ < .03) break;
    float haze; vec2 e = burning(p, size, haze); float d = clamp(e.y * .40, least, .03), k = d * uFire.x * (e.x * 62. + haze * 3.2);
    if (k > 0.) { light += clear_ * mix(vec3(.05, .10, .95), vec3(.30, .47, 1.), min(e.x * 1.1 + .1, 1.)) * (1. - exp(-k)); clear_ *= exp(-1.05 * k); }
    t += d;
  }
  return vec4(light, 1. - clear_);
}
`;export function flameMaterial({own:r,shared:n,read:s,steps:l,waves:c,first:e,second:a}){const f=(...i)=>`vec${i.length}(${i.map(h=>h.toFixed(5)).join()})`,t=i=>i.toFixed(5);return new o.ShaderMaterial({uniforms:{...r,...n},userData:{soft:{own:r,shared:n,flame:{first:e,second:a,steps:l,waves:c}}},transparent:!0,depthWrite:!1,side:o.FrontSide,blending:o.CustomBlending,blendSrc:o.OneFactor,blendDst:o.OneMinusSrcAlphaFactor,vertexShader:`attribute float shown, around; varying vec3 vIn, vWay; varying float vShown, vAround;
      vec3 own(vec3 p) { float c = cos(around), s = sin(around); return ${e?`${e.tilt?`mat3(${[Math.cos(e.tilt),Math.sin(e.tilt),0,-Math.sin(e.tilt),Math.cos(e.tilt),0,0,0,1].map(t)}) * `:""}(vec3(p.x, c * p.y + s * p.z, c * p.z - s * p.y) - ${f(...e.origin)}) / ${t(e.scale)}`:"p"}; }
      void main() {
        vec4 p = instanceMatrix * vec4(position, 1.); vIn = own(p.xyz); vWay = vIn - own((inverse(modelMatrix) * vec4(cameraPosition, 1.)).xyz); vShown = shown; vAround = around;
        gl_Position = shown < .01 ? vec4(0., 0., 2., 1.) : projectionMatrix * modelViewMatrix * p;
      }`,fragmentShader:`#define STEPS ${l}
#define WAVES ${c}
#define ROOM ${f(...(e||a).room)}
      ${e?`#define RIM ${t(e.rim)}
#define WILD ${t(e.wild)}
#define MANY ${t(e.many||1)}
#define RING ${t(e.ring||0)}`:""}
      ${e?`#define HALF ${!!e.half}`:`#define STEP ${t(a.step)}
#define LONG ${t(a.long)}
#define HALF_STEP ${t(a.half)}`}
      varying vec3 vIn, vWay; varying float vShown, vAround; ${s}${u}${e?d:p}
      void main() {
        vec3 way = normalize(vWay); float grain = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))), size = min(length(fwidth(vWay)) * .7, .02);
        gl_FragColor = ${e?"fire(vIn, way, leaves(vIn, way), grain, size)":"fire(vIn, way, grain, size)"} * vShown; if (gl_FragColor.a < .003) discard;
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`})}
