// Đóng banner đăng nhập cố định phía dưới (Flatsome lo menu mobile, accordion, sticky header)
(function () {
  var box = document.getElementById('lx-bottom');
  var x = box && box.querySelector('.lx-bottom__close');
  if (x) x.addEventListener('click', function () { box.classList.add('is-hidden'); document.body.style.paddingBottom = '0'; });
})();
