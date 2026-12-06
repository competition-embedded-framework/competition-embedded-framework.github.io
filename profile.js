/* Category picker for the examples. Without JavaScript all four categories are shown. */
(function () {
  var KEY = 'edf-perfil';
  var pt = (document.documentElement.lang || '').toLowerCase().indexOf('pt') === 0;
  var labels = pt
    ? { baja: 'Baja SAE', formula: 'Fórmula SAE', drone: 'Drone', foguete: 'Foguete', todos: 'Todos' }
    : { baja: 'Baja SAE', formula: 'Formula SAE', drone: 'Drone', foguete: 'Rocket', todos: 'All' };
  var blocks = document.querySelectorAll('.ex4');
  if (!blocks.length) return;
  var current = 'todos';
  try { current = localStorage.getItem(KEY) || 'todos'; } catch (e) {}
  if (!labels[current]) current = 'todos';
  function set(v) {
    current = v;
    try { localStorage.setItem(KEY, v); } catch (e) {}
    document.documentElement.setAttribute('data-perfil', v);
    document.querySelectorAll('.ex4 .pick button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-v') === v ? 'true' : 'false');
    });
  }
  blocks.forEach(function (x) {
    var d = document.createElement('div');
    d.className = 'pick';
    d.setAttribute('role', 'group');
    d.setAttribute('aria-label', pt ? 'Categoria do exemplo' : 'Example category');
    Object.keys(labels).forEach(function (k) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('data-v', k);
      b.textContent = labels[k];
      b.addEventListener('click', function () { set(k); });
      d.appendChild(b);
    });
    x.insertBefore(d, x.children[1] || null);
  });
  set(current);
})();
