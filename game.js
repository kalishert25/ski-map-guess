'use strict';
(() => {
  const MISS = 5000, SKIP = 15000, TRIES = 3, REACH = 16; // ms, ms, guesses, click radius in px
  const LENGTH_BIAS = 0.5; // how much longer trails are favoured: 0 = not at all, 0.5 = 4x as long is about 2x as likely, 1 = about 4x
  const LEVELS = { easy: 'Easier', mid: 'More difficult', hard: 'Most difficult', expert: 'Expert', park: 'Freestyle', none: 'Unrated' };
  const DIAMOND = x => `<path d="M${x} 1l7 9-7 9-7-9z"/>`;
  const SYMBOLS = { // [width, shape], all 20 tall
    easy: [20, '<circle cx="10" cy="10" r="8.5"/>'],
    mid: [20, '<rect x="2" y="2" width="16" height="16"/>'],
    hard: [16, DIAMOND(8)],
    expert: [31, DIAMOND(8) + DIAMOND(23)],
    park: [30, '<rect x="1.5" y="3" width="27" height="14" rx="7"/>'],
  };
  const symbol = level => {
    if (!SYMBOLS[level]) return '';
    const [w, shape] = SYMBOLS[level];
    return `<svg class="symbol ${level}" viewBox="0 0 ${w} 20" width="${w}" height="20" aria-hidden="true">${shape}</svg>`;
  };
  const STORE = 'name-that-trail';
  const $ = id => document.getElementById(id);
  const maps = window.TRAIL_MAPS;
  const svg = $('map'), world = $('world');

  /* ---------- saved data ---------- */
  let saved = { scores: {}, player: '' };
  try { saved = Object.assign(saved, JSON.parse(localStorage.getItem(STORE))); } catch { /* start fresh */ }
  const persist = () => {
    try { localStorage.setItem(STORE, JSON.stringify(saved)); return true; } catch { return false; }
  };

  /* ---------- map drawing ---------- */
  let map, trails, view = { x: 0, y: 0, k: 1 }, fitK = 1;
  const el = (tag, attrs, parent) => {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const a in attrs) n.setAttribute(a, attrs[a]);
    parent.append(n);
    return n;
  };
  const path = (pts, close) => 'M' + pts.map(p => p.join(' ')).join('L') + (close ? 'Z' : '');

  // Trails come as straight steps. This gives each piece a smooth curve through its main points instead. Points that
  // pieces share stay put, so junctions still meet, and a piece that leads into another bends into it.
  const gap = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  function smooth(trails) {
    const lines = [...new Map(trails.flatMap(t => t.parts).map(p => [p.pts.join(), p.pts])).values()];
    const uses = {}, nexts = {}; // how many pieces touch a point, and the way on from each end
    for (const pts of lines) {
      for (const k of new Set(pts.map(String))) uses[k] = (uses[k] || 0) + 1;
      if (String(pts[0]) === String(pts.at(-1))) continue;
      (nexts[pts[0]] ||= []).push(pts[Math.min(2, pts.length - 1)]);
      (nexts[pts.at(-1)] ||= []).push(pts.at(-Math.min(3, pts.length)));
    }
    const onward = (from, end) => { // the straightest way on, if there is one
      const turn = q => ((end[0] - from[0]) * (q[0] - end[0]) + (end[1] - from[1]) * (q[1] - end[1])) / (gap(from, end) * gap(end, q) || 1);
      const best = (nexts[end] || []).reduce((a, q) => (!a || turn(q) > turn(a) ? q : a), null);
      return best && turn(best) > .6 ? best : [2 * end[0] - from[0], 2 * end[1] - from[1]];
    };
    const thin = pts => { // drop points that barely bend the line, but leave none more than STEP apart
      const STEP = 60, keep = [pts[0]];
      for (let i = 1, from = 0; i < pts.length; i++) {
        const [a, b] = [pts[from], pts[i + 1]];
        const off = b && pts.slice(from + 1, i + 1).some(q =>
          Math.abs((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / (gap(a, b) || 1) > 1.5);
        if (!b || off || uses[pts[i]] > 1 || gap(a, b) > STEP) { keep.push(pts[i]); from = i; }
      }
      return keep;
    };
    const curve = (pts, area) => {
      const k = thin(pts.filter((p, i) => !i || String(p) !== String(pts[i - 1])));
      if (k.length < 3) return pts;
      const all = area ? [k.at(-2), ...k, k[1]] : [onward(k[1], k[0]), ...k, onward(k.at(-2), k.at(-1))];
      const out = [k[0]];
      for (let i = 1; i < all.length - 2; i++) { // centripetal Catmull-Rom: no loops or overshoot at tight bends
        const [a, b, c, d] = all.slice(i - 1, i + 3), [u, v, w] = [[a, b], [b, c], [c, d]].map(([p, q]) => Math.sqrt(gap(p, q)) || 1);
        const [m, n] = [0, 1].map(e => [0, 1].map(x => e
          ? c[x] - b[x] + v * ((d[x] - c[x]) / w - (d[x] - b[x]) / (v + w))
          : c[x] - b[x] + v * ((b[x] - a[x]) / u - (c[x] - a[x]) / (u + v))));
        const steps = Math.max(1, Math.ceil(gap(b, c) / 6));
        for (let j = 1; j <= steps; j++) {
          const t = j / steps, t2 = t * t, t3 = t2 * t;
          out.push(j === steps ? c : [0, 1].map(x => +((2 * t3 - 3 * t2 + 1) * b[x] + (t3 - 2 * t2 + t) * m[x] +
            (3 * t2 - 2 * t3) * c[x] + (t3 - t2) * n[x]).toFixed(1)));
        }
      }
      return out;
    };
    return trails.map(t => ({ ...t, parts: t.parts.map(p => ({ ...p, pts: curve(p.pts, p.area) })) }));
  }

  function loadMap(m) {
    map = m;
    for (const id of ['lifts', 'trails', 'liftnames', 'labels']) $(id).replaceChildren();
    const img = $('terrain');
    img.style.visibility = 'hidden'; // don't show the last mountain while this one loads
    img.onload = () => { img.style.visibility = ''; };
    img.setAttribute('href', m.image); img.setAttribute('width', m.width); img.setAttribute('height', m.height);
    for (const l of m.lifts) {
      el('path', { d: path(l.pts), class: 'lift' }, $('lifts'));
      if (l.name) addLabel(l.name, l.pts, 'liftname', $('liftnames'));
    }
    trails = smooth(m.trails).map(t => {
      const g = el('g', { class: `trail ${t.level}${t.glade ? ' glade' : ''}` }, $('trails'));
      for (const c of ['casing', 'line'])
        for (const p of t.parts)
          el('path', { d: path(p.pts, p.area), class: c === 'line' && p.level ? `line ${p.level}` : c }, p.area ? el('g', { class: 'area' }, g) : g);
      return { ...t, g };
    });
    $('place').textContent = maps.length > 1 ? m.place : `${m.name}, ${m.place}`;
    const extras = trails.some(t => t.name && t.glade);
    $('gladesField').hidden = !extras;
    if (!extras) $('glades').checked = false;
    $('extras').textContent = m.extras || 'glades';
    fit();
  }

  function addLabel(text, pts, cls, parent) {
    const seg = [0];
    for (let i = 1; i < pts.length; i++)
      seg.push(seg[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const at = f => {
      const d = seg.at(-1) * f;
      const i = Math.max(1, seg.findIndex(s => s >= d));
      const u = (d - seg[i - 1]) / (seg[i] - seg[i - 1] || 1);
      return [0, 1].map(a => pts[i - 1][a] + (pts[i][a] - pts[i - 1][a]) * u);
    };
    const [x, y] = at(.5), a = at(.35), b = at(.65);
    let deg = Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI;
    if (deg > 90) deg -= 180; else if (deg < -90) deg += 180;
    const t = el('text', { class: cls, transform: `translate(${x} ${y}) rotate(${deg})`, dy: '-.4em' }, parent);
    t.textContent = text;
  }

  const longest = t => t.parts.reduce((a, b) => (b.pts.length > a.pts.length ? b : a));
  const nameClass = (t, p) => `name ${p.level || t.level}`; // the name takes the color of the line it sits on

  /* ---------- pan and zoom ---------- */
  function insets() {
    const W = innerWidth, H = innerHeight;
    if (document.body.dataset.screen === 'play') return { l: 0, t: $('hud').offsetHeight, w: W, h: H - $('hud').offsetHeight };
    const l = W > 900 ? $('panel').offsetWidth : 0;
    return { l, t: 0, w: W - l, h: H };
  }
  function draw() {
    const b = insets(), w = map.width * view.k, h = map.height * view.k;
    const hold = (v, start, size, len) => len <= size ? start + (size - len) / 2 : Math.min(start, Math.max(start + size - len, v));
    view.x = hold(view.x, b.l, b.w, w); view.y = hold(view.y, b.t, b.h, h);
    world.setAttribute('transform', `translate(${view.x} ${view.y}) scale(${view.k})`);
    const px = Math.min(16, 11 * Math.sqrt(view.k / fitK)) / view.k;
    for (const id of ['labels', 'liftnames']) {
      $(id).setAttribute('font-size', px * (id === 'liftnames' ? .9 : 1));
      $(id).setAttribute('stroke-width', px * .28);
    }
  }
  function fit() {
    const b = insets();
    fitK = view.k = Math.min(b.w / map.width, b.h / map.height);
    if (document.body.dataset.screen !== 'play') view.k = Math.max(b.w / map.width, b.h / map.height);
    view.x = b.l + (b.w - map.width * view.k) / 2; view.y = b.t;
    draw();
  }
  function zoomAt(f, x, y) {
    const k = Math.min(fitK * 9, Math.max(fitK, view.k * f));
    view.x = x - (x - view.x) * k / view.k; view.y = y - (y - view.y) * k / view.k; view.k = k;
    draw();
  }
  function bringIntoView(pts) {
    const b = insets(), [x, y] = pts[pts.length >> 1];
    const sx = view.x + x * view.k, sy = view.y + y * view.k, m = 60;
    if (sx < b.l + m || sx > b.l + b.w - m || sy < b.t + m || sy > b.t + b.h - m) {
      view.x += b.l + b.w / 2 - sx; view.y += b.t + b.h / 2 - sy; draw();
    }
  }

  /* ---------- which trail is under the pointer ---------- */
  function distance(t, x, y) {
    let best = Infinity;
    for (const { pts, area } of t.parts) {
      let inside = false;
      for (let i = 1; i < pts.length; i++) {
        const [ax, ay] = pts[i - 1], [bx, by] = pts[i], dx = bx - ax, dy = by - ay;
        const u = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
        best = Math.min(best, Math.hypot(ax + u * dx - x, ay + u * dy - y));
        if (area && (ay > y) !== (by > y) && x < ax + (y - ay) * dx / dy) inside = !inside;
      }
      if (inside) best = Math.min(best, 8 / view.k); // a run crossing the area still wins
    }
    return best * view.k;
  }
  function pick(cx, cy) {
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k;
    let hit = null, near = REACH;
    for (const t of trails) {
      if ((!t.name && !study) || t.g.classList.contains('done') || t.g.classList.contains('off')) continue;
      const d = distance(t, x, y);
      if (d < near) { near = d; hit = t; }
    }
    // where two trails overlap, a click on both counts for the one being asked
    if (hit && game && distance(game.now, x, y) <= near + 2) hit = game.now;
    return hit;
  }
  let hovered = null;
  function hover(t) {
    if (t === hovered) return;
    hovered?.g.classList.remove('hover');
    hovered = t; t?.g.classList.add('hover');
    svg.classList.toggle('hit', !!t);
  }

  /* ---------- pointer input ---------- */
  const pointers = new Map();
  let moved = false, origin = null;
  const pinch = () => {
    const [a, b] = [...pointers.values()];
    return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
  };
  svg.addEventListener('pointerdown', e => {
    if (!(game || study) || e.button) return;
    svg.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 1) { moved = false; origin = { x: e.clientX, y: e.clientY }; } else moved = true;
  });
  svg.addEventListener('pointermove', e => {
    if (!(game || study)) return;
    const tag = $('tag');
    if (study && !pointers.size) { // set the tag's text before it is placed
      hover(pick(e.clientX, e.clientY));
      tag.innerHTML = describeAt(e.clientX, e.clientY);
    }
    tag.classList.toggle('on', e.pointerType === 'mouse' && !!(game || hovered));
    const flip = e.clientX + tag.offsetWidth + 24 > innerWidth;
    tag.style.transform = `translate(${flip ? e.clientX - tag.offsetWidth - 14 : e.clientX + 14}px, ${e.clientY + 16}px)`;
    const p = pointers.get(e.pointerId);
    if (!p) return hover(pick(e.clientX, e.clientY));
    if (pointers.size === 2) {
      const a = pinch(); p.x = e.clientX; p.y = e.clientY; const b = pinch();
      view.x += b.x - a.x; view.y += b.y - a.y; zoomAt(b.d / (a.d || 1), b.x, b.y);
      return;
    }
    if (!moved && Math.hypot(e.clientX - origin.x, e.clientY - origin.y) < 6) return;
    moved = true; hover(null); svg.classList.add('drag');
    view.x += e.clientX - p.x; view.y += e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; draw();
  });
  const lift = e => {
    if (!pointers.delete(e.pointerId)) return;
    svg.classList.remove('drag');
    if (e.type !== 'pointerup' || moved) return;
    if (game) guess(pick(origin.x, origin.y));
    else if (study && pick(origin.x, origin.y)) { toast('', 'good'); $('toast').innerHTML = describeAt(origin.x, origin.y); }
  };
  svg.addEventListener('pointerup', lift);
  svg.addEventListener('pointercancel', lift);
  svg.addEventListener('pointerleave', () => { hover(null); $('tag').classList.remove('on'); });
  svg.addEventListener('wheel', e => {
    e.preventDefault();
    if (game || study) zoomAt(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0018)), e.clientX, e.clientY);
  }, { passive: false });
  $('zoom').addEventListener('click', e => {
    const z = e.target.dataset.zoom;
    if (z === 'fit') fit(); else if (z) zoomAt(+z, innerWidth / 2, innerHeight / 2);
  });

  /* ---------- the round ---------- */
  let game = null, study = false, last = null, toastTimer;
  const options = () => ({ len: document.querySelector('[name=len]:checked').value, glades: $('glades').checked });
  const pool = () => trails.filter(t => t.name && ($('glades').checked || !t.glade));
  const boardKey = () => { const o = options(); return `${map.id}|${o.len}|${o.glades ? 'glades' : 'runs'}`; };
  const clock = ms => {
    const s = Math.floor(ms / 100);
    return `${Math.floor(s / 600)}:${String(Math.floor(s / 10) % 60).padStart(2, '0')}.${s % 10}`;
  };
  function toast(text, kind) {
    const t = $('toast'); t.textContent = text; t.className = `show ${kind}`;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.className = ''; }, 1900);
  }
  function flash(t, cls, ms) {
    t.g.classList.add(cls); setTimeout(() => t.g.classList.remove(cls), ms);
  }
  function screen(name) { document.body.dataset.screen = name; fit(); }

  function shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1)); [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
  }
  // n different trails, longer ones more likely: each draw is weighted by length
  function sample(list, n) {
    return list.map(t => ({ t, key: -Math.log(1 - Math.random()) / t.length ** LENGTH_BIAS }))
      .sort((a, b) => a.key - b.key).slice(0, n).map(x => x.t);
  }
  function start() {
    const len = options().len, list = pool();
    const queue = shuffle(len === 'all' ? list : sample(list, +len));
    $('labels').replaceChildren();
    trails.forEach(t => t.g.classList.remove('done', 'wrong', 'right', 'reveal'));
    game = { queue, i: 0, now: queue[0], tries: 0, misses: 0, penalty: 0, lost: [], t0: performance.now() };
    ask(); screen('play'); requestAnimationFrame(tick);
  }
  function tick() {
    if (!game) return;
    $('time').textContent = clock(performance.now() - game.t0 + game.penalty);
    requestAnimationFrame(tick);
  }
  function ask() {
    const t = game.now = game.queue[game.i];
    game.tries = 0;
    $('target').textContent = $('tag').textContent = t.name;
    $('progress').textContent = `${game.i + 1} of ${game.queue.length}`;
    $('marker').textContent = ''; // the difficulty hint waits for a miss
  }
  const levels = t => ['expert', 'hard', 'park', 'mid', 'easy', 'none'] // hardest first: that's how they run, top to bottom
    .filter(l => t.parts.some(p => (p.level || t.level) === l));
  const rating = t => levels(t).map(l => LEVELS[l]).join(', then ') + (t.slide ? ' slide' : t.glade ? ' glade' : '');
  const describe = t => { // HTML: the name, its rating symbols, then anything the symbols can't say
    const marks = levels(t).map(l => symbol(l).replace('aria-hidden="true"', `role="img" aria-label="${LEVELS[l]}"`)).join('');
    const notes = [!marks && 'unrated', t.slide ? 'slide' : t.glade && !/glade/i.test(t.name) && 'glade', t.estimated && 'estimated position'];
    const name = (t.name || 'No name in the data').replace(/&/g, '&amp;').replace(/</g, '&lt;');
    return `<span class="about">${name}${marks}${notes.some(Boolean) ? ` (${notes.filter(Boolean).join(', ')})` : ''}</span>`;
  };
  function describeAt(cx, cy) { // every trail here, since some share a stretch
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k;
    const near = trails.map(t => [t, distance(t, x, y)]).filter(([, d]) => d < REACH);
    const best = Math.min(...near.map(([, d]) => d));
    return near.filter(([, d]) => d <= best + 1).map(([t]) => describe(t)).join(' + ');
  }
  function hint() {
    $('marker').innerHTML = levels(game.now).map(symbol).join('') + rating(game.now);
  }
  function penalise(ms) {
    game.penalty += ms;
    $('penalty').textContent = `+${game.penalty / 1000}s`;
  }
  function guess(t) {
    if (!t) return;
    if (t === game.now) { toast(t.name, 'good'); flash(t, 'right', 700); place(true); return; }
    game.misses++; game.tries++; penalise(MISS); flash(t, 'wrong', 700);
    if (game.tries >= TRIES) { giveUp(); return; }
    hint(); toast(`That's ${t.name}. +5s`, 'bad');
  }
  function giveUp() {
    const t = game.now;
    game.lost.push(t.name); toast(`${t.name} is here`, 'bad');
    flash(t, 'reveal', 2200); bringIntoView(longest(t).pts); place(false);
  }
  function place(ok) {
    const t = game.now;
    const p = longest(t);
    addLabel(t.name, p.pts, nameClass(t, p) + (ok ? '' : ' miss'), $('labels'));
    t.g.classList.add('done'); hover(null);
    if (++game.i < game.queue.length) ask(); else finish();
  }
  function finish() {
    last = { ms: Math.round(performance.now() - game.t0 + game.penalty), misses: game.misses, lost: game.lost.length };
    const n = game.queue.length, placed = n - last.lost;
    $('finalTime').textContent = clock(last.ms);
    $('summary').textContent = `${placed} of ${n} trails placed, ${last.misses} wrong ${last.misses === 1 ? 'click' : 'clicks'}` +
      (game.penalty ? `, ${game.penalty / 1000}s in penalties.` : '. Clean run!');
    $('missed').textContent = game.lost.length ? `Worth another look: ${game.lost.join(', ')}.` : '';
    leave(); $('save').hidden = false; $('player').value = saved.player;
    screen('result'); board(); $('player').focus();
  }
  function leave() {
    game = null; study = false; document.body.classList.remove('study'); $('quit').textContent = 'Quit';
    pointers.clear(); hover(null); svg.classList.remove('drag');
    $('tag').classList.remove('on'); $('penalty').textContent = '';
  }
  function menu() { if (study) $('labels').replaceChildren(); leave(); screen('menu'); board(); }

  /* ---------- every name on the map, for checking the data ---------- */
  function showNames() {
    study = true; document.body.classList.add('study');
    $('labels').replaceChildren();
    for (const t of trails) {
      t.g.classList.remove('done', 'wrong', 'right', 'reveal', 'off');
      if (t.name) for (const p of t.parts) addLabel(t.name, p.pts, nameClass(t, p), $('labels')); // each piece, so strays show up
    }
    $('target').textContent = map.name; $('progress').textContent = '';
    $('marker').textContent = `${trails.filter(t => t.name).length} named trails`;
    $('tag').textContent = ''; $('quit').textContent = 'Back to menu';
    screen('play');
  }

  /* ---------- leaderboard ---------- */
  function board(fresh) {
    const o = options(), rows = saved.scores[boardKey()] || [];
    trails.forEach(t => t.g.classList.toggle('off', t.glade && !o.glades));
    $('allLabel').textContent = `All ${pool().length}`;
    $('boardName').textContent = `${o.len === 'all' ? 'all trails' : o.len + ' trails'}${o.glades ? ` with ${map.extras || 'glades'}` : ''}, ${map.name}`;
    $('scores').replaceChildren(...rows.map((r, i) => {
      const li = document.createElement('li');
      if (r === fresh) li.className = 'new';
      for (const [cls, text] of [['rank', i + 1], ['who', r.who], ['miss', `${r.misses} wrong`], ['ms', clock(r.ms)]]) {
        const s = document.createElement('span'); s.className = cls; s.textContent = text; li.append(s);
      }
      li.title = new Date(r.at).toLocaleDateString();
      return li;
    }));
    $('empty').hidden = rows.length > 0; $('clear').hidden = !rows.length;
  }
  $('save').addEventListener('submit', e => {
    e.preventDefault();
    const who = $('player').value.trim();
    if (!who || !last) return;
    const row = { who, ms: last.ms, misses: last.misses, lost: last.lost, at: Date.now() };
    const rows = [...(saved.scores[boardKey()] || []), row].sort((a, b) => a.ms - b.ms).slice(0, 10);
    saved.scores[boardKey()] = rows; saved.player = who; last = null;
    $('save').hidden = true; board(row);
    if (!persist()) toast("This browser won't store scores, so this one lasts until you close the page.", 'bad');
    else if (!rows.includes(row)) toast('Saved your name, but that time missed the top 10.', 'bad');
    $('again').focus();
  });
  $('clear').addEventListener('click', () => {
    if (confirm(`Delete the saved times for ${$('boardName').textContent}?`)) {
      delete saved.scores[boardKey()]; persist(); board();
    }
  });

  /* ---------- wiring ---------- */
  $('start').onclick = $('again').onclick = start;
  $('study').onclick = showNames;
  $('toMenu').onclick = $('quit').onclick = menu;
  $('skip').onclick = () => { penalise(SKIP); giveUp(); };
  $('lengths').onchange = $('glades').onchange = () => board();
  $('mapSelect').append(...maps.map(m => new Option(m.name, m.id)));
  $('mapField').hidden = maps.length < 2;
  $('mapSelect').onchange = e => { saved.map = e.target.value; persist(); loadMap(maps.find(m => m.id === saved.map)); board(); };
  addEventListener('resize', fit);
  for (const m of maps) new Image().src = m.image;
  loadMap(maps.find(m => m.id === saved.map) || maps[0]);
  $('mapSelect').value = map.id; board();
})();
