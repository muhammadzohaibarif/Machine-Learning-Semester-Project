/* Plotly charts. Every chart falls back to a short message if Plotly could not load (for example, no internet). */
window.JM = window.JM || {};

JM.charts = (function () {
  var INK = '#101828', INK3 = '#667085', LINE = '#E4E8F0', HI = '#FFE14D', COBALT = '#1D3FE0';
  var FONT = { family: 'IBM Plex Sans, Segoe UI, system-ui, sans-serif', color: INK, size: 13 };
  var CONFIG = { displayModeBar: false, responsive: true };

  function ready(el) {
    if (window.Plotly) return true;
    el.innerHTML = '<p class="plot-fallback">The chart could not load. Check your internet connection and reload the page.</p>';
    return false;
  }

  // Resolves when the chart is on screen. The charts sit far below the fold, so an animation that starts at once
  // would be over before anyone scrolls to it.
  function whenVisible(el) {
    return new Promise(function (resolve) {
      if (!('IntersectionObserver' in window)) { resolve(); return; }
      var io = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { io.disconnect(); el.__io = null; resolve(); }
      }, { threshold: 0.35 });
      if (el.__io) el.__io.disconnect();
      el.__io = io;
      io.observe(el);
    });
  }

  // Draw a bar chart with every bar at zero, then grow the bars to their real length once the chart is in view.
  function grow(el, trace, layout, finalX) {
    var still = JM.util.reducedMotion();
    trace.x = still ? finalX : finalX.map(function () { return 0; });
    return Plotly.newPlot(el, [trace], layout, CONFIG).then(function () {
      if (still) return null;
      return whenVisible(el).then(function () {
        if (!el.data) return null;                       // the chart was replaced while it waited
        return Plotly.animate(el, { data: [{ x: finalX }] },
          { transition: { duration: 1100, easing: 'cubic-out' }, frame: { duration: 1100, redraw: false } });
      });
    }).catch(function () {
      if (!el.data) return;
      var full = {}; for (var k in trace) full[k] = trace[k]; full.x = finalX;
      Plotly.react(el, [full], layout, CONFIG);
    });
  }

  // Ring: how many of a job's skills are on the resume. The ring colour follows the percentage, and a bright band
  // keeps running along the filled part, forward and back. Plain SVG, so it also works without internet.
  function coverage(el, matched, missing) {
    var total = matched + missing;
    if (!total) {
      el.innerHTML = '<p class="plot-fallback">This job lists no skills to compare.</p>';
      return;
    }
    var pct = Math.round(matched / total * 100);
    var color = JM.util.heat(matched / total);
    var R = 80, C = 100;                       // circle drawn with pathLength=100, so one unit is one percent
    var circle = function (cls, extra) {
      return '<circle class="' + cls + '" cx="100" cy="100" r="' + R + '" pathLength="100" fill="none" ' + (extra || '') + '/>';
    };
    var arc = pct > 0 ? pct : 0;
    el.innerHTML =
      '<svg class="ring" viewBox="0 0 200 200" role="img" aria-label="' + matched + ' of ' + total + ' skills on your resume" style="--fill:' + color + '; --end:-' + arc + '">' +
        '<title>' + matched + ' of ' + total + ' skills on your resume</title>' +
        '<defs><mask id="ringMask" maskUnits="userSpaceOnUse" x="0" y="0" width="200" height="200">' +
          '<circle cx="100" cy="100" r="' + R + '" pathLength="100" fill="none" stroke="#fff" stroke-width="26" stroke-dasharray="' + arc + ' ' + (C - arc) + '" transform="rotate(-90 100 100)"/>' +
        '</mask></defs>' +
        circle('ring__track') +
        (arc ? '<g transform="rotate(-90 100 100)">' + circle('ring__fill', 'stroke-dasharray="' + arc + ' ' + (C - arc) + '"') + '</g>' : '') +
        (arc ? '<g mask="url(#ringMask)"><g transform="rotate(-90 100 100)">' + circle('ring__shine', 'stroke-dasharray="14 86"') + '</g></g>' : '') +
        '<text x="100" y="104" text-anchor="middle" class="ring__pct">' + pct + '%</text>' +
        '<text x="100" y="128" text-anchor="middle" class="ring__lbl">coverage</text>' +
      '</svg>';
  }

  // Which missing skills show up in the most job postings.
  function skillsToLearn(el, items, jobCount) {
    if (!items.length) {
      el.innerHTML = '<p class="plot-fallback">Nothing is missing in the jobs shown.</p>';
      return;
    }
    if (!ready(el)) return;
    var shown = items.slice(0, 8).reverse();
    var xs = shown.map(function (i) { return i.count; });
    grow(el, {
      type: 'bar', orientation: 'h',
      y: shown.map(function (i) { return JM.util.pretty(i.skill); }),
      text: shown.map(function (i) { return String(i.count); }), textposition: 'outside', cliponaxis: false,
      marker: { color: shown.map(function (i) { return JM.util.heatNeed(i.count / Math.max(jobCount, 1)); }),
                line: { color: 'rgba(16,24,40,.35)', width: 1 } },
      hovertemplate: '%{y}: missing in %{x} of ' + jobCount + ' jobs<extra></extra>'
    }, {
      height: 50 + shown.length * 34, font: FONT, bargap: 0.35,
      margin: { t: 6, b: 34, l: 130, r: 30 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
      xaxis: { range: [0, Math.max(jobCount, 1) + 0.4], dtick: jobCount <= 10 ? 1 : undefined, gridcolor: LINE,
               zeroline: false, title: { text: 'Jobs missing this skill', font: { size: 12, color: INK3 } } },
      yaxis: { automargin: true, ticks: '', fixedrange: true },
      dragmode: false
    }, xs);
  }

  // Other roles that fit the resume.
  function alternatives(el, items) {
    if (!items.length) {
      el.innerHTML = '<p class="plot-fallback">No other roles to suggest yet.</p>';
      return;
    }
    if (!ready(el)) return;
    var shown = items.slice(0, 6).reverse();
    var xs = shown.map(function (i) { return JM.util.pct(i.match_score); });
    grow(el, {
      type: 'bar', orientation: 'h',
      y: shown.map(function (i) { return i.title; }),
      text: xs.map(function (x) { return x + '%'; }), textposition: 'outside', cliponaxis: false,
      marker: { color: shown.map(function (i) { return JM.util.band(i.match_score).color; }),
                line: { color: 'rgba(16,24,40,.35)', width: 1 } },
      hovertemplate: '%{y}: %{x}% match<extra></extra>'
    }, {
      height: 50 + shown.length * 38, font: FONT, bargap: 0.32,
      margin: { t: 6, b: 34, l: 150, r: 40 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
      xaxis: { range: [0, 105], ticksuffix: '%', gridcolor: LINE, zeroline: false,
               title: { text: 'Match score', font: { size: 12, color: INK3 } } },
      yaxis: { automargin: true, ticks: '', fixedrange: true },
      dragmode: false
    }, xs);
  }

  function purge(el) { if (el && el.__io) { el.__io.disconnect(); el.__io = null; } if (window.Plotly && el) { try { Plotly.purge(el); } catch (e) { /* ignore */ } } }

  return { coverage: coverage, skillsToLearn: skillsToLearn, alternatives: alternatives, purge: purge };
})();
