/* 檯燈開關:開燈是淺色,關燈是深色。沒按過的跟著系統;按過就記在這台裝置上,按回和系統一樣時就取消記錄。
   這支直接寫在 <head> 裡、畫面出現之前就跑,換頁時才不會先閃一下另一種顏色。
   深色與淺色專用的樣式都帶 data-scheme,這裡只切換它們的 media。沒有腳本時就單純跟著系統。 */
(function () {
  'use strict';
  var KEY = 'theme';
  var system = matchMedia('(prefers-color-scheme: dark)');
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) { /* 瀏覽器不給存就每次跟著系統 */ }
  if (saved !== 'dark' && saved !== 'light') saved = null;

  function now() { return saved || (system.matches ? 'dark' : 'light'); }

  function apply() {
    var t = now();
    document.querySelectorAll('[data-scheme]').forEach(function (s) {
      s.media = s.getAttribute('data-scheme') === t ? 'all' : 'not all';
    });
    var b = document.querySelector('.lamp');
    if (!b) return;
    b.hidden = false;
    b.setAttribute('aria-checked', String(t === 'light'));
    b.title = t === 'light' ? '關燈（深色）' : '開燈（淺色）';
  }

  function toggle() {
    var next = now() === 'dark' ? 'light' : 'dark';
    saved = next === (system.matches ? 'dark' : 'light') ? null : next;
    try {
      if (saved) localStorage.setItem(KEY, saved); else localStorage.removeItem(KEY);
    } catch (e) { /* 存不了就只在這一頁有效 */ }
    // 燈光從檯燈擴散或縮回:這裡只交代燈在哪、光要照多遠,動畫寫在 main.css
    var r = document.querySelector('.lamp').getBoundingClientRect();
    var x = r.left + r.width / 2, y = r.top + r.height / 2;
    var root = document.documentElement;
    root.style.setProperty('--lamp-x', x + 'px');
    root.style.setProperty('--lamp-y', y + 'px');
    root.style.setProperty('--lamp-r', Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) + 'px');
    root.setAttribute('data-lamp', next === 'light' ? 'on' : 'off');
    if (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) document.startViewTransition(apply);
    else apply();
  }

  apply();
  system.addEventListener('change', apply);
  // 在別的分頁切換時一起換
  window.addEventListener('storage', function (e) {
    if (e.key !== KEY && e.key !== null) return;
    saved = e.newValue === 'dark' || e.newValue === 'light' ? e.newValue : null;
    apply();
  });
  document.addEventListener('DOMContentLoaded', function () {
    apply();
    document.querySelector('.lamp').addEventListener('click', toggle);
  });
})();
