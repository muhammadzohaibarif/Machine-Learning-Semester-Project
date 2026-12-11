/* Small helpers shared by the other scripts. */
window.JM = window.JM || {};

JM.util = (function () {
  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

  // Everything that comes from the backend (job titles, skills) is escaped before it is put in HTML.
  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (c) { return ESC[c]; });
  }

  var SPECIAL = {
    'sql': 'SQL', 'nlp': 'NLP', 'aws': 'AWS', 'html': 'HTML', 'css': 'CSS', 'api': 'API', 'apis': 'APIs',
    'rest': 'REST', 'ci/cd': 'CI/CD', 'mlops': 'MLOps', 'ui': 'UI', 'ux': 'UX', 'qa': 'QA', 'c++': 'C++',
    'javascript': 'JavaScript', 'typescript': 'TypeScript', 'pytorch': 'PyTorch', 'tensorflow': 'TensorFlow',
    'postgresql': 'PostgreSQL', 'mysql': 'MySQL', 'github': 'GitHub', 'opencv': 'OpenCV', 'latex': 'LaTeX',
    'powerpoint': 'PowerPoint', 'power bi': 'Power BI', 'scikit-learn': 'scikit-learn', 'node.js': 'Node.js',
    'devops': 'DevOps', 'numpy': 'NumPy'
  };

  // "power bi" -> "Power BI", "data visualization" -> "Data visualization"
  function pretty(skill) {
    var s = String(skill || '').trim();
    var key = s.toLowerCase();
    if (SPECIAL[key]) return SPECIAL[key];
    var words = key.split(' ').map(function (w) { return SPECIAL[w] || w; });
    var out = words.join(' ');
    return out.charAt(0).toUpperCase() + out.slice(1);
  }

  function titleCase(text) {
    return String(text || '').split(' ').map(function (w) {
      return SPECIAL[w.toLowerCase()] || (w.charAt(0).toUpperCase() + w.slice(1));
    }).join(' ');
  }

  function pct(score) { return Math.round(score * 100); }

  // The label is always shown next to the colour, so colour is never the only signal.
  // Match score bands. The colours are the same red to green scale used for every fill on the page.
  function band(score) {
    if (score >= 0.75) return { key: 'strong', label: 'Strong fit', color: '#3DD68C' };
    if (score >= 0.55) return { key: 'good', label: 'Good fit', color: '#A3D94F' };
    if (score >= 0.35) return { key: 'partial', label: 'Partial fit', color: '#FFD60A' };
    if (score >= 0.2) return { key: 'weak', label: 'Weak fit', color: '#FF9F1C' };
    return { key: 'poor', label: 'Poor fit', color: '#FF5C5C' };
  }

  // Colour of a filled bar or ring, chosen by how full it is (0 to 1): red, orange, yellow, lime, green.
  function heat(ratio) {
    if (ratio == null) return '#FFD60A';
    if (ratio >= 0.8) return '#3DD68C';
    if (ratio >= 0.6) return '#A3D94F';
    if (ratio >= 0.4) return '#FFD60A';
    if (ratio >= 0.2) return '#FF9F1C';
    return '#FF5C5C';
  }

  // For "how often is this skill missing": the more jobs miss it, the hotter the colour.
  function heatNeed(ratio) {
    if (ratio >= 0.6) return '#FF5C5C';
    if (ratio >= 0.4) return '#FF9F1C';
    if (ratio >= 0.2) return '#FFD60A';
    return '#A3D94F';
  }

  // Numbers that count up from 0 to their final value. Elements: <b class="count" data-to="77">77</b>
  function countUp(root, ms) {
    var els = (root || document).querySelectorAll('.count[data-to]');
    var dur = ms || 900;
    [].forEach.call(els, function (el) {
      var to = parseFloat(el.getAttribute('data-to'));
      if (isNaN(to) || reducedMotion()) { el.textContent = isNaN(to) ? el.textContent : String(to); return; }
      var t0 = null;
      function tick(t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
        el.textContent = String(Math.round(to * e));
        if (k < 1) requestAnimationFrame(tick);
      }
      el.textContent = '0';
      requestAnimationFrame(tick);
    });
  }

  function coverage(job) {
    var total = job.matched_skills.length + job.missing_skills.length;
    return total ? job.matched_skills.length / total : null;
  }

  function fmtSize(bytes) {
    if (bytes < 1024 * 1024) return Math.max(1, Math.round(bytes / 1024)) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  }

  function reducedMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function normalizeTarget(t) {
    var list = function (v) { return Array.isArray(v) ? v.map(String) : []; };
    var required = list(t.required_skills), missing = list(t.missing_skills);
    var lower = missing.map(function (x) { return x.toLowerCase(); });
    var matched = t.matched_skills ? list(t.matched_skills)
      : required.filter(function (x) { return lower.indexOf(x.toLowerCase()) === -1; });
    return {
      title: String(t.title), required_skills: required, missing_skills: missing, matched_skills: matched,
      postings: Number(t.postings) || 0,
      coverage: required.length ? matched.length / required.length : null,
      companies: list(t.companies),
      suggestions: (Array.isArray(t.suggestions) ? t.suggestions : []).map(function (x) { return String(x.title || x); })
    };
  }

  // Makes any backend response safe to render: fixed types, sorted by score, scores between 0 and 1.
  function normalize(raw) {
    raw = raw || {};
    var num = function (v) { return Math.min(1, Math.max(0, Number(v) || 0)); };
    var list = function (v) { return Array.isArray(v) ? v.map(String) : []; };

    var matches = (Array.isArray(raw.matches) ? raw.matches : []).map(function (m, i) {
      return {
        job_id: m.job_id != null ? m.job_id : i,
        title: String(m.title || 'Untitled job'),
        company: String(m.company || ''),
        match_score: num(m.match_score),
        matched_skills: list(m.matched_skills),
        missing_skills: list(m.missing_skills),
        description: String(m.description || ''),
        location: String(m.location || ''),
        apply_url: /^https?:\/\//i.test(String(m.apply_url || '')) ? String(m.apply_url) : '',
        source: String(m.source || ''),
        posted_at: String(m.posted_at || ''),
        remote: !!m.remote
      };
    }).sort(function (a, b) { return b.match_score - a.match_score; });

    var target = null;
    if (raw.target_job && raw.target_job.title) {
      target = normalizeTarget(raw.target_job);
    }

    var alternatives = (Array.isArray(raw.alternatives) ? raw.alternatives : []).map(function (a) {
      return { title: String(a.title || 'Untitled role'), match_score: num(a.match_score) };
    }).sort(function (a, b) { return b.match_score - a.match_score; });

    return {
      resume_skills: list(raw.resume_skills),
      matches: matches,
      target_job: target,
      alternatives: alternatives,
      dataset_note: String(raw.dataset_note || ''),
      source: String(raw.source || ''),
      provider_notes: Array.isArray(raw.provider_notes) ? raw.provider_notes.map(String) : [],
      region: String(raw.region || ''),
      disclaimer: String(raw.disclaimer || 'Scores are similarity estimates, not a guarantee of suitability.')
    };
  }

  // How many of the shown jobs miss each skill, most common first.
  function missingSkillCounts(matches) {
    var counts = {};
    matches.forEach(function (m) {
      m.missing_skills.forEach(function (s) {
        var k = s.toLowerCase();
        counts[k] = (counts[k] || 0) + 1;
      });
    });
    return Object.keys(counts).map(function (k) { return { skill: k, count: counts[k] }; })
      .sort(function (a, b) { return b.count - a.count || a.skill.localeCompare(b.skill); });
  }

  return { esc: esc, pretty: pretty, titleCase: titleCase, pct: pct, band: band, heat: heat, heatNeed: heatNeed, countUp: countUp, coverage: coverage,
           fmtSize: fmtSize, reducedMotion: reducedMotion, normalize: normalize, normalizeTarget: normalizeTarget,
           missingSkillCounts: missingSkillCounts };
})();
