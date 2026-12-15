/* Учебный центр ИП Морозова А.М. — меню и версия для слабовидящих */
(function () {
  'use strict';

  // --- Мобильное меню ---
  var nav = document.querySelector('.site-nav');
  var toggle = document.querySelector('.nav-toggle');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // --- Выпадающий раздел «Сведения» ---
  var dd = document.querySelector('.nav-list .has-sub');
  var ddBtn = dd ? dd.querySelector('button') : null;
  if (dd && ddBtn) {
    ddBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = dd.classList.toggle('is-open');
      ddBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('click', function (e) {
      if (!dd.contains(e.target)) {
        dd.classList.remove('is-open');
        ddBtn.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        dd.classList.remove('is-open');
        ddBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // --- Версия для слабовидящих (ст. 29 273-ФЗ, приказ Рособрнадзора № 1493, п. 21) ---
  var html = document.documentElement;
  var KEY = 'a11y-version';
  function setA11y(on) {
    html.classList.toggle('a11y', on);
    var btns = document.querySelectorAll('.a11y-btn');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      btns[i].querySelector('.a11y-btn__text').textContent = on ? 'Обычная версия' : 'Версия для слабовидящих';
    }
    try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (err) { /* хранилище недоступно */ }
  }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (err) { saved = null; }
  if (saved === '1') { setA11y(true); }
  var a11yButtons = document.querySelectorAll('.a11y-btn');
  for (var j = 0; j < a11yButtons.length; j++) {
    a11yButtons[j].addEventListener('click', function () {
      setA11y(!html.classList.contains('a11y'));
    });
  }

  // --- Форма обратной связи: отправка письмом (без стороннего сервера) ---
  var form = document.querySelector('form.form');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = form.querySelector('[name=name]').value.trim();
      var phone = form.querySelector('[name=phone]').value.trim();
      var email = form.querySelector('[name=email]').value.trim();
      var msg = form.querySelector('[name=message]').value.trim();
      var agree = form.querySelector('[name=agree]').checked;
      if (!agree) { alert('Для отправки нужно согласие на обработку персональных данных.'); return; }
      var body = 'Имя: ' + name + '\nТелефон: ' + phone + '\nE-mail: ' + email + '\n\n' + msg;
      window.location.href = 'mailto:' + form.getAttribute('data-to') +
        '?subject=' + encodeURIComponent('Обращение с сайта ipmorozova.ru') +
        '&body=' + encodeURIComponent(body);
    });
  }
})();
