/* Talks to the Flask backend (or to the demo data).
   Contract: POST /api/match  multipart form: resume (PDF), target_job (optional), top_k (optional)
   Response: see docs/contracts.md (resume_skills, matches[], target_job, alternatives[], disclaimer). */
window.JM = window.JM || {};

JM.api = (function () {
  var cfg = JM.config;

  function ApiError(kind, message) {
    var e = new Error(message);
    e.kind = kind;          // 'network' | 'server'
    return e;
  }

  function base() { return cfg.apiBase || location.origin; }

  function ping() {
    var ctrl = new AbortController();
    var timer = setTimeout(function () { ctrl.abort(); }, cfg.healthTimeoutMs);
    return fetch(cfg.apiBase + cfg.healthPath, { signal: ctrl.signal })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        if (j && j.status === 'ok') { JM.state.jobCount = j.jobs || 0; JM.state.dataset = j.dataset || ''; }
        return !!(j && j.status === 'ok');
      })
      .catch(function () { return false; })
      .then(function (ok) { clearTimeout(timer); return ok; });
  }

  // Decides between live and demo mode once, when the page opens.
  function init() {
    if (cfg.mode === 'demo') { JM.state.mode = 'demo'; return Promise.resolve('demo'); }
    if (cfg.mode === 'live') { JM.state.mode = 'live'; return Promise.resolve('live'); }
    return ping().then(function (ok) {
      JM.state.mode = ok ? 'live' : 'demo';
      return JM.state.mode;
    });
  }

  function analyze(opts) {
    if (JM.state.mode === 'demo') return JM.mock.analyze(opts);

    var fd = new FormData();
    fd.append('resume', opts.file);
    if (opts.targetJob) fd.append('target_job', opts.targetJob);
    fd.append('top_k', String(opts.topK));

    return fetch(cfg.apiBase + cfg.matchPath, { method: 'POST', body: fd })
      .catch(function () {
        throw ApiError('network', 'Can’t reach the server at ' + base() + '.');
      })
      .then(function (res) {
        return res.json().catch(function () { return null; }).then(function (body) {
          if (!res.ok || !body || body.status === 'error') {
            throw ApiError('server', (body && body.message) || 'The server returned an error (' + res.status + ').');
          }
          return body;
        });
      });
  }

  // Job title suggestions for the autocomplete boxes. Never rejects: no suggestions is a normal answer.
  function titles(q) {
    if (JM.state.mode === 'demo') return Promise.resolve(JM.mock.titles(q, 8));
    return fetch(cfg.apiBase + cfg.titlesPath + '?limit=8&q=' + encodeURIComponent(q || ''))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return j && Array.isArray(j.titles) ? j.titles : []; })
      .catch(function () { return []; });
  }

  // Checks one job title against the skills already found on the resume. The PDF is not sent again.
  function target(title, skills) {
    if (JM.state.mode === 'demo') return JM.mock.target(title, skills);
    return fetch(cfg.apiBase + cfg.targetPath, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: title, skills: skills })
    })
      .catch(function () { throw ApiError('network', 'Can’t reach the server at ' + base() + '.'); })
      .then(function (res) {
        return res.json().catch(function () { return null; }).then(function (body) {
          if (!res.ok || !body || body.status === 'error') {
            throw ApiError('server', (body && body.message) || 'The server returned an error (' + res.status + ').');
          }
          return body.target_job;
        });
      });
  }


  function atsCheck(file) {
    var fd = new FormData(); fd.append('resume', file);
    return fetch(cfg.apiBase + '/api/ats-check', { method: 'POST', body: fd })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.status === 'error') throw ApiError('server', j.message || 'ATS check failed.'); return j; }); })
      .catch(function (e) { if (e.kind) throw e; throw ApiError('network', 'Could not run the resume readiness check.'); });
  }

  // Fetch external job-board feeds now and rank them against the selected resume.
  function liveMatch(opts) {
    if (JM.state.mode !== 'live') {
      return Promise.reject(ApiError('server', 'Start the Flask backend to search live external jobs.'));
    }
    var fd = new FormData();
    fd.append('resume', opts.file);
    fd.append('q', opts.query || '');
    fd.append('region', opts.region || 'worldwide');
    fd.append('location', opts.location || '');
    fd.append('work_mode', opts.workMode || 'any');
    return fetch(cfg.apiBase + '/api/live-match', { method: 'POST', body: fd })
      .catch(function () { throw ApiError('network', 'Could not reach the live job search service.'); })
      .then(function (res) {
        return res.json().catch(function () { return null; }).then(function (body) {
          if (!res.ok || !body || body.status === 'error') {
            throw ApiError('server', (body && body.message) || 'Live search failed (' + res.status + ').');
          }
          return body;
        });
      });
  }

  function trackerRequest(path, method, body) {
    return fetch(cfg.apiBase + path, { method: method || 'GET', headers: body ? { 'Content-Type': 'application/json' } : {}, body: body ? JSON.stringify(body) : undefined })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw ApiError('server', j.message || 'Request failed.'); return j; }); });
  }
  function tracker() { return trackerRequest('/api/tracker'); }
  function saveJob(job) { return trackerRequest('/api/tracker', 'POST', job); }
  function updateApplication(id, status, notes) { return trackerRequest('/api/tracker/' + encodeURIComponent(id), 'PATCH', { status: status, notes: notes || '' }); }
  function deleteApplication(id) { return trackerRequest('/api/tracker/' + encodeURIComponent(id), 'DELETE'); }
  function saveAlert(keyword, region) { return trackerRequest('/api/alerts', 'POST', { keyword: keyword, region: region }); }
  function deleteAlert(id) { return trackerRequest('/api/alerts/' + encodeURIComponent(id), 'DELETE'); }

  return { init: init, analyze: analyze, base: base, titles: titles, target: target, liveMatch: liveMatch,
    tracker: tracker, saveJob: saveJob, updateApplication: updateApplication, deleteApplication: deleteApplication, atsCheck: atsCheck,
    saveAlert: saveAlert, deleteAlert: deleteAlert };
})();
