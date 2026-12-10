// 課程網站的小功能（沒有 JavaScript 時，網頁一樣能用）：
// 1. 課頁：點章節或「從影片看這一題」，讓上面的播放器停在那一秒，由觀眾自己按播放（沒有 JavaScript 時直接開 YouTube 的那一秒）。
//    一課分幾支的課（2-7 起）：連結帶 data-v／data-pn，播放器先換到那一支再停在那一秒。
//    不加 autoplay：YouTube 說明「Embedded videos that are autoplayed don't increment video views.」
//    （https://support.google.com/youtube/answer/171780）。網址帶 #t=秒數 的情況寫在課頁播放器正下方（build.py 的 CUE_FROM_HASH）。
// 2. 「看完了」打勾：只記在這台裝置的這個瀏覽器（localStorage），讀不到就整個不顯示。
// 3. 技能樹頁（/tree/）：照網址 # 後面（check.py tree 印的）和「看完了」打勾，把葉子畫上去（在檔案最後）。
(function () {
  'use strict';

  function stamp(t) {
    var h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = t % 60;
    return (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-t]') : null;
    if (!a || ev.button !== 0 || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey) return;
    var f = document.getElementById('player');
    if (!f) return;
    ev.preventDefault();
    var t = parseInt(a.getAttribute('data-t'), 10) || 0;
    // 一課分幾支（2-7 起）：章節和「從第 N 支看這一題」帶 data-v（那一支的影片 ID）、data-pn（第幾支），播放器先換到那一支
    var vid = a.getAttribute('data-v'), pn = a.getAttribute('data-pn');
    if (vid) f.setAttribute('data-src', 'https://www.youtube-nocookie.com/embed/' + vid);
    f.src = f.getAttribute('data-src') + '?start=' + t + '&rel=0';
    var note = document.getElementById('cue-note');
    if (note) note.textContent = '播放器停在' + (pn ? '第 ' + pn + ' 支的 ' : ' ') + stamp(t) + '，按播放鍵開始看。';
    var r = f.getBoundingClientRect();
    if (r.top < 0 || r.bottom > window.innerHeight) f.scrollIntoView({block: 'start'});
    // 用鍵盤按的（click 的 detail 是 0）：焦點移到播放器，下一個 Tab 就是播放鍵
    if (ev.detail === 0) f.focus({preventScroll: true});
  });

  var KEY = 'plusform-course:done';
  var store = null;
  try {
    store = window.localStorage;
    store.setItem(KEY + ':t', '1');
    store.removeItem(KEY + ':t');
  } catch (err) {
    store = null;
  }
  if (!store) return;

  function read() {
    try {
      var v = JSON.parse(store.getItem(KEY) || '[]');
      return Array.isArray(v) ? v : [];
    } catch (err) {
      return [];
    }
  }
  function write(list) {
    try { store.setItem(KEY, JSON.stringify(list)); } catch (err) { /* 存不了就算了，畫面照常 */ }
  }

  var boxes = document.querySelectorAll('input[data-done]');
  if (!boxes.length) return;

  function refresh() {
    var done = read();
    var i;
    for (i = 0; i < boxes.length; i++) {
      var id = boxes[i].getAttribute('data-done');
      var on = done.indexOf(id) >= 0;
      boxes[i].checked = on;
      var row = boxes[i].closest('.lesson');
      if (row) row.classList.toggle('done', on);
    }
    // 首頁：每一級看完幾課、總共看完幾課、下一課
    var levels = document.querySelectorAll('.level');
    for (i = 0; i < levels.length; i++) {
      var n = levels[i].querySelectorAll('.lesson.done').length;
      var mine = levels[i].querySelector('.mine');
      if (mine) {
        mine.textContent = n ? '，你看完 ' + n + ' 課' : '';
        mine.hidden = !n;
      }
    }
    var total = document.getElementById('mine-total');
    var rows = document.querySelectorAll('.lesson[data-id]');
    var count = document.querySelectorAll('.lesson.done').length;
    if (total) {
      total.textContent = count ? '你在這個瀏覽器標了 ' + count + ' 課看完了。' : '';
      total.hidden = !count;
    }
    var resume = document.getElementById('resume');
    if (resume) {
      var last = -1;
      for (i = 0; i < rows.length; i++) if (rows[i].classList.contains('done')) last = i;
      var next = null;
      for (i = last + 1; last >= 0 && i < rows.length; i++) {
        if (rows[i].classList.contains('live') && !rows[i].classList.contains('done')) { next = rows[i]; break; }
      }
      resume.textContent = '';
      if (next) {
        var link = document.createElement('a');
        var title = next.querySelector('.body a');
        link.href = next.getAttribute('data-href');
        link.textContent = next.getAttribute('data-id') + ' ' + (title ? title.firstChild.textContent : '');
        resume.appendChild(document.createTextNode('你看完的最後一課是 ' + rows[last].getAttribute('data-id') + '，下一課：'));
        resume.appendChild(link);
      }
      resume.hidden = !next;
    }
  }

  for (var i = 0; i < boxes.length; i++) {
    boxes[i].closest('label').hidden = false;
    boxes[i].addEventListener('change', function () {
      var id = this.getAttribute('data-done');
      var list = read().filter(function (x) { return x !== id; });
      if (this.checked) list.push(id);
      write(list);
      refresh();
    });
  }
  var hints = document.querySelectorAll('.check-hint');
  for (var j = 0; j < hints.length; j++) hints[j].hidden = false;
  refresh();
  // 別的分頁改了（例如在課頁打勾），回到首頁時跟著更新
  window.addEventListener('storage', function (ev) { if (ev.key === KEY) refresh(); });
})();

