/* 文章的圖片:點了在同一頁放大,不離開文章。再點一下切換成原始大小,可以拖曳。
   沒有這支腳本時,包了連結的圖照樣能打開原圖。 */
(function () {
  'use strict';
  var imgs = document.querySelectorAll('.post .content img');
  if (!imgs.length || !window.HTMLDialogElement) return;

  var box = document.createElement('dialog');
  box.className = 'zoom';
  box.setAttribute('aria-label', '放大的圖片');
  box.innerHTML = '<div class="zoom-view"><img alt=""></div><p></p><button type="button" aria-label="關閉">✕</button>';
  document.body.appendChild(box);
  var view = box.querySelector('.zoom-view');
  var big = view.querySelector('img');
  var text = box.querySelector('p');
  var drag = null;
  var moved = false;

  function open(img, src) {
    box.classList.remove('full');
    big.src = src;
    big.alt = img.alt;
    text.textContent = img.alt;
    box.showModal();
    // 多記一筆瀏覽紀錄,按瀏覽器的返回(手機的返回手勢)才會關掉大圖,而不是離開文章
    history.pushState({ zoom: true }, '');
  }
  // 不管怎麼關的(按鈕、空白處、Esc),都把多記的那一筆退掉
  box.addEventListener('close', function () {
    if (history.state && history.state.zoom) history.back();
  });
  function close() { box.close(); }

  imgs.forEach(function (img) {
    var link = img.closest('a');
    // 連到別頁的圖維持原本的連結
    if (link && !/\.(png|jpe?g|webp|gif|svg)$/i.test(link.pathname)) return;
    var target = link || img;
    if (!link) { img.tabIndex = 0; img.setAttribute('role', 'button'); }
    img.classList.add('zoomable');
    target.addEventListener('click', function (e) {
      // 按著 Ctrl、Cmd、Shift 點是想開新分頁,不攔
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      open(img, link ? link.href : img.currentSrc || img.src);
    });
    if (!link) img.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(img, img.currentSrc || img.src); }
    });
  });

  window.addEventListener('popstate', function () { if (box.open) box.close(); });
  box.querySelector('button').addEventListener('click', close);

  // 點圖:在「看全圖」和「原始大小」之間切換,放大時以點的位置為中心
  big.addEventListener('click', function (e) {
    if (moved) return;
    var r = big.getBoundingClientRect();
    var x = (e.clientX - r.left) / r.width;
    var y = (e.clientY - r.top) / r.height;
    if (!box.classList.toggle('full')) return;
    view.scrollLeft = big.offsetLeft + x * big.offsetWidth - view.clientWidth / 2;
    view.scrollTop = big.offsetTop + y * big.offsetHeight - view.clientHeight / 2;
  });
  box.addEventListener('click', function (e) {
    if (!moved && (e.target === box || e.target === view || e.target === text)) close();
  });

  // 滑鼠拖曳;觸控用瀏覽器自己的捲動
  box.addEventListener('pointerdown', function () { moved = false; });
  view.addEventListener('pointerdown', function (e) {
    if (e.pointerType !== 'mouse' || e.button !== 0 || !box.classList.contains('full')) return;
    drag = { x: e.clientX, y: e.clientY, left: view.scrollLeft, top: view.scrollTop };
  });
  window.addEventListener('pointermove', function (e) {
    if (!drag) return;
    if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 4) moved = true;
    view.scrollLeft = drag.left - (e.clientX - drag.x);
    view.scrollTop = drag.top - (e.clientY - drag.y);
  });
  window.addEventListener('pointerup', function () { drag = null; });
  big.draggable = false;
})();
