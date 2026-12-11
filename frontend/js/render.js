/* Draws the results page from the (already normalized) response. */
window.JM = window.JM || {};

JM.render = (function () {
  var U = JM.util, esc = U.esc;
  var $ = function (id) { return document.getElementById(id); };
  var ui = { data: null, selected: null, sort: 'score', minScore: 0, query: '', open: {}, checked: [], current: null };

  /* ---------- small building blocks ---------- */

  function chips(skills, kind, startAt) {
    return skills.map(function (s, i) {
      return '<span class="chip chip--' + kind + '" style="--i:' + ((startAt || 0) + i) + '">' + esc(U.pretty(s)) + '</span>';
    }).join('');
  }

  // One segment per skill the job asks for. Highlighted = found on the resume, empty = missing.
  function strip(matched, missing) {
    var total = matched + missing;
    if (!total) return '<span class="strip strip--none" aria-hidden="true"></span>';
    var segs = Math.min(total, 24);
    var on = total > 24 ? Math.round(24 * matched / total) : matched;
    var onHtml = '', offHtml = '';
    for (var i = 0; i < segs; i++) {
      if (i < on) onHtml += '<i class="seg on" style="--i:' + i + '"></i>';
      else offHtml += '<i class="seg"></i>';
    }
    return '<span class="strip" style="--fill:' + U.heat(matched / total) + '" aria-hidden="true">' +
           (on ? '<span class="strip__on">' + onHtml + '</span>' : '') + offHtml + '</span>';
  }

  function coverageText(matched, missing) {
    var total = matched + missing;
    if (!total) return 'No skills listed for this job';
    return matched + ' of ' + total + ' skills on your resume';
  }

  // The posting text, escaped, with blank lines as paragraphs and single line breaks kept.
  function descHtml(m) {
    var text = (m.description || '').trim();
    if (!text) return '<p class="muted mb-0">The posting has no description text.</p>';
    return text.split(/\n{2,}/).map(function (p) {
      return '<p>' + esc(p).replace(/\n/g, '<br>') + '</p>';
    }).join('');
  }

  var CHEVRON = '<svg class="job__chev" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 5l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  function kpis(d) {
    var best = d.matches[0];
    var learn = U.missingSkillCounts(d.matches)[0];
    var bestHeat = best ? U.band(best.match_score).color : '#D5DBE6';
    var tiles = [
      { n: d.resume_skills.length, unit: '', label: 'Skills found on your resume', color: '#1D3FE0' },
      { n: d.matches.length, unit: '', label: 'Jobs compared and ranked', color: '#1D3FE0' },
      { n: best ? U.pct(best.match_score) : 0, unit: '%', label: best ? 'Best match: ' + best.title : 'Best match', color: bestHeat }
    ];
    var html = tiles.map(function (t, i) {
      return '<div class="kpi" style="--c:' + t.color + '; --k:' + i + '"><b class="kpi__num"><span class="count" data-to="' + t.n + '">' + t.n + '</span>' + t.unit + '</b><span class="kpi__lbl">' + esc(t.label) + '</span></div>';
    });
    html.push('<div class="kpi" style="--c:' + (learn ? '#FF9F1C' : '#3DD68C') + '; --k:3"><b class="kpi__num kpi__num--text">' +
      (learn ? esc(U.pretty(learn.skill)) : 'Nothing') + '</b><span class="kpi__lbl">' +
      (learn ? 'Skill to learn first (missing in ' + learn.count + ' jobs)' : 'to learn: every listed skill is covered') + '</span></div>');
    $('kpis').innerHTML = html.join('');
    U.countUp($('kpis'), 1100);
  }

  /* ---------- sections ---------- */

  function summary(d) {
    var best = d.matches[0];
    var text = 'Found <strong>' + d.resume_skills.length + ' skills</strong> on your resume and compared them with <strong>' +
      d.matches.length + ' jobs</strong>.';
    if (best) {
      text += ' The best fit is <strong>' + esc(best.title) + '</strong>' + (best.company ? ' at ' + esc(best.company) : '') +
        ' (' + U.pct(best.match_score) + '% match).';
    }
    if (d.source === 'live') text += ' <strong>Live provider search</strong> — fetched from external job feeds at request time.';
    $('summary').innerHTML = text;
  }

  function resumeSkills(d) {
    $('resumeSkills').innerHTML = d.resume_skills.length
      ? chips(d.resume_skills, 'have', 0)
      : '<p class="muted mb-0">No skills were found. Try a PDF that contains selectable text, not a scanned image.</p>';
  }

  var SORTERS = {
    score: function (x, y) { return y.match_score - x.match_score; },
    coverage: function (x, y) { return (U.coverage(y) || 0) - (U.coverage(x) || 0) || y.match_score - x.match_score; },
    missing: function (x, y) { return x.missing_skills.length - y.missing_skills.length || y.match_score - x.match_score; },
    company: function (x, y) { return (x.company || '\uffff').localeCompare(y.company || '\uffff') || y.match_score - x.match_score; },
    title: function (x, y) { return x.title.localeCompare(y.title) || y.match_score - x.match_score; }
  };

  function visibleJobs() {
    var q = ui.query.trim().toLowerCase();
    var jobs = ui.data.matches.filter(function (m) {
      if (U.pct(m.match_score) < ui.minScore) return false;
      return !q || (m.title + ' ' + m.company).toLowerCase().indexOf(q) !== -1;
    });
    return jobs.slice().sort(SORTERS[ui.sort] || SORTERS.score);
  }

  function listCount(shown) {
    var total = ui.data.matches.length;
    var notes = [];
    if (ui.minScore > 0) notes.push('score ' + ui.minScore + '% or more');
    if (ui.query.trim()) notes.push('matching “' + ui.query.trim() + '”');
    $('listCount').innerHTML = 'Showing <strong>' + shown + '</strong> of ' + total + ' jobs' + (notes.length ? ' (' + esc(notes.join(', ')) + ')' : '') +
      ', sorted by ' + esc($('sortBy').selectedOptions[0].textContent.toLowerCase()) + '.';
    $('resetFilters').hidden = !(ui.minScore > 0 || ui.query.trim() || ui.sort !== 'score');
  }

  function jobList(animate) {
    var list = $('jobList');
    var jobs = visibleJobs();
    $('jobEmpty').hidden = jobs.length > 0;
    listCount(jobs.length);
    list.classList.toggle('is-fresh', !!animate);

    list.innerHTML = jobs.map(function (m) {
      var rank = ui.data.matches.indexOf(m) + 1;
      var b = U.band(m.match_score);
      var sel = ui.selected === m;
      var open = !!ui.open[m.job_id];
      var did = 'desc-' + rank;
      return '<li style="--k:' + jobs.indexOf(m) + '" data-jid="' + esc(String(m.job_id)) + '" data-about="' + (rank - 1) + '"><button type="button" class="job' + (sel ? ' is-selected' : '') + '" style="--heat:' + b.color + '" data-rank="' + (rank - 1) + '" aria-pressed="' + sel + '">' +
        '<span class="job__rank" aria-hidden="true">' + rank + '</span>' +
        '<span class="job__main">' +
          (rank === 1 ? '<span class="job__best">Best match</span>' : '') +
          '<span class="job__title">' + esc(m.title) + '</span>' +
          (m.company ? '<span class="job__co">' + esc(m.company) + '</span>' : '') +
          strip(m.matched_skills.length, m.missing_skills.length) +
          '<span class="job__cov">' + coverageText(m.matched_skills.length, m.missing_skills.length) + '</span>' +
        '</span>' +
        '<span class="job__score"><span class="job__num"><b class="count" data-to="' + U.pct(m.match_score) + '">' + U.pct(m.match_score) + '</b>%</span><small class="pill" style="background:' + b.color + '">' + b.label + '</small></span>' +
      '</button>' +
      '<button type="button" class="job__about" data-about-btn="' + (rank - 1) + '" aria-expanded="' + open + '" aria-controls="' + did + '">' +
        '<span class="job__about-txt">' + (open ? 'Hide job description' : 'About this job') + '</span>' + CHEVRON + '</button>' +
      '<div class="job__desc' + (open ? ' is-open' : '') + '" id="' + did + '"><div class="job__desc-clip"><div class="job__desc-in">' +
        '<p class="job__desc-h">What the posting says</p>' + descHtml(m) + '</div></div></div>' +
      (m.location || m.source ? '<p class="job-live-meta">' + esc([m.location, m.source ? 'Source: ' + m.source : '', m.posted_at ? 'Listed: ' + m.posted_at : ''].filter(Boolean).join(' · ')) + '</p>' : '') +
      (m.apply_url ? '<a class="btn btn-apply-live" href="' + esc(m.apply_url) + '" target="_blank" rel="noopener noreferrer">View listing &amp; apply <span aria-hidden="true">↗</span></a>' : '') +
      '<button type="button" class="btn btn-ghost btn-sm save-job-btn" data-save-rank="' + (rank - 1) + '">Save to tracker</button>' +
      '</li>';
    }).join('');
    if (animate) U.countUp(list, 1000);
  }

  function detail() {
    var m = ui.selected, el = $('detail');
    if (!m) { el.innerHTML = '<p class="muted mb-0">Select a job to see which skills you have and which are missing.</p>'; return; }
    var b = U.band(m.match_score);
    var cov = U.coverage(m);
    JM.charts.purge($('plotCoverage'));
    el.innerHTML =
      '<h4 class="detail__title">' + esc(m.title) + '</h4>' +
      (m.company ? '<p class="detail__co">' + esc(m.company) + '</p>' : '') +
      '<dl class="detail__nums">' +
        '<div><dt>Match score</dt><dd><b class="count" data-to="' + U.pct(m.match_score) + '">' + U.pct(m.match_score) + '</b>%<span class="pill" style="background:' + b.color + '">' + b.label + '</span></dd></div>' +
        '<div><dt>Skill coverage</dt><dd>' + (cov == null ? 'n/a' : '<b class="count" data-to="' + Math.round(cov * 100) + '">' + Math.round(cov * 100) + '</b>%') + '</dd></div>' +
      '</dl>' +
      '<div id="plotCoverage" class="plot plot--donut" role="img" aria-label="Skill coverage chart"></div>' +
      '<h5 class="detail__h">On your resume</h5>' +
      '<div class="chips" style="--fill:' + U.heat(cov) + '">' + (m.matched_skills.length ? chips(m.matched_skills, 'have') : '<span class="muted">None of the listed skills.</span>') + '</div>' +
      '<h5 class="detail__h">Missing from your resume</h5>' +
      '<div class="chips">' + (m.missing_skills.length ? chips(m.missing_skills, 'miss') : '<span class="muted">Nothing is missing.</span>') + '</div>' +
      '<details class="detail__about"><summary>Read the job description</summary><div class="detail__about-in">' + descHtml(m) + '</div></details>' +
      '<p class="detail__note">Match score compares the wording of your resume with the job description. Skill coverage counts only the listed skills.</p>';
    JM.charts.coverage($('plotCoverage'), m.matched_skills.length, m.missing_skills.length);
    U.countUp(el, 800);
  }

  function skillsToLearn(d) {
    var counts = U.missingSkillCounts(d.matches);
    var n = d.matches.length;
    var top = counts[0];
    $('learnLead').innerHTML = top
      ? 'Start with <strong>' + esc(U.pretty(top.skill)) + '</strong>. It is missing from ' + top.count + ' of the ' + n + ' jobs shown.'
      : 'Your resume covers every skill listed in the jobs shown.';
    JM.charts.purge($('plotLearn'));
    JM.charts.skillsToLearn($('plotLearn'), counts, n);
  }

  var READY = [
    [0.75, 'Ready to apply', '#3DD68C', 'You already have most of what this job asks for.'],
    [0.5, 'Close', '#A3D94F', 'You have about half of it. A few skills would make you a strong candidate.'],
    [0.25, 'Needs work', '#FFD60A', 'Some skills match, but several important ones are missing.'],
    [0, 'Big gap', '#FF9F1C', 'Most of the usual skills are not on your resume yet.']
  ];
  function readiness(c) {
    for (var i = 0; i < READY.length; i++) if (c >= READY[i][0]) return READY[i];
    return READY[READY.length - 1];
  }

  function remember(t) {
    if (!t || !t.required_skills.length) return;
    var key = t.title.toLowerCase();
    ui.checked = ui.checked.filter(function (x) { return x.title.toLowerCase() !== key; });
    ui.checked.unshift(t);
    ui.checked = ui.checked.slice(0, 6);
  }

  function history() {
    var el = $('targetHistory');
    if (ui.checked.length < 2) { el.hidden = true; el.innerHTML = ''; return; }
    el.hidden = false;
    el.innerHTML = '<p class="history__h">Compared so far <small>(click one to open it)</small></p><ul>' + ui.checked.map(function (t) {
      var c = t.coverage || 0;
      return '<li><button type="button" class="history__row' + (ui.current && ui.current.title === t.title ? ' is-on' : '') + '" data-check="' + esc(t.title) + '">' +
        '<span class="history__t">' + esc(t.title) + '</span>' +
        '<span class="meter__bar"><i style="width:' + Math.round(c * 100) + '%; background:' + U.heat(c) + '"></i></span>' +
        '<b>' + Math.round(c * 100) + '%</b></button></li>';
    }).join('') + '</ul>';
  }

  function quickPicks(d) {
    var seen = {}, out = [];
    var LEVEL = /^(junior|senior|lead|principal|staff|associate|intern|jr\.?|sr\.?)\s+/i;
    d.matches.map(function (m) { return m.title; }).concat(d.alternatives.map(function (a) { return a.title; })).forEach(function (t) {
      t = t.replace(LEVEL, '').replace(LEVEL, '');
      var k = t.toLowerCase();
      if (!seen[k] && out.length < 6) { seen[k] = 1; out.push(t); }
    });
    var el = $('targetQuick');
    el.hidden = !out.length;
    el.innerHTML = out.length ? '<span class="quick__h">Try one of these:</span>' + out.map(function (t) {
      return '<button type="button" class="quick" data-check="' + esc(t) + '">' + esc(t) + '</button>';
    }).join('') : '';
  }

  function target(t) {
    var el = $('targetBody');
    ui.current = t || null;
    if (!t) {
      el.innerHTML = '<p class="muted mb-0">Type a job title on the right to see the skills it usually asks for and which of them you are missing. Any field works: nursing, accounting, teaching, engineering and so on.</p>';
      history();
      return;
    }
    if (!t.required_skills.length) {
      var sug = t.suggestions || [];
      el.innerHTML = '<h4 class="target__title">' + esc(t.title) + '</h4>' +
        '<p class="muted">No postings with this title were found, so there is no skill list to compare with.</p>' +
        (sug.length ? '<p class="mb-2">Did you mean:</p><div class="quicks">' + sug.map(function (x) {
          return '<button type="button" class="quick" data-check="' + esc(x) + '">' + esc(x) + '</button>';
        }).join('') + '</div>' : '<p class="muted mb-0">Try a shorter or more common title.</p>');
      history();
      return;
    }
    var c = t.coverage || 0, r = readiness(c), have = t.matched_skills;
    el.innerHTML =
      '<div class="target__top"><h4 class="target__title">' + esc(t.title) + '</h4>' +
      '<span class="ready" style="--c:' + r[2] + '">' + r[1] + '</span></div>' +
      '<p class="target__sub">' + r[3] + '</p>' +
      strip(have.length, t.missing_skills.length) +
      '<p class="target__cov"><strong><span class="count" data-to="' + Math.round(c * 100) + '">' + Math.round(c * 100) + '</span>%</strong> covered: you have <strong>' + have.length +
        ' of ' + t.required_skills.length + '</strong> of the skills this job usually asks for.</p>' +
      '<div class="chips">' + chips(have, 'have') + chips(t.missing_skills, 'miss', have.length) + '</div>' +
      (t.missing_skills.length ? '<h5 class="target__h">Learn these first</h5><ol class="learnlist">' + t.missing_skills.slice(0, 5).map(function (s, i) {
        return '<li style="--i:' + i + '">' + esc(U.pretty(s)) + '</li>';
      }).join('') + '</ol><button type="button" class="btn btn-ghost btn-sm" id="copyMissing">Copy missing skills</button>' : '<p class="ok-note">Nothing is missing from the usual list.</p>') +
      '<p class="target__src">' + (t.postings ? 'Based on ' + t.postings + (t.postings === 1 ? ' posting' : ' postings') + ' with this title' +
        (t.companies.length ? ', for example at ' + esc(t.companies.join(', ')) : '') + '.' : '') + '</p>';
    U.countUp(el, 800);
    history();
  }

  function alternatives(d) {
    JM.charts.purge($('plotAlt'));
    JM.charts.alternatives($('plotAlt'), d.alternatives);
  }

  /* ---------- public ---------- */

  function results(data, opts) {
    ui.data = data;
    ui.selected = data.matches[0] || null;
    ui.sort = 'score';
    ui.minScore = 0;
    ui.query = '';
    ui.open = {};
    ui.checked = [];
    $('sortBy').value = 'score';
    $('jobSearch').value = '';
    var bestPct = data.matches.length ? U.pct(data.matches[0].match_score) : 0;
    var maxMin = Math.max(5, Math.floor(bestPct / 5) * 5);
    $('minScore').max = String(maxMin);
    $('minScore').value = 0;
    $('minScoreOut').textContent = '0%';
    $('presets').querySelector('[data-min="good"]').dataset.val = String(Math.min(55, maxMin));
    $('presets').querySelector('[data-min="strong"]').dataset.val = String(Math.min(75, maxMin));

    var root = $('results');
    root.classList.add('is-fresh');
    $('resultsTitle').textContent = opts.fileName ? 'Results for ' + opts.fileName : 'Results';
    // A notice is shown when the results are not from real data: demo mode, or a backend running on sample jobs.
    var notice = $('demoNotice');
    if (opts.mode === 'demo') {
      $('noticeLead').textContent = 'These are sample results.';
      $('noticeText').textContent = 'The backend is not connected, so nothing below is based on your file. Start the Flask server to analyze a real resume.';
      notice.hidden = false;
    } else if (data.dataset_note) {
      $('noticeLead').textContent = 'Sample jobs.';
      $('noticeText').textContent = data.dataset_note;
      notice.hidden = false;
    } else {
      notice.hidden = true;
    }

    summary(data);
    kpis(data);
    resumeSkills(data);
    jobList(true);
    root.hidden = false;           // charts need a visible container to measure their width
    detail();
    skillsToLearn(data);
    remember(data.target_job);
    target(data.target_job);
    quickPicks(data);
    alternatives(data);
    $('disclaimer').textContent = data.disclaimer;
  }

  function selectJob(index) {
    ui.selected = ui.data.matches[index];
    jobList(false);
    detail();
  }

  // Opens or closes the description under one job card without redrawing the list, so the panel can slide.
  function toggleAbout(index) {
    var m = ui.data.matches[index];
    if (!m) return;
    var on = !ui.open[m.job_id];
    ui.open[m.job_id] = on;
    var li = $('jobList').querySelector('li[data-about="' + index + '"]');
    if (!li) return;
    li.querySelector('.job__desc').classList.toggle('is-open', on);
    var btn = li.querySelector('.job__about');
    btn.setAttribute('aria-expanded', String(on));
    btn.querySelector('.job__about-txt').textContent = on ? 'Hide job description' : 'About this job';
  }

  // Redraws the list and slides every card from its old place to its new one, so a change in sorting or
  // filtering is visible instead of a silent swap.
  function refreshList() {
    var list = $('jobList'), before = {};
    var animate = !U.reducedMotion();
    if (animate) [].forEach.call(list.children, function (li) { before[li.dataset.jid] = li.getBoundingClientRect().top; });
    jobList(false);
    if (!animate) return;
    [].forEach.call(list.children, function (li) {
      var old = before[li.dataset.jid];
      if (old == null) { li.classList.add('pop'); return; }
      var dy = old - li.getBoundingClientRect().top;
      if (!dy) return;
      li.style.transition = 'none'; li.style.transform = 'translateY(' + dy + 'px)';
      requestAnimationFrame(function () {
        li.style.transition = 'transform .45s cubic-bezier(.2,.8,.2,1)'; li.style.transform = '';
        setTimeout(function () { li.style.transition = ''; }, 500);
      });
    });
  }
  function setSort(v) { ui.sort = v; refreshList(); }
  function setMin(v) {
    ui.minScore = Number(v) || 0;
    $('minScoreOut').textContent = ui.minScore + '%';
    $('minScore').value = ui.minScore;
    refreshList();
  }
  function setQuery(v) { ui.query = v || ''; refreshList(); }
  function resetFilters() {
    ui.sort = 'score'; ui.minScore = 0; ui.query = '';
    $('sortBy').value = 'score'; $('minScore').value = 0; $('minScoreOut').textContent = '0%'; $('jobSearch').value = '';
    refreshList();
  }
  function setTarget(t) { var n = U.normalizeTarget(t); remember(n); target(n); }
  function state() { return ui; }

  return { setQuery: setQuery, resetFilters: resetFilters, setTarget: setTarget, state: state, results: results, selectJob: selectJob, toggleAbout: toggleAbout, setSort: setSort, setMin: setMin, target: target };
})();
