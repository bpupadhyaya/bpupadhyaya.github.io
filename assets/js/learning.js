/* Learning apps catalogue on the home page: category chips, search, "Show more". Cards are static HTML (all visible without JS).
   State in the URL: ?learn=<category>&lq=<search>. No dependencies. */
(function () {
  'use strict';
  var grid = document.getElementById('learn-grid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.learn-card'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.learn-filter'));
  var search = document.getElementById('learn-search'), count = document.getElementById('learn-count');
  var more = document.getElementById('learn-more'), empty = document.getElementById('learn-empty');
  var STEP = 24, limit = STEP, cat = '', q = '';
  function norm(t) { return String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\s+/g, ' ').trim(); }
  var idx = cards.map(function (c) {
    var t = c.textContent + ' ' + c.getAttribute('data-cat');
    if (c.querySelector('a[href*="play.google.com"]')) t += ' android';
    t += ' ios iphone ipad';
    return norm(t);
  });
  function render() {
    var words = norm(q).split(' ').filter(Boolean), match = 0, shown = 0;
    cards.forEach(function (c, i) {
      var ok = (!cat || c.getAttribute('data-cat') === cat) && words.every(function (w) { return idx[i].indexOf(w) > -1; });
      if (ok) match++;
      var vis = ok && shown < limit;
      if (vis) shown++;
      c.hidden = !vis;
    });
    chips.forEach(function (b) { b.setAttribute('aria-pressed', String((b.getAttribute('data-cat') || '') === cat)); });
    count.textContent = 'Showing ' + shown + ' of ' + match + ' app' + (match === 1 ? '' : 's') + (cat ? ' in ' + cat : '');
    more.hidden = shown >= match;
    empty.hidden = match !== 0;
    var u = new URL(location.href);
    cat ? u.searchParams.set('learn', cat) : u.searchParams.delete('learn');
    q.trim() ? u.searchParams.set('lq', q.trim()) : u.searchParams.delete('lq');
    history.replaceState(null, '', u.pathname + u.search + u.hash);
  }
  chips.forEach(function (b) { b.addEventListener('click', function () { cat = b.getAttribute('data-cat') || ''; limit = STEP; render(); }); });
  search.addEventListener('input', function () { q = search.value; limit = STEP; render(); });
  more.addEventListener('click', function () { limit += STEP; render(); });
  var p = new URLSearchParams(location.search);
  if (p.get('learn') && chips.some(function (b) { return b.getAttribute('data-cat') === p.get('learn'); })) cat = p.get('learn');
  if (p.get('lq')) { q = p.get('lq'); search.value = q; }
  render();
})();
