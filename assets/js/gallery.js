/* 3D 列印頁的相簿:點縮圖時在原地換大圖,不離開頁面。 */
(function () {
  'use strict';
  document.querySelectorAll('.gallery').forEach(function (g) {
    var big = g.querySelector('figure img');
    var links = g.querySelectorAll('li a');
    links.forEach(function (a) {
      a.addEventListener('click', function (e) {
        // 按著 Ctrl、Cmd、Shift 點是想開新分頁,不攔
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        big.src = a.href;
        big.alt = a.querySelector('img').alt;
        links.forEach(function (x) { x.removeAttribute('aria-current'); });
        a.setAttribute('aria-current', 'true');
      });
    });
  });
})();
