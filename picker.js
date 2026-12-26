// Finding a mountain. MountainList is a box to type in with a list under it, and <mountain-picker> is a button that opens
// one in a panel. Give either one mountains with an id, name, place and region, in the order to show them.
(() => {
  const plain = s => s.toLowerCase().replace(/[^a-z0-9]/g, ''); // so "smugglers notch" finds Smugglers' Notch
  const byRegion = list => [...new Set(list.map(m => m.region))].map(r => [r, list.filter(m => m.region === r)]);

  // how well a mountain fits what was typed: 0 its name starts with it, then a later word of its name, its place or its region
  // does, 4 it's only in the middle of its name, which counts when nothing fits better, and 5 not at all
  function fit(m, typed) {
    const starts = s => { const words = s.split(/[\s,-]+/); return words.findIndex((_, i) => plain(words.slice(i).join('')).startsWith(typed)); };
    const name = starts(m.name);
    return name === 0 ? 0 : name > 0 ? 1 : starts(m.place) >= 0 ? 2 : starts(m.region) >= 0 ? 3 : plain(m.name).includes(typed) ? 4 : 5;
  }

  // items() gives the mountains, pick(m) gets the chosen one and row(option, m) can add to its row. popup: the list only shows
  // while you use the box. grid: it can have columns, so the left and right arrows work too.
  class MountainList {
    #found = []; #active = -1;
    constructor(input, list, { items, pick, row, popup, grid }) {
      Object.assign(this, { input, list, items, row, pick });
      for (const [k, v] of Object.entries({ role: 'combobox', 'aria-autocomplete': 'list', 'aria-expanded': !popup, 'aria-controls': list.id, spellcheck: false, autocomplete: 'off' })) input.setAttribute(k, v);
      list.setAttribute('role', 'listbox'); list.setAttribute('aria-label', 'Mountains'); list.classList.add('mountains'); list.hidden = !!popup;
      input.oninput = () => this.show();
      list.onmousedown = e => e.preventDefault(); // keep the cursor in the box
      if (popup) { input.onclick = () => { if (list.hidden) this.show(true); }; input.onblur = () => this.hide(); }
      input.onkeydown = e => {
        const arrow = { ArrowDown: 1, ArrowUp: -1, ...(grid && !input.value && { ArrowRight: 1, ArrowLeft: -1 }) }[e.key];
        if (arrow) {
          e.preventDefault();
          if (list.hidden) this.show(!!MountainList.find(this.items(), input.value));
          this.#move(arrow, e.key === 'ArrowDown' || e.key === 'ArrowUp');
        } else if (e.key === 'Escape' && popup) this.hide();
        else if (e.key === 'Enter' && !list.hidden && this.#active >= 0) { e.preventDefault(); pick(this.#found[this.#active]); }
      };
    }
    static find(items, name) { return items.find(m => plain(m.name) === plain(name)); }
    show(all) { // all: whatever is in the box
      const { input, list } = this, typed = all ? '' : plain(input.value);
      const at = new Map(this.items().map(m => [m, fit(m, typed)])), best = Math.min(...at.values());
      const groups = byRegion([...at.keys()].filter(m => at.get(m) < (best < 4 ? 4 : 5)).sort((a, b) => at.get(a) - at.get(b)));
      this.#found = groups.flatMap(([, ms]) => ms); // in the order they're shown, for the arrow keys
      const box = (cls, role, ...inside) => { const div = document.createElement('div'); div.className = cls; if (role) div.setAttribute('role', role); div.append(...inside); return div; };
      list.replaceChildren(...groups.map(([region, ms]) => {
        const group = box('', 'group', box('region', 'presentation', region), box('rows', 'presentation', ...ms.map(m => {
          const place = document.createElement('small'), option = box('', 'option', m.name, place);
          option.id = `${list.id}-${this.#found.indexOf(m)}`; place.textContent = m.place;
          option.onclick = () => this.pick(m); this.row?.(option, m);
          return option;
        })));
        group.setAttribute('aria-label', region); return group;
      }));
      if (!this.#found.length) list.append(box('nothing', '', 'No mountain by that name here'));
      list.hidden = false; list.scrollTop = 0; input.setAttribute('aria-expanded', 'true');
      this.#highlight(typed && this.#found.length ? 0 : -1);
    }
    hide() { this.list.hidden = true; this.input.setAttribute('aria-expanded', 'false'); this.#highlight(-1); }
    highlight(m) { this.#highlight(this.#found.indexOf(m)); this.#rows()[this.#active]?.scrollIntoView({ block: 'center' }); }
    #rows() { return [...this.list.querySelectorAll('[role=option]')]; }
    #highlight(i) {
      this.#active = i;
      const rows = this.#rows();
      rows.forEach((row, j) => row.setAttribute('aria-selected', j === i));
      if (i < 0) return this.input.removeAttribute('aria-activedescendant');
      this.input.setAttribute('aria-activedescendant', rows[i].id);
      (i ? rows[i] : this.list.querySelector('.region')).scrollIntoView({ block: 'nearest' }); // the first one's region too
    }
    #move(step, vertical) {
      const n = this.#found.length, i = this.#active;
      if (!n) return;
      if (i < 0) return this.#highlight(step > 0 ? 0 : n - 1);
      if (!vertical) return this.#highlight((i + step + n) % n);
      const boxes = this.#rows().map(row => row.getBoundingClientRect()), from = boxes[i]; // the nearest one in the next line, or around from the far end
      const past = boxes.filter(b => step * (b.top - from.top) > 1), lines = (past.length ? past : boxes).map(b => step * b.top), next = Math.min(...lines);
      const line = boxes.filter(b => Math.abs(step * b.top - next) < 1).sort((a, b) => Math.abs(a.left - from.left) - Math.abs(b.left - from.left));
      this.#highlight(boxes.indexOf(line[0]));
    }
  }
  window.MountainList = MountainList;

  // Set items, and badge(m) for a tag of HTML in place of where the mountain is. Like a <select>, it has a value, the
  // mountain's id, and a change event for when someone picks another.
  let count = 0;
  customElements.define('mountain-picker', class extends HTMLElement {
    items = []; badge = null; #value = '';
    connectedCallback() {
      if (this.button) return;
      const id = `mountains-${++count}`;
      this.innerHTML = `<span id="${id}-label">Mountain</span><button type="button" id="${id}-button" aria-labelledby="${id}-label ${id}-button" aria-haspopup="dialog"></button>`;
      this.button = this.lastChild;
      this.dialog = document.createElement('dialog'); this.dialog.className = 'picker'; this.dialog.setAttribute('aria-label', 'Choose a mountain');
      this.dialog.innerHTML = `<div><header><input aria-label="Find a mountain" placeholder="Name or state"><select aria-label="Region"></select><button type="button">Close</button></header><div id="${id}"></div></div>`;
      document.body.append(this.dialog);
      const [input, region, shut, list] = this.dialog.querySelectorAll('input, select, header button, div[id]');
      this.region = region;
      this.list = new MountainList(input, list, {
        grid: true, items: () => this.items.filter(m => !region.value || m.region === region.value),
        row: (option, m) => {
          if (m.id === this.value) option.setAttribute('aria-current', 'true');
          if (this.badge) option.lastChild.outerHTML = this.badge(m);
        },
        pick: m => {
          this.dialog.close();
          if (m.id !== this.value) { this.value = m.id; this.dispatchEvent(new Event('change')); }
        },
      });
      this.button.onclick = () => this.open();
      region.onchange = () => { this.#show(); if (input.autofocus) input.focus(); }; // ready to type or use the arrow keys
      shut.onclick = () => this.dialog.close();
      this.dialog.onclick = e => { if (e.target === this.dialog) this.dialog.close(); }; // outside the panel
      addEventListener('resize', () => { if (this.dialog.open) this.#place(); });
      addEventListener('hashchange', () => this.dialog.close());
      input.autofocus = matchMedia('(pointer: fine)').matches; shut.autofocus = !input.autofocus; // on a phone the keyboard would cover the list
    }
    get value() { return this.#value; }
    set value(id) {
      this.#value = id;
      const m = this.items.find(m => m.id === id), name = document.createElement('span'); name.textContent = m?.name ?? 'Choose a mountain';
      this.button.replaceChildren(name); if (m && this.badge) this.button.insertAdjacentHTML('beforeend', this.badge(m));
    }
    open() {
      const regions = [...new Set(this.items.map(m => m.region))];
      this.region.replaceChildren(new Option('All regions', ''), ...regions.map(r => new Option(r))); this.region.hidden = regions.length < 2;
      this.list.input.value = ''; this.dialog.showModal(); this.#show();
      this.#place();
    }
    #show() { this.list.show(); if (!this.list.input.value) this.list.highlight(this.items.find(m => m.id === this.value)); }
    #place() { // under the button, or as near as fits
      const at = this.button.getBoundingClientRect(), { offsetWidth: w, offsetHeight: h, style } = this.dialog, clamp = (v, room) => `${Math.max(12, Math.min(v, room - 12))}px`;
      style.left = clamp(at.left, innerWidth - w); style.top = clamp(at.bottom + 6, innerHeight - h);
    }
  });
})();