// 技能樹頁：網址 # 後面是 check.py tree 印的 s=課號.數字,…&d=日期（1＝作業全對、2＝「2 課後」那片葉子、4＝「5 課後」那片，加起來）。
// # 後面的字瀏覽器不會送到網站；讀到了就記在這個瀏覽器（localStorage），之後直接打開 /tree/ 也看得到。沒有動畫。
(function () {
  'use strict';
  var svg = document.getElementById('tree');
  if (!svg) return;
  var TREE = 'plusform-course:tree', DONE = 'plusform-course:done';
  var store = null;
  try {
    store = window.localStorage;
    store.setItem(TREE + ':t', '1');
    store.removeItem(TREE + ':t');
  } catch (err) {
    store = null;
  }

  function parse(hash) {
    var m = /(?:^#|&)s=([^&]*)/.exec(hash || '');
    if (!m) return null;
    var d = /&d=(\d{4}-\d{2}-\d{2})/.exec(hash);
    var s = {}, parts = decodeURIComponent(m[1]).split(','), i, kv;
    for (i = 0; i < parts.length; i++) {
      kv = /^(\d+-[0-9A-Za-z]+)\.([0-7])$/.exec(parts[i]);
      if (kv) s[kv[1]] = +kv[2];
    }
    return {s: s, d: d ? d[1] : ''};
  }
  function readJSON(key, fallback) {
    if (!store) return fallback;
    try {
      var v = JSON.parse(store.getItem(key) || 'null');
      return v === null ? fallback : v;
    } catch (err) {
      return fallback;
    }
  }

  var data = parse(location.hash);
  if (data && store) {
    try { store.setItem(TREE, JSON.stringify(data)); } catch (err) { /* 存不了就只畫這一次 */ }
  }
  if (!data) {
    var saved = readJSON(TREE, null);
    if (saved && saved.s && typeof saved.s === 'object') data = saved;
  }
  var done = readJSON(DONE, []);
  if (!Array.isArray(done)) done = [];

  var rows = {}, lis = document.querySelectorAll('.tree-list li[data-id]'), i;
  for (i = 0; i < lis.length; i++) rows[lis[i].getAttribute('data-id')] = lis[i];
  var nodes = svg.querySelectorAll('.node[data-id]'), leaves = 0, passed = 0, seen = 0;
  var lvLeaves = {}, lvTotal = {};
  for (i = 0; i < nodes.length; i++) {
    var id = nodes[i].getAttribute('data-id'), lv = nodes[i].getAttribute('data-lv');
    var v = data && data.s[id] ? data.s[id] : 0;
    var isSeen = done.indexOf(id) >= 0;
    var n = (v & 2 ? 1 : 0) + (v & 4 ? 1 : 0);
    nodes[i].classList.toggle('pass', !!(v & 1) || n > 0);
    nodes[i].classList.toggle('l2', !!(v & 2));
    nodes[i].classList.toggle('l5', !!(v & 4));
    nodes[i].classList.toggle('seen', isSeen);
    leaves += n;
    lvLeaves[lv] = (lvLeaves[lv] || 0) + n;
    lvTotal[lv] = (lvTotal[lv] || 0) + 2;
    if (v & 1) passed += 1;
    if (isSeen) seen += 1;
    var li = rows[id];
    if (li) {
      li.querySelector('.tree-state').textContent =
        n === 2 ? '兩片葉子都長了' : n === 1 ? '長了 1 片葉子' : (v & 1) ? '作業全對，等回顧題' : isSeen ? '看完了' : '';
      li.classList.toggle('grown', n > 0);
    }
  }
  for (var key in lvTotal) {
    var bar = document.querySelector('[data-lv-bar="' + key + '"]');
    var cnt = document.querySelector('[data-lv-cnt="' + key + '"]');
    if (bar) bar.style.width = Math.round(100 * lvLeaves[key] / lvTotal[key]) + '%';
    if (cnt) cnt.textContent = lvLeaves[key] + '／' + lvTotal[key] + ' 片';
  }

  var count = document.getElementById('tree-count'), note = document.getElementById('tree-note');
  if (count) count.textContent = String(leaves);
  var msg = '';
  if (data) {
    var day = data.d ? (+data.d.slice(5, 7)) + '/' + (+data.d.slice(8, 10)) : '';
    msg = (day ? '這是你 ' + day + ' 的樹' : '這是你的樹') + (passed ? '：作業全對 ' + passed + ' 課。' : '。') +
      (leaves ? '' : '第一片葉子，要等作業全對、再上兩課以後，改天答對回顧題。');
  } else if (seen) {
    msg = '你在這個瀏覽器標了 ' + seen + ' 課看完了，小枝上先冒出芽。打下面這行指令，就會畫上你的葉子。';
  }
  if (msg && note) note.textContent = msg;
  var title = document.getElementById('tree-title');
  if (title && (data || seen)) title.textContent = '技能樹：長了 ' + leaves + ' 片葉子。' + msg;

  var forget = document.getElementById('tree-forget');
  if (forget && store && store.getItem(TREE)) {
    forget.parentNode.hidden = false;
    forget.addEventListener('click', function () {
      try { store.removeItem(TREE); } catch (err) { /* 沒存就算了 */ }
      location.replace(location.pathname);
    });
  }
})();
