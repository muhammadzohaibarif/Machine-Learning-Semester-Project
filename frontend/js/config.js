/* Frontend settings. Change values here, not in the other files. */
window.JM = window.JM || {};

JM.config = {
  // Where the Flask backend lives.
  // Empty string = same server that served this page (Flask serving /frontend).
  // When index.html is opened directly from disk (file://), fall back to local Flask.
  apiBase: location.protocol === 'file:' ? 'http://127.0.0.1:5000' : '',

  matchPath: '/api/match',
  healthPath: '/api/health',
  titlesPath: '/api/titles',
  targetPath: '/api/target',

  // Your own branding. It appears in the top bar, the footer and at the top of the printed report.
  // Put your logo at frontend/assets/logo.png (or logo.svg). Leave a text empty to hide it.
  brand: {
    name: 'JobMatch',
    tagline: 'AI-based job matching system',
    owner: '',            // for example 'Department of Computer Science, University of Narowal'
    team: '',             // for example 'Prepared by: Muhammad Saad, Ali Khan, Sara Ahmed'
    supervisor: '',       // for example 'Supervisor: Dr. Name Surname'
    logo: 'assets/logo.png',
    logoFallback: 'assets/logo.svg'
  },

  // 'auto'  : use the backend if /api/health answers, otherwise show demo data
  // 'live'  : always use the backend
  // 'demo'  : always use built-in sample data
  // Shortcut: add ?demo=1 or ?live=1 to the page URL.
  mode: 'auto',
  healthTimeoutMs: 2500,

  maxFileMB: 5,
  defaultTopK: 10,
  topKOptions: [5, 10, 20]
};

(function () {
  var q = new URLSearchParams(location.search);
  if (q.get('demo') === '1') JM.config.mode = 'demo';
  if (q.get('live') === '1') JM.config.mode = 'live';
})();

JM.state = { mode: 'checking', file: null, data: null, fileName: '', jobCount: 0, dataset: '' };
