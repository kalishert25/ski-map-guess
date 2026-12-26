'use strict';
// Draws the trail and lift lines on the graphics card, since the browser is slow to redraw hundreds of them at every step of a zoom.
// Their SVG elements stay in the page but unseen: their classes and style.css still decide how each one looks, and
// this reads the result. Returns null without WebGL 2 or a real graphics card; the SVG lines are shown then.
window.glTrails = canvas => {
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: false, stencil: true, premultipliedAlpha: true, failIfMajorPerformanceCaveat: true });
  if (!gl) return null;
  // Each line is a ribbon of triangles, wide enough for its line and a soft edge. bend: across the line, longer at a bend so
  // the edges stay straight; past: -1 or 1 on the round ends; far: distance along the line
  const VERTEX = `#version 300 es
    layout(location=0) in vec2 spot; layout(location=1) in vec2 bend; layout(location=2) in vec2 ahead;
    layout(location=3) in float side; layout(location=4) in float past; layout(location=5) in float far;
    layout(location=6) in vec3 ends;
    uniform vec3 view; uniform vec2 win; uniform float reach; out vec2 off; out float along; out vec3 tips;
    void main() {
      vec2 at = spot * view.z + view.xy + (bend * side + ahead * past) * reach;
      off = vec2(past, side) * reach; along = far * view.z + past * reach; tips = vec3(ends.x * view.z, ends.yz);
      gl_Position = vec4(at.x / win.x * 2. - 1., 1. - at.y / win.y * 2., 0, 1);
    }`;
  const FRAGMENT = `#version 300 es
    precision highp float; in vec2 off; in float along; in vec3 tips; out vec4 color;
    uniform vec4 paint; uniform float wide, inner, dpr, room; uniform vec2 dash; uniform bool plain; uniform vec2 fade;
    float cover(float w, float d) { return clamp((w / 2. - d) * dpr + .5, 0., 1.); }
    void main() {
      float d = length(off), a = 1.;
      if (dash.y > 0.) { float m = mod(along + dash.y / 2., dash.x + dash.y) - dash.y / 2.; d = length(vec2(max(0., max(-m, m - dash.x)), off.y)); }
      float cut = min(room, tips.x * .2), before = tips.y * cut - along, after = along - tips.x + tips.z * cut; // stop short of other trails
      if (tips.y > 0. && before > 0.) d = max(d, length(vec2(before, off.y)));
      if (tips.z > 0. && after > 0.) d = max(d, length(vec2(after, off.y)));
      if (!plain) a = cover(wide, d) * (inner > 0. ? 1. - cover(inner, d) : 1.);
      if (fade.x > 0.) a *= clamp(along / fade.x, 0., 1.); // where a lift goes on out of sight, behind a ridge
      if (fade.y > 0.) a *= clamp((tips.x - along) / fade.y, 0., 1.);
      color = vec4(paint.rgb, 1.) * paint.a * a;
    }`;
  const FLOATS = 12, ROOM = 6; // how far a line stops from a junction with another trail, in pixels
  let program, at, trails = [], lifts = [], ribbons = null, waiting = 0, view = null;

  function setUp() {
    program = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); gl.attachShader(program, s);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return false;
    gl.useProgram(program);
    at = Object.fromEntries(['view', 'win', 'reach', 'paint', 'wide', 'inner', 'dpr', 'dash', 'plain', 'room', 'fade'].map(n => [n, gl.getUniformLocation(program, n)]));
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    [2, 2, 2, 1, 1, 1, 3].reduce((from, n, i) => {
      gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, FLOATS * 4, from * 4);
      return from + n;
    }, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    return true;
  }

  function ribbon(out, pts, stops) { // stops: whether each end meets another trail
    pts = pts.filter((p, i) => !i || p[0] !== pts[i - 1][0] || p[1] !== pts[i - 1][1]);
    if (pts.length < 2) return;
    const ways = pts.slice(1).map((p, i) => { const x = p[0] - pts[i][0], y = p[1] - pts[i][1], n = Math.hypot(x, y); return [x / n, y / n, n]; });
    const first = out.length, tips = [ways.reduce((n, w) => n + w[2], 0), ...stops.map(Number)];
    let far = 0;
    const pair = ([x, y], bend, way, past) => {
      const l = [x, y, ...bend, way[0], way[1], -1, past, far, ...tips], r = [x, y, ...bend, way[0], way[1], 1, past, far, ...tips];
      if (out.length > first && past < 0) out.push(...out.slice(-FLOATS), ...l); // a new stretch: jump there without drawing
      out.push(...l, ...r);
    };
    const flat = w => [-w[1], w[0]];
    pair(pts[0], flat(ways[0]), ways[0], -1); pair(pts[0], flat(ways[0]), ways[0], 0);
    for (let i = 1; i < pts.length; i++) {
      const a = ways[i - 1], b = ways[i]; far += a[2];
      const turn = b ? a[0] * b[0] + a[1] * b[1] : -1;
      if (turn > .5) { const n = 1 + turn; pair(pts[i], [-(a[1] + b[1]) / n, (a[0] + b[0]) / n], a, 0); continue; }
      pair(pts[i], flat(a), a, 0); pair(pts[i], flat(a), a, 1); // the end, or a sharp corner: round it off
      if (b) { pair(pts[i], flat(b), b, -1); pair(pts[i], flat(b), b, 0); }
    }
  }
  function set(list, over = []) { // over: the lines of the lifts, drawn over the trails in this order
    const at1 = ([x, y]) => x * 1e6 + y, data = [], owners = new Map(); // which trails pass each point
    for (const { name, g, parts } of list) for (const p of parts) for (const q of p.pts) {
      const key = at1(q); if (!owners.has(key)) owners.set(key, new Set());
      owners.get(key).add(name || g);
    }
    const meets = ({ name, parts }, p, q) => owners.get(at1(q)).size > 1 && !parts.some(o => o !== p && o.pts.some(r => r[0] === q[0] && r[1] === q[1]));
    trails = list.map(t => ({ g: t.g, parts: t.parts.map(p => {
      const from = data.length / FLOATS; ribbon(data, p.area ? [...p.pts, p.pts[0]] : p.pts, p.area ? [false, false] : [p.pts[0], p.pts.at(-1)].map(q => meets(t, p, q)));
      const mid = data.length / FLOATS;
      if (p.area) for (const [x, y] of p.pts) data.push(x, y, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
      return { from, count: mid - from, mid, corners: p.area ? p.pts.length : 0, fade: p.fade || [0, 0] };
    }) }));
    lifts = over.map(({ el, pts, fade = [0, 0] }) => { const from = data.length / FLOATS; ribbon(data, pts, [false, false]); return { from, count: data.length / FLOATS - from, fade, ...lookOf(el) }; });
    ribbons = new Float32Array(data); gl.bufferData(gl.ARRAY_BUFFER, ribbons, gl.STATIC_DRAW);
    trails.forEach(look);
    watch.disconnect(); watch.observe(list[0].g.parentNode, { attributes: true, attributeFilter: ['class'], subtree: true });
  }

  const rgba = text => { const [r, g, b, a = 1] = text.match(/[\d.]+/g)?.map(Number) || [0, 0, 0, 0]; return [r / 255, g / 255, b / 255, a]; };
  function lookOf(path) {
    const s = getComputedStyle(path), [on, gap] = s.strokeDasharray.match(/[\d.]+/g)?.map(Number) || [0, 0];
    return { paint: rgba(s.stroke), wide: parseFloat(s.strokeWidth), opacity: +s.opacity, fill: s.fill === 'none' ? null : rgba(s.fill), dash: [on, gap] };
  }
  function look(t) { // read how a trail looks now
    const paths = [...t.g.querySelectorAll('path')], n = t.parts.length;
    t.opacity = +getComputedStyle(t.g).opacity;
    t.looks = paths.map(lookOf);
    if (paths.length !== n * 2) t.looks = null;
  }
  const watch = new MutationObserver(changes => {
    const hit = new Set(changes.map(c => c.target));
    trails.forEach(t => { if (hit.has(t.g)) look(t); });
    soon();
  });
  const soon = () => { waiting ||= requestAnimationFrame(() => { waiting = 0; if (view) draw(view); }); };

  function draw(v) {
    view = v;
    const dpr = devicePixelRatio || 1, w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
    gl.uniform3f(at.view, v.x, v.y, v.k); gl.uniform2f(at.win, innerWidth, innerHeight); gl.uniform1f(at.dpr, dpr); gl.uniform1f(at.room, ROOM * v.slim);
    let moving = false;
    for (const t of trails) {
      if (t.g.classList.contains('reveal')) { look(t); moving = true; } // it pulses
      if (!t.looks) continue;
      t.looks.forEach((l, i) => { // the white edges of every part, then the lines
        const n = t.parts.length, p = t.parts[i % n], edge = i < n, alpha = l.opacity * t.opacity;
        const paint = ([r, g, b, a]) => gl.uniform4f(at.paint, r, g, b, a * alpha);
        if (p.corners && l.fill) { // mark the inside, then color what's marked
          gl.uniform1i(at.plain, 1); gl.uniform1f(at.reach, 0); gl.uniform2f(at.dash, 0, 0); paint(l.fill);
          gl.enable(gl.STENCIL_TEST); gl.colorMask(false, false, false, false);
          gl.stencilFunc(gl.ALWAYS, 0, 1); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INVERT); gl.drawArrays(gl.TRIANGLE_FAN, p.mid, p.corners);
          gl.colorMask(true, true, true, true);
          gl.stencilFunc(gl.EQUAL, 1, 1); gl.stencilOp(gl.KEEP, gl.KEEP, gl.ZERO); gl.drawArrays(gl.TRIANGLE_FAN, p.mid, p.corners);
          gl.disable(gl.STENCIL_TEST);
        }
        gl.uniform1i(at.plain, 0); paint(l.paint); gl.uniform1f(at.wide, l.wide * v.slim); gl.uniform1f(at.reach, l.wide * v.slim / 2 + 1);
        gl.uniform1f(at.inner, edge && t.opacity < 1 && !t.looks[i + n].dash[1] ? t.looks[i + n].wide * v.slim : 0); // no white showing through a faded line
        gl.uniform2f(at.dash, ...l.dash.map(d => d * v.slim));
        gl.uniform2f(at.fade, ...p.fade.map(n => n * v.k)); gl.drawArrays(gl.TRIANGLE_STRIP, p.from, p.count);
      });
    }
    gl.uniform1i(at.plain, 0); gl.uniform1f(at.inner, 0); gl.uniform2f(at.dash, 0, 0);
    for (const { from, count, paint: [r, g, b, a], wide, fade } of lifts) {
      gl.uniform2f(at.fade, ...fade.map(n => n * v.k));
      gl.uniform4f(at.paint, r, g, b, a); gl.uniform1f(at.wide, wide * v.slim); gl.uniform1f(at.reach, wide * v.slim / 2 + 1);
      gl.drawArrays(gl.TRIANGLE_STRIP, from, count);
    }
    if (moving) soon();
  }
  canvas.addEventListener('webglcontextlost', e => e.preventDefault()); // the card was reset: start again when it's back
  canvas.addEventListener('webglcontextrestored', () => {
    if (setUp() && ribbons) { gl.bufferData(gl.ARRAY_BUFFER, ribbons, gl.STATIC_DRAW); if (view) draw(view); }
  });
  return setUp() ? { set, draw, gl } : null;
};
