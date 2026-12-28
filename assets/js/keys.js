/* Skill 頁的鍵帽:按哪一顆,底下就顯示哪一支的說明。 */
(function () {
  'use strict';
  var keys = document.querySelectorAll('.keys button');
  var says = document.querySelectorAll('.say li');
  keys.forEach(function (k, i) {
    k.addEventListener('click', function () {
      keys.forEach(function (x, j) { x.setAttribute('aria-pressed', String(i === j)); });
      says.forEach(function (x, j) { x.classList.toggle('on', i === j); });
    });
  });
})();
