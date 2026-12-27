// Run in the game's page (a browser JavaScript tool, or the console). Plays a full round on every mountain by
// clicking the middle of each trail, with glades on and off, then the famous ones. Open #lifts first to play
// the lifts instead. Returns {mountain: {placed, missed}}. Saves no scores.
(() => {
  const $ = id => document.getElementById(id), map = $('map'), result = {}, lifts = !$('liftRules').hidden, chosen = $('mapSelect').value;
  map.setPointerCapture = () => {}; // made-up pointer events can't be captured
  const media = window.matchMedia; window.matchMedia = q => /reduced-motion/.test(q) ? { matches: true } : media.call(window, q); // an inset opens at once
  try {
    for (const m of TRAIL_MAPS) {
      $('mapSelect').value = m.id;
      $('mapSelect').dispatchEvent(new Event('change'));
      const list = Object.keys(window.FAMOUS_TRAILS?.[m.id] || {}), read = () => { if (!$('fact').hidden) $('factNext').click(); },  base = t => list.includes(t.name) ? t.name : t.name?.replace(/^(Upper|Middle|Lower) /, '');
      const piece = l => l.name?.replace(/ (Upper|Lower|Stage \d)$/, '').replace(/'/g, '\u2019');
      const rounds = lifts ? [' lifts'] : [...(m.trails.some(t => t.name && t.glade) ? [' with glades'] : []), '', ...(list.length ? [' famous'] : [])];
      for (const round of rounds) {
        const famous = round === ' famous';
        $('glades').checked = round === ' with glades';
        document.querySelector(`[name=len][value=${famous ? 'famous' : 'all'}]`).checked = true;
        $('lengths').onchange();
        $('start').click();
        const missed = [];
        let asked = 0;
        while (document.body.dataset.screen === 'play' && asked++ < 500) {
          const name = $('target').textContent, before = $('progress').textContent;
          const pts = lifts ? m.lifts.find(l => piece(l) === name).pts : (p => p.area ? [p.spot] : p.pts)(m.trails.findLast(t => (famous ? base(t) : t.name) === name).parts.reduce((a, b) => (a.area === b.area ? b.pts.length > a.pts.length : a.area) ? b : a)); // a line before a region, which is clicked at its symbol
          const [x, y] = pts[pts.length >> 1];
          const click = () => {
            const at = $('world').getCTM();
            for (const type of ['pointerdown', 'pointerup'])
              map.dispatchEvent(new PointerEvent(type, { pointerId: 1, pointerType: 'mouse', button: 0, bubbles: true,
                clientX: x * at.a + at.e, clientY: y * at.d + at.f }));
            return $('world').getCTM().a !== at.a;
          };
          if (click()) click(); // the first one opened the inset
          read();
          if (document.body.dataset.screen === 'play' && $('progress').textContent === before) {
            missed.push(name);
            $('skip').click(); read();
          }
        }
        result[m.id + round] = { placed: asked - missed.length, missed };
        if (lifts) result[m.id + round].unknown = m.lifts.filter(l => l.name && !window.LIFTS[m.id]?.[piece(l)]).map(l => l.name)
          .concat(Object.keys(window.LIFTS[m.id] || {}).filter(n => !m.lifts.some(l => piece(l) === n))); // on the map or in lifts.js, but not both
        if (famous) result[m.id + round].unknown = list.filter(n => !m.trails.some(t => base(t) === n)); // not on the map
        $('toMenu').click();
      }
    }
  } finally {
    delete map.setPointerCapture; window.matchMedia = media;
    $('mapSelect').value = chosen; // back to the mountain that was selected
    $('mapSelect').dispatchEvent(new Event('change'));
  }
  return JSON.stringify(result);
})();
