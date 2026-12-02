// 課程網站的小功能（沒有 JavaScript 時，網頁一樣能用）：
// 1. 課頁：點章節或「從影片看這一題」，讓上面的播放器停在那一秒，由觀眾自己按播放（沒有 JavaScript 時直接開 YouTube 的那一秒）。
//    不加 autoplay：YouTube 說明「Embedded videos that are autoplayed don't increment video views.」
//    （https://support.google.com/youtube/answer/171780）。網址帶 #t=秒數 的情況寫在課頁播放器正下方（build.py 的 CUE_FROM_HASH）。
// 2. 「看完了」打勾：只記在這台裝置的這個瀏覽器（localStorage），讀不到就整個不顯示。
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
    f.src = f.getAttribute('data-src') + '?start=' + t + '&rel=0';
    var note = document.getElementById('cue-note');
    if (note) note.textContent = '播放器停在 ' + stamp(t) + '，按播放鍵開始看。';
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
