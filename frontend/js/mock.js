/* Sample data used in demo mode, so the whole interface works before the backend exists.
   It returns the same JSON shape as POST /api/match. The uploaded file is NOT read here. */
window.JM = window.JM || {};

JM.mock = (function () {
  var RESUME_SKILLS = ['python', 'sql', 'pandas', 'numpy', 'scikit-learn', 'excel',
                       'data visualization', 'statistics', 'git', 'matplotlib'];

  var JOBS = [
    { id: 101, title: 'Data Analyst', company: 'Northwind Analytics', sim: 0.72,
      skills: ['sql', 'excel', 'python', 'tableau', 'data visualization', 'statistics', 'communication'] },
    { id: 102, title: 'Junior Data Scientist', company: 'Lumen Labs', sim: 0.68,
      skills: ['python', 'pandas', 'scikit-learn', 'statistics', 'machine learning', 'sql', 'git'] },
    { id: 103, title: 'Machine Learning Engineer', company: 'Orbit AI', sim: 0.58,
      skills: ['python', 'tensorflow', 'pytorch', 'scikit-learn', 'docker', 'machine learning', 'git', 'sql'] },
    { id: 104, title: 'Business Intelligence Analyst', company: 'Harbor Retail', sim: 0.55,
      skills: ['sql', 'power bi', 'excel', 'data visualization', 'data modeling', 'statistics'] },
    { id: 105, title: 'Research Assistant, NLP', company: 'Campus AI Lab', sim: 0.50,
      skills: ['python', 'nlp', 'pytorch', 'pandas', 'statistics', 'git', 'latex'] },
    { id: 106, title: 'Marketing Analyst', company: 'Brightside Media', sim: 0.46,
      skills: ['excel', 'sql', 'google analytics', 'data visualization', 'statistics', 'communication'] },
    { id: 107, title: 'Data Engineer', company: 'Streamline Systems', sim: 0.44,
      skills: ['python', 'sql', 'spark', 'airflow', 'aws', 'docker', 'git'] },
    { id: 108, title: 'Operations Analyst', company: 'Cargo Link', sim: 0.42,
      skills: ['excel', 'sql', 'python', 'power bi', 'process improvement', 'communication'] },
    { id: 109, title: 'Financial Analyst', company: 'Meridian Capital', sim: 0.35,
      skills: ['excel', 'financial modeling', 'sql', 'statistics', 'powerpoint', 'communication'] },
    { id: 110, title: 'Computer Vision Engineer', company: 'Sightline', sim: 0.33,
      skills: ['python', 'opencv', 'pytorch', 'numpy', 'deep learning', 'c++'] },
    { id: 111, title: 'Backend Developer', company: 'Pixel Forge', sim: 0.30,
      skills: ['python', 'flask', 'sql', 'rest apis', 'docker', 'git', 'postgresql'] },
    { id: 112, title: 'Software QA Engineer', company: 'TestBench', sim: 0.22,
      skills: ['python', 'selenium', 'git', 'sql', 'test automation', 'jira'] }
  ];

  var ROLES = {
    'data scientist': ['python', 'sql', 'statistics', 'machine learning', 'pandas', 'scikit-learn', 'data visualization', 'deep learning'],
    'data analyst': ['sql', 'excel', 'python', 'tableau', 'data visualization', 'statistics'],
    'machine learning engineer': ['python', 'machine learning', 'tensorflow', 'pytorch', 'docker', 'git', 'sql'],
    'web developer': ['html', 'css', 'javascript', 'react', 'git', 'rest apis'],
    'backend developer': ['python', 'flask', 'sql', 'rest apis', 'docker', 'git', 'postgresql'],
    'data engineer': ['python', 'sql', 'spark', 'airflow', 'aws', 'docker'],
    'business analyst': ['excel', 'sql', 'power bi', 'communication', 'requirements gathering', 'data visualization'],
    'devops engineer': ['docker', 'kubernetes', 'linux', 'ci/cd', 'aws', 'git', 'python'],
    'registered nurse': ['patient care', 'medication administration', 'bls', 'electronic health records', 'triage', 'communication', 'teamwork'],
    'pharmacist': ['pharmacology', 'dispensing', 'patient counseling', 'inventory management', 'attention to detail', 'communication'],
    'accountant': ['excel', 'bookkeeping', 'financial reporting', 'quickbooks', 'taxation', 'accounts payable', 'attention to detail'],
    'financial analyst': ['excel', 'financial modeling', 'forecasting', 'budgeting', 'powerpoint', 'communication'],
    'marketing manager': ['seo', 'content marketing', 'google analytics', 'email marketing', 'social media', 'budgeting', 'communication'],
    'sales representative': ['negotiation', 'crm', 'lead generation', 'communication', 'customer service', 'presentation'],
    'civil engineer': ['autocad', 'structural analysis', 'site supervision', 'primavera', 'cost estimation', 'project management'],
    'mechanical engineer': ['solidworks', 'autocad', 'thermodynamics', 'cad', 'quality control', 'problem solving'],
    'electrical engineer': ['circuit design', 'plc', 'autocad', 'matlab', 'troubleshooting', 'safety standards'],
    'teacher': ['lesson planning', 'classroom management', 'curriculum design', 'assessment', 'communication', 'special education'],
    'human resources manager': ['recruitment', 'employee relations', 'payroll', 'onboarding', 'labor law', 'communication'],
    'project manager': ['project planning', 'risk management', 'stakeholder management', 'budgeting', 'jira', 'communication'],
    'graphic designer': ['photoshop', 'illustrator', 'typography', 'branding', 'figma', 'creativity'],
    'customer service representative': ['customer service', 'communication', 'crm', 'problem solving', 'conflict resolution'],
    'supply chain analyst': ['excel', 'inventory management', 'logistics', 'sap', 'forecasting', 'procurement']
  };

  // Demo-only list for the title suggestions: roles from many fields, because the page is for every kind of resume.
  var TITLES = ['Data Scientist', 'Data Analyst', 'Software Engineer', 'Web Developer', 'Machine Learning Engineer', 'Data Engineer',
    'Backend Developer', 'DevOps Engineer', 'Business Analyst', 'Registered Nurse', 'Pharmacist', 'Medical Laboratory Technician',
    'Physical Therapist', 'Accountant', 'Financial Analyst', 'Auditor', 'Bookkeeper', 'Marketing Manager', 'Digital Marketing Specialist',
    'Content Writer', 'Social Media Manager', 'Sales Representative', 'Account Executive', 'Civil Engineer', 'Mechanical Engineer',
    'Electrical Engineer', 'Site Engineer', 'Quality Engineer', 'Teacher', 'Lecturer', 'Teaching Assistant', 'Human Resources Manager',
    'Recruiter', 'Office Administrator', 'Customer Service Representative', 'Project Manager', 'Operations Manager',
    'Supply Chain Analyst', 'Graphic Designer', 'UX Designer', 'Video Editor', 'Legal Assistant'];

  // Demo-only examples for the hero: one per field, so the example never looks like it is only for computer science.
  var EXAMPLES = [
    { field: 'Technology', role: 'data analyst',
      skills: [['Python', 1], ['SQL', 1], ['Excel', 1], ['Tableau', 0], ['Statistics', 0]],
      meter: [['Data analyst', 86], ['QA engineer', 57], ['Network engineer', 29]] },
    { field: 'Healthcare', role: 'registered nurse',
      skills: [['Patient care', 1], ['Medication administration', 1], ['BLS', 1], ['Electronic health records', 0], ['Triage', 0]],
      meter: [['Registered nurse', 84], ['Clinical coordinator', 55], ['Medical sales rep', 27]] },
    { field: 'Business and finance', role: 'accountant',
      skills: [['Excel', 1], ['Bookkeeping', 1], ['Financial reporting', 1], ['QuickBooks', 0], ['Taxation', 0]],
      meter: [['Accountant', 82], ['Financial analyst', 58], ['Payroll specialist', 31]] },
    { field: 'Marketing and sales', role: 'digital marketer',
      skills: [['SEO', 1], ['Content writing', 1], ['Google Analytics', 1], ['Email marketing', 0], ['Paid ads', 0]],
      meter: [['Digital marketer', 85], ['Sales executive', 54], ['Content editor', 30]] },
    { field: 'Engineering', role: 'civil engineer',
      skills: [['AutoCAD', 1], ['Structural analysis', 1], ['Site supervision', 1], ['Primavera', 0], ['Cost estimation', 0]],
      meter: [['Civil engineer', 83], ['Site supervisor', 59], ['Quantity surveyor', 33]] },
    { field: 'Education', role: 'teacher',
      skills: [['Lesson planning', 1], ['Classroom management', 1], ['Curriculum design', 1], ['Assessment', 0], ['Special education', 0]],
      meter: [['Teacher', 85], ['Teaching assistant', 60], ['Corporate trainer', 28]] }
  ];

  function titles(q, limit) {
    q = String(q || '').trim().toLowerCase();
    limit = limit || 8;
    var list = TITLES.map(function (t) { return { title: t, postings: 0 }; });
    if (!q) return list.slice(0, limit);
    var rank = function (t) {
      var l = t.toLowerCase();
      if (l.indexOf(q) === 0) return 0;
      if (l.indexOf(' ' + q) !== -1) return 1;
      return l.indexOf(q) !== -1 ? 2 : 3;
    };
    return list.filter(function (x) { return rank(x.title) < 3; })
      .sort(function (a, b) { return rank(a.title) - rank(b.title); }).slice(0, limit);
  }

  function target_(title) {
    var key = findRole(title);
    var req = key ? ROLES[key] : [];
    var sp = split(req);
    return {
      title: title.trim(), required_skills: req, missing_skills: sp.missing, matched_skills: sp.matched,
      postings: req.length ? 6 : 0, coverage: req.length ? sp.matched.length / req.length : null,
      companies: req.length ? ['Northwind Analytics', 'Lumen Labs', 'Harbor Retail'] : [],
      suggestions: req.length ? [] : titles(title.trim().split(/\s+/).pop(), 5)
    };
  }

  function split(skills) {
    var have = RESUME_SKILLS;
    return {
      matched: skills.filter(function (s) { return have.indexOf(s) !== -1; }),
      missing: skills.filter(function (s) { return have.indexOf(s) === -1; })
    };
  }

  // Demo only: a short made-up description so the "About this job" view can be tried without the backend.
  function describe(j) {
    var list = j.skills.map(function (s) { return JM.util.pretty(s); });
    return 'Sample posting from ' + j.company + '.\n\n' +
      'We are hiring a ' + j.title + ' to join our team. You will work with colleagues across the company, ' +
      'turn questions into clear answers and explain your results to people who are not specialists.\n\n' +
      'What we look for: experience with ' + list.slice(0, -1).join(', ') + ' and ' + list[list.length - 1] + '. ' +
      'Curiosity, care for detail and a habit of checking your own work matter as much as any tool.';
  }

  function findRole(title) {
    var t = title.trim().toLowerCase();
    if (!t) return null;
    var keys = Object.keys(ROLES);
    for (var i = 0; i < keys.length; i++) {
      if (keys[i].indexOf(t) !== -1 || t.indexOf(keys[i]) !== -1) return keys[i];
    }
    return null;
  }

  function build(opts) {
    var topK = opts.topK || 10;

    var matches = JOBS.map(function (j) {
      var s = split(j.skills);
      var cov = s.matched.length / j.skills.length;
      return {
        job_id: j.id, title: j.title, company: j.company,
        match_score: Math.round((0.5 * cov + 0.5 * j.sim) * 100) / 100,
        matched_skills: s.matched, missing_skills: s.missing,
        description: describe(j)
      };
    }).sort(function (a, b) { return b.match_score - a.match_score; }).slice(0, topK);

    var target = null;
    if (opts.targetJob && opts.targetJob.trim()) {
      var key = findRole(opts.targetJob);
      var req = key ? ROLES[key] : [];
      target = target_(opts.targetJob);
    }

    var bestTitle = matches.length ? matches[0].title.toLowerCase() : '';
    var alternatives = Object.keys(ROLES).map(function (role) {
      var s = split(ROLES[role]);
      return { title: JM.util.titleCase(role), match_score: Math.round(0.9 * s.matched.length / ROLES[role].length * 100) / 100 };
    }).filter(function (a) {
      return a.match_score > 0 && bestTitle.indexOf(a.title.toLowerCase()) === -1;
    }).sort(function (a, b) { return b.match_score - a.match_score; }).slice(0, 5);

    return {
      status: 'ok',
      resume_skills: RESUME_SKILLS.slice(),
      matches: matches,
      target_job: target,
      alternatives: alternatives,
      disclaimer: 'Scores are similarity estimates, not a guarantee of suitability.'
    };
  }

  function analyze(opts) {
    return new Promise(function (resolve) {
      setTimeout(function () { resolve(build(opts)); }, 900);
    });
  }

  function checkTarget(title, skills) {
    return new Promise(function (resolve) {
      var t = target_(title);
      if (Array.isArray(skills)) {
        var have = skills.map(function (x) { return String(x).toLowerCase(); });
        t.matched_skills = t.required_skills.filter(function (x) { return have.indexOf(x) !== -1; });
        t.missing_skills = t.required_skills.filter(function (x) { return have.indexOf(x) === -1; });
        t.coverage = t.required_skills.length ? t.matched_skills.length / t.required_skills.length : null;
      }
      setTimeout(function () { resolve(t); }, 250);
    });
  }

  return { analyze: analyze, titles: titles, target: checkTarget, examples: EXAMPLES };
})();
