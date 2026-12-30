/* 文章右側的導引欄:標出現在讀到哪一段。沒有這支腳本時連結照樣能跳,只是不會亮。 */
(function () {
  'use strict';
  var items = [];
  document.querySelectorAll('.rail a').forEach(function (a) {
    var h = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (h) items.push({ a: a, h: h });
  });
  if (!items.length) return;

  var rail = document.querySelector('.rail');
  var foot = document.querySelector('.site-foot');
  var current = null;
  var queued = false;

  function update() {
    queued = false;
    // 平常上下置中;捲到底時頁尾會升上來,往上讓才不會壓到頁尾的字
    var room = foot.getBoundingClientRect().top - rail.offsetHeight / 2 - 12;
    rail.style.top = Math.min(window.innerHeight / 2, room) + 'px';

    // 只比跳過去時標題停的位置低一點;再低的話,點了大標題會亮到緊跟在後的小標題
    var line = 100;
    var now = null;
    items.forEach(function (it) { if (it.h.getBoundingClientRect().top <= line) now = it; });
    // 最後幾段很短時標題捲不到那條線,到底了就算最後一段
    if (window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) now = items[items.length - 1];
    if (now === current) return;
    if (current) current.a.removeAttribute('aria-current');
    if (now) now.a.setAttribute('aria-current', 'location');
    current = now;
  }

  function queue() {
    if (!queued) { queued = true; requestAnimationFrame(update); }
  }

  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  update();
})();
