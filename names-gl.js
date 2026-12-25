'use strict';
// Draws the trail names on the graphics card. Each letter is drawn once, upright, as two small pictures (its white outline
// and its inside) on one sheet, the atlas. The card then stamps tilted, colored copies along the trails, which is quick
// enough to do in every frame. Returns null without WebGL 2 or a real graphics card; game.js then draws the names on a plain canvas.
window.glNames = (canvas, family) => {
  const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, failIfMajorPerformanceCaveat: true });
  if (!gl) return null;
  const TOP = 1.12, BOTTOM = .42, PAD = .18; // a letter's cell, in text sizes: above and below the baseline, and at the sides
  const FLOATS = 13; // per stamp: middle, tilt, half size, place on the atlas, color
  const VERTEX = `#version 300 es
    layout(location=0) in vec4 spot; layout(location=1) in vec2 size; layout(location=2) in vec4 cell; layout(location=3) in vec3 color;
    uniform vec3 view; uniform vec2 win; out vec2 uv; out vec3 tint;
    void main() {
      vec2 corner = vec2(gl_VertexID & 1, gl_VertexID >> 1), p = (corner * 2. - 1.) * size;
      vec2 at = (spot.xy + vec2(p.x * spot.z - p.y * spot.w, p.x * spot.w + p.y * spot.z)) * view.z + view.xy;
      gl_Position = vec4(at.x / win.x * 2. - 1., 1. - at.y / win.y * 2., 0, 1);
      uv = mix(cell.xy, cell.zw, corner); tint = color;
    }`;
  const FRAGMENT = `#version 300 es
    precision highp float; uniform sampler2D atlas; in vec2 uv; in vec3 tint; out vec4 color;
    void main() { // four samples in each pixel keep tilted letters sharp
      vec2 a = dFdx(uv) * .25, b = dFdy(uv) * .25;
      float s = (texture(atlas, uv + a * .5 + b, -1.).a + texture(atlas, uv - a * .5 - b, -1.).a
        + texture(atlas, uv + a - b * .5, -1.).a + texture(atlas, uv - a + b * .5, -1.).a) / 4.;
      color = vec4(tint * s, s);
    }`;
  let program, buffer, atlas, count = 0, last = null;
  const sheet = document.createElement('canvas'), pen = sheet.getContext('2d', { willReadFrequently: true });
  let cells = new Map(), scale = 0, em = 0, next = { x: 0, y: 0 }, changed = false;

  function setUp() {
    program = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); gl.attachShader(program, s);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return false;
    gl.useProgram(program);
    buffer = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    [4, 2, 4, 3].reduce((from, n, i) => {
      gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, FLOATS * 4, from * 4); gl.vertexAttribDivisor(i, 1);
      return from + n;
    }, 0);
    atlas = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, atlas);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    changed = true;
    return true;
  }
  function freshSheet() { // letters are kept at twice the largest size they're shown at
    scale = devicePixelRatio || 1; em = Math.ceil(32 * scale);
    sheet.width = 2048; sheet.height = 2048;
    pen.fillStyle = pen.strokeStyle = '#fff'; pen.lineJoin = 'round'; pen.textAlign = 'center'; pen.textBaseline = 'alphabetic';
    pen.fillRect(0, 0, 16, 16); // plain white, for the gaps in the lines
    cells = new Map(); next = { x: 24, y: 0 }; changed = true;
  }
  function cell(ch, weight, outline, shape) { // shape: the rating symbol drawn in place of a line break
    const mark = ch === '\n', key = (mark ? shape.level : ch) + weight + outline;
    let c = cells.get(key);
    if (c) return c;
    pen.font = `${weight} ${em}px ${family}`;
    const wide = Math.ceil((mark ? shape.wide / 20 * shape.tall * em : pen.measureText(ch).width) + 2 * PAD * em), tall = Math.ceil((TOP + BOTTOM) * em);
    if (next.x + wide > sheet.width) next = { x: 0, y: next.y + tall + 8 };
    const { x, y } = next;
    pen.lineWidth = em * .28;
    if (mark) { // as high as the middle of the letters
      const s = shape.tall * em / 20;
      pen.save(); pen.translate(x + wide / 2, y + (TOP - .35) * em); pen.scale(s, s); pen.translate(-shape.wide / 2, -10);
      pen.lineWidth /= s; pen[outline ? 'stroke' : 'fill'](new Path2D(shape.d)); pen.restore();
    } else pen[outline ? 'strokeText' : 'fillText'](ch, x + wide / 2, y + TOP * em);
    c = { uv: [x, y, x + wide, y + tall].map(v => v / 2048), w: wide / em / 2, h: tall / em / 2 };
    cells.set(key, c); next.x += wide + 8; changed = true;
    return c;
  }

  function set(names, k, slim = 1) { // where everything goes, in the map's own units; k: the zoom it was laid out for, slim: how wide the lines are, 1 being full
    if (scale !== (devicePixelRatio || 1)) freshSheet();
    const total = names.reduce((n, { cut, letters }) => n + (cut ? cut.length - 1 : 0) + letters.length * 2, 0);
    const data = new Float32Array(total * FLOATS), white = [1, 1, 1], blank = [4, 4, 12, 12].map(v => v / 2048);
    let i = 0;
    const stamp = (x, y, c, s, w, h, uv, color) => {
      data[i] = x; data[i + 1] = y; data[i + 2] = c; data[i + 3] = s; data[i + 4] = w; data[i + 5] = h;
      data.set(uv, i + 6); data.set(color, i + 10); i += FLOATS;
    };
    for (const { cut, lift } of names) if (cut)
      for (let j = 1; j < cut.length; j++) {
        const [ax, ay] = cut[j - 1], [bx, by] = cut[j], long = Math.hypot(bx - ax, by - ay) || 1;
        stamp((ax + bx) / 2, (ay + by) / 2, (bx - ax) / long, (by - ay) / long, long / 2 + .3 / k, (lift ? 2.5 : 3.6) * slim / k, blank, white);
      }
    for (const { letters, em: size, weight, color, shape } of names) {
      const rgb = [1, 3, 5].map(at => parseInt(color.trim().slice(at, at + 2), 16) / 255), drop = ((BOTTOM - TOP) / 2 + .35) * size;
      for (const outline of [true, false])
        for (const { ch, at, turn } of letters) {
          const c = Math.cos(turn), s = Math.sin(turn), g = cell(ch, weight, outline, shape);
          stamp(at[0] - s * drop, at[1] + c * drop, c, s, g.w * size, g.h * size, g.uv, outline ? white : rgb);
        }
    }
    count = total; last = [names, k, slim];
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    if (changed) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sheet); gl.generateMipmap(gl.TEXTURE_2D); changed = false;
    }
  }
  function draw(view) {
    const dpr = devicePixelRatio || 1, w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    if (!count) return;
    gl.uniform3f(gl.getUniformLocation(program, 'view'), view.x, view.y, view.k);
    gl.uniform2f(gl.getUniformLocation(program, 'win'), innerWidth, innerHeight);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count);
  }
  canvas.addEventListener('webglcontextlost', e => e.preventDefault()); // the card was reset: start again when it's back
  canvas.addEventListener('webglcontextrestored', () => { if (setUp() && last) { set(...last); canvas.dispatchEvent(new Event('ready')); } });
  return setUp() ? { set, draw, clear() { count = 0; last = null; }, gl } : null;
};
