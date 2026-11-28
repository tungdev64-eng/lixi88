// Menu mobile (off-canvas) + thanh nút cố định phía dưới
(function () {
  var b = document.body;
  var burger = document.querySelector('.burger');
  var overlay = document.querySelector('.overlay');
  var close = document.querySelector('.nav-close');
  function setMenu(open) {
    b.classList.toggle('menu-open', open);
    if (burger) burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (burger) burger.addEventListener('click', function () { setMenu(!b.classList.contains('menu-open')); });
  if (overlay) overlay.addEventListener('click', function () { setMenu(false); });
  if (close) close.addEventListener('click', function () { setMenu(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });

  var fix = document.querySelector('.fixbar');
  var fx = document.querySelector('.fixbar-x');
  if (fix && fx) fx.addEventListener('click', function () { fix.classList.add('hidden'); b.style.paddingBottom = '0'; });
})();
