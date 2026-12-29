// Fold the ancestor tree: lay out the boxes of the open branches and draw the links between them.
// Data comes from arbre.py: TREE = {units, w, col, gap, top, open, colour, dash}.
(() => {
  const { units, w, col, gap, top, open, colour, dash } = TREE;
  const svg = document.querySelector('.tree svg');
  const links = svg.querySelector('.links');
  const buttons = svg.querySelector('.buttons');
  const panel = document.getElementById('panel');
  const boxes = [...svg.querySelectorAll('.box')];
  const isOpen = units.map(u => u.depth < open);
  const child = [], unitOf = [];  // the unit below each unit, and the unit of each box
  units.forEach((u, n) => {
    u.parents.forEach(([p]) => { child[p] = n; });
    u.boxes.forEach(b => { unitOf[b] = n; });
  });
  let start = 0, saved = null;  // the unit the tree is drawn from, and the folding of the full tree
  const NS = 'http://www.w3.org/2000/svg';
  const height = b => +boxes[b].dataset.h;
  const tall = u => u.boxes.reduce((sum, b) => sum + height(b), 0) + gap * (u.boxes.length - 1);

  const add = (parent, tag, attrs) => {
    const node = parent.appendChild(document.createElementNS(NS, tag));
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    return node;
  };

  const wire = (x1, y1, x2, y2, mx, level) => add(links, 'path', {
    d: `M${x1} ${y1}H${mx}V${y2}H${x2}`, fill: 'none', stroke: colour[level], 'stroke-width': 1.6, 'stroke-dasharray': dash[level],
  });

  // Where each visible unit goes, starting at y: fills spots, returns the centre and bottom of the branch.
  function measure(n, y, spots) {
    const u = units[n], h = tall(u);
    if (!isOpen[n] || !u.parents.length) {
      spots.set(n, y);
      return { centre: y + h / 2, bottom: y + h };
    }
    const found = new Map();
    let bottom = y - gap, sum = 0;
    for (const [p] of u.parents) {
      const r = measure(p, bottom + gap, found);
      sum += r.centre;
      bottom = r.bottom;
    }
    const centre = sum / u.parents.length;
    if (centre - h / 2 < y - 0.5) return measure(n, y + y - (centre - h / 2), spots);  // taller than its parents
    found.forEach((v, k) => spots.set(k, v));
    spots.set(n, centre - h / 2);
    return { centre, bottom: Math.max(bottom, centre + h / 2) };
  }

  function button(x, y, label, width, title, n) {
    const g = add(buttons, 'g', { class: 'fold', tabindex: 0, role: 'button', 'data-unit': n, 'aria-label': title });
    add(g, 'title', {}).textContent = title;
    add(g, 'rect', { x, y: y - 10, width, height: 20, rx: 10 });
    add(g, 'text', { x: x + width / 2, y: y + 4, 'text-anchor': 'middle', 'font-size': 11.5 }).textContent = label;
  }

  function draw() {
    const spots = new Map();
    const { bottom } = measure(start, top, spots);
    links.textContent = buttons.textContent = '';
    boxes.forEach(b => b.setAttribute('display', 'none'));
    let right = 0;
    spots.forEach((y, n) => {
      const u = units[n], x = 20 + (u.depth - units[start].depth) * col, mid = y + tall(u) / 2, elbow = x + w + (col - w) / 2;
      let at = y;
      for (const b of u.boxes) {
        boxes[b].removeAttribute('display');
        boxes[b].setAttribute('transform', `translate(${x} ${at})`);
        at += height(b) + gap;
      }
      right = Math.max(right, x + w);
      if (!u.parents.length) return;
      if (!isOpen[n]) {
        const label = `+ ${u.behind} ancêtre${u.behind > 1 ? 's' : ''}`;
        button(x + w + 8, mid, label, 104, `Déplier : ${label}`, n);
        right = Math.max(right, x + w + 112);
        return;
      }
      let from = y;
      for (const b of u.boxes) {
        wire(x + w, from + height(b) / 2, elbow, mid, elbow, u.stubs[u.boxes.indexOf(b)]);
        from += height(b) + gap;
      }
      for (const [p, level] of u.parents) wire(elbow, mid, x + col, spots.get(p) + tall(units[p]) / 2, elbow, level);
      button(elbow - 10, mid, '−', 20, 'Replier cette branche', n);
    });
    const width = right + 20, total = bottom + 24;
    svg.setAttribute('width', width);
    svg.setAttribute('height', total);
    svg.setAttribute('viewBox', `0 0 ${width} ${total}`);
  }

  // Redraw, then scroll so that the box the reader acted on has not moved on screen.
  function toggle(n) {
    const box = boxes[units[n].boxes[0]], frame = svg.parentElement;
    const before = box.getBoundingClientRect();
    isOpen[n] = !isOpen[n];
    draw();
    const after = box.getBoundingClientRect();
    frame.scrollLeft += after.left - before.left;
    window.scrollBy(0, after.top - before.top);
    buttons.querySelector(`[data-unit="${n}"]`)?.focus({ preventScroll: true });
  }

  const within = n => n === start || (n > start && within(child[n]));

  function centre(box) {
    box.scrollIntoView({ block: 'center', inline: 'center' });
  }

  function all(value) {
    units.forEach((u, n) => { if (within(n)) isOpen[n] = value(u); });
    draw();
    svg.parentElement.scrollLeft = 0;
    boxes[units[start].boxes[0]].scrollIntoView({ block: 'center', inline: 'nearest' });
  }

  const nameOf = box => document.getElementById(box.dataset.info).content.querySelector('h4').textContent;

  // Draw the tree from unit n only, or the full tree again when n is 0.
  function focus(n) {
    if (start === 0) saved = [...isOpen];
    start = n;
    if (n === 0) saved.forEach((value, k) => { isOpen[k] = value; });
    else units.forEach((u, k) => { if (within(k)) isOpen[k] = u.depth - units[n].depth < open; });
    const bar = document.getElementById('focused');
    bar.hidden = n === 0;
    if (n) bar.querySelector('strong').textContent = `Les ancêtres de ${nameOf(boxes[units[n].boxes[0]])}`;
    hide();
    all(u => isOpen[units.indexOf(u)]);
  }

  // Open the branches that lead to a box, then bring it on screen with its details.
  function reveal(box) {
    const target = unitOf[boxes.indexOf(box)];
    if (!within(target)) focus(0);
    for (let n = target; n !== start;) { n = child[n]; isOpen[n] = true; }
    draw();
    centre(box);
    show(box);
  }

  function show(box) {
    boxes.forEach(b => b.classList.toggle('chosen', b === box));
    panel.querySelector('div').replaceChildren(document.getElementById(box.dataset.info).content.cloneNode(true));
    const n = unitOf[boxes.indexOf(box)];
    if (n !== start && units[n].parents.length) {
      const see = document.createElement('button');
      see.type = 'button';
      see.textContent = 'Voir ses ancêtres';
      see.addEventListener('click', () => focus(n));
      panel.querySelector('div').append(see);
    }
    panel.hidden = false;
  }

  function hide() {
    panel.hidden = true;
    boxes.forEach(b => b.classList.remove('chosen'));
  }

  function act(target) {
    const fold = target.closest('.fold'), box = target.closest('.box');
    if (fold) toggle(+fold.dataset.unit);
    else if (box) show(box);
  }

  svg.addEventListener('click', e => act(e.target));
  svg.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(e.target); }
  });
  document.getElementById('unfold').addEventListener('click', () => all(() => true));
  document.getElementById('fold').addEventListener('click', () => all(u => u.depth - units[start].depth < open));
  document.getElementById('back').addEventListener('click', () => focus(0));
  panel.querySelector(':scope > button').addEventListener('click', hide);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
  const plain = s => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  const input = document.getElementById('search'), found = document.getElementById('found');
  const people = [...new Map(boxes.map(b => [b.dataset.person, b])).values()].map(box => {
    const years = box.querySelectorAll(':scope > text')[1].textContent;
    return { box, key: plain(nameOf(box)), label: years ? `${nameOf(box)} · ${years}` : nameOf(box) };
  });

  function search() {
    const words = plain(input.value).split(/\s+/).filter(Boolean);
    const hits = words.length ? people.filter(p => words.every(w => p.key.includes(w))) : [];
    found.replaceChildren(...hits.slice(0, 30).map(p => {
      const item = document.createElement('li'), pick = item.appendChild(document.createElement('button'));
      pick.type = 'button';
      pick.textContent = p.label;
      pick.addEventListener('click', () => { found.hidden = true; reveal(p.box); });
      return item;
    }));
    const note = hits.length > 30 ? `et ${hits.length - 30} autres : précise le nom` : hits.length ? '' : 'Personne de ce nom dans l’arbre';
    if (note) Object.assign(found.appendChild(document.createElement('li')), { className: 'none', textContent: note });
    found.hidden = !words.length;
  }

  input.addEventListener('input', search);
  input.addEventListener('focus', search);
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter') found.querySelector('button')?.click();
    if (e.key === 'Escape') found.hidden = true;
  });
  document.addEventListener('click', e => { if (!e.target.closest('.search')) found.hidden = true; });
  draw();
})();
