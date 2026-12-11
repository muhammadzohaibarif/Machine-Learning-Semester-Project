/* The two example cards in the hero. Before a resume is analyzed they show an example from one field at a time
   (technology, healthcare, finance, ...), so nobody thinks the tool is only for one kind of resume.
   After an analysis they show the visitor's own best match and top three jobs. */
window.JM = window.JM || {};

JM.hero = (function () {
  var U = JM.util, esc = U.esc;
  var $ = function (id) { return document.getElementById(id); };
  var examples = JM.mock.examples, at = 0, timer = null, own = false, paused = false;

  function chipsHtml(skills) {
    return skills.map(function (s, i) {
      return '<span class="chip chip--' + (s[1] ? 'have' : 'miss') + ' sweep" style="--i:' + i + '">' + esc(s[0]) + '</span>';
    }).join('');
  }

  function meterRows(rows) {
    return rows.map(function (r) {
      var p = r[1], c = U.heat(p / 100);
      return '<div class="meter__row" style="--w:' + p + '%; --c:' + c + '"><span class="meter__name" title="' + esc(r[0]) + '">' + esc(r[0]) +
        '</span><span class="meter__bar"><i></i></span><b class="meter__num"><span class="count" data-to="' + p + '">' + p + '</span>%</b></div>';
    }).join('');
  }

  function pills() {
    $('heroFields').innerHTML = examples.map(function (e, i) {
      return '<button type="button" class="fieldpill' + (i === at ? ' is-on' : '') + '" data-i="' + i + '" aria-pressed="' + (i === at) + '">' + esc(e.field) + '</button>';
    }).join('');
  }

  function drawExample(animate) {
    var e = examples[at];
    var card = $('heroCards');
    card.classList.remove('swap'); void card.offsetWidth; if (animate) card.classList.add('swap');
    $('legendTitle').textContent = 'Example: a ' + e.role + ' posting asks for';
    $('legendChips').innerHTML = chipsHtml(e.skills);
    $('legendNote').textContent = 'Highlighted skills are on the resume. Dashed skills are missing from it.';
    $('meterTitle').textContent = 'Example: how three jobs might fit a ' + e.field.toLowerCase() + ' resume';
    $('meterRows').innerHTML = meterRows(e.meter);
    $('meterNote').textContent = 'Examples only. Your own results come from your PDF.';
    U.countUp($('meterRows'), 1000);
    pills();
  }

  function stopTimer() { clearInterval(timer); timer = null; }
  function startTimer() {
    stopTimer();
    if (U.reducedMotion() || own) return;
    timer = setInterval(function () {
      if (paused || document.hidden || own) return;
      at = (at + 1) % examples.length;
      drawExample(true);
    }, 6500);
  }

  // The visitor's own result: best match requirements and the top three jobs.
  function showResults(data) {
    var m = data.matches;
    if (!m.length) return;
    own = true; stopTimer();
    var best = m[0];
    var skills = best.matched_skills.slice(0, 4).map(function (s) { return [U.pretty(s), 1]; })
      .concat(best.missing_skills.slice(0, 3).map(function (s) { return [U.pretty(s), 0]; }));
    $('legendTitle').textContent = 'Your best match, ' + best.title + ', asks for';
    $('legendChips').innerHTML = skills.length ? chipsHtml(skills) : '<span class="muted">No skill list for this posting.</span>';
    $('legendNote').textContent = 'Highlighted skills are on your resume. Dashed skills are missing from it.';
    $('meterTitle').textContent = 'Your top ' + Math.min(3, m.length) + ' matches';
    $('meterRows').innerHTML = meterRows(m.slice(0, 3).map(function (x) { return [x.title, U.pct(x.match_score)]; }));
    $('meterNote').textContent = 'From the resume you uploaded.';
    $('heroFields').hidden = true;
    $('heroCards').classList.remove('swap'); void $('heroCards').offsetWidth; $('heroCards').classList.add('swap');
    U.countUp($('meterRows'), 1000);
  }

  function reset() {
    own = false; $('heroFields').hidden = false; drawExample(true); startTimer();
  }

  function init() {
    $('heroFields').addEventListener('click', function (ev) {
      var b = ev.target.closest('.fieldpill');
      if (!b) return;
      at = Number(b.dataset.i); stopTimer(); drawExample(true);
    });
    var wrap = $('heroCards');
    wrap.addEventListener('mouseenter', function () { paused = true; });
    wrap.addEventListener('mouseleave', function () { paused = false; });
    drawExample(false);
    startTimer();
  }

  return { init: init, showResults: showResults, reset: reset };
})();
