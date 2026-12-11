/* Wires the page together: upload form, loading, errors, results actions. */
(function () {
  var U = JM.util, cfg = JM.config, S = JM.state;
  var $ = function (id) { return document.getElementById(id); };

  var els = {
    form: $('uploadForm'), input: $('resumeInput'), drop: $('drop'), chip: $('fileChip'),
    chipName: $('fileName'), chipSize: $('fileSize'), remove: $('fileRemove'),
    target: $('targetJob'), topK: $('topK'), error: $('formError'), submit: $('submitBtn'),
    privacy: $('privacyNote'), pill: $('modePill'), results: $('results')
  };

  /* ---------- mode pill and privacy note ---------- */

  function showMode() {
    var m = S.mode;
    els.pill.dataset.mode = m;
    els.pill.textContent = m === 'live' ? 'Server connected' : m === 'demo' ? 'Demo data' : 'Checking server';
    els.pill.title = m === 'live' ? 'Resumes are analyzed by the backend at ' + JM.api.base()
      : m === 'demo' ? 'The backend was not found, so sample results are shown.' : '';
    els.privacy.textContent = m === 'live'
      ? 'Your PDF is sent to the server at ' + JM.api.base() + ' to be analyzed.'
      : m === 'demo' ? 'Demo mode: your file stays in your browser and the results are sample data.' : '';
  }

  /* ---------- file handling ---------- */

  function clearError() { els.error.hidden = true; els.error.innerHTML = ''; }

  function showError(message, offerDemo) {
    els.error.innerHTML = '<span>' + U.esc(message) + '</span>' +
      (offerDemo ? ' <button type="button" class="linklike" id="useDemo">Use demo data</button>' : '');
    els.error.hidden = false;
    var b = $('useDemo');
    if (b) b.addEventListener('click', function () {
      S.mode = 'demo'; showMode(); clearError(); submit();
    });
  }

  function validate(file) {
    if (!file) return 'Choose a PDF resume to analyze.';
    var isPdf = file.type === 'application/pdf' || /\.pdf$/i.test(file.name);
    if (!isPdf) return 'Upload a PDF file. Other formats like Word documents are not supported.';
    if (file.size === 0) return 'This file is empty. Choose a different PDF.';
    if (file.size > cfg.maxFileMB * 1024 * 1024) {
      return 'This file is ' + U.fmtSize(file.size) + '. The limit is ' + cfg.maxFileMB + ' MB.';
    }
    return '';
  }

  // A real PDF starts with the five characters %PDF-. This catches a renamed Word or image file before it is sent.
  function hasPdfHeader(file) {
    return new Promise(function (resolve) {
      try {
        var r = new FileReader();
        r.onload = function () { resolve(String(r.result).indexOf('%PDF-') === 0); };
        r.onerror = function () { resolve(true); };      // cannot read it here: let the server decide
        r.readAsText(file.slice(0, 5));
      } catch (e) { resolve(true); }
    });
  }

  function setFile(file) {
    clearError();
    var problem = file ? validate(file) : '';
    if (problem) { showError(problem); file = null; }
    if (file) {
      var chosen = file;
      hasPdfHeader(chosen).then(function (ok) {
        if (!ok && S.file === chosen) {
          setFile(null);
          showError('This file is named like a PDF but is not one. Export your resume as PDF and try again.');
        }
      });
    }
    S.file = file || null;
    S.fileName = file ? file.name : '';
    els.chip.hidden = !file;
    els.drop.hidden = !!file;
    if (file) { els.chipName.textContent = file.name; els.chipSize.textContent = U.fmtSize(file.size); }
    else { els.input.value = ''; }
  }

  els.input.addEventListener('change', function () { setFile(els.input.files[0]); });
  els.remove.addEventListener('click', function () { setFile(null); els.input.focus(); });

  // A PDF can be dropped anywhere on the page. The listeners sit on the document and run first (capture phase), so they
  // do not depend on which element is under the pointer, and the browser never opens the dropped file by itself.
  function hasFiles(e) { return e.dataTransfer && [].indexOf.call(e.dataTransfer.types || [], 'Files') !== -1; }
  var dragDepth = 0;
  function dragging(on) { document.body.classList.toggle('is-dragging', on); }
  document.addEventListener('dragenter', function (e) {
    if (!hasFiles(e)) return;
    dragDepth++; dragging(true);
  }, true);
  document.addEventListener('dragleave', function (e) {
    if (!hasFiles(e)) return;
    dragDepth = Math.max(0, dragDepth - 1);
    if (!dragDepth) dragging(false);
  }, true);
  document.addEventListener('dragover', function (e) {
    if (!hasFiles(e)) return;
    e.preventDefault();
    try { e.dataTransfer.dropEffect = 'copy'; } catch (x) { /* ignore */ }
  }, true);
  document.addEventListener('drop', function (e) {
    if (!hasFiles(e)) return;
    e.preventDefault();
    dragDepth = 0; dragging(false);
    var files = e.dataTransfer.files;
    if (!files || !files.length) return;
    var f = files[0];
    setFile(f);
    if (files.length > 1 && S.file) showError('Drop one PDF at a time. Using the first file: ' + f.name + '.');
    $('analyze').scrollIntoView({ behavior: U.reducedMotion() ? 'auto' : 'smooth', block: 'start' });
  }, true);

  /* ---------- analyze ---------- */

  // While the server works, the file card shows a scan line and a changing status, so the wait has a shape.
  var SCAN_STEPS = ['Reading your resume', 'Finding your skills', 'Comparing with job postings', 'Ranking the best matches'];
  var scanTimer = null;

  function scanning(on) {
    var line = $('scanStatus');
    clearInterval(scanTimer);
    els.chip.classList.toggle('is-scanning', on);
    if (!on) { line.hidden = true; return; }
    var i = 0;
    line.hidden = false;
    line.textContent = SCAN_STEPS[0] + '...';
    scanTimer = setInterval(function () {
      i = Math.min(i + 1, SCAN_STEPS.length - 1);
      line.textContent = SCAN_STEPS[i] + '...';
    }, 1400);
  }

  function setLoading(on) {
    scanning(on);
    els.submit.disabled = on;
    els.submit.innerHTML = on
      ? '<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Analyzing resume'
      : 'Analyze resume';
    els.form.setAttribute('aria-busy', on ? 'true' : 'false');
  }

  function submit() {
    clearError();
    var problem = validate(S.file);
    if (problem && S.mode !== 'demo') { showError(problem); return; }
    // In demo mode a file is not required to look around; the sample data does not use it.
    setLoading(true);
    JM.api.analyze({ file: S.file, targetJob: els.target.value.trim(), topK: Number(els.topK.value) })
      .then(function (raw) {
        S.data = U.normalize(raw);
        els.chip.classList.add('is-done');
        setTimeout(function () { els.chip.classList.remove('is-done'); }, 1600);
        JM.render.results(S.data, { mode: S.mode, fileName: S.fileName });
        renderCareerInsights(); loadTracker();
        JM.hero.showResults(S.data);
        $('navResults').hidden = false;
        els.results.scrollIntoView({ behavior: U.reducedMotion() ? 'auto' : 'smooth', block: 'start' });
        $('resultsTitle').focus({ preventScroll: true });
      })
      .catch(function (err) {
        var live = S.mode === 'live';
        if (err && err.kind === 'network') {
          showError(err.message + ' Start the Flask backend and try again.', live);
        } else {
          showError((err && err.message) || 'Something went wrong. Try again.', false);
        }
      })
      .then(function () { setLoading(false); });
  }

  els.form.addEventListener('submit', function (e) { e.preventDefault(); submit(); });

  /* ---------- live external job search ---------- */
  $('liveSearchBtn').addEventListener('click', function () {
    var status = $('liveSearchStatus');
    var button = $('liveSearchBtn');
    if (!S.file) { status.textContent = 'Upload and analyze a PDF resume first, then search live jobs.'; return; }
    if (S.mode !== 'live') { status.textContent = 'Live search needs the Flask backend. Open this page at http://127.0.0.1:5000/ and restart the server.'; return; }
    button.disabled = true;
    button.textContent = 'Searching live feeds…';
    status.textContent = 'Contacting external job providers and ranking listings against your resume. This can take several seconds.';
    JM.api.liveMatch({ file: S.file, query: $('liveQuery').value.trim(), region: $('liveRegion').value, location: $('liveLocation').value.trim(), workMode: $('liveWorkMode').value })
      .then(function (raw) {
        S.data = U.normalize(raw);
        if (!S.data.matches.length) {
          status.textContent = raw.message || 'No live jobs matched. Try a broader search or Worldwide.';
        } else {
          status.textContent = 'Found ' + S.data.matches.length + ' live listings. Provider updates may be delayed; check the external listing before applying. ' + (S.data.provider_notes || []).join(' ');
        }
        JM.render.results(S.data, { mode: S.mode, fileName: S.fileName });
        renderCareerInsights(); loadTracker();
        JM.hero.showResults(S.data);
      })
      .catch(function (err) { status.textContent = (err && err.message) || 'Live job search failed. Check your internet connection.'; })
      .then(function () { button.disabled = false; button.textContent = 'Find live jobs'; });
  });

  /* ---------- career toolkit ---------- */
  function renderCareerInsights() {
    if (!S.data) return;
    var skills = S.data.resume_skills || [];
    $('atsScore').textContent = 'Checking resume structure…';
    $('atsTips').innerHTML = '<li>Checking contact details, sections, content length and measurable achievements.</li>';
    if (S.mode === 'live' && S.file) {
      JM.api.atsCheck(S.file).then(function (a) {
        $('atsScore').textContent = 'Resume readiness: ' + a.score + '/100';
        $('atsMeterFill').style.width = a.score + '%';
        var failed = (a.checks || []).filter(function (x) { return !x.passed; });
        $('atsTips').innerHTML = (failed.length ? failed.map(function (x) { return '<li><strong>' + U.esc(x.name) + ':</strong> ' + U.esc(x.tip) + '</li>'; }) : ['<li>All checklist items passed. Continue tailoring keywords to each job description.</li>']).join('');
        $('atsDisclaimer').textContent = a.note + ' Words: ' + a.word_count + ' · Skills detected: ' + a.skills_found;
      }).catch(function (e) { $('atsScore').textContent = 'ATS check unavailable'; $('atsTips').innerHTML = '<li>' + U.esc(e.message) + '</li>'; });
    } else {
      $('atsScore').textContent = 'Demo mode — connect backend for ATS checks';
      $('atsMeterFill').style.width = '0%';
      $('atsTips').innerHTML = '<li>Start the Flask backend and analyze a real PDF to run the checklist.</li>';
    }
    var missing = [];
    (S.data.matches || []).slice(0, 8).forEach(function (j) { (j.missing_skills || []).forEach(function (x) { if (missing.indexOf(x) < 0) missing.push(x); }); });
    $('roadmapIntro').textContent = missing.length ? 'Skills frequently requested by matching jobs but not detected in your resume:' : 'Your resume skills were not enough to identify clear gaps. Try a live search for a target role.';
    $('roadmapList').innerHTML = missing.slice(0, 8).map(function (x, i) { return '<li><strong>' + U.esc(U.pretty(x)) + '</strong> — learn the basics, complete a small project, then add evidence to your portfolio.</li>'; }).join('');
  }
  function loadTracker() {
    if (S.mode !== 'live') return;
    JM.api.tracker().then(function (data) {
      var st = data.stats || {};
      $('trackerStats').innerHTML = ['Saved jobs: '+(st.saved||0), 'Applied: '+(st.applied||0), 'Interviews: '+(st.interviews||0), 'Offers: '+(st.offers||0), 'Total tracked: '+(st.total||0)].map(function(x){return '<span>'+U.esc(x)+'</span>';}).join('');
      $('applicationList').innerHTML = (data.applications || []).map(function (a) {
        return '<div class="application-row" data-app-id="'+U.esc(a.id)+'"><div><strong>'+U.esc(a.title)+'</strong><small>'+U.esc([a.company,a.location].filter(Boolean).join(' · '))+'</small>'+(a.url?'<a href="'+U.esc(a.url)+'" target="_blank" rel="noopener">Open listing</a>':'')+'</div><select class="form-select form-select-sm app-status"><option '+(a.status==='Saved'?'selected':'')+'>Saved</option><option '+(a.status==='Applied'?'selected':'')+'>Applied</option><option '+(a.status==='Interview'?'selected':'')+'>Interview</option><option '+(a.status==='Rejected'?'selected':'')+'>Rejected</option><option '+(a.status==='Selected'?'selected':'')+'>Selected</option></select><button class="btn btn-ghost btn-sm app-delete" type="button">Remove</button></div>';
      }).join('') || 'No saved applications yet.';
      $('alertList').innerHTML = (data.alerts || []).map(function(a){return '<li data-alert-id="'+U.esc(a.id)+'">'+U.esc(a.keyword)+' · '+U.esc(a.region)+' <button type="button" class="linkbtn alert-delete">Remove</button></li>';}).join('') || '<li>No saved searches yet.</li>';
    }).catch(function(){});
  }
  function saveTrackedJob(job, button) {
    if (S.mode !== 'live') { alert('Start the Flask backend to save jobs.'); return; }
    button.disabled = true;
    JM.api.saveJob({title:job.title, company:job.company, location:job.location, url:job.apply_url}).then(function(){button.textContent='Saved';loadTracker();}).catch(function(e){button.disabled=false;alert(e.message);});
  }
  $('makeLetter').addEventListener('click', function () {
    var job = JM.render.state().selected || (S.data && S.data.matches[0]);
    if (!S.data || !job) { $('coverLetter').value='Analyze a resume and select a job first.'; return; }
    var skills = (job.matched_skills || S.data.resume_skills || []).slice(0,8).join(', ');
    var missing = (job.missing_skills || []).slice(0,3).join(', ');
    $('coverLetter').value = 'Dear Hiring Team,\n\nI am writing to express my interest in the ' + job.title + ' position' + (job.company ? ' at ' + job.company : '') + '. My background includes ' + (skills || 'relevant skills and experience') + '.\n\nI have reviewed the role requirements and am interested in contributing through practical problem-solving, collaboration and continuous learning. ' + (missing ? 'I am also actively developing my knowledge of ' + missing + '. ' : '') + 'I would welcome the opportunity to discuss how my experience aligns with your requirements.\n\nThank you for your time and consideration.\n\nSincerely,\n[Your Name]';
  });
  $('copyLetter').addEventListener('click', function(){var t=$('coverLetter').value;if(navigator.clipboard&&t)navigator.clipboard.writeText(t).then(function(){$('copyLetter').textContent='Copied';setTimeout(function(){$('copyLetter').textContent='Copy draft';},1200);});});
  $('alertForm').addEventListener('submit', function(e){e.preventDefault();if(S.mode!=='live'){alert('Start the Flask backend to save alerts.');return;}JM.api.saveAlert($('alertKeyword').value.trim(),$('alertRegion').value).then(function(){$('alertKeyword').value='';loadTracker();}).catch(function(x){alert(x.message);});});
  $('checkAlerts').addEventListener('click',function(){
    if(!S.file){$('alertCheckStatus').textContent='Upload and analyze a PDF resume first.';return;}
    if(S.mode!=='live'){ $('alertCheckStatus').textContent='Start the Flask backend to check alerts.';return; }
    $('checkAlerts').disabled=true;$('alertCheckStatus').textContent='Checking saved searches against current provider feeds…';
    JM.api.tracker().then(function(d){var alerts=d.alerts||[];if(!alerts.length){$('alertCheckStatus').textContent='No saved searches yet.';return null;}return Promise.all(alerts.map(function(a){return JM.api.liveMatch({file:S.file,query:a.keyword,region:a.region}).then(function(r){return {keyword:a.keyword,count:(r.matches||[]).length};}).catch(function(){return {keyword:a.keyword,count:0,failed:true};});}));})
      .then(function(rows){if(!rows)return;$('alertCheckStatus').textContent=rows.map(function(x){return x.keyword+': '+(x.failed?'provider unavailable':x.count+' matching listings');}).join(' · ');})
      .catch(function(){$('alertCheckStatus').textContent='Could not check saved searches. Try again.';})
      .then(function(){$('checkAlerts').disabled=false;});
  });
  $('applicationList').addEventListener('change',function(e){if(!e.target.matches('.app-status'))return;var row=e.target.closest('[data-app-id]');JM.api.updateApplication(row.dataset.appId,e.target.value,'').then(loadTracker);});
  $('applicationList').addEventListener('click',function(e){if(!e.target.matches('.app-delete'))return;var row=e.target.closest('[data-app-id]');JM.api.deleteApplication(row.dataset.appId).then(loadTracker);});
  $('alertList').addEventListener('click',function(e){if(!e.target.matches('.alert-delete'))return;var row=e.target.closest('[data-alert-id]');JM.api.deleteAlert(row.dataset.alertId).then(loadTracker);});

  /* ---------- results actions ---------- */

  $('jobList').addEventListener('click', function (e) {
    var save = e.target.closest('[data-save-rank]');
    if (save) { var job = S.data && S.data.matches[Number(save.dataset.saveRank)]; if (job) saveTrackedJob(job, save); return; }
    var more = e.target.closest('.job__about');
    if (more) { JM.render.toggleAbout(Number(more.dataset.aboutBtn)); return; }
    var btn = e.target.closest('.job');
    if (btn) JM.render.selectJob(Number(btn.dataset.rank));
  });
  $('sortBy').addEventListener('change', function (e) { JM.render.setSort(e.target.value); });
  $('minScore').addEventListener('input', function (e) { JM.render.setMin(e.target.value); });
  $('jobSearch').addEventListener('input', function (e) { JM.render.setQuery(e.target.value); });
  $('presets').addEventListener('click', function (e) {
    var b = e.target.closest('.preset');
    if (b) JM.render.setMin(b.dataset.val);
  });
  $('resetFilters').addEventListener('click', function () { JM.render.resetFilters(); });
  $('emptyReset').addEventListener('click', function () { JM.render.resetFilters(); });

  $('btnJson').addEventListener('click', function () {
    var blob = new Blob([JSON.stringify(S.data, null, 2)], { type: 'application/json' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'jobmatch-results.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });
  $('btnPrint').addEventListener('click', function () { JM.report.print(); });
  $('btnReset').addEventListener('click', function () {
    els.results.hidden = true;
    els.results.classList.remove('is-fresh');
    S.data = null;
    $('navResults').hidden = true;
    JM.hero.reset();
    setFile(null);
    els.target.value = '';
    $('analyze').scrollIntoView({ behavior: U.reducedMotion() ? 'auto' : 'smooth' });
    els.input.focus({ preventScroll: true });
  });

  // Check a job title against the skills already found on the resume. The PDF is not sent again.
  var checkBusy = false;
  function checkTarget(title) {
    var msg = $('targetMsg');
    msg.textContent = '';
    title = (title || '').trim();
    if (!title) { msg.textContent = 'Enter a job title first.'; return; }
    if (!S.data) return;
    if (checkBusy) return;
    checkBusy = true;
    var btn = $('targetBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Checking';
    $('targetBody').classList.add('is-busy');
    JM.api.target(title, S.data.resume_skills)
      .then(function (t) {
        $('targetInput').value = title;
        JM.render.setTarget(t);
        S.data.target_job = JM.render.state().current;
      })
      .catch(function (err) { msg.textContent = (err && err.message) || 'Could not check this job title.'; })
      .then(function () {
        checkBusy = false; btn.disabled = false; btn.textContent = 'Check job';
        $('targetBody').classList.remove('is-busy');
      });
  }
  $('targetForm').addEventListener('submit', function (e) { e.preventDefault(); checkTarget($('targetInput').value); });
  $('targetSection').addEventListener('click', function (e) {
    var q = e.target.closest('[data-check]');
    if (q) { checkTarget(q.dataset.check); return; }
    if (e.target.id === 'copyMissing') {
      var t = JM.render.state().current;
      var text = t ? t.missing_skills.map(U.pretty).join(', ') : '';
      var done = function () { e.target.textContent = 'Copied'; setTimeout(function () { e.target.textContent = 'Copy missing skills'; }, 1500); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
    }
  });

  JM.suggest.attach($('targetJob'));
  JM.suggest.attach($('targetInput'), { onPick: function (t) { checkTarget(t); } });

  /* ---------- your branding and the menu ---------- */

  (function brand() {
    var b = cfg.brand || {};
    var set = function (id, text) { var el = $(id); if (el) el.textContent = text; };
    set('brandName', b.name || 'JobMatch'); set('footName', b.name || 'JobMatch'); set('footOwner', b.owner || '');
    set('aboutTeam', [b.team, b.supervisor].filter(Boolean).join('. '));
    if (b.name) document.title = b.name + ': resume to job matching';
    // Show a logo only if the file really exists; otherwise the built-in mark stays.
    function tryLogo(img, mark) {
      if (!b.logo) return;
      var probe = new Image(), second = false;
      probe.onload = function () { img.src = probe.src; img.hidden = false; if (mark) mark.style.display = 'none'; };
      probe.onerror = function () {
        if (!second && b.logoFallback) { second = true; probe.src = b.logoFallback; }
      };
      probe.src = b.logo;
    }
    tryLogo($('brandLogo'), $('brandMark'));
    tryLogo($('footLogo'), null);
  })();

  var nav = $('topnav'), menuBtn = $('menuBtn');
  menuBtn.addEventListener('click', function () {
    var on = !nav.classList.contains('is-open');
    nav.classList.toggle('is-open', on);
    menuBtn.setAttribute('aria-expanded', String(on));
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a')) { nav.classList.remove('is-open'); menuBtn.setAttribute('aria-expanded', 'false'); }
  });

  // The menu item of the section on screen is underlined.
  if ('IntersectionObserver' in window) {
    var links = {};
    [].forEach.call(nav.querySelectorAll('a'), function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        Object.keys(links).forEach(function (k) { links[k].classList.toggle('is-here', k === en.target.id); });
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    Object.keys(links).forEach(function (k) { var sec = $(k); if (sec) spy.observe(sec); });
  }

  // About: say how many postings the loaded dataset holds.
  function updateAbout() {
    if (S.mode === 'live' && S.jobCount) {
      $('aboutData').textContent = S.jobCount.toLocaleString() + ' baseline postings from the bundled ' +
        (S.dataset === 'sample' ? 'sample dataset. ' : 'prepared dataset. ') +
        'Use Find live jobs to fetch external listings from Arbeitnow and Remotive when you search.';
    }
  }

  /* ---------- start ---------- */

  var sel = els.topK;
  cfg.topKOptions.forEach(function (n) {
    var o = document.createElement('option');
    o.value = n; o.textContent = n + ' jobs';
    if (n === cfg.defaultTopK) o.selected = true;
    sel.appendChild(o);
  });

  showMode();
  JM.api.init().then(function () { showMode(); updateAbout(); });

  /* ---------- page motion ---------- */

  JM.hero.init();

  // The step icons draw in when they scroll into view. Without script or without IntersectionObserver nothing is hidden.
  var stepItems = document.querySelectorAll('.steps li');
  if ('IntersectionObserver' in window && !U.reducedMotion()) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.35 });
    [].forEach.call(stepItems, function (li) { li.classList.add('will-reveal'); io.observe(li); });
  }
})();
