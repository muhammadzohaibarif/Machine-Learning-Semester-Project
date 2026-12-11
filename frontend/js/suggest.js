/* Job title autocomplete. Suggestions come from the job postings (GET /api/titles), so they fit every field,
   not only computer science. Replaces the browser's <datalist>: keyboard friendly and screen reader friendly. */
window.JM = window.JM || {};

JM.suggest = (function () {
  var uid = 0;

  function attach(input, opts) {
    opts = opts || {};
    var id = 'sug' + (++uid);
    var box = document.createElement('ul');
    box.className = 'sug'; box.id = id; box.setAttribute('role', 'listbox'); box.hidden = true;
    input.parentNode.classList.add('sug-wrap');
    input.parentNode.appendChild(box);
    input.setAttribute('role', 'combobox');
    input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-expanded', 'false');
    input.setAttribute('aria-controls', id);
    input.setAttribute('autocomplete', 'off');

    var items = [], active = -1, timer = null, seq = 0;

    function close() {
      box.hidden = true; active = -1;
      input.setAttribute('aria-expanded', 'false');
      input.removeAttribute('aria-activedescendant');
    }
    function mark(i) {
      active = i;
      [].forEach.call(box.children, function (li, k) {
        li.classList.toggle('is-active', k === i);
        li.setAttribute('aria-selected', String(k === i));
      });
      if (i >= 0) {
        input.setAttribute('aria-activedescendant', id + '-' + i);
        box.children[i].scrollIntoView({ block: 'nearest' });
      } else input.removeAttribute('aria-activedescendant');
    }
    function hit(text, q) {
      var esc = JM.util.esc(text);
      if (!q) return esc;
      var at = text.toLowerCase().indexOf(q.toLowerCase());
      if (at < 0) return esc;
      return JM.util.esc(text.slice(0, at)) + '<mark>' + JM.util.esc(text.slice(at, at + q.length)) + '</mark>' + JM.util.esc(text.slice(at + q.length));
    }
    function draw(list, q) {
      items = list;
      if (!list.length) {
        if (!q) { close(); return; }
        box.innerHTML = '<li class="sug__head" role="presentation">No job title in the data matches “' + JM.util.esc(q) + '”. You can still check it.</li>';
        box.hidden = false; active = -1; items = [];
        input.setAttribute('aria-expanded', 'true');
        return;
      }
      box.innerHTML = '<li class="sug__head" role="presentation">' + (q ? 'Matching job titles' : 'Popular job titles') + '</li>' +
        list.map(function (t, i) {
          return '<li role="option" id="' + id + '-' + i + '" data-i="' + i + '" aria-selected="false">' +
            '<span class="sug__t">' + hit(t.title, q) + '</span>' +
            (t.postings ? '<small>' + t.postings + (t.postings === 1 ? ' posting' : ' postings') + '</small>' : '') + '</li>';
        }).join('');
      box.hidden = false; active = -1;
      input.setAttribute('aria-expanded', 'true');
    }
    function load() {
      var q = input.value.trim(), mine = ++seq;
      JM.api.titles(q).then(function (list) {
        if (mine !== seq || document.activeElement !== input) return;
        draw(list, q);
      });
    }
    function choose(i) {
      if (!items[i]) return;
      input.value = items[i].title;
      close();
      input.dispatchEvent(new Event('change', { bubbles: true }));
      if (opts.onPick) opts.onPick(items[i].title);
    }

    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(load, 130); });
    input.addEventListener('focus', load);
    input.addEventListener('blur', function () { setTimeout(close, 120); });
    input.addEventListener('keydown', function (e) {
      if (box.hidden) { if (e.key === 'ArrowDown') { load(); e.preventDefault(); } return; }
      if (e.key === 'ArrowDown') { mark((active + 1) % items.length); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { mark((active - 1 + items.length) % items.length); e.preventDefault(); }
      else if (e.key === 'Enter' && active >= 0) { e.preventDefault(); choose(active); }
      else if (e.key === 'Escape') { close(); }
    });
    box.addEventListener('mousedown', function (e) {
      var li = e.target.closest('li[data-i]');
      if (li) { e.preventDefault(); choose(Number(li.dataset.i)); }
    });
    return { close: close };
  }

  return { attach: attach };
})();
