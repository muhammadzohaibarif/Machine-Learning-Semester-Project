/* The printed report. It is built from the current results when the person presses Print (or Ctrl+P) and is
   hidden on screen. The browser's print dialog can also save it as a PDF. */
window.JM = window.JM || {};

JM.report = (function () {
  var U = JM.util, esc = U.esc;
  var $ = function (id) { return document.getElementById(id); };

  function logoHtml(b) {
    if (!b.logo) return '';
    return '<img class="rp__logo" src="' + esc(b.logo) + '" alt="" ' +
      'onerror="if(this.dataset.f||!' + JSON.stringify(!!b.logoFallback) + '){this.remove();}else{this.dataset.f=1;this.src=' + esc(JSON.stringify(b.logoFallback || '')) + ';}">';
  }

  function list(items, kind) {
    return items.length ? items.map(function (s) { return '<span class="rp__chip rp__chip--' + kind + '">' + esc(U.pretty(s)) + '</span>'; }).join('')
      : '<span class="rp__none">None</span>';
  }

  function bar(ratio, color) {
    return '<span class="rp__bar"><i style="width:' + Math.round((ratio || 0) * 100) + '%; background:' + color + '"></i></span>';
  }

  function snippet(text, n) {
    text = String(text || '').replace(/\s+/g, ' ').trim();
    return text.length > n ? text.slice(0, n).replace(/\s\S*$/, '') + '...' : text;
  }

  function build() {
    var S = JM.state, d = S.data, b = JM.config.brand;
    if (!d) return;
    var ui = JM.render.state();
    var now = new Date();
    var when = now.toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' }) + ', ' +
      now.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });
    var best = d.matches[0];
    var counts = U.missingSkillCounts(d.matches);
    var source = S.mode === 'demo'
      ? 'Demo mode: sample data. These results are not based on the uploaded file.'
      : (d.dataset_note ? 'Sample job set: ' + d.dataset_note
        : 'Real job postings' + (S.jobCount ? ' (' + S.jobCount.toLocaleString() + ' postings in the dataset)' : '') + '.');

    var h = '';
    h += '<header class="rp__head">' + logoHtml(b) +
      '<div class="rp__brand"><b>' + esc(b.name) + '</b><span>' + esc(b.tagline || '') + '</span>' +
      (b.owner ? '<span>' + esc(b.owner) + '</span>' : '') + '</div>' +
      '<div class="rp__title"><h1>Resume match report</h1><span>' + esc(when) + '</span></div></header>';

    h += '<table class="rp__meta"><tr><th>Resume file</th><td>' + esc(S.fileName || 'Not named') + '</td><th>Jobs compared</th><td>' + d.matches.length + ' shown</td></tr>' +
      '<tr><th>Data used</th><td colspan="3">' + esc(source) + '</td></tr>' +
      (ui.checked.length ? '' : '') + '</table>';

    h += '<h2>Summary</h2><div class="rp__kpis">' +
      '<div><b>' + d.resume_skills.length + '</b><span>skills found on the resume</span></div>' +
      '<div><b>' + d.matches.length + '</b><span>jobs ranked</span></div>' +
      '<div><b>' + (best ? U.pct(best.match_score) + '%' : '-') + '</b><span>best match</span></div>' +
      '<div><b>' + (counts[0] ? esc(U.pretty(counts[0].skill)) : 'None') + '</b><span>skill to learn first</span></div></div>';
    if (best) {
      h += '<p>The closest job is <strong>' + esc(best.title) + '</strong>' + (best.company ? ' at ' + esc(best.company) : '') +
        ' with a match score of <strong>' + U.pct(best.match_score) + '%</strong> (' + U.band(best.match_score).label.toLowerCase() + '). ' +
        'It lists ' + (best.matched_skills.length + best.missing_skills.length) + ' skills and ' + best.matched_skills.length + ' of them are on the resume.</p>';
    }

    h += '<h2>Skills found on the resume</h2><div class="rp__chips">' + list(d.resume_skills, 'have') + '</div>';

    h += '<h2>Ranked jobs</h2><table class="rp__tbl"><thead><tr><th>#</th><th>Job</th><th>Company</th><th>Match</th><th>Fit</th><th>Skills</th><th>Main missing skills</th></tr></thead><tbody>' +
      d.matches.map(function (m, i) {
        var bd = U.band(m.match_score), tot = m.matched_skills.length + m.missing_skills.length;
        return '<tr><td>' + (i + 1) + '</td><td><strong>' + esc(m.title) + '</strong></td><td>' + esc(m.company || '-') + '</td>' +
          '<td class="rp__score">' + U.pct(m.match_score) + '%' + bar(m.match_score, bd.color) + '</td><td>' + bd.label + '</td>' +
          '<td>' + (tot ? m.matched_skills.length + ' of ' + tot : 'n/a') + '</td>' +
          '<td>' + (m.missing_skills.slice(0, 4).map(function (s) { return esc(U.pretty(s)); }).join(', ') || '-') + '</td></tr>';
      }).join('') + '</tbody></table>';

    h += '<h2>The top ' + Math.min(3, d.matches.length) + ' jobs in detail</h2>' + d.matches.slice(0, 3).map(function (m, i) {
      return '<div class="rp__job"><h3>' + (i + 1) + '. ' + esc(m.title) + (m.company ? ', ' + esc(m.company) : '') + ' <small>' + U.pct(m.match_score) + '%</small></h3>' +
        '<p class="rp__lbl">On the resume</p><div class="rp__chips">' + list(m.matched_skills, 'have') + '</div>' +
        '<p class="rp__lbl">Missing from the resume</p><div class="rp__chips">' + list(m.missing_skills, 'miss') + '</div>' +
        (m.description ? '<p class="rp__desc">' + esc(snippet(m.description, 420)) + '</p>' : '') + '</div>';
    }).join('');

    if (counts.length) {
      var n = d.matches.length;
      h += '<h2>Skills to learn next</h2><table class="rp__tbl rp__tbl--s"><thead><tr><th>Skill</th><th>Missing in</th><th></th></tr></thead><tbody>' +
        counts.slice(0, 8).map(function (c) {
          return '<tr><td>' + esc(U.pretty(c.skill)) + '</td><td>' + c.count + ' of ' + n + ' jobs</td><td>' + bar(c.count / n, U.heatNeed(c.count / n)) + '</td></tr>';
        }).join('') + '</tbody></table>';
    }

    if (ui.checked.length) {
      h += '<h2>Target jobs checked</h2>' + ui.checked.map(function (t) {
        var c = t.coverage || 0;
        return '<div class="rp__job"><h3>' + esc(t.title) + ' <small>' + Math.round(c * 100) + '% of usual skills covered</small></h3>' +
          bar(c, U.heat(c)) +
          '<p class="rp__lbl">You have</p><div class="rp__chips">' + list(t.matched_skills, 'have') + '</div>' +
          '<p class="rp__lbl">You are missing</p><div class="rp__chips">' + list(t.missing_skills, 'miss') + '</div></div>';
      }).join('');
    }

    if (d.alternatives.length) {
      h += '<h2>Other roles that fit the skills</h2><ul class="rp__alts">' + d.alternatives.map(function (a) {
        return '<li><span>' + esc(a.title) + '</span><b>' + U.pct(a.match_score) + '%</b></li>';
      }).join('') + '</ul>';
    }

    h += '<h2>How to read this report</h2><div class="rp__how">' +
      '<p><strong>Match score</strong> shows how close the wording of the resume is to the wording of a job posting (TF-IDF with cosine similarity), with a small part for the share of listed skills found. It is a similarity estimate, not a prediction of being hired.</p>' +
      '<p><strong>Skill coverage</strong> is the share of the skills a job lists that were found on the resume. Skills are found by matching a list of about 245 known skills, so a skill written in an unusual way can be missed.</p>' +
      '<p class="rp__key"><span style="--c:#FF5C5C"></span>under 20% <span style="--c:#FF9F1C"></span>20-34% <span style="--c:#FFD60A"></span>35-54% <span style="--c:#A3D94F"></span>55-74% <span style="--c:#3DD68C"></span>75% and up</p></div>';

    h += '<p class="rp__disc">' + esc(d.disclaimer) + ' The PDF was read to produce this report and is not stored by the system.</p>';

    var credit = [b.team, b.supervisor, b.owner].filter(Boolean).join('   |   ');
    h += '<footer class="rp__foot"><span>' + esc(b.name) + (credit ? '   |   ' + esc(credit) : '') + '</span><span>Generated ' + esc(when) + '</span></footer>';

    $('printReport').innerHTML = h;
    // Shown at the bottom of every printed page (CSS @page footer).
    var foot = b.name + ' - Resume match report - ' + (S.fileName || '');
    document.documentElement.style.setProperty('--rp-foot', JSON.stringify(foot.replace(/\s+-\s*$/, '')));
  }

  function print() { build(); window.print(); }

  window.addEventListener('beforeprint', build);   // also covers Ctrl+P

  return { build: build, print: print };
})();
