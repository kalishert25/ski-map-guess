'use strict';
(() => {
  const BESIDE = 120; // map px: a trail's name isn't repeated on a piece this close to one that has it
  const MISS = 5000, SKIP = 15000, TRIES = 3, REACH = 16, NEAR = .5; // ms, ms, guesses, click radius in px, degrees
  const LENGTH_BIAS = 0.5; // how much longer trails are favoured: 0 = not at all, 0.5 = 4x as long is about 2x as likely, 1 = about 4x
  const LEVELS = { easy: 'Easier', mid: 'More difficult', mid2: 'Advanced intermediate', hard: 'Most difficult', expert: 'Expert', triple: 'Extreme', park: 'Freestyle', none: 'Unrated' };
  const DIAMONDS = (...xs) => xs.map(x => `M${x} 2.2l6.1 7.8-6.1 7.8-6.1-7.8z`).join(''); // one shape, so only its outside is outlined
  const SYMBOLS = { // [width, outline], all 20 tall
    easy: [20, 'M1.5 10a8.5 8.5 0 1 0 17 0a8.5 8.5 0 1 0-17 0z'],
    mid: [20, 'M2 2h16v16h-16z'],
    mid2: [24, 'M2 2h12v4h8v12h-12v-4h-8z'], // two squares, the second a step lower
    hard: [16, DIAMONDS(8)],
    expert: [25, DIAMONDS(8, 17)],
    triple: [34, DIAMONDS(8, 17, 26)],
    park: [30, 'M8.5 3h13a7 7 0 0 1 0 14h-13a7 7 0 0 1 0-14z'],
  };
  const symbol = level => {
    if (!SYMBOLS[level]) return '';
    const [w, shape] = SYMBOLS[level];
    return `<svg class="symbol ${level}" viewBox="0 0 ${w} 20" width="${w}" height="20" aria-hidden="true"><path d="${shape}"/></svg>`;
  };
  const STORE = 'name-that-trail';
  const $ = id => document.getElementById(id);
  const maps = window.TRAIL_MAPS;
  const svg = $('map'), world = $('world');
  // each mountain's state comes from its place, like "Stowe, Vermont", and its region from here
  const REGIONS = {
    Northeast: ['Maine', 'New Hampshire', 'Vermont', 'Massachusetts', 'Connecticut', 'New York', 'New Jersey', 'Pennsylvania'],
    Midwest: ['Michigan', 'Minnesota', 'Wisconsin'],
    Rockies: ['Colorado', 'Idaho', 'Montana', 'New Mexico', 'Utah', 'Wyoming'],
    'West Coast': ['Alaska', 'California', 'Oregon', 'Washington'],
    Canada: ['Alberta', 'British Columbia', 'Ontario', 'Quebec'],
  };
  for (const m of maps) {
    m.state = m.place.split(', ').at(-1);
    m.region = Object.keys(REGIONS).find(r => REGIONS[r].includes(m.state)) || m.state;
  }
  const coverage = m => window.COVERAGE?.[m.id] ?? 0; // the share of its runs with a Street View photo, in percent
  const tier = m => coverage(m) >= 50 ? ['High', 'easy'] : coverage(m) >= 10 ? ['Medium', 'mid'] : ['Low', 'hard']; // each marked like a run
  const badge = m => { const [name, run] = tier(m); return `<span class="tier ${run}">${symbol(run)}${name} Street View</span>`; };
  const inOrder = (list, first = () => 0) => { // by region, then any that come first, then by name
    const rank = m => Object.keys(REGIONS).indexOf(m.region);
    return [...list].sort((a, b) => rank(a) - rank(b) || first(b) - first(a) || a.name.localeCompare(b.name));
  };

  /* ---------- saved data ---------- */
  let saved = { scores: {}, player: '' };
  try { saved = Object.assign(saved, JSON.parse(localStorage.getItem(STORE))); } catch { /* start fresh */ }
  const persist = () => {
    try { localStorage.setItem(STORE, JSON.stringify(saved)); return true; } catch { return false; }
  };

  /* ---------- map drawing ---------- */
  const lines = new URLSearchParams(location.search).get('lines') !== 'svg' && window.glTrails?.($('glTrails')); // ?lines=svg: the plain lines, to compare
  if (lines) { svg.append($('trails')); for (const id of ['trails', 'lifts']) $(id).style.visibility = 'hidden'; } // out of the way of the zoom, but still styled
  let mode = 'trails', scenery = []; // or 'lifts': then the lifts take the trails' place in the round, and the trails are only scenery
  let map, trails, view = { x: 0, y: 0, k: 1 }, fitK = 1;
  let busy = 1; // how slim lines and names start out: under 1 on a mountain with many trails, or a small screen
  const slim = () => busy + (1 - busy) * Math.min(1, Math.max(0, (view.k / fitK - 1) / 2)); // full size from three times closer
  const el = (tag, attrs, parent) => {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const a in attrs) n.setAttribute(a, attrs[a]);
    parent.append(n);
    return n;
  };
  const path = (pts, close) => (pts.curve || 'M' + pts.map(p => p.join(' ')).join('L')) + (close ? 'Z' : '');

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
      out.curve = `M${k[0].join(' ')}`; // the same line as Bezier curves, which the browser draws faster than many short steps
      for (let i = 1; i < all.length - 2; i++) { // centripetal Catmull-Rom: no loops or overshoot at tight bends
        const [a, b, c, d] = all.slice(i - 1, i + 3), [u, v, w] = [[a, b], [b, c], [c, d]].map(([p, q]) => Math.sqrt(gap(p, q)) || 1);
        const [m, n] = [0, 1].map(e => [0, 1].map(x => e
          ? c[x] - b[x] + v * ((d[x] - c[x]) / w - (d[x] - b[x]) / (v + w))
          : c[x] - b[x] + v * ((b[x] - a[x]) / u - (c[x] - a[x]) / (u + v))));
        out.curve += `C${[b[0] + m[0] / 3, b[1] + m[1] / 3, c[0] - n[0] / 3, c[1] - n[1] / 3, ...c].map(v => +v.toFixed(1)).join(' ')}`;
        const steps = Math.max(1, Math.ceil(gap(b, c) / 6));
        for (let j = 1; j <= steps; j++) {
          const t = j / steps, t2 = t * t, t3 = t2 * t;
          out.push(j === steps ? c : [0, 1].map(x => +((2 * t3 - 3 * t2 + 1) * b[x] + (t3 - 2 * t2 + t) * m[x] +
            (3 * t2 - 2 * t3) * c[x] + (t3 - t2) * n[x]).toFixed(1)));
        }
      }
      return out;
    };
    const dot = ([x, y]) => [[x, y], [x + .01, y]]; // a trail known only by a spot on the resort's map
    return trails.map(t => ({ ...t, parts: t.parts.map(p => ({ ...p, pts: p.pts.length > 1 ? curve(p.pts, p.area) : dot(p.pts[0]) })), spot: t.parts.every(p => p.pts.length < 2) }));
  }

  // A region (a bowl, an open slope, a patch of glades) has no line of its own: like on a printed trail map, only its name
  // or its symbol lies on the slope. This finds the spot: inside, near the middle, slanted, and clear of the lines that cross it.
  function placeRegions(m, trails) {
    const regions = trails.flatMap(t => t.name ? t.parts.filter(p => p.area).map(p => ({ t, p })) : []);
    if (!regions.length) return;
    const size = pts => { const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; };
    const box = m.inset?.box, within = ([x, y]) => box && x > box[0] && x < box[0] + box[2] && y > box[1] && y < box[1] + box[3];
    const lines = [...trails.flatMap(t => t.parts.filter(p => !p.area).map(p => p.pts)), ...m.lifts.map(l => l.pts)];
    pen.font = `900 100px ${family}`;
    for (const { t, p } of regions.sort((a, b) => b.p.pts.length - a.p.pts.length)) {
      const { pts } = p, em = (within(pts[0]) ? box[2] : m.width) / 150, [l, u, r, b] = size(pts);
      const busy = new Set(), cell = (x, y) => Math.floor(x / em) * 1e4 + Math.floor(y / em); // squares with a line in them
      const occupy = line => {
        for (let i = 1; i < line.length; i++) {
          const [a, c] = [line[i - 1], line[i]], n = Math.ceil(gap(a, c) / em * 2) || 1;
          if (Math.max(a[0], c[0]) < l || Math.min(a[0], c[0]) > r || Math.max(a[1], c[1]) < u || Math.min(a[1], c[1]) > b) continue;
          for (let j = 0; j <= n; j++) busy.add(cell(a[0] + (c[0] - a[0]) * j / n, a[1] + (c[1] - a[1]) * j / n));
        }
      };
      lines.forEach(occupy);
      const inside = ([x, y]) => {
        let is = false;
        for (let i = 0, j = pts.length - 1; i < pts.length; j = i++)
          if ((pts[i][1] > y) !== (pts[j][1] > y) && x < pts[i][0] + (y - pts[i][1]) * (pts[j][0] - pts[i][0]) / (pts[j][1] - pts[i][1])) is = !is;
        return is;
      };
      const spots = [];
      for (let i = 1; i < 12; i++) for (let j = 1; j < 12; j++) { const q = [l + (r - l) * i / 12, u + (b - u) * j / 12]; if (inside(q)) spots.push(q); }
      if (!spots.length) spots.push([(l + r) / 2, (u + b) / 2]);
      const mid = [0, 1].map(k => spots.reduce((n, q) => n + q[k], 0) / spots.length);
      let xx = 0, yy = 0, xy = 0; for (const q of spots) { const dx = q[0] - mid[0], dy = q[1] - mid[1]; xx += dx * dx; yy += dy * dy; xy += dx * dy; }
      const long = Math.atan2(2 * xy, xx - yy) / 2, stretch = Math.hypot(xx - yy, 2 * xy) / (xx + yy || 1); // which way it runs, and how long and thin it is
      const half = (pen.measureText(t.name.toUpperCase()).width / 100 + t.name.length * .03 + 1.4) * em / 2, wide = Math.hypot(r - l, b - u) / 2 || 1;
      spots.sort((a, b) => gap(a, mid) - gap(b, mid)); // the likeliest first, so the rest are soon ruled out
      let best = null;
      for (const c of spots) for (const turn of [0, -15, 15, -30, 30, -45, 45, -60, 60]) {
        const a = turn * Math.PI / 180, dx = Math.cos(a), dy = Math.sin(a), n = Math.ceil(half / em);
        let cost = gap(c, mid) / wide * 3 + (1 - Math.abs(Math.cos(a - long))) * stretch * 4 + Math.abs(turn) / 60;
        for (let i = -n; i <= n && (!best || cost < best.cost); i++) {
          const x = c[0] + dx * half * i / n, y = c[1] + dy * half * i / n;
          for (const side of [-.45, .45]) if (busy.has(cell(x - dy * em * side, y + dx * em * side))) cost += 6 / n;
          if ((!best || cost < best.cost) && !inside([x, y])) cost += 5 / n;
          if (!i) for (const [u, v] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if (busy.has(cell(x + u * em, y + v * em))) cost += u || v ? 2 : 6; // the symbol may stand here alone
        }
        if (!best || cost < best.cost) best = { cost, c, dx, dy };
      }
      const { c: at, dx, dy } = best;
      m.trails[trails.indexOf(t)].parts[t.parts.indexOf(p)].spot = at; // the round test clicks here
      let reach = half * .6; // as long as the region is there, the same both ways
      while (reach < wide && inside([at[0] + dx * reach, at[1] + dy * reach]) && inside([at[0] - dx * reach, at[1] - dy * reach])) reach += em / 2;
      p.label = [[at[0] - dx * reach, at[1] - dy * reach], [at[0] + dx * reach, at[1] + dy * reach]];
      const text = Math.min(reach, half); lines.push([[at[0] - dx * text, at[1] - dy * text], [at[0] + dx * text, at[1] + dy * text]]); // the next one keeps clear of it
    }
  }

  let queue; // the other mountains' pictures, a few at a time once the first mountain shown has its own, so they don't slow it down
  function loadOthers() {
    if (queue) return;
    queue = maps.flatMap(m => [m.image, m.inset?.image]).filter(Boolean);
    const load = () => { if (!queue.length) return; const i = new Image(); i.onload = i.onerror = load; i.src = queue.shift(); };
    for (let i = 0; i < 3; i++) load();
  }

  const smoothed = new Map(); // each mountain's trails, once it has been shown
  function loadMap(m) {
    map = m;
    for (const id of ['lifts', 'trails']) $(id).replaceChildren();
    names = []; blank();
    const img = $('terrain');
    const inset = $('inset'), pictures = [[img, m.image], ...(m.inset ? [[inset.querySelector('image'), m.inset.image]] : [])];
    img.style.visibility = inset.style.visibility = 'hidden'; // don't show the last mountain while this one loads
    let left = pictures.length;
    const arrived = () => { if (map === m && !--left) { img.style.visibility = inset.style.visibility = ''; loadOthers(); } }; // both at once
    img.setAttribute('width', m.width); img.setAttribute('height', m.height);
    setInset(m.inset);
    for (const [image, href] of pictures) { image.onload = image.onerror = arrived; image.setAttribute('href', href); }
    const lifts = mode === 'lifts' ? liftsOf(m) : [], over = [];
    for (const l of m.lifts) {
      if (lifts.some(t => t.parts.some(p => p.pts === l.pts))) continue;
      const spot = ([x, y]) => [[x, y], [x + .01, y]]; // a dot at each end
      for (const edge of [' edge', ''])
        for (const [pts, end] of [[l.pts, ''], ...[l.pts[0], l.pts.at(-1)].filter((_, i) => !l.fade?.[i]).map(q => [spot(q), ' end'])])
          over.push({ el: el('path', { d: path(pts), class: `lift${end}${edge}` }, $('lifts')), pts, fade: end ? undefined : l.fade });
      if (l.name && !daily) nameLift(l); // a lift's name can give the mountain away
    }
    const add = list => list.map(t => {
      const g = el('g', { class: `trail ${t.level}${t.glade ? ' glade' : ''}${t.spot ? ' spot' : ''}` }, $('trails'));
      for (const c of ['casing', 'line'])
        for (const p of t.parts)
          el('path', { d: path(p.pts, p.area), class: c === 'line' && p.level ? `line ${p.level}` : c }, p.area ? el('g', { class: 'area' }, g) : g);
      const trail = { ...t, g };
      for (const p of t.parts) if (p.label) p.label.region = trail;
      return trail;
    });
    if (!smoothed.has(m)) { smoothed.set(m, smooth(m.trails)); placeRegions(m, smoothed.get(m)); }
    scenery = add(smoothed.get(m)); trails = lifts.length ? add(lifts) : scenery;
    if (lifts.length) scenery.forEach(t => t.g.classList.add('scenery'));
    if (lines) lines.set(lifts.length ? [...scenery, ...trails] : trails, over);
    if (daily) return fit(); // the menu stays on the mountain picked there
    $('place').textContent = maps.length > 1 ? m.place : `${m.name}, ${m.place}`;
    if (mode === 'lifts') return fit();
    if (!trails.some(t => t.name && t.glade)) $('glades').checked = false;
    $('famousField').hidden = !famous().length;
    if (!famous().length && options().len === 'famous') document.querySelector('[name=len]').checked = true;
    $('extras').textContent = m.extras || 'glades';
    fit();
  }

  // The lifts to ask for, as trails. Stage 1 and 2 of a gondola, or its Upper and Lower halves, are one lift.
  const STAGE = / (Upper|Lower|Stage \d)$/;
  const liftsOf = m => Object.entries(window.LIFTS?.[m.id] || {}).map(([key, [type, year, maker, long, up, ride, fact]]) => {
    const parts = m.lifts.filter(l => l.name?.replace(STAGE, '').replace(/'/g, '\u2019') === key).map(l => ({ area: false, pts: l.pts, fade: l.fade }));
    const feet = n => `${n.toLocaleString('en-US')} ft`, mins = ride < 1 ? 'under a minute' : `${ride} min`;
    const stats = [type, year && `${year}`, maker, long && `${feet(long)} long`, up && `climbs ${feet(up)}`, ride && `${mins} ride`].filter(Boolean);
    return { name: key, level: 'cable', type: `${type}${year ? `, ${/^\d/.test(year) ? year : year.toLowerCase()}` : ''}`, group: type, stats, fact, glade: false, parts };
  }).filter(t => t.parts.length);

  /* ---------- names, set into the lines ---------- */
  // A name follows its line and sits in a gap in it: ---- Name ----. It starts from the middle and slides along only to
  // dodge a sharp bend or another name. If the line is too short or too crooked for that at this zoom, the name goes beside it.
  // The names are drawn on a canvas over the map. Curved, outlined letters are slow to place and draw, so while the map moves
  // the finished picture just moves with it. On a pause they're drawn afresh on a second canvas, a little in each frame so
  // nothing stutters: first the names in view, then the canvases swap, then the names just past the edges.
  const SPARE = 240, SLICE = 5, LETTERS = 90; // drawn this far past the window's edges; ms and letters per frame
  // not on the graphics card: there, a canvas that isn't showing saves its drawing up and does it all in one go
  const penFor = canvas => canvas.getContext('2d', { willReadFrequently: true });
  let [sheet, back] = document.querySelectorAll('.names'), pen = penFor(sheet);
  const style = getComputedStyle(document.documentElement), family = style.getPropertyValue('--map-font');
  const card = new URLSearchParams(location.search).get('names') !== '2d' && window.glNames?.($('glNames'), family); // ?names=2d: the plain canvas, to compare
  let shown = 0; // the text size on the graphics card now, 0 when there are no names on it
  let covered = null; // the part of the map whose names the graphics card has, null when it has them all
  let stale = true; // the names have moved since the graphics card was told where they are
  $('glNames').addEventListener('ready', () => card.draw(view));
  const ink = kind => ({ lift: style.getPropertyValue('--cable'), cable: style.getPropertyValue('--cable'), none: '#66757b', miss: style.getPropertyValue('--flag') })[kind]
    || style.getPropertyValue(`--${kind === 'expert' || kind === 'triple' ? 'hard' : kind === 'mid2' ? 'mid' : kind}`);
  let names = [], taken = [], sized = 0, drawn = null, pause, job; // taken: the space in use; sized: text size it was laid out for
  // A name shows only where it has room: in its own line, or just beside a short one, and clear of the other names. The ones
  // that matter most go first: the one placed last, then the longest trails, then the lifts. A trail whose name has no room
  // yet gets its rating symbol instead. All the way in, every name shows.
  let dotted = false, newest = null; // whether the symbols are down; the name placed last, which always shows
  const rank = n => n === newest ? 0 : n.mark ? .3 : n.region ? .6 : n.lift ? 2 : 1;
  const byRank = (a, b) => rank(a) - rank(b) || b.ends.at(-1) - a.ends.at(-1);
  const clash = (line, box, em) => taken.reduce((n, o) => n + (box[0] < o.box[2] && o.box[0] < box[2] && box[1] < o.box[3] && o.box[1] < box[3] ? touching(line, o, em) : 0), 0);
  function blocked(line, [l, t, r, b], room) { // whether another name is this close; every other point is enough to tell
    for (const { line: other, box } of taken) if (l < box[2] && box[0] < r && t < box[3] && box[1] < b)
      for (let i = 0; i < line.length; i += 2) {
        const [x, y] = line[i];
        if (x > box[0] && x < box[2] && y > box[1] && y < box[3])
          for (let j = 0; j < other.length; j += 2) { const dx = other[j][0] - x, dy = other[j][1] - y; if (dx * dx + dy * dy < room * room) return true; }
      }
    return false;
  }
  function addName(text, pts, kind, level = kind) { // level: whose symbol stands in for the name. A region's pts are its label
    const ends = [0], lift = kind === 'lift', weight = 900, mark = SYMBOLS[kind], MARK = .9, name = text; // its rating symbol comes first, this tall
    for (let i = 1; i < pts.length; i++) ends.push(ends[i - 1] + gap(pts[i - 1], pts[i]));
    pen.font = `${weight} 100px ${family}`;
    text = text.toUpperCase();
    const from = mark ? mark[0] / 20 * MARK : 0;
    const upTo = [...(mark ? ' ' + text : text)].map((_, i, all) => from + pen.measureText(all.slice(0, i + 1).join('')).width / 100 + (i + 1) * .03);
    if (mark) { text = `\n ${text}`; upTo.unshift(from); } // the line break stands for the symbol
    const shapeOf = l => SYMBOLS[l] && { level: l, wide: SYMBOLS[l][0], d: SYMBOLS[l][1], tall: MARK }, mine = shapeOf(kind);
    sized = 0; // the others may have to make room
    names.push({ name, text, shape: mine, mine, dot: lift ? null : shapeOf(level) || shapeOf('easy'), always: kind === 'cable', pts, ends, lift, region: pts.region, gap: kind === 'cable' ? 7.2 : 5, weight, color: ink(kind), upTo, ems: upTo.at(-1), size: lift ? .92 : 1, placed: 0 });
    return names.at(-1);
  }
  // While a region's name isn't on the map, its symbol is: that's what there is to find and click
  function markRegions() {
    const named = new Set(names.filter(n => !n.mark).map(n => n.name)), now = names.filter(n => n.mark);
    const want = trails === scenery ? trails.filter(t => t.name && !named.has(t.name) && !['done', 'off', 'ruled-out'].some(c => t.g.classList.contains(c))).flatMap(t => t.parts.filter(p => p.label)) : [];
    if (want.length === now.length && want.every((p, i) => now[i].pts === p.label)) return;
    names = names.filter(n => !n.mark);
    for (const { label: pts, level = pts.region.level } of want) {
      const [wide, d] = SYMBOLS[level] || SYMBOLS.easy, shape = { level: SYMBOLS[level] ? level : 'easy', wide, d, tall: .9 }, w = wide / 20 * .9;
      names.push({ name: pts.region.name, mark: true, region: pts.region, text: '\n', shape, mine: shape, dot: null, always: true, pts, ends: [0, gap(...pts)], gap: 0, weight: 900, color: ink(level), upTo: [w], ems: w, size: 1.5, placed: 0 });
    }
    sized = 0; stale = true;
  }
  function regionAt(cx, cy) { // the region whose name or symbol is under the pointer
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k;
    return names.find(n => n.region && n.letters?.some(({ at }) => Math.hypot(at[0] - x, at[1] - y) < Math.max(n.em * .75, (n.mark ? 13 : 0) / view.k)))?.region;
  }
  function along({ pts, ends }, d) { // the point this far down the line, carrying straight on past either end
    let lo = 1, hi = pts.length - 1;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (ends[mid] < d) lo = mid + 1; else hi = mid; }
    const u = (d - ends[lo - 1]) / (ends[lo] - ends[lo - 1] || 1);
    return [0, 1].map(i => pts[lo - 1][i] + (pts[lo][i] - pts[lo - 1][i]) * u);
  }
  function touching(line, { line: other, box }, em) { // how many points of a line are within em of another name
    let hits = 0;
    for (const [x, y] of line) if (x > box[0] && x < box[2] && y > box[1] && y < box[3])
      for (const q of other) { const dx = q[0] - x, dy = q[1] - y; if (dx * dx + dy * dy < em * em) { hits++; break; } }
    return hits;
  }
  function setLabel(label, em, stay) { // stay: only refit it at the spot it has, without looking for a better one
    const total = label.ends.at(-1), wide = label.ems * em, step = em / 2, n = Math.ceil(wide / step / 2) + 1;
    const spare = label.region ? 0 : (total - wide) / 2 - em, inline = label.region ? true : spare > 0; // a region's name stays where it was put
    let best = null;
    const { spot } = label;
    for (const slide of label.region ? [0] : stay ? [inline && spot ? spot.slide : 0] : inline ? [0, .15, -.15, .3, -.3, .45, -.45, .6, -.6, .8, -.8, .95, -.95] : [0]) {
      if (best && best.cost <= Math.abs(slide) * 1.5) break; // going further out can't beat this
      const mid = total / 2 + slide * spare;
      const raw = [], middle = []; // middle: evened out, so letters don't jostle on small kinks
      for (let i = -n - 3; i <= n + 3; i++) raw.push(along(label, mid + i * step));
      for (let i = 0; i < raw.length - 6; i++) {
        let x = 0, y = 0; for (let j = i; j < i + 7; j++) { x += raw[j][0]; y += raw[j][1]; }
        middle.push([x / 7, y / 7]);
      }
      const across = middle.at(-1)[0] - middle[0][0], down = middle.at(-1)[1] - middle[0][1];
      if (across + down * .2 < 0) middle.reverse(); // read left to right, and down the steepest ones
      for (const side of stay ? [spot?.side || (inline ? 0 : -1)] : label.region ? [0] : !inline ? [-1, 1] : slide ? [0] : [0, -1, 1]) {
        let line = middle;
        if (side) { // straight, just off the middle of the line
          const c = line[n], q = line[Math.max(0, n - 4)], r = line[Math.min(2 * n, n + 4)], len = gap(q, r) || 1;
          const [ux, uy] = [(r[0] - q[0]) / len, (r[1] - q[1]) / len];
          line = line.map((_, i) => [c[0] + ux * (i - n) * step - side * uy * em * .9, c[1] + uy * (i - n) * step + side * ux * em * .9]);
        }
        let bend = 0, sharp = 0;
        for (let i = 1; i < line.length - 1; i++) {
          const p = line[i - 1], q = line[i], r = line[i + 1], ax = q[0] - p[0], ay = q[1] - p[1], bx = r[0] - q[0], by = r[1] - q[1];
          const turn = Math.abs(Math.atan2(ax * by - ay * bx, ax * bx + ay * by));
          bend += turn; if (turn > sharp) sharp = turn;
        }
        let cost = Math.abs(slide) * 1.5 + bend * bend + sharp * 4 + (side ? 4 : 0) + (side > 0 ? .2 : 0);
        if (best && cost >= best.cost) continue; // no need to look for names in the way
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const [x, y] of line) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
        const box = [x0 - em, y0 - em, x1 + em, y1 + em];
        if (!stay) cost += clash(line, box, em);
        if (!best || cost < best.cost) best = { cost, line, box, mid, side, slide };
      }
    }
    if (!stay) label.spot = { side: best.side, slide: best.slide };
    label.em = em; label.shape = label.mine; label.tried = view.k;
    const close = view.k / fitK, room = em * (!stay ? 1.05 : label.hidden ? 1.25 : .85); // while zooming, slow to change, so names don't flicker
    label.hidden = !(label.always || label === newest || close > 8) && ((!inline || label.region) && wide > total * 1.4 && close < 5 || blocked(best.line, best.box, room));
    if (label.hidden) { label.cut = null; label.letters = []; return; }
    taken.push(best);
    label.cut = best.side || label.region ? null : Array.from({ length: 2 * n + 1 }, (_, i) => along(label, best.mid + (i / n - 1) * (wide / 2 + em * .3)));
    const rail = { pts: best.line, ends: [0] }; // each letter stands on the line at its own angle
    for (let i = 1; i < best.line.length; i++) rail.ends.push(rail.ends[i - 1] + gap(best.line[i - 1], best.line[i]));
    const from = (rail.ends.at(-1) - wide) / 2;
    label.letters = [...label.text].map((ch, i) => {
      const a = from + (label.upTo[i - 1] || 0) * em, b = from + label.upTo[i] * em, p = along(rail, a), q = along(rail, b);
      return { ch, at: along(rail, (a + b) / 2), turn: Math.atan2(q[1] - p[1], q[0] - p[0]) };
    });
  }
  function setDots(list, stay) { // once the names are down: the symbols of the trails still waiting for theirs, where there's space
    for (const label of list) if (label.hidden && label.dot) {
      const total = label.ends.at(-1), { em } = label;
      label.letters = [];
      for (const slide of label.region ? [0] : stay ? [label.dotAt ?? 0] : [0, .25, -.25, .5, -.5, .75, -.75]) {
        const p = along(label, total / 2 * (1 + slide)), box = [p[0] - em, p[1] - em, p[0] + em, p[1] + em];
        if (!label.region && blocked([p], box, em * 1.1)) continue; // nothing else shows where a region is
        label.dotAt = slide; label.shape = label.dot; label.letters = [{ ch: '\n', at: p, turn: 0 }]; taken.push({ line: [p], box });
        break;
      }
    }
  }
  function nameLift(l) { addName(l.name, l.pts, 'lift'); }
  function clearNames() { newest = null; names = names.filter(n => n.lift); blank(); }
  function rest() { clearTimeout(pause); cancelAnimationFrame(job); }
  function blank() { // take the names off now, and place them afresh next time
    rest(); sized = 0; drawn = null; stale = true;
    if (card) { card.clear(); card.draw(view); shown = 0; }
    pen.setTransform(1, 0, 0, 1, 0, 0); pen.clearRect(0, 0, sheet.width, sheet.height);
  }
  function paintNames() {
    rest();
    const steps = redraw(), run = () => {
      const t = performance.now();
      for (let letters = 0; letters < LETTERS && performance.now() - t < SLICE;) {
        const { value, done } = steps.next();
        if (done) return;
        letters += value;
      }
      job = requestAnimationFrame(run);
    };
    run();
  }
  const textSize = () => Math.min(15, 9.5 * Math.sqrt(slim() * view.k / fitK)) / view.k; // the names nearly keep their size on screen
  const inSight = spare => [(-spare - view.x) / view.k, (-spare - view.y) / view.k, (innerWidth + spare - view.x) / view.k, (innerHeight + spare - view.y) / view.k];
  function reaches(label, em, [l, t, r, b]) { // whether a name could touch this part of the map, without laying it out
    const total = label.ends.at(-1), wide = label.ems * em, spare = (total - wide) / 2 - em; // its middle is where setLabel puts it
    const [x, y] = along(label, total / 2 + (spare > 0 && label.spot ? label.spot.slide * spare : 0)), far = wide / 2 + 3 * em;
    return x > l - far && x < r + far && y > t - far && y < b + far;
  }
  function resizeNames() { // while zooming: every name stays at its spot, and looks for the best one on the next pause
    const px = textSize(), [l, t, r, b] = inSight(0);
    if (!shown || px === shown && (!covered || l >= covered[0] && t >= covered[1] && r <= covered[2] && b <= covered[3])) return;
    covered = inSight(SPARE);
    const near = names.filter(name => reaches(name, px * name.size, covered)).sort(byRank); // the rest wait for the pause
    taken = [];
    for (const name of near) {
      if (name.hidden && Math.abs(Math.log(view.k / name.tried)) < .1) name.em = px * name.size; // no need to try it again yet
      else setLabel(name, px * name.size, true);
    }
    setDots(near, true);
    card.set(near, view.k, slim()); shown = px; sized = 0; stale = true;
  }
  function* redraw() { // gives the number of letters drawn in each step
    const px = textSize(); markRegions();
    if (px !== sized) { sized = px; taken = []; names.sort(byRank); for (const name of names) name.placed = 0; dotted = false; }
    for (const name of names) if (name.placed !== px) { setLabel(name, px * name.size); name.placed = px; stale = true; yield 0; }
    if (!dotted) { setDots(names); dotted = stale = true; }
    if (card) {
      if (stale) { card.set(names, view.k, slim()); card.draw(view); stale = false; shown = px; covered = null; }
      return;
    }

    const dpr = devicePixelRatio || 1, { k } = view, w = Math.round((innerWidth + 2 * SPARE) * dpr), h = Math.round((innerHeight + 2 * SPARE) * dpr);
    const next = penFor(back);
    if (back.width !== w || back.height !== h) {
      back.width = w; back.height = h; back.style.width = `${w / dpr}px`; back.style.height = `${h / dpr}px`;
    } else { next.setTransform(1, 0, 0, 1, 0, 0); next.clearRect(0, 0, w, h); }
    const X = x => (view.x + x * k + SPARE) * dpr, Y = y => (view.y + y * k + SPARE) * dpr;
    next.setTransform(1, 0, 0, 1, 0, 0);
    next.lineCap = 'butt'; next.lineJoin = 'round'; next.strokeStyle = '#fff'; next.textAlign = 'center'; next.textBaseline = 'alphabetic';
    const within = (l, t, r, b) => ({ letters, em }) => {
      const m = em * k;
      return letters.some(({ at }) => { const x = view.x + at[0] * k, y = view.y + at[1] * k; return x > l - m && x < r + m && y > t - m && y < b + m; });
    };
    const b = insets(), near = names.filter(within(-SPARE, -SPARE, innerWidth + SPARE, innerHeight + SPARE));
    const inView = within(b.l, b.t, b.l + b.w, b.t + b.h), first = near.filter(inView);
    function* write(list) {
      next.setTransform(1, 0, 0, 1, 0, 0);
      for (const { cut, gap } of list) if (cut) {
        next.lineWidth = gap * slim() * dpr;
        next.beginPath(); for (const [x, y] of cut) next.lineTo(X(x), Y(y)); next.stroke();
      }
      for (const { letters, em, weight, color, shape } of list) {
        const size = em * k * dpr;
        next.font = `${weight} ${size}px ${family}`; next.fillStyle = color; next.lineWidth = size * .28;
        for (const pass of ['strokeText', 'fillText'])
          for (const { ch, at, turn } of letters) {
            const c = Math.cos(turn), d = Math.sin(turn);
            next.setTransform(c, d, -d, c, X(at[0]), Y(at[1]));
            if (ch !== '\n') { next[pass](ch, 0, size * .35); continue; }
            const s = shape.tall * size / 20; // the symbol, in a box 20 tall
            next.save(); next.scale(s, s); next.translate(-shape.wide / 2, -10); next.lineWidth = size * .28 / s;
            next[pass === 'fillText' ? 'fill' : 'stroke'](new Path2D(shape.d)); next.restore();
          }
        yield letters.length;
      }
    }
    yield* write(first);
    back.style.transform = ''; back.style.opacity = 1; sheet.style.opacity = 0;
    [sheet, back] = [back, sheet]; pen = next; drawn = { ...view };
    yield* write(near.filter(n => !first.includes(n))); // then the ones just out of sight, ready for a drag
  }

  const longest = t => t.parts.reduce((a, b) => (!b.fade && b.pts.length > a.pts.length ? b : a)); // fade: a lift's second view

  /* ---------- an inset: a second view set into the picture ---------- */
  // Small, it's a preview: a click opens it, zooming in until it fills the space. From there on its runs can be clicked.
  function setInset(inset) {
    const [beam, frame, image, sign] = $('inset').children;
    $('inset').style.display = inset ? '' : 'none'; image.removeAttribute('href');
    if (!inset) return;
    const [x, y, w, h] = inset.box;
    for (const [a, v, more] of [['x', x, -8], ['y', y, -8], ['width', w, 16], ['height', h, 16]]) { image.setAttribute(a, v); frame.setAttribute(a, v + more); }
    sign.textContent = daily ? '' : inset.title; // it could give the mountain away
    sign.setAttribute('x', x + 18); sign.setAttribute('y', y + 40);
    if (!inset.ridge) return beam.removeAttribute('d');
    const [a, b] = inset.ridge, side = a[0] > x + w ? x + w + 8 : b[0] < x ? x - 8 : 0; // from the side that faces the ridge, or else from below
    beam.setAttribute('d', side === x - 8 ? `M${side} ${y - 8}L${a}L${b}L${side} ${y + h + 8}Z` : side ? `M${side} ${y - 8}L${b}L${a}L${side} ${y + h + 8}Z` : `M${x - 8} ${y + h + 8}L${a}L${b}L${x + w + 8} ${y + h + 8}Z`);
  }
  const openedAt = () => { const b = insets(), [, , w, h] = map.inset.box; return Math.min(b.w / w, b.h / h) * .97; }; // the zoom that fills the space with it
  const preview = () => !!map.inset && view.k < openedAt() * .6;
  function previewAt(cx, cy) {
    if (!preview()) return false;
    const [x, y, w, h] = map.inset.box, u = (cx - view.x) / view.k, v = (cy - view.y) / view.k;
    return u >= x && v >= y && u <= x + w && v <= y + h;
  }
  function openInset() {
    const b = insets(), [x, y, w, h] = map.inset.box, k = openedAt();
    glide({ k, x: b.l + b.w / 2 - (x + w / 2) * k, y: b.t + b.h / 2 - (y + h / 2) * k });
  }
  function placeInset() { // its button
    const flip = $('insetFlip');
    flip.hidden = !map.inset; if (!map.inset) return;
    const b = insets(), [x, y, w, h] = map.inset.box;
    const l = view.x + x * view.k, t = view.y + y * view.k, r = l + w * view.k, low = t + h * view.k;
    flip.hidden = r < b.l + 60 || low < b.t + 40 || l > b.l + b.w || t > b.t + b.h;
    const small = preview();
    if (!flip.innerHTML || flip.classList.contains('small') !== small) {
      flip.classList.toggle('small', small); flip.title = small ? 'Open the inset' : ''; flip.setAttribute('aria-label', small ? 'Open the inset' : 'Full map');
      flip.innerHTML = small ? '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9.5 2H14v4.5M14 2L9 7M6.5 14H2V9.5M2 14l5-5"/></svg>' : 'Full map';
    }
    if (!flip.hidden) flip.style.transform = `translate(${Math.min(r, b.l + b.w) - 6}px, ${Math.max(t, b.t) + 6}px) translateX(-100%)`;
  }
  $('insetFlip').onclick = () => { if (preview()) openInset(); else glide(whole()); };

  /* ---------- pan and zoom ---------- */
  let gliding = 0;
  function stopGlide() { cancelAnimationFrame(gliding); gliding = 0; }
  function glide(to) { // zooms smoothly to a view
    stopGlide();
    const from = { ...view }, t0 = performance.now(), quick = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const step = now => {
      const u = quick ? 1 : Math.min(1, Math.max(0, now - t0) / 380), e = u * u * (3 - 2 * u), k = from.k * (to.k / from.k) ** e;
      const s = to.k === from.k ? e : (k - from.k) / (to.k - from.k); // so it heads straight there
      view.k = k; view.x = from.x + (to.x - from.x) * s; view.y = from.y + (to.y - from.y) * s;
      gliding = u < 1 ? requestAnimationFrame(step) : 0; draw(u < 1);
    };
    step(t0);
  }
  function insets() {
    const W = innerWidth, H = innerHeight;
    const small = matchMedia('(max-width: 720px)').matches, on = document.body.dataset.screen;
    if (['steep', 'guessr', 'profile'].includes(on) && !small) return { l: $(on).offsetWidth, t: 0, w: W - $(on).offsetWidth, h: H };
    const bar = { play: 'hud', daily: 'daily', mystery: 'daily', steep: 'steep', guessr: 'guessr', profile: 'profile', photo: 'guessBar', pin: 'guessBar' }[on], t = bar && $(bar).offsetHeight;
    if (bar) return { l: 0, t, w: W, h: H - t };
    const l = W > 900 ? $('panel').offsetWidth : 0;
    return { l, t: 0, w: W - l, h: H };
  }
  function draw(moving) {
    const b = insets(), w = map.width * view.k, h = map.height * view.k;
    const hold = (v, start, size, len) => len <= size ? start + (size - len) / 2 : Math.min(start, Math.max(start + size - len, v));
    view.x = hold(view.x, b.l, b.w, w); view.y = hold(view.y, b.t, b.h, h);
    for (const g of lines ? [world] : [world, $('lifts')]) g.setAttribute('transform', `translate(${view.x} ${view.y}) scale(${view.k})`);
    view.slim = slim(); placePins(); placeInset();
    if (lines) lines.draw(view); else $('lifts').style.setProperty('--slim', view.slim);
    rest();
    if (card) { resizeNames(); card.draw(view); }
    if (drawn) {
      const f = view.k / drawn.k, left = view.x - drawn.x * f - SPARE * (f - 1), top = view.y - drawn.y * f - SPARE * (f - 1);
      sheet.style.transform = `translate(${left}px, ${top}px) scale(${f})`;
    }
    if (moving) pause = setTimeout(paintNames, 160); else paintNames();
  }
  function whole() { const b = insets(); return { k: fitK, x: b.l + (b.w - map.width * fitK) / 2, y: b.t + (b.h - map.height * fitK) / 2 }; }
  function fit() {
    stopGlide();
    const b = insets();
    fitK = view.k = Math.min(b.w / map.width, b.h / map.height);
    busy = Math.max(.5, Math.min(1, Math.sqrt(60 / map.trails.filter(t => t.name).length)) * Math.min(1, Math.sqrt(map.width * fitK / 900)));
    if (!['play', 'daily', 'mystery', 'steep', 'guessr', 'profile', 'photo', 'pin'].includes(document.body.dataset.screen)) view.k = Math.max(b.w / map.width, b.h / map.height);
    view.x = b.l + (b.w - map.width * view.k) / 2; view.y = b.t;
    draw();
  }
  function zoomAt(f, x, y) {
    stopGlide();
    const k = Math.min(fitK * 9, Math.max(fitK, view.k * f));
    view.x = x - (x - view.x) * k / view.k; view.y = y - (y - view.y) * k / view.k; view.k = k;
    draw(true);
  }
  function bringIntoView(pts) {
    const b = insets(), [x, y] = pts[pts.length >> 1];
    if (previewAt(view.x + x * view.k, view.y + y * view.k)) return openInset();
    const sx = view.x + x * view.k, sy = view.y + y * view.k, m = 60;
    if (sx < b.l + m || sx > b.l + b.w - m || sy < b.t + m || sy > b.t + b.h - m) {
      view.x += b.l + b.w / 2 - sx; view.y += b.t + b.h / 2 - sy; draw();
    }
  }

  /* ---------- which trail is under the pointer ---------- */
  function distance(t, x, y) {
    let best = Infinity;
    for (const { pts, area } of t.parts) {
      let inside = false, near = Infinity;
      for (let i = 1; i < pts.length; i++) {
        const [ax, ay] = pts[i - 1], [bx, by] = pts[i], dx = bx - ax, dy = by - ay;
        const u = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
        near = Math.min(near, Math.hypot(ax + u * dx - x, ay + u * dy - y));
        if (area && (ay > y) !== (by > y) && x < ax + (y - ay) * dx / dy) inside = !inside;
      }
      best = Math.min(best, area ? (inside ? 0 : near) + 8 / view.k : near); // a run crossing an area wins, as its edge isn't drawn
    }
    return best * view.k;
  }
  function pick(cx, cy) {
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k, region = regionAt(cx, cy);
    if (region && game && pieces(game.now).includes(region)) return region; // even where a run is squeezed in beside it
    let hit = null, near = REACH;
    for (const t of trails) {
      if ((!t.name && !study) || ['done', 'off', 'ruled-out'].some(c => t.g.classList.contains(c))) continue;
      const d = t === region ? Math.min(4, distance(t, x, y)) : distance(t, x, y); // its symbol counts, unless a line runs right there
      if (d < near) { near = d; hit = t; }
    }
    // where two trails overlap, a click on both counts for the one being asked
    if (hit && steep) return steep.top.find(t => !steep.found.includes(t) && distance(t, x, y) <= near + 2) || hit;
    return hit && game && pieces(game.now).find(t => distance(t, x, y) <= near + 2) || hit;
  }
  function waiting(cx, cy) { // a name that has no room to show, for the line under the pointer
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k;
    let best = 8, name = '';
    for (const n of names) if (n.hidden && (game || guessr || n.lift)) {
      const d = distance({ parts: [n] }, x, y);
      if (d < best) { best = d; name = n.name; }
    }
    return name;
  }
  let hovered = null, lit = null; // lit: the region whose name or symbol is under the pointer, which shows how far it reaches
  function light(t) {
    if (t === lit) return;
    lit?.g.classList.remove('lit');
    lit = t; t?.g.classList.add('lit');
  }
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
  const playing = () => game || study || daily || steep || guessr || profile;
  svg.addEventListener('pointerdown', e => {
    if (!playing() || e.button) return;
    stopGlide();
    svg.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 1) { moved = false; origin = { x: e.clientX, y: e.clientY }; } else moved = true;
  });
  svg.addEventListener('pointermove', e => {
    if (!playing()) return;
    const tag = $('tag'), opens = !pointers.size && previewAt(e.clientX, e.clientY);
    svg.classList.toggle('opens', opens);
    light(opens || pointers.size ? null : regionAt(e.clientX, e.clientY));
    if (opens) { hover(null); tag.classList.remove('on'); return; }
    if ((study || steep || profile) && !pointers.size) { // set the tag's text before it is placed
      hover(pick(e.clientX, e.clientY));
      tag.innerHTML = describeAt(e.clientX, e.clientY);
    }
    const under = pointers.size || daily ? '' : waiting(e.clientX, e.clientY);
    if (under) tag.dataset.under = under; else delete tag.dataset.under;
    tag.classList.toggle('on', e.pointerType === 'mouse' && !!(game ? !game.held : hovered || under));
    const flip = e.clientX + tag.offsetWidth + 24 > innerWidth;
    tag.style.transform = `translate(${flip ? e.clientX - tag.offsetWidth - 14 : e.clientX + 14}px, ${e.clientY + 16}px)`;
    const p = pointers.get(e.pointerId);
    if (!p) return daily || guessr || hover(pick(e.clientX, e.clientY));
    if (pointers.size === 2) {
      const a = pinch(); p.x = e.clientX; p.y = e.clientY; const b = pinch();
      view.x += b.x - a.x; view.y += b.y - a.y; zoomAt(b.d / (a.d || 1), b.x, b.y);
      return;
    }
    if (!moved && Math.hypot(e.clientX - origin.x, e.clientY - origin.y) < 6) return;
    moved = true; hover(null); svg.classList.add('drag');
    view.x += e.clientX - p.x; view.y += e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; draw(true);
  });
  const lift = e => {
    if (!pointers.delete(e.pointerId)) return;
    svg.classList.remove('drag');
    if (e.type !== 'pointerup' || moved) return;
    if (previewAt(origin.x, origin.y)) return openInset();
    if (game) guess(pick(origin.x, origin.y));
    else if (guessr) dropPin(origin.x, origin.y);
    else if (profile) chooseRun(pick(origin.x, origin.y), (origin.x - view.x) / view.k, (origin.y - view.y) / view.k);
    else if (steep) steepGuess(pick(origin.x, origin.y), e.pointerType !== 'mouse');
    else if (study && pick(origin.x, origin.y)) { toast('', 'good'); $('toast').innerHTML = describeAt(origin.x, origin.y); }
  };
  svg.addEventListener('pointerup', lift);
  svg.addEventListener('pointercancel', lift);
  svg.addEventListener('pointerleave', () => { hover(null); light(null); $('tag').classList.remove('on'); });
  svg.addEventListener('wheel', e => {
    e.preventDefault();
    if (playing()) zoomAt(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0018)), e.clientX, e.clientY);
  }, { passive: false });
  $('zoom').addEventListener('click', e => {
    const z = e.target.dataset.zoom;
    if (z === 'fit') fit(); else if (z) zoomAt(+z, innerWidth / 2, innerHeight / 2);
  });

  // the arrow keys move the map while they're held, two at once for a diagonal
  const ways = { ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }, held = new Set();
  let panning = 0;
  function pan(before) {
    panning = requestAnimationFrame(now => {
      if (!held.size || !playing() || gliding) { held.clear(); panning = 0; return; }
      const [x, y] = [...held].reduce((sum, key) => sum.map((v, i) => v + ways[key][i]), [0, 0]);
      const far = Math.max(0, Math.min(50, now - before)) * .9 / (Math.hypot(x, y) || 1); // 900 pixels a second
      view.x += x * far; view.y += y * far; draw(true); pan(now);
    });
  }
  addEventListener('keydown', e => {
    if (!ways[e.key] || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey || !playing()) return;
    if (e.target.closest?.('input, select, textarea, dialog')) return; // they use the arrows themselves
    e.preventDefault();
    if (e.repeat) return;
    stopGlide(); hover(null); light(null); $('tag').classList.remove('on'); held.add(e.key);
    view.x += ways[e.key][0] * 20; view.y += ways[e.key][1] * 20; draw(true); // even the quickest tap moves it a little
    if (!panning) pan(performance.now());
  });
  addEventListener('keyup', e => held.delete(e.key));
  addEventListener('blur', () => held.clear());

  /* ---------- the round ---------- */
  let game = null, study = false, daily = null, steep = null, guessr = null, profile = null, versus = null, last = null, toastTimer;
  const options = () => mode === 'lifts' ? { len: 'all', glades: false } : ({ len: document.querySelector('[name=len]:checked').value, glades: $('glades').checked });
  const thing = n => `${mode === 'lifts' ? 'lift' : 'trail'}${n === 1 ? '' : 's'}`;
  const pool = () => mode === 'lifts' ? trails : trails.filter(t => t.name && ($('glades').checked || !t.glade));
  const pieces = t => t.of || [t];
  // the best-known trails; one that the map splits into Upper and Lower is asked for once, and any piece of it counts
  const famous = () => Object.entries(window.FAMOUS_TRAILS?.[map.id] || {}).map(([name, fact]) => {
    const of = trails.filter(t => t.name && (t.name === name || t.name.replace(/^(Upper|Middle|Lower) /, '') === name));
    return { name, fact, of, glade: of.every(t => t.glade), slide: of.every(t => t.slide),
      parts: of.flatMap(t => t.parts.map(p => ({ ...p, level: p.level || t.level }))) };
  }).filter(t => t.of.length);
  const boardKey = () => { const o = options(); return mode === 'lifts' ? `${map.id}|lifts|${trails.length}` : o.len === 'famous' ? `${map.id}|famous|${famous().length}` : /* times only compare over the same number of trails */ `${map.id}|${o.len}|${o.glades ? 'glades' : 'runs'}`; };
  const clock = ms => {
    const s = Math.floor(ms / 100);
    return `${Math.floor(s / 600)}:${String(Math.floor(s / 10) % 60).padStart(2, '0')}.${s % 10}`;
  };
  function toast(text, kind) {
    const t = $('toast'); t.textContent = text; t.className = `show ${kind}`;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.className = ''; }, 1900);
  }
  function flash(t, cls, ms) {
    for (const { g } of pieces(t)) { g.classList.add(cls); setTimeout(() => g.classList.remove(cls), ms); }
  }
  function screen(name) { document.body.dataset.screen = name; fit(); underBar(); }
  function underBar() { $('photo').style.top = `${insets().t}px`; } // the photo starts where the bar above it ends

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
    const queue = shuffle(len === 'famous' ? famous() : len === 'all' ? list : sample(list, +len));
    clearNames();
    trails.forEach(t => t.g.classList.remove('done', 'wrong', 'right', 'reveal'));
    game = { queue, i: 0, now: queue[0], tries: 0, misses: 0, penalty: 0, lost: [], t0: performance.now() };
    ask(); screen('play'); requestAnimationFrame(tick);
  }
  function tick() {
    if (!game) return;
    $('time').textContent = clock((game.held || performance.now()) - game.t0 + game.penalty);
    requestAnimationFrame(tick);
  }
  function ask() {
    const t = game.now = game.queue[game.i];
    game.tries = 0;
    $('target').textContent = $('tag').textContent = t.name;
    $('progress').textContent = `${game.i + 1} of ${game.queue.length}`;
    $('marker').textContent = ''; // the difficulty hint waits for a miss
  }
  const levels = t => { // from the top of the trail to the bottom
    const spots = {};
    for (const p of t.parts) (spots[p.level || t.level] ||= []).push(...p.pts.map(q => q[1]));
    const top = l => spots[l].reduce((a, y) => Math.min(a, y)), middle = l => spots[l].reduce((a, y) => a + y) / spots[l].length;
    return Object.keys(spots).sort((a, b) => top(a) - top(b) || middle(a) - middle(b));
  };
  const setting = t => t.slide ? ' slide' : t.glade ? ' glade' : '';
  const rating = t => t.type || levels(t).map(l => LEVELS[l]).join(', then ') + setting(t);
  const kind = t => t.group || levels(t).sort() + setting(t); // the same ratings in any order
  const describe = t => { // HTML: the name, its rating symbols, then anything the symbols can't say
    if (t.type) return `<span class="about">${t.name} (${t.type})</span>`;
    const marks = levels(t).map(l => symbol(l).replace('aria-hidden="true"', `role="img" aria-label="${LEVELS[l]}"`)).join('');
    const notes = [!marks && 'unrated', t.slide ? 'slide' : t.glade && !/glade/i.test(t.name) && 'glade', t.estimated && 'estimated position'];
    const name = (t.name || 'No name in the data').replace(/&/g, '&amp;').replace(/</g, '&lt;');
    return `<span class="about">${name}${marks}${notes.some(Boolean) ? ` (${notes.filter(Boolean).join(', ')})` : ''}</span>`;
  };
  function describeAt(cx, cy) { // every trail here, since some share a stretch
    const x = (cx - view.x) / view.k, y = (cy - view.y) / view.k;
    const region = regionAt(cx, cy), near = trails.map(t => [t, t === region ? Math.min(4, distance(t, x, y)) : distance(t, x, y)]).filter(([, d]) => d < REACH);
    const best = Math.min(...near.map(([, d]) => d));
    return near.filter(([, d]) => d <= best + 1).map(([t]) => describe(t)).join(' + ');
  }
  const ruleOut = test => { if (trails.filter(t => t.g.classList.contains('ruled-out') !== t.g.classList.toggle('ruled-out', test(t))).length) paintNames(); };
  function hint() {
    $('marker').innerHTML = levels(game.now).map(symbol).join('') + rating(game.now);
    $('tag').innerHTML = describe({ ...game.now, estimated: false }); // the name at the pointer gets the symbols too
    const same = pieces(game.now).map(kind);
    ruleOut(t => !same.includes(kind(t))); // now that the type is known, only trails of that type stay in play
  }
  function penalise(ms) {
    game.penalty += ms;
    $('penalty').textContent = `+${game.penalty / 1000}s`;
  }
  function guess(t) {
    if (!t || game.held) return;
    if (pieces(game.now).includes(t)) { toast(game.now.name, 'good'); flash(game.now, 'right', 700); place(true); return; }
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
    for (const o of t.parts) if (o.fade) addName(t.name, o.pts, ok ? t.level : 'miss', t.level); // and on the part of a lift that an inset shows
    newest = addName(t.name, p.label || p.pts, ok ? p.level || t.level : 'miss', p.level || t.level); paintNames(); // in the color of the line it sits on
    pieces(t).forEach(({ g }) => g.classList.add('done')); hover(null); ruleOut(() => false);
    if (t.fact) showFact(t); else next();
  }
  function next() { if (++game.i < game.queue.length) ask(); else finish(); }
  function showFact(t) { // the clock waits while it's read
    game.held = performance.now();
    $('factName').textContent = t.name; $('factText').textContent = t.fact;
    $('factStats').textContent = (t.stats || []).join(' \u00b7 '); $('factStats').hidden = !t.stats;
    $('factNext').textContent = game.i + 1 < game.queue.length ? `Next ${thing(1)}` : 'See your time';
    $('fact').hidden = false; $('skip').disabled = true; $('tag').classList.remove('on'); $('factNext').focus({ preventScroll: true });
  }
  function closeFact() { $('fact').hidden = true; $('skip').disabled = false; }
  $('factNext').onclick = () => { game.t0 += performance.now() - game.held; game.held = 0; closeFact(); next(); };
  function finish() {
    last = { ms: Math.round(performance.now() - game.t0 + game.penalty), misses: game.misses, lost: game.lost.length };
    const n = game.queue.length, placed = n - last.lost;
    $('finalTime').textContent = clock(last.ms);
    $('summary').textContent = `${placed} of ${n} ${thing(n)} placed, ${last.misses} wrong ${last.misses === 1 ? 'click' : 'clicks'}` +
      (game.penalty ? `, ${game.penalty / 1000}s in penalties.` : '. Clean run!');
    $('missed').textContent = game.lost.length ? `Worth another look: ${game.lost.join(', ')}.` : '';
    leave(); $('save').hidden = false; $('player').value = saved.player;
    screen('result'); board(); $('player').focus();
  }
  function leave() {
    closeFact(); game = null; study = false; document.body.classList.remove('study'); $('quit').textContent = 'Quit';
    pointers.clear(); hover(null); light(null); ruleOut(() => false); svg.classList.remove('drag');
    $('tag').classList.remove('on'); $('penalty').textContent = '';
  }
  function setMode(to) { // the same menu and round serve both games
    if (mode !== to) { mode = to; loadMap(map); }
    const lifts = to === 'lifts';
    $('menuTitle').textContent = `Name the ${thing()}`;
    $('menuLede').textContent = lifts ? 'The names have come off the lifts. Put each one back, and find out something about it as you go.'
      : 'The names have come off the map. Put each one back on its trail, as fast as you can.';
    $('lengthField').hidden = lifts; $('trailRules').hidden = lifts; $('liftRules').hidden = !lifts;
  }
  function menu() { if (study) clearNames(); leave(); screen('menu'); board(); }

  /* ---------- every name on the map, for checking the data ---------- */
  function nameAll(list) { // the longest piece of a trail gets the name, and so do pieces away from it, so strays show up, or rated differently
    for (const { name, parts, level } of list) {
      const lines = parts.map(p => [p, p.label || p.pts]).map(([p, pts]) => ({ pts, level: p.level || level, ends: pts.map((n => (q, i) => n += i && gap(pts[i - 1], q))(0)) }));
      const named = [];
      for (const line of lines.sort((a, b) => b.ends.at(-1) - a.ends.at(-1))) {
        if (named.some(o => o.level === line.level && distance({ parts: [o] }, ...along(line, line.ends.at(-1) / 2)) < BESIDE * view.k)) continue;
        named.push(line); addName(name, line.pts, line.level);
      }
    }
  }
  function showNames() {
    study = true; document.body.classList.add('study');
    clearNames();
    for (const t of trails) {
      t.g.classList.remove('done', 'wrong', 'right', 'reveal', 'off');
    }
    const only = options().len === 'famous', named = only ? famous().flatMap(t => t.of) : trails.filter(t => t.name);
    nameAll(named);
    $('target').textContent = map.name; $('progress').textContent = '';
    $('marker').textContent = only ? `${famous().length} famous trails` : `${named.length} named ${thing(named.length)}`;
    $('tag').textContent = ''; $('quit').textContent = 'Back to menu';
    screen('play');
  }

  /* ---------- mountain of the day ---------- */
  // Every mountain gets a day, in a fixed mixed-up order, then the order starts again. A new one starts at midnight, local time.
  const today = () => { const d = new Date(); return Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5; };
  const mix = id => [...id].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);
  const order = [...maps].sort((a, b) => mix(a.id) - mix(b.id));
  const named = id => maps.find(m => m.id === id)?.name;
  const solved = d => d.guesses.includes(d.id), over = d => solved(d) || d.guesses.length >= TRIES;
  function puzzle(kind) { // today's, with any guesses already made
    const day = today(), { id } = kind === 'mystery' ? mystery(day) : order[day % order.length], d = saved[kind];
    return { day, id, guesses: d?.day === day && d.id === id ? d.guesses : [], kind };
  }
  function dailyNote(kind) {
    const d = puzzle(kind), left = TRIES - d.guesses.length;
    return solved(d) ? `Solved in ${d.guesses.length}` : over(d) ? 'New one at midnight' : `${left} ${left === 1 ? 'guess' : 'guesses'} left`;
  }
  function openDaily(kind) {
    daily = puzzle(kind);
    $('dailyGuess').value = ''; daybox.hide();
    loadMap(maps.find(m => m.id === daily.id));
    if (kind === 'mystery') loadPhoto(mystery(daily.day).view);
    showDaily(); screen(kind);
    if (!over(daily) && matchMedia('(pointer: fine)').matches) $('dailyGuess').focus(); // on a phone the keyboard would cover the map
  }
  function showDaily() {
    const spot = daily.kind === 'mystery' && mystery(daily.day).view, done = over(daily), left = TRIES - daily.guesses.length;
    $('dailyTitle').textContent = done ? named(daily.id) : spot ? 'Which mountain are you on?' : 'Which mountain is this?';
    const m = maps.find(m => m.id === daily.id), hint = ['', ` It\u2019s in the ${m.region}.`, ` It\u2019s in ${m.state}.`][daily.guesses.length]; // the region after one miss, then the state
    $('dailyStatus').textContent = !done ? `${left} ${left === 1 ? 'guess' : 'guesses'} left${hint && `.${hint}`}`
      : `${solved(daily) ? `You got it in ${daily.guesses.length}.` : 'Out of guesses.'}${spot ? ` You were on ${runAt(spot.at).name}.` : ''} New mountain at midnight.`;
    $('dailyWrong').replaceChildren(...daily.guesses.filter(id => id !== daily.id).map(id => {
      const s = document.createElement('s'); s.textContent = named(id); return s;
    }));
    $('dailyForm').hidden = done;
    $('dailyReset').hidden = !spot; $('dailyFlip').hidden = !spot || !done;
    if (spot && done) setPins([{ real: spot.at }]);
    if (done) for (const l of map.lifts) if (l.name) addName(l.name, l.pts, 'lift');
  }

  // Mystery mountain: a photo a day from Ski-o-Guessr's. Every mountain gets a turn, in a new order each time round.
  // A photo is left out if its label could name the place (v.named).
  const hints = m => (m.views || []).filter(v => !v.named), mysteries = maps.filter(m => hints(m).length >= 5); // fewer would soon repeat
  const turns = n => [...mysteries].sort((a, b) => mix(`${n}|${a.id}`) - mix(`${n}|${b.id}`));
  function mystery(day) {
    const n = mysteries.length, i = day % n, round = Math.floor(day / n), list = turns(round);
    if (n > 2 && list[0] === turns(round - 1)[n - 1]) [list[0], list[1]] = [list[1], list[0]]; // not the same one two days running
    const views = hints(list[i]);
    return { id: list[i].id, view: views[mix(`${day}|photo`) % views.length] };
  }
  const choices = () => daily.kind === 'mystery' ? mysteries : maps;
  function flipDaily() { // Google doesn't allow the photo and the map on one screen
    const photo = document.body.dataset.screen === 'daily';
    $('dailyFlip').textContent = photo ? 'See it on the map' : 'Back to the photo'; $('dailyReset').hidden = !photo;
    screen(photo ? 'mystery' : 'daily');
  }
  $('dailyFlip').onclick = flipDaily;
  $('dailyReset').onclick = () => loadPhoto(mystery(daily.day).view);

  // the box you type in, and its list
  const daybox = new MountainList($('dailyGuess'), $('dailyList'), {
    popup: true, items: () => inOrder(choices().filter(m => !daily.guesses.includes(m.id))),
    pick: m => { $('dailyGuess').value = m.name; daybox.hide(); $('dailyGuess').focus(); }, // Enter again to guess
  });
  function closeDaily() { daybox.hide(); $('photo').replaceChildren(); setPins([]); $('dailyFlip').textContent = 'See it on the map'; }
  $('dailyForm').addEventListener('submit', e => {
    e.preventDefault();
    const m = MountainList.find(choices(), $('dailyGuess').value);
    if (!m || daily.guesses.includes(m.id)) { // costs nothing
      $('dailyGuess').focus(); daybox.show();
      if (m) toast(`You already tried ${m.name}`, 'bad');
      return;
    }
    daily.guesses.push(m.id); saved[daily.kind] = { day: daily.day, id: daily.id, guesses: daily.guesses }; persist();
    $('dailyGuess').value = ''; daybox.hide(); showDaily();
    if (over(daily)) { fit(); $(daily.kind === 'mystery' ? 'dailyFlip' : 'dailyQuit').focus(); }
    else { draw(); toast(`Not ${m.name}`, 'bad'); $('dailyGuess').focus(); }
    underBar();
  });
  document.addEventListener('visibilitychange', () => { // left open past midnight
    if (document.hidden) return;
    if (document.body.dataset.screen === 'home') showGames();
    if (daily && daily.day !== today() && over(daily)) { closeDaily(); openDaily(daily.kind); }
  });

  /* ---------- steepest trails ---------- */
  // Find the ten steepest, in any order. t.steep, from the map builder, is the angle of a trail's steepest 50 m.
  // Glades sit out: people ski all over them, so the angle under a mapped line says little. Slides are open ground and stay in.
  const ranks = t => t.name && !t.spot && (!t.glade || t.slide);
  const angle = t => `${t.steep.toFixed(1)}\u00b0`;
  function openSteep() {
    if (map.id !== $('mapSelect').value) loadMap(maps.find(m => m.id === $('mapSelect').value));
    const ranked = trails.filter(ranks).sort((a, b) => b.steep - a.steep);
    steep = { ranked, top: ranked.slice(0, ranked.length < 20 ? 5 : 10), found: [], wrong: [], close: [], aim: null, over: false };
    trails.forEach(t => t.g.classList.remove('done', 'wrong', 'right', 'reveal', 'off', 'found', 'lost', 'tried', 'aim'));
    trails.forEach(t => t.g.classList.toggle('off', t.name && !ranks(t))); // a point has no slope to rank
    clearNames();
    $('steepMap').value = map.id;
    showSteep(); screen('steep');
  }
  function closeSteep() {
    steep = null; clearNames();
    trails.forEach(t => t.g.classList.remove('wrong', 'off', 'found', 'lost', 'tried', 'aim'));
  }
  function showSteep(fresh) {
    const { top, found, wrong, over } = steep, left = TRIES - wrong.length;
    $('steepAsk').textContent = `Click the ${top.length} steepest trails, in any order.`;
    $('steepStatus').textContent = found.length === top.length ? `You found all ${top.length}!`
      : over ? `You found ${found.length} of ${top.length}.`
      : `${found.length} of ${top.length} found, ${left} wrong ${left === 1 ? 'guess' : 'guesses'} left`;
    $('steepList').replaceChildren(...top.map(t => {
      const li = document.createElement('li'), got = found.includes(t);
      if (!got && !over) return li;
      li.className = `${got ? 'found' : 'lost'}${t === fresh ? ' new' : ''}`;
      li.innerHTML = `${describe({ ...t, estimated: false })}<span>${angle(t)}</span>`;
      return li;
    }));
    $('steepEnd').textContent = over ? 'Play again' : 'Give up';
    $('steepEnd').className = over ? 'primary' : '';
  }
  function aim(t) { // marks the trail a finger has picked out
    steep.aim?.g.classList.remove('aim'); steep.aim = t; t?.g.classList.add('aim');
  }
  function mark(t, cls, kind) { // on the map, with its name
    t.g.classList.add(cls); const p = longest(t); newest = addName(t.name, p.label || p.pts, kind || p.level || t.level, p.level || t.level);
  }
  function steepGuess(t, touch) {
    if (!t) return aim(null);
    const { ranked, top, found, wrong, close } = steep, rank = `number ${ranked.indexOf(t) + 1} at ${angle(t)}`;
    if (steep.over) { toast(`${t.name} is ${rank}`, 'good'); return; } // looking around afterwards
    if ([found, wrong, close].some(l => l.includes(t))) { aim(null); toast(`You already guessed ${t.name}`, ''); return; } // costs nothing
    if (touch && steep.aim !== t) { aim(t); toast(`${t.name}: tap again to guess`, ''); return; } // no pointer to show the name first
    aim(null); hover(null);
    if (top.includes(t)) {
      found.push(t); mark(t, 'found'); flash(t, 'right', 700); toast(`${t.name} is ${rank}`, 'good');
      if (found.length === top.length) steep.over = true;
      showSteep(t);
    } else if (top.at(-1).steep - t.steep <= NEAR) { // just missed the list: costs nothing
      close.push(t); mark(t, 'tried', 'none'); toast(`So close! ${t.name} is ${rank}. No guess lost.`, '');
    } else {
      wrong.push(t); mark(t, 'tried', 'none'); flash(t, 'wrong', 700); toast(`${t.name} is only ${rank}`, 'bad');
      if (wrong.length >= TRIES) endSteep(); else showSteep();
    }
    paintNames();
  }
  function endSteep() {
    steep.over = true;
    for (const t of steep.top) if (!steep.found.includes(t)) mark(t, 'lost', 'miss');
    showSteep(); paintNames();
  }
  $('steepEnd').onclick = () => { if (steep.over) openSteep(); else endSteep(); };
  $('steepMap').onchange = e => { chooseMap(e.target.value); openSteep(); };

  /* ---------- trail profiles ---------- */
  // Click a run to see its heights. They come from heights/<id>.js, made by tools/profiles.py, which says how they're stored.
  const FEET = 3.28084; // feet in a metre
  const feet = n => Math.round(n * FEET).toLocaleString('en-US') + ' ft';
  const fetched = {};
  const heightsOf = id => fetched[id] ||= new Promise((done, failed) => {
    const s = document.createElement('script');
    s.onload = () => done(window.TRAIL_HEIGHTS[id]);
    s.onerror = () => { delete fetched[id]; s.remove(); failed(); };
    s.src = `heights/${id}.js`; document.head.append(s);
  });
  function openProfile() {
    if (map.id !== $('mapSelect').value) loadMap(maps.find(m => m.id === $('mapSelect').value));
    trails.forEach(t => t.g.classList.remove('done', 'wrong', 'right', 'reveal', 'off'));
    clearNames(); nameAll(trails.filter(t => t.name)); setPins([]);
    profile = { trail: null, lines: [], at: 0 };
    $('profileMap').value = map.id;
    const named = trails.filter(t => t.name).sort((a, b) => a.name.localeCompare(b.name, 'en', { numeric: true }));
    $('profileRun').replaceChildren(new Option('Choose a run', ''), ...named.map(t => new Option(t.name, trails.indexOf(t))));
    heightsOf(map.id).catch(() => {}); // ready for the first click
    showProfile(); screen('profile');
  }
  function closeProfile() {
    profile.trail?.g.classList.remove('aim'); profile = null; setPins([]); clearNames();
  }
  function lineOf(t, { p, d, h, s }) { // one line down a run: its distances, heights and places on the map
    const parts = map.trails[trails.indexOf(t)].parts, spots = [], joins = new Set();
    for (const i of p) {
      if (spots.length) joins.add(spots.length - 1);
      const { pts } = parts[i < 0 ? ~i : i]; spots.push(...(i < 0 ? [...pts].reverse() : pts));
    }
    const each = (h.length - 1) / d.length, ways = [0], ups = []; let up = 0;
    for (const v of h) ups.push((up += v) / 10);
    for (const v of d) for (let i = 0; i < each; i++) ways.push(ways.at(-1) + v / each);
    const long = ways.at(-1);
    const find = x => { // where that distance falls, as a place in `ways`
      let a = 0, b = ways.length - 1;
      while (b - a > 1) { const m = (a + b) >> 1; if (ways[m] <= x) a = m; else b = m; }
      return a + Math.min(1, Math.max(0, (x - ways[a]) / (ways[b] - ways[a] || 1)));
    };
    const height = x => { const i = find(x), a = Math.floor(i), b = Math.min(a + 1, ups.length - 1); return ups[a] + (ups[b] - ups[a]) * (i - a); };
    const place = x => {
      const i = find(x) / each, a = Math.min(Math.floor(i), spots.length - 1), b = Math.min(a + 1, spots.length - 1);
      const u = joins.has(a) ? Math.round(i - a) : i - a; // nothing is drawn between two pieces
      return [0, 1].map(n => spots[a][n] + (spots[b][n] - spots[a][n]) * u);
    };
    const slope = x => { // over the 50 m around it
      const a = Math.max(0, Math.min(x - 25, long - 50)), b = Math.min(long, a + 50);
      return Math.atan(Math.abs(height(a) - height(b)) / (b - a)) * 180 / Math.PI;
    };
    return { ways, ups, long, height, place, slope, steep: s[0], from: s[1], to: Math.min(long, s[1] + 50),
      snow: ways.reduce((n, w, i) => i ? n + Math.hypot(w - ways[i - 1], ups[i] - ups[i - 1]) : 0, 0) };
  }
  async function chooseRun(t, x, y) { // x, y: where it was clicked, for a run with several lines
    if (!t) return;
    const mine = profile, id = map.id;
    mine.trail?.g.classList.remove('aim'); mine.trail = t; t.g.classList.add('aim');
    $('profileRun').value = trails.indexOf(t);
    let heights;
    try { heights = await heightsOf(id); } catch { /* said below */ }
    if (profile !== mine || mine.trail !== t) return; // moved on while it loaded
    mine.failed = !heights;
    mine.lines = (heights?.[t.name] || []).map(l => lineOf(t, l)); mine.at = 0;
    if (x !== undefined && mine.lines.length > 1) {
      const near = l => l.ways.reduce((n, w) => Math.min(n, gap(l.place(w), [x, y])), Infinity);
      mine.at = mine.lines.reduce((best, l, i) => near(l) < near(mine.lines[best]) - 1 ? i : best, 0);
    }
    showProfile();
    if (matchMedia('(max-width: 720px)').matches || x === undefined) { draw(); bringIntoView(longest(t).pts); }
  }
  function showProfile() {
    const { trail: t, lines, at } = profile, l = lines[at];
    $('profileAsk').hidden = !!t; $('profileName').hidden = !t; $('profileMore').hidden = !l; $('profileNext').hidden = lines.length < 2;
    $('profileNone').textContent = !t || l ? '' : profile.failed ? 'The heights didn\u2019t load. Check your connection, then click the run again.'
      : t.spot ? 'This one is only marked by a point on the map, so there\u2019s no line to follow down it.'
      : 'This is an open area with no set way down, so it has no profile.';
    $('profileName').innerHTML = t ? describe(t) : '';
    if (!l) { setPins([]); return; }
    const drop = l.ups[0] - l.ups.at(-1);
    $('profileStats').innerHTML = [['Drop', feet(drop)], ['Length', l.snow * FEET < 5280 ? feet(l.snow) : `${(l.snow * FEET / 5280).toFixed(1)} mi`],
      ['Average', `${(Math.atan(drop / l.long) * 180 / Math.PI).toFixed(0)}\u00b0`], ['Steepest', `${l.steep.toFixed(0)}\u00b0`]]
      .map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    $('profileNext').textContent = `Line ${at + 1} of ${lines.length}: show the next one`;
    drawProfile(l);
  }
  function drawProfile(l) {
    const chart = $('profileChart'); chart.style.height = ''; // back to the most it may take
    const W = chart.clientWidth, L = 46, R = 10, T = 12, B = 24, w = W - L - R, most = chart.clientHeight - T - B;
    const low = Math.min(...l.ups), high = Math.max(...l.ups), k = Math.min(w / l.long, most / (high - low || 1)); // pixels in a metre, the same both ways, so slopes look as steep as they are
    const h = Math.max(58, (high - low) * k), H = T + h + B; chart.style.height = `${H}px`;
    const X = v => L + v * k, Y = v => T + h - (v - low) * k;
    const ticks = (from, to, most) => { // round numbers
      const raw = (to - from) / most, ten = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].find(n => n * ten >= raw) * ten, out = [];
      for (let v = Math.ceil(from / step) * step; v <= to + step * .001; v += step) out.push(+v.toFixed(6));
      return out;
    };
    chart.replaceChildren(); chart.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const text = (x, y, words, cls) => { el('text', { x, y, class: cls }, chart).textContent = words; };
    let levels = [];
    for (let n = Math.max(1, h / 45); levels.length < 2; n++) levels = ticks(low * FEET, (low + h / k) * FEET, n);
    for (const v of levels) {
      const y = Y(v / FEET); el('line', { x1: L, x2: W - R, y1: y, y2: y, class: 'rule' }, chart); text(L - 6, y + 4, v.toLocaleString('en-US'), 'up');
    }
    text(W - R, T + 14, 'Elevation in feet', 'up');
    const miles = l.long * FEET > 5280, unit = FEET / (miles ? 5280 : 1), marks = ticks(0, l.long * unit, Math.max(1, Math.min(4, l.long * k / 75)));
    marks.forEach((v, i) => text(Math.min(X(v / unit), W - 26), H - 6, v.toLocaleString('en-US') + (i === marks.length - 1 ? miles ? ' mi' : ' ft' : ''), 'along'));
    const line = (a, b) => 'M' + [[a, l.height(a)], ...l.ways.map((v, i) => [v, l.ups[i]]).filter(([v]) => v > a && v < b), [b, l.height(b)]].map(([v, u]) => `${X(v).toFixed(1)} ${Y(u).toFixed(1)}`).join('L');
    el('path', { d: `${line(0, l.long)}V${T + h}H${L}Z`, class: 'ground' }, chart);
    el('path', { d: line(0, l.long), class: 'slope' }, chart);
    el('path', { d: line(l.from, l.to), class: 'steepest' }, chart);
    const cross = el('line', { y1: T, y2: T + h, class: 'cross' }, chart), dot = el('circle', { r: 5, class: 'dot' }, chart);
    const point = (v, touched) => { // the same spot on the chart and the map
      l.now = v; const y = Y(l.height(v));
      cross.setAttribute('x1', X(v)); cross.setAttribute('x2', X(v)); cross.style.display = touched ? '' : 'none';
      dot.setAttribute('cx', X(v)); dot.setAttribute('cy', y);
      const words = touched ? `${feet(v)} along, at ${feet(l.height(v))}, ${l.slope(v).toFixed(0)}\u00b0` : `The steepest part, ${feet(l.from)} along: ${l.steep.toFixed(0)}\u00b0`;
      $('profileHere').textContent = words;
      chart.setAttribute('aria-valuenow', Math.round(v * FEET)); chart.setAttribute('aria-valuetext', words);
      setPins([{ here: l.place(v) }]);
    };
    const rest = () => point((l.from + l.to) / 2);
    const follow = e => point(Math.max(0, Math.min(l.long, (e.clientX - chart.getBoundingClientRect().left - L) / k)), true);
    chart.onpointermove = chart.onpointerdown = follow;
    chart.onpointerleave = e => { if (e.pointerType === 'mouse') rest(); }; // a finger leaves the dot where it was
    chart.onkeydown = e => {
      const to = { ArrowLeft: l.now - l.long / 50, ArrowRight: l.now + l.long / 50, Home: 0, End: l.long }[e.key];
      if (to === undefined) return;
      e.preventDefault(); point(Math.max(0, Math.min(l.long, to)), true);
    };
    chart.setAttribute('aria-valuemin', 0); chart.setAttribute('aria-valuemax', Math.round(l.long * FEET));
    rest();
  }
  $('profileNext').onclick = () => { profile.at = (profile.at + 1) % profile.lines.length; showProfile(); };
  $('profileMap').onchange = e => { closeProfile(); chooseMap(e.target.value); openProfile(); };
  $('profileRun').onchange = e => { if (e.target.value) chooseRun(trails[e.target.value]); };

  /* ---------- Ski-o-Guessr ---------- */
  // Street View photos from the runs, to find on the map. The builder puts the photo spots (m.views) in the map files, with a
  // grid of the real ground (m.ground), in metres, so a guess is scored on true distance however the picture is bent.
  const PHOTOS = 5, FULL = 5000, SLACK = 15, CLOSE = 10; // photos in a round, points for the right spot, metres its pin can be off (OFF in find_views.py), and metres beyond that which still count as right on it
  const key = () => window.STREET_VIEW_KEY || '', guessable = maps.filter(m => m.views?.length >= PHOTOS);
  function groundAt([x, y]) { // the real spot there, across and away in metres; null in the sky
    const box = map.inset?.box, inside = box && x >= box[0] && y >= box[1] && x < box[0] + box[2] && y < box[1] + box[3];
    if (inside) { x -= box[0]; y -= box[1]; } // the inset has a grid of its own
    const { gap, wide, across, away } = inside ? map.inset.ground : map.ground, i = Math.floor(x / gap), j = Math.floor(y / gap), u = x / gap - i, v = y / gap - j;
    let sum = 0, a = 0, b = 0;
    for (const [p, w] of [[j * wide + i, (1 - u) * (1 - v)], [j * wide + i + 1, u * (1 - v)], [(j + 1) * wide + i, (1 - u) * v], [(j + 1) * wide + i + 1, u * v]])
      if (away[p] != null) { sum += w; a += w * across[p]; b += w * away[p]; }
    return sum ? [a / sum, b / sum] : null;
  }
  const points = d => Math.round(FULL * Math.exp(-10 * Math.max(0, d - CLOSE) / map.ground.size));
  const comma = n => n.toLocaleString('en-US');
  const far = d => { const ft = d * 3.281; return d <= CLOSE ? 'right on it' : ft < 1000 ? `${Math.round(ft / 10) * 10} ft away` : `${(ft / 5280).toFixed(1)} miles away`; };
  const total = () => guessr.done.reduce((n, g) => n + g.points, 0);
  function openGuessr() {
    const want = $('mapSelect').value, m = guessable.find(m => m.id === want) || guessable[0];
    if (map !== m) loadMap(m);
    trails.forEach(t => t.g.classList.remove('done', 'wrong', 'right', 'reveal', 'off'));
    setPins([]); guessrNames(!saved.unnamed); $('tag').textContent = '';
    guessr = { queue: [], done: [], spot: null, held: false };
    $('guessrMap').value = m.id; document.querySelector(`[name=named][value=${saved.unnamed ? 'off' : 'on'}]`).checked = true;
    guessrPanel(); screen('guessr');
  }
  function guessrNames(on) { // both the runs' and the lifts', or neither
    names = []; clearNames();
    if (!on) return;
    map.lifts.filter(l => l.name).forEach(nameLift); nameAll(trails.filter(t => t.name));
  }
  // each version keeps its own best scores, as it's harder without names
  const bests = () => saved[saved.unnamed ? 'guessrUnnamed' : 'guessr'] || {};
  function closeGuessr() {
    guessr = null; $('photo').replaceChildren(); setPins([]); guessrNames(true); clearNames(); // the lifts' stay
    if (map.id !== $('mapSelect').value) loadMap(maps.find(m => m.id === $('mapSelect').value));
  }
  function guessrPanel(record) { // before a round, or after one
    const over = guessr.done.length > 0, best = bests()[map.id];
    $('guessrTitle').textContent = over ? `${comma(total())} points` : 'Ski-o-Guessr';
    $('guessrAsk').textContent = over ? `Out of ${comma(FULL * PHOTOS)}.${record ? ' Your best yet!' : ''}` : 'You\u2019re standing somewhere on the mountain. Look around, then find the spot on the map.';
    $('guessrBest').textContent = best == null || record ? '' : `Your best here${saved.unnamed ? ' without names' : ''}: ${comma(best)} points`;
    $('guessrList').hidden = !over;
    $('guessrList').replaceChildren(...guessr.done.map(g => {
      const li = document.createElement('li');
      for (const [cls, text] of [['where', g.where], ['far', far(g.off)], ['score', comma(g.points)]]) { const s = document.createElement('span'); s.className = cls; s.textContent = text; li.append(s); }
      return li;
    }));
    $('guessrGo').textContent = over ? 'Play again' : 'Start'; $('guessrGo').disabled = !key(); $('guessrKey').hidden = !!key();
  }
  function startGuessr() {
    setPins([]);
    guessr = { queue: shuffle([...map.views]).slice(0, PHOTOS), done: [], spot: null, held: false };
    showPhoto();
  }
  function loadPhoto(v) { // a new frame each time, so the Back button doesn't go through the photos
    const f = document.createElement('iframe');
    f.title = 'Street View photo'; f.referrerPolicy = 'no-referrer-when-downgrade'; // Google checks which site the key is used on
    f.src = `https://www.google.com/maps/embed/v1/streetview?${new URLSearchParams({ key: key(), pano: v.pano, location: v.near.join(), heading: v.heading, pitch: 0, fov: 90 })}`;
    $('photo').replaceChildren(f);
  }
  function showPhoto() { guessr.spot = null; guessr.held = false; setPins([]); loadPhoto(guessr.queue[guessr.done.length]); flip('photo'); }
  function flip(to) { guessBar(to); screen(to); }
  function guessBar(on) {
    const { done, spot, held } = guessr, photo = on === 'photo', last = done.at(-1);
    $('guessTitle').textContent = held ? `${far(last.off).replace(/^r/, 'R')}: ${comma(last.points)} points` : photo ? 'Where on the mountain is this?' : spot ? 'Is this the spot?' : 'Click the map where you started';
    $('guessStatus').textContent = held ? `It was on ${last.where}` : `Photo ${done.length + 1} of ${PHOTOS}, ${comma(total())} points`;
    $('guessReset').hidden = !photo; $('guessFlip').hidden = photo || held; $('guessFlip').textContent = 'Back to the photo';
    $('guessNext').textContent = held ? done.length < PHOTOS ? 'Next photo' : 'See your score' : photo ? 'Guess on the map' : 'Guess';
    $('guessNext').disabled = !photo && !held && !spot;
  }
  function dropPin(cx, cy) {
    if (guessr.held || document.body.dataset.screen !== 'pin') return;
    const at = [(cx - view.x) / view.k, (cy - view.y) / view.k];
    if (at[0] < 0 || at[1] < 0 || at[0] > map.width || at[1] > map.height) return;
    if (!groundAt(at)) { toast('That\u2019s the sky. Pick a spot on the mountain.', ''); return; }
    guessr.spot = at; setPins([{ mine: at }]); guessBar('pin');
  }
  const runAt = at => trails.filter(t => t.name).reduce((best, t) => { const d = distance(t, ...at); return !best || d < best.d ? { t, d } : best; }, null).t; // the nearest
  function lockIn() {
    const v = guessr.queue[guessr.done.length], [a, b] = groundAt(guessr.spot), off = Math.max(0, Math.hypot(a - v.ground[0], b - v.ground[1]) - SLACK);
    guessr.done.push({ mine: guessr.spot, real: v.at, off, points: points(off), where: runAt(v.at).name }); guessr.held = true;
    setPins([guessr.done.at(-1)]); flip('pin');
  }
  function endGuessr() {
    const best = bests()[map.id], record = best == null || total() > best;
    if (record) { saved[saved.unnamed ? 'guessrUnnamed' : 'guessr'] = { ...bests(), [map.id]: total() }; persist(); }
    guessr.held = false; $('photo').replaceChildren();
    setPins(guessr.done, true); guessrPanel(record); screen('guessr');
  }
  // the pins stay the same size, so they have their own layer over the map
  let pins = [];
  function setPins(list, numbered) {
    $('pins').replaceChildren(); pins = [];
    list.forEach(({ mine, real, here }, i) => {
      if (here) { const g = el('g', {}, $('pins')); el('circle', { r: 7, class: 'here' }, g); pins.push({ g, at: here }); }
      if (mine && real) pins.push({ line: el('line', {}, $('pins')), from: mine, to: real });
      for (const [at, cls] of [[mine, 'mine'], [real, 'real']]) if (at) {
        const g = el('g', {}, $('pins')); el('path', { class: cls, d: 'M0 0C-3-9-13-15-13-26a13 13 0 0 1 26 0C13-15 3-9 0 0z' }, g);
        if (numbered) el('text', { y: -20.5 }, g).textContent = i + 1; else el('circle', { cy: -26, r: 4.5, fill: cls === 'mine' ? '#14282d' : '#fff' }, g);
        pins.push({ g, at });
      }
    });
    placePins();
  }
  function placePins() {
    const X = p => view.x + p[0] * view.k, Y = p => view.y + p[1] * view.k;
    for (const p of pins) if (p.g) p.g.setAttribute('transform', `translate(${X(p.at)} ${Y(p.at)})`);
      else for (const [a, v] of [['x1', X(p.from)], ['y1', Y(p.from)], ['x2', X(p.to)], ['y2', Y(p.to)]]) p.line.setAttribute(a, v);
  }
  $('guessrGo').onclick = startGuessr;
  $('guessrNames').onchange = e => { saved.unnamed = e.target.value === 'off'; persist(); openGuessr(); };
  $('guessrMap').onchange = e => { chooseMap(e.target.value); openGuessr(); };
  $('guessReset').onclick = () => loadPhoto(guessr.queue[guessr.done.length]);
  $('guessFlip').onclick = () => flip('photo');
  $('guessQuit').onclick = openGuessr;
  $('guessNext').onclick = () => {
    if (document.body.dataset.screen === 'photo') flip('pin');
    else if (!guessr.held) lockIn();
    else if (guessr.done.length < PHOTOS) showPhoto();
    else endGuessr();
  };

  /* ---------- head to head ---------- */
  // Two mountains that are close in one figure: click the one with more of it. The third miss ends the round.
  // stats.js, from tools/stats.py, has the figures that aren't on the maps, and says where they come from.
  const WITHIN = .15, APART = .02; // how far below the higher figure the lower one can be, and must be, so no answer rests on rounding
  const steepestOf = m => m.trails.filter(t => t.name && t.steep && (!t.glade || t.slide) && t.parts.some(p => p.pts.length > 1)).reduce((a, t) => t.steep > a.steep ? t : a, { steep: 0 });
  const countNames = list => new Set(list.map(t => t.name)).size, unit = word => n => `${comma(n)} ${word}`;
  // of: the figure, from the map m and its row s in stats.js. more: what it belongs to, shown with the answer. within: where few mountains are close. apart: where sources differ
  const FIGURES = [
    { ask: 'Which has more skiable acres?', of: (m, s) => s.acres, say: unit('acres'), within: .2, note: 'Skiable acres are as published. Resorts don\u2019t all count the woods between trails the same way.' },
    { ask: 'Which gets more snow a year?', of: (m, s) => s.snow, say: unit('inches'), within: .3, apart: .1, note: 'This is the average yearly snowfall, as published. Resorts measure it in different places and over different years, so it\u2019s a rough figure.' },
    { ask: 'Which has the higher summit?', of: (m, s) => s.top, say: unit('ft'), note: 'This is the highest point of any trail on our map, measured by laser. A peak you can\u2019t ski from doesn\u2019t count.' },
    { ask: 'Which has the bigger vertical drop?', of: (m, s) => s.top - s.foot, say: unit('ft'), note: 'This is from the highest point of any trail on our map to the lowest, measured by laser, so it can differ from what the resort says.' },
    { ask: 'Which has more lifts?', of: m => new Set(m.lifts.map((l, i) => l.name?.replace(STAGE, '') ?? i)).size, say: unit('lifts'), within: .2, note: 'These are the lifts on our map. Beginner carpets aren\u2019t counted.' },
    { ask: 'Which has more trails?', of: m => countNames(m.trails.filter(t => t.name)), say: unit('trails'), note: 'These are the named trails and glades on our map. Upper and Lower count separately, so a resort may give another number.' },
    { ask: 'Which has more black diamond trails?', of: m => countNames(m.trails.filter(t => t.name && ['hard', 'expert', 'triple'].includes(t.level))), say: unit('trails'), note: 'These are the named trails and glades on our map with one diamond or more.' },
    { ask: 'Which one\u2019s steepest trail is steeper?', of: m => steepestOf(m).steep, say: n => `${n.toFixed(1)}\u00b0`, more: m => steepestOf(m).name, note: 'A trail\u2019s angle is that of its steepest 50 meters. Glades are left out.' },
    { ask: 'Which one\u2019s longest trail is longer?', of: (m, s) => s.long?.[1], say: n => `${(n / 5280).toFixed(2)} mi`, more: (m, s) => s.long[0], note: 'This is one trail by itself, under one name. Resorts often add several together for their longest run.' },
  ].map(f => ({ ...f, on: new Map(maps.map(m => [m, f.of(m, window.MOUNTAIN_STATS?.[m.id] || {})]).filter(([, n]) => n)) }));
  const PAIRS = FIGURES.flatMap(f => [...f.on].flatMap(([a, x], i, all) => all.slice(i + 1).map(([b, y]) => ({ f, sides: [a, b], short: 1 - Math.min(x, y) / Math.max(x, y) }))))
    .filter(({ f, short }) => short >= (f.apart || APART) && short <= (f.within || WITHIN));
  function openVersus() { versus = { used: versus?.used || new Set(), now: versus?.now, right: 0, wrong: 0, picked: null }; askVersus(); screen('versus'); }
  function askVersus() {
    const { used, now } = versus;
    if (used.size === PAIRS.length) used.clear();
    const left = PAIRS.filter(p => !used.has(p)), fresh = left.filter(p => p.f !== now?.f && !p.sides.some(m => now?.sides.includes(m))); // something new each time
    const pool = fresh.length ? fresh : left, kinds = [...new Set(pool.map(p => p.f))], f = shuffle(kinds)[0]; // every figure as often, however many pairs it has
    const pair = shuffle(pool.filter(p => p.f === f))[0];
    used.add(pair); versus.now = { f, sides: shuffle([...pair.sides]) }; versus.picked = null;
    $('versusSides').replaceChildren(...versus.now.sides.map(m => {
      const side = document.createElement('button'); side.type = 'button'; side.className = 'side';
      side.innerHTML = `${portrait(m)}<span class="words"><b>${m.name}</b><small>${m.place}</small><span class="value"></span></span>`;
      side.onclick = () => pickSide(m); return side;
    }));
    showVersus();
  }
  function portrait(m) { // the map, small, with its runs drawn on. A tall one is shown whole, or it would lose its summit
    const ink = { easy: '--easy', mid: '--mid', mid2: '--mid', hard: '--hard', expert: '--hard', triple: '--hard', park: '--park' }, runs = {};
    for (const t of m.trails) for (const p of t.parts) if (!p.area && p.pts.length > 1) (runs[p.level || t.level] ||= []).push(path(p.pts));
    const [x, y, w, h] = m.inset?.box || [];
    return `<svg viewBox="0 0 ${m.width} ${m.height}" preserveAspectRatio="xMidYMid ${m.height > m.width * .8 ? 'meet' : 'slice'}" aria-hidden="true"><image href="${m.image}" width="${m.width}" height="${m.height}"/>`
      + (m.inset ? `<rect x="${x - 8}" y="${y - 8}" width="${w + 16}" height="${h + 16}" fill="#fff"/><image href="${m.inset.image}" x="${x}" y="${y}" width="${w}" height="${h}"/>` : '')
      + Object.entries(runs).map(([level, d]) => `<path d="${d.join('')}" style="stroke:${ink[level] ? `var(${ink[level]})` : '#66757b'}"/>`).join('') + '</svg>';
  }
  function pickSide(m) {
    if (versus.picked) return;
    const { f, sides } = versus.now; versus.picked = m;
    if (sides.every(o => f.on.get(m) >= f.on.get(o))) versus.right++; else versus.wrong++;
    versus.record = versus.right > (saved.versus || 0);
    if (versus.record) { saved.versus = versus.right; persist(); }
    showVersus(); $('versusNext').focus();
  }
  function showVersus() {
    const { now: { f, sides }, picked, right, wrong, record } = versus, left = TRIES - wrong, best = sides.reduce((a, b) => f.on.get(b) > f.on.get(a) ? b : a);
    $('versusAsk').textContent = f.ask;
    [...$('versusSides').children].forEach((side, i) => {
      const m = sides[i]; side.setAttribute('aria-disabled', !!picked);
      if (!picked) return;
      side.classList.toggle('right', m === best); side.classList.toggle('wrong', m === picked && m !== best);
      const value = side.querySelector('.value'); value.textContent = f.say(f.on.get(m));
      if (f.more) { const what = document.createElement('small'); what.textContent = f.more(m, window.MOUNTAIN_STATS?.[m.id]); value.append(what); }
    });
    const tally = `${right} right, ${left} ${left === 1 ? 'miss' : 'misses'} left`;
    $('versusStatus').textContent = !picked ? tally : `${picked === best ? 'Yes' : 'No'}, it\u2019s ${best.name}. `
      + (left ? `${tally}.` : `That\u2019s three misses. You got ${right} right${record || right && right === saved.versus ? ', your best yet!' : `. Your best is ${saved.versus || 0}.`}`);
    $('versusNext').hidden = !picked; $('versusNext').textContent = left ? 'Next' : 'Play again';
    $('versusNote').textContent = f.note;
  }
  $('versusNext').onclick = () => { if (versus.wrong < TRIES) askVersus(); else openVersus(); $('versusSides').firstChild.focus({ preventScroll: true }); };

  /* ---------- leaderboard ---------- */
  function board(fresh) {
    const o = options(), lifts = mode === 'lifts', rows = saved.scores[boardKey()] || [];
    const best = o.len === 'famous' ? famous() : [], shown = new Set(best.flatMap(t => t.of));
    trails.forEach(t => t.g.classList.toggle('off', t.glade && !(best.length ? shown.has(t) : o.glades)));
    paintNames(); // the regions to mark may have changed
    $('gladesField').hidden = lifts || best.length > 0 || !trails.some(t => t.name && t.glade); // a famous round has its own list
    $('study').textContent = best.length ? 'Show famous names' : 'Show all names';
    $('allLabel').textContent = `All ${pool().length}`;
    $('boardName').textContent = lifts ? `${trails.length} lifts, ${map.name}` : `${best.length ? `${best.length} famous` : o.len} trails${o.glades && !best.length ? ` with ${map.extras || 'glades'}` : ''}, ${map.name}`;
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

  /* ---------- the home screen ---------- */
  // To add a game, add it here. Its id is also its address, like #daily, so links and the Back button work.
  // note: a short line that can change, open: shows the game, art: what's drawn on its card, 320 by 150
  const RIDGE = 'M0 150V96L46 70l34 18 52-50 30 24 26-34 62 60 34-20 36 30v56z', SNOW = 'M132 38l30 24 26-34 24 23-14 10-12-9-18 24-14-14-18 12-14-10-14 6z';
  const scene = (sky, hill, more) => `<rect width="320" height="150" fill="${sky}"/><path d="${RIDGE}" fill="${hill}"/><path d="${SNOW}" fill="#f6fafc"/>${more}`;
  const run = (color, d) => `<g fill="none" stroke-linecap="round"><path d="${d}" stroke="#fff" stroke-width="9"/><path d="${d}" stroke="${color}" stroke-width="4.5"/></g>`;
  const GAMES = [
    { id: 'daily', name: 'Mountain of the day', about: 'One map with no names on it. Work out which mountain it is in three guesses, with a hint after each miss. There\u2019s a new one every day.',
      note: () => dailyNote('daily'), open: () => openDaily('daily'),
      art: scene('#8fb9d6', '#17343a', '<text x="160" y="132" text-anchor="middle" font-size="76" font-weight="700" fill="#ffd34d">?</text>') },
    ...(key() && mysteries.length ? [{ id: 'mystery', name: 'Mystery mountain', about: 'You\u2019re dropped on a ski run in Street View. Look around and work out which mountain you\u2019re on in three guesses, with a hint after each miss. A new one every day.',
      note: () => dailyNote('mystery'), open: () => openDaily('mystery'),
      art: scene('#9fc3dc', '#28505a', '<path d="M160 142c-6-19-29-33-29-57a29 29 0 0 1 58 0c0 24-23 38-29 57z" fill="#ffd34d" stroke="#fff" stroke-width="4"/><text x="160" y="101" text-anchor="middle" font-size="44" font-weight="700" fill="#14282d">?</text>') }] : []),
    { id: 'trails', name: 'Name the trails', about: 'Pick a mountain, then put each name back on its trail as fast as you can.',
      note: () => `${maps.length} mountains`, open: menu,
      art: scene('#b7d2e3', '#3f6b57', run('#1f8f45', 'M186 34C214 62 250 74 238 98S262 130 292 142') + run('#1b67c9', 'M184 36C186 66 158 78 170 102S190 130 180 144') + run('#15191b', 'M134 44C122 70 130 86 104 104S84 128 60 142')) },
    { id: 'lifts', name: 'Name the lifts', about: 'Match every chairlift, gondola and tram to its name, and get a fun fact about each one.',
      note: () => `${maps.reduce((n, m) => n + liftsOf(m).length, 0)} lifts`, open: menu,
      art: scene('#c9dbe6', '#2c5560', '<path d="M0 118L320 14" stroke="#14282d" stroke-width="3"/><path d="M160 66v26" stroke="#14282d" stroke-width="4"/><rect x="126" y="90" width="68" height="48" rx="11" fill="#b3261e"/><path d="M134 98h25v18h-25zM161 98h25v18h-25z" fill="#f6fafc"/>') },
    { id: 'versus', name: 'Head to head', about: 'Two mountains, one question: which has more snow, more lifts, a steeper trail? The answers are always close. Three misses and the round is over.',
      note: () => saved.versus ? `Your best: ${saved.versus} right` : `${maps.length} mountains`, open: openVersus,
      art: '<rect width="320" height="150" fill="#b7d2e3"/><path d="M0 150V112L74 34l86 92v24z" fill="#17343a"/><path d="M74 34l30 32-16 8-14-11-13 13-17-10z" fill="#f6fafc"/><path d="M160 150v-20l88-104 72 82v42z" fill="#3f6b57"/><path d="M248 26l29 33-15 9-14-12-15 14-15-10z" fill="#f6fafc"/>'
        + '<circle cx="160" cy="84" r="30" fill="#d6402b" stroke="#fff" stroke-width="4"/><text x="160" y="95" text-anchor="middle" font-size="31" font-weight="700" fill="#fff">vs</text>' },
    { id: 'steepest', name: 'Steepest trails', about: 'Find the ten steepest trails on a mountain. Three wrong guesses and the round is over.',
      note: () => `${maps.length} mountains`, open: openSteep,
      art: '<rect width="320" height="150" fill="#dbe7ee"/><path d="M0 150V22l54 4 150 112 116 4v8z" fill="#234a51"/><path d="M0 22l54 4 150 112 116 4v-10l-112-4L58 14 0 10z" fill="#fff"/>'
        + '<path d="M112 138h92M146 138a58 58 0 0 1 11.6-34.7" fill="none" stroke="#ffd34d" stroke-width="4" stroke-linecap="round"/><text x="92" y="136" text-anchor="middle" font-size="30" font-weight="700" fill="#ffd34d">37\u00b0</text>' },
    { id: 'profiles', name: 'Trail profiles', about: 'Click any run to see how it drops from top to bottom, how steep it gets, and where.',
      note: () => `${maps.length} mountains`, open: openProfile,
      art: '<rect width="320" height="150" fill="#dbe7ee"/><g stroke="#b9cbd5"><path d="M0 40H320M0 75H320M0 110H320"/></g><path d="M0 150V24C40 30 58 40 84 48L132 98C168 112 196 106 226 118S290 132 320 134V150Z" fill="#9dbac9"/>'
        + '<path d="M0 24C40 30 58 40 84 48L132 98C168 112 196 106 226 118S290 132 320 134" fill="none" stroke="#17343a" stroke-width="5"/><path d="M84 48L132 98" stroke="#d6402b" stroke-width="7" stroke-linecap="round"/><circle cx="108" cy="73" r="9" fill="#ffd34d" stroke="#17343a" stroke-width="3"/>' },
    { id: 'guessr', name: 'Ski-o-Guessr', about: 'You\u2019re dropped somewhere on the slopes in Street View. Look around, then mark the spot on the map. Closer is better.',
      note: () => `${guessable.length} mountains`, open: openGuessr,
      art: scene('#a9cbe0', '#2f5d50', '<path d="M160 134c-5-16-24-27-24-47a24 24 0 0 1 48 0c0 20-19 31-24 47z" fill="#d6402b" stroke="#fff" stroke-width="4"/><circle cx="160" cy="87" r="9" fill="#fff"/>') },
  ];
  function showGames() {
    $('games').innerHTML = GAMES.map(g => `<a class="game" href="#${g.id}"><svg viewBox="0 0 320 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${g.art}</svg>
      <div><h2>${g.name}</h2><p>${g.about}</p><span class="note">${g.note()}</span></div></a>`).join('');
  }
  function go() { // to the game in the address, or home
    const next = GAMES.find(g => `#${g.id}` === location.hash);
    if (study) clearNames();
    if (steep) closeSteep();
    if (guessr) closeGuessr();
    if (profile) closeProfile();
    versus = null;
    leave();
    if (daily) { closeDaily(); daily = null; loadMap(maps.find(m => m.id === $('mapSelect').value)); }
    setMode(next?.id === 'lifts' ? 'lifts' : 'trails');
    if (next) next.open(); else { showGames(); screen('home'); }
    document.title = next ? `${next.name} \u00b7 Name That Trail` : 'Name That Trail';
  }
  addEventListener('hashchange', go);

  /* ---------- wiring ---------- */
  $('start').onclick = $('again').onclick = start;
  $('study').onclick = showNames;
  $('toMenu').onclick = $('quit').onclick = menu;
  $('skip').onclick = () => { penalise(SKIP); giveUp(); };
  $('lengths').onchange = $('glades').onchange = () => board();
  $('mapSelect').items = $('steepMap').items = $('profileMap').items = inOrder(maps);
  $('guessrMap').items = inOrder(guessable, coverage); $('guessrMap').badge = badge; // the most Street View first
  $('mapSelect').hidden = maps.length < 2;
  function chooseMap(id) { saved.map = $('mapSelect').value = id; persist(); loadMap(maps.find(m => m.id === id)); board(); }
  $('mapSelect').onchange = e => chooseMap(e.target.value);
  let wide = innerWidth;
  addEventListener('resize', () => {
    const keyboard = innerWidth === wide && document.activeElement.matches('[role=combobox]'); // a phone's, opening: keep the zoom
    wide = innerWidth;
    if (keyboard) draw(); else fit();
    if (profile) showProfile();
    underBar();
  });
  loadMap(maps.find(m => m.id === saved.map) || maps[0]);
  $('mapSelect').value = map.id; board(); go();
})();
