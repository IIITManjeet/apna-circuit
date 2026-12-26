// The value of one bought option, as a solid: price across, days deep, profit and loss up.
// Every height is worked out with the Black-Scholes formula. Drawn with plain WebGL2, no library.
const OPTION = { strike: 25000, paid: 120, lot: 65, days: 7, iv: .0867, from: 24300, to: 25700 };
const normal = x => { const t = 1 / (1 + .2316419 * Math.abs(x)), d = .3989423 * Math.exp(-x * x / 2), p = d * t * (.3193815 + t * (-.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return x > 0 ? 1 - p : p; };
function callPrice(s, days, k = OPTION.strike, iv = OPTION.iv) {
  if (days <= .002) return Math.max(0, s - k);
  const v = iv * Math.sqrt(days / 365), d = Math.log(s / k) / v + v / 2; return s * normal(d) - k * normal(d - v);
}
const result = (s, days) => (callPrice(s, days) - OPTION.paid) * OPTION.lot;

function surface(canvas, changed) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: false }); if (!gl) return null;
  const O = OPTION, NX = 128, NZ = 72, W = 1.75, D = 1.2, H = 1 / 34000, FLOOR = -.42;
  const px = s => ((s - O.from) / (O.to - O.from) * 2 - 1) * W, pz = d => (1 - d / O.days * 2) * D, py = v => v * H;
  const at = [], add = (x, y, z, nx, ny, nz, v, wall) => at.push(x, y, z, nx, ny, nz, v, wall), idx = [];
  for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
    const s = O.from + (O.to - O.from) * i / NX, d = O.days * (1 - j / NZ) ** 1.6, v = result(s, d), ds = 6, dd = .03;
    const gx = (py(result(s + ds, d)) - py(result(s - ds, d))) / (px(s + ds) - px(s - ds)), d0 = Math.max(0, d - dd), gz = (py(result(s, d0)) - py(result(s, d + dd))) / (pz(d0) - pz(d + dd)), l = Math.hypot(gx, 1, gz);
    add(px(s), py(v), pz(d), -gx / l, 1 / l, -gz / l, v, 0);
    if (i < NX && j < NZ) { const a = j * (NX + 1) + i; idx.push(a, a + NX + 1, a + 1, a + 1, a + NX + 1, a + NX + 2); }
  }
  const wall = (n, p, nx, nz) => { for (let i = 0; i <= n; i++) { const [x, y, z, v] = p(i / n), b = at.length / 8; add(x, y, z, nx, 0, nz, v, 1); add(x, FLOOR, z, nx, 0, nz, v, 1); if (i < n) idx.push(b, b + 1, b + 2, b + 2, b + 1, b + 3); } };
  wall(NX, u => { const s = O.from + (O.to - O.from) * u, v = result(s, 0); return [px(s), py(v), pz(0), v]; }, 0, 1);
  wall(NZ, u => { const d = O.days * (1 - u) ** 1.6, v = result(O.to, d); return [px(O.to), py(v), pz(d), v]; }, 1, 0);
  wall(NZ, u => { const d = O.days * (1 - u) ** 1.6, v = result(O.from, d); return [px(O.from), py(v), pz(d), v]; }, -1, 0);
  const build = (v, f) => { const p = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(k); gl.shaderSource(x, '#version 300 es\nprecision highp float;\n' + s); gl.compileShader(x); gl.attachShader(p, x); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('surface'); return p; };
  let solid, ball;
  try {
    solid = build('layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec2 k;uniform mat4 m;out vec3 N;out vec2 K;out vec3 P;void main(){N=n;K=k;P=p;gl_Position=m*vec4(p,1.);}',
      `in vec3 N;in vec2 K;in vec3 P;uniform vec3 eye;out vec4 c;
      vec3 tone(float v){vec3 loss=vec3(.80,.10,.33),pale=vec3(.955,.94,.95),gain=vec3(.0,.47,.53),deep=vec3(.03,.27,.36);float a=clamp(-v/7800.,0.,1.),b=clamp(v/15000.,0.,1.),e=clamp((v-15000.)/22000.,0.,1.);return v<0.?mix(pale,loss,pow(a,.72)):mix(mix(pale,gain,pow(b,.7)),deep,e);}
      float line(float x,float w){float f=fwidth(x);return 1.-smoothstep(0.,w,abs(fract(x-.5)-.5)/max(f,1e-5));}
      void main(){vec3 n=normalize(N),L=normalize(vec3(-.55,1.,.45)),V=normalize(eye-P);vec3 b=tone(K.x);
        if(K.y>.5){float g=smoothstep(-.42,.35,P.y);vec3 w=mix(vec3(.90,.92,.94),b,.18+.45*g);float s=n.z>.5?1.:.86;c=vec4(w*s,1.);return;}
        float d=.66+.42*max(dot(n,L),0.),r=pow(1.-max(dot(n,V),0.),3.)*.12,h=pow(max(dot(n,normalize(L+V)),0.),42.)*.22;vec3 o=b*d+h+r;
        float fine=line(K.x/2600.,1.1)*.20*smoothstep(-7790.,-7300.,K.x);o=mix(o,vec3(1.),fine);float z=1.-smoothstep(0.,2.4,abs(K.x)/max(fwidth(K.x),1e-3));o=mix(o,vec3(.05,.13,.21),z*.92);c=vec4(o,1.);}`);
    ball = build('uniform vec3 p;uniform mat4 m;uniform float size;void main(){gl_Position=m*vec4(p,1.);gl_PointSize=size;}',
      'out vec4 c;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;vec3 n=vec3(q.x,-q.y,sqrt(1.-r));float l=max(dot(n,normalize(vec3(-.5,.9,.6))),0.);c=vec4(mix(vec3(.93,.55,.02),vec3(1.,.86,.42),l)+pow(l,30.)*.6,1.-smoothstep(.9,1.,r));}');
  } catch { return null; }
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(at), gl.STATIC_DRAW);
  for (const [i, n, o] of [[0, 3, 0], [1, 3, 12], [2, 2, 24]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 32, o); }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(idx), gl.STATIC_DRAW);
  gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const U = (p, n) => gl.getUniformLocation(p, n), u = { m: U(solid, 'm'), eye: U(solid, 'eye'), bm: U(ball, 'm'), p: U(ball, 'p'), size: U(ball, 'size') };
  const sub = (a, b) => a.map((x, i) => x - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a); return a.map(x => x / l); };
  const me = { price: 25060, days: 7, turn: 0, shift: [0, 0], zoom: 1, dirty: true, matrix: null };
  function matrix(w, h) {
    const a = -.52 + me.turn, wide = w / h, r = (wide < 1 ? 4.5 / Math.max(.55, wide) : 6.2) / me.zoom, eye = [Math.sin(a) * r * .86, r * .56, Math.cos(a) * r * .86], to = [0, .12, 0], f = unit(sub(eye, to)), s = unit(cross([0, 1, 0], f)), v = cross(f, s);
    const k = 1 / Math.tan(.31), n = .5, fr = 30, view = [s[0], v[0], f[0], 0, s[1], v[1], f[1], 0, s[2], v[2], f[2], 0, -dot(s, eye), -dot(v, eye), -dot(f, eye), 1], p = [k / wide, 0, 0, 0, 0, k, 0, 0, -me.shift[0], -me.shift[1], -(fr + n) / (fr - n), -1, 0, 0, -2 * fr * n / (fr - n), 0], m = [];
    for (let c = 0; c < 4; c++) for (let q = 0; q < 4; q++) m.push(p[q] * view[c * 4] + p[4 + q] * view[c * 4 + 1] + p[8 + q] * view[c * 4 + 2] + p[12 + q] * view[c * 4 + 3]);
    me.eye = eye; return m;
  }
  me.point = (s, d, lift = 0) => { const p = [px(s), py(result(s, d)) + lift, pz(d), 1], m = me.matrix, o = [0, 1, 3].map(q => m[q] * p[0] + m[4 + q] * p[1] + m[8 + q] * p[2] + m[12 + q]); return [(o[0] / o[2] + 1) / 2 * canvas.clientWidth, (1 - o[1] / o[2]) / 2 * canvas.clientHeight]; };
  me.draw = () => {
    const q = Math.min(2, devicePixelRatio || 1), w = Math.round(canvas.clientWidth * q), h = Math.round(canvas.clientHeight * q); if (!w || !h) return; if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); const m = me.matrix = matrix(w, h);
    gl.useProgram(solid); gl.uniformMatrix4fv(u.m, false, m); gl.uniform3fv(u.eye, me.eye); gl.drawElements(gl.TRIANGLES, idx.length, gl.UNSIGNED_INT, 0);
    gl.useProgram(ball); gl.uniformMatrix4fv(u.bm, false, m); gl.uniform3f(u.p, px(me.price), py(result(me.price, me.days)) + .045, pz(me.days)); gl.disable(gl.DEPTH_TEST); gl.uniform1f(u.size, Math.max(20, Math.min(46, h * .034)) * (q > 1 ? 1.15 : 1)); gl.drawArrays(gl.POINTS, 0, 1); gl.enable(gl.DEPTH_TEST);
    changed?.(me);
  };
  let seen = true; new IntersectionObserver(e => { seen = e[0].isIntersecting; me.dirty = true; }).observe(canvas); addEventListener('resize', () => me.dirty = true);
  me.step = null; const loop = t => { if (seen && !document.hidden) { me.step?.(t); if (me.dirty) { me.dirty = false; me.draw(); } } requestAnimationFrame(loop); }; requestAnimationFrame(loop);
  return me;
}
