// Run in the game's page (a browser JavaScript tool, or the console). Plays a full round on every mountain by
// clicking the middle of each trail, with glades on and off. Returns {mountain: {placed, missed}}. Saves no scores.
(() => {
  const $ = id => document.getElementById(id), map = $('map'), result = {}, chosen = $('mapSelect').value;
  map.setPointerCapture = () => {}; // made-up pointer events can't be captured
  try {
    for (const m of TRAIL_MAPS) {
      $('mapSelect').value = m.id;
      $('mapSelect').dispatchEvent(new Event('change'));
      for (const glades of m.trails.some(t => t.name && t.glade) ? [true, false] : [false]) {
        $('glades').checked = glades;
        document.querySelector('[name=len][value=all]').checked = true;
        $('lengths').onchange();
        $('start').click();
        const missed = [];
        let asked = 0;
        while (document.body.dataset.screen === 'play' && asked++ < 500) {
          const name = $('target').textContent, before = $('progress').textContent;
          const pts = m.trails.find(t => t.name === name).parts.reduce((a, b) => (b.pts.length > a.pts.length ? b : a)).pts;
          const [x, y] = pts[pts.length >> 1], at = $('world').getCTM();
          for (const type of ['pointerdown', 'pointerup'])
            map.dispatchEvent(new PointerEvent(type, { pointerId: 1, pointerType: 'mouse', button: 0, bubbles: true,
              clientX: x * at.a + at.e, clientY: y * at.d + at.f }));
          if (document.body.dataset.screen === 'play' && $('progress').textContent === before) {
            missed.push(name);
            $('skip').click();
          }
        }
        result[m.id + (glades ? ' with glades' : '')] = { placed: asked - missed.length, missed };
        $('toMenu').click();
      }
    }
  } finally {
    delete map.setPointerCapture;
    $('mapSelect').value = chosen; // back to the mountain that was selected
    $('mapSelect').dispatchEvent(new Event('change'));
  }
  return JSON.stringify(result);
})();
