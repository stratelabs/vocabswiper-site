/* English vocabulary level test, shared by every page _tools/english_test_pages.py writes (one per native language).
   Everything page-specific (words, meanings, levels, strings, the game) comes from <script id="cfg">,
   written by _tools/english_test_pages.py. */
(function () {
  'use strict';
  var C = JSON.parse(document.getElementById('cfg').textContent), S = C.s, LV = C.levels, PER = 6;
  var NAMES = LV.map(function (l) { return l.name; });
  var KEY = 'vs_entest_' + C.lang;
  function $(id) { return document.getElementById(id); }
  function shuffle(a) { for (var j = a.length - 1; j > 0; j--) { var k = Math.floor(Math.random() * (j + 1)), x = a[j]; a[j] = a[k]; a[k] = x; } return a; }
  function fmt(n) { return Number(n).toLocaleString(C.locale); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  /* A string can also be {one, two, few, many, other} forms, picked with the locale's plural rules (v._n, else v.n). */
  var PR = window.Intl && Intl.PluralRules ? new Intl.PluralRules(C.locale) : null;
  function t(key, v) {
    var s = S[key];
    if (s && typeof s === 'object') { var n = v && '_n' in v ? v._n : +(v && v.n); s = (PR && s[PR.select(n)]) || s.other; }
    for (var k in v) s = s.split('{' + k + '}').join(v[k]);
    return s;
  }

  /* ---- speech ---- */
  var canSay = 'speechSynthesis' in window, voice = null;
  function pickVoice() {
    var vs = speechSynthesis.getVoices();
    voice = vs.filter(function (v) { return /^en[-_]US/i.test(v.lang); })[0] || vs.filter(function (v) { return /^en/i.test(v.lang); })[0] || null;
  }
  if (canSay) { pickVoice(); speechSynthesis.onvoiceschanged = pickVoice; } else document.body.classList.add('no-say');
  function say(w) {
    if (!canSay) return;
    speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(w); u.lang = 'en-US'; u.rate = .9; if (voice) u.voice = voice;
    speechSynthesis.speak(u);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-say]');
    if (b) { say(b.getAttribute('data-say')); return; }
    var c = e.target.closest('.wc');
    if (c) c.classList.add('show');
    var u = e.target.closest('.unk');
    if (u) { u.classList.add('show'); say(u.textContent); }
  });
  function card(w, g, open) {
    return '<li class="wc' + (open ? ' show' : '') + '"><span class="w" lang="en" dir="ltr">' + esc(w) + '</span>' +
      '<button class="say" type="button" data-say="' + esc(w) + '" aria-label="' + esc(S.hear) + ': ' + esc(w) + '"></button>' +
      '<span class="g">' + esc(g) + '</span></li>';
  }

  /* ---- the test ---- */
  var qs = [], i = 0, score = {}, missed = [], asked = {}, locked = false;
  function corrected(s) { return s.asked ? Math.max(0, (s.right - s.wrong / 3) / s.asked) : 0; }
  function build() {
    qs = []; score = {}; missed = []; asked = {}; i = 0;
    LV.forEach(function (l) {
      score[l.name] = { right: 0, wrong: 0, skip: 0, asked: 0 };
      var pool = C.pool[l.name];
      shuffle(pool.slice()).slice(0, PER).forEach(function (w) {
        var others = shuffle(pool.filter(function (o) { return o[1] !== w[1]; })).slice(0, 3).map(function (o) { return o[1]; });
        qs.push({ level: l.name, word: w[0], answer: w[1], options: shuffle(others.concat([w[1]])) });
        asked[w[0]] = 1;
      });
    });
  }
  function show(id) {
    ['intro', 'quiz', 'result'].forEach(function (s) { $(s).hidden = s !== id; });
    var top = $('test').getBoundingClientRect().top + window.pageYOffset - 76;
    if (Math.abs(window.pageYOffset - top) > 40) window.scrollTo(0, top);
  }
  function ask() {
    var q = qs[i]; locked = false;
    $('qlevel').textContent = t('qlevel', { level: q.level });
    $('qn').textContent = (i + 1) + ' / ' + qs.length;
    $('bar').style.width = (100 * i / qs.length) + '%';
    $('qword').textContent = q.word;
    $('qsay').setAttribute('data-say', q.word);
    var box = $('opts'); box.innerHTML = '';
    q.options.forEach(function (o, n) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'opt';
      b.innerHTML = '<span class="k">' + (n + 1) + '</span>' + esc(o);
      b.setAttribute('data-v', o);
      b.onclick = function () { answer(o, b); };
      box.appendChild(b);
    });
    $('skip').disabled = false;
  }
  function answer(o, btn) {
    if (locked) return; locked = true;
    var q = qs[i], s = score[q.level];
    [].forEach.call(document.querySelectorAll('#opts .opt'), function (b) {
      b.disabled = true; if (b.getAttribute('data-v') === q.answer) b.classList.add('right');
    });
    s.asked++;
    if (o === null) { s.skip++; missed.push([q.word, q.answer]); }
    else if (o === q.answer) s.right++;
    else { s.wrong++; btn.classList.add('wrong'); missed.push([q.word, q.answer]); }
    $('skip').disabled = true;
    setTimeout(next, o === q.answer ? 420 : 1150);
  }
  function next() {
    var q = qs[i]; i++;
    // A level that is clearly out of reach ends the test.
    if (i < qs.length && qs[i].level !== q.level && corrected(score[q.level]) < .25) return finish();
    if (i >= qs.length) return finish();
    ask();
  }
  document.addEventListener('keydown', function (e) {
    if ($('quiz').hidden || locked || e.metaKey || e.ctrlKey || e.altKey) return;
    var n = parseInt(e.key, 10);
    if (n >= 1 && n <= 4) { var b = document.querySelectorAll('#opts .opt')[n - 1]; if (b) b.click(); }
    else if (e.key === '0') $('skip').click();
  });

  function finish() {
    var est = -1, known = 0, rows = '';
    LV.forEach(function (l, k) {
      var s = score[l.name], c = corrected(s);
      known += l.count * c;
      if (s.asked && c >= .6 && est === k - 1) est = k;
      var pct = s.asked ? Math.round(100 * s.right / s.asked) : 0;
      rows += '<div class="lvl"><span class="lname">' + l.name + '</span><span class="bar"><i style="width:' + Math.max(3, pct) +
        '%"></i></span><span class="lcount">' + (s.asked ? s.right + '/' + s.asked : '–') + '</span></div>';
    });
    known = Math.round(known / 50) * 50;
    var L = LV[est], N = LV[est + 1];
    $('rlevel').textContent = L ? L.name : S.pre;
    $('rname').textContent = L ? L.label : S.pre_label;
    $('rknown').textContent = known ? t('known', { n: fmt(known) }) : '';
    $('rline').textContent = L ? (N ? t('line_next', { level: L.name, next: N.name }) : t('line_top', { level: L.name })) : S.line_none;
    $('rcan').textContent = L ? L.can : '';
    $('req').innerHTML = L ? L.eq.map(function (x) { return '<span class="chip">' + esc(x) + '</span>'; }).join('') : '';
    $('rbars').innerHTML = rows;
    $('rmiss').innerHTML = missed.length
      ? '<h3>' + t('missed_h', { n: missed.length }) + '</h3><ul class="wcs">' + missed.map(function (m) { return card(m[0], m[1], true); }).join('') + '</ul>'
      : '<h3>' + esc(S.missed_none) + '</h3>';
    var T = N || L || LV[0];
    var fresh = shuffle(C.pool[T.name].filter(function (w) { return !asked[w[0]]; })).slice(0, 9);
    $('rnext').innerHTML = '<h3>' + t('next_h', { level: T.name }) + '</h3><p class="hint">' + esc(S.tap_hint) + '</p><ul class="wcs">' +
      fresh.map(function (w) { return card(w[0], w[1], false); }).join('') + '</ul>';
    $('rcta-t').textContent = t('rcta', { level: T.name });
    window.__res = { level: L ? L.name : S.pre, known: known };
    try { localStorage.setItem(KEY, JSON.stringify({ level: window.__res.level, known: known, at: Date.now() })); } catch (e) {}
    setText(Math.max(0, est));
    setCalc(est, Math.min(est + 1, LV.length - 1));
    $('share').textContent = S.share;
    show('result');
  }
  $('start').onclick = function () { build(); show('quiz'); ask(); };
  $('again').onclick = function () { build(); show('quiz'); ask(); };
  $('skip').onclick = function () { answer(null, null); };
  $('share').onclick = function () {
    var r = window.__res, url = location.href.split('#')[0];
    var text = r.known ? t('share_text', { level: r.level, n: fmt(r.known) }) : S.share_none;
    if (navigator.share) navigator.share({ title: document.title, text: text, url: url }).catch(function () {});
    else if (navigator.clipboard) { navigator.clipboard.writeText(text + ' ' + url); $('share').textContent = S.copied; }
  };
  try {
    var last = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (last && last.level) { $('last').textContent = t('last', { level: last.level, n: fmt(last.known || 0) }); $('last').hidden = false; }
  } catch (e) {}

  /* ---- level tabs (shared by the text and the level explorer) ---- */
  function tabs(box, on, pick) {
    box.innerHTML = NAMES.map(function (n, k) {
      return '<button type="button" class="ltab" role="tab" aria-selected="' + (k === on) + '" data-k="' + k + '">' + n + '</button>';
    }).join('');
    box.onclick = function (e) { var b = e.target.closest('.ltab'); if (b) pick(+b.getAttribute('data-k')); };
  }

  /* ---- "a text at your level" ---- */
  function setText(k) {
    var known = 0, total = 0, h = '';
    C.text.forEach(function (p) {
      if (p[1] < 0) { h += esc(p[0]); return; }
      total++;
      if (p[1] <= k) { known++; h += esc(p[0]); }
      else h += '<span class="unk" data-l="' + NAMES[p[1]] + '">' + esc(p[0]) + '</span>';
    });
    $('ptext').innerHTML = h;
    $('tline').innerHTML = t('text_line', { level: NAMES[k], pct: Math.round(100 * known / total) });
    tabs($('ttabs'), k, setText);
  }
  setText(1);

  /* ---- level explorer ---- */
  function setLevel(k) {
    var l = LV[k], cum = 0;
    for (var j = 0; j <= k; j++) cum += LV[j].count;
    var words = shuffle(C.pool[l.name].slice()).slice(0, 9);
    $('lpanel').innerHTML =
      '<div class="lp-head"><span class="lp-name">' + l.name + '</span><span class="lp-label">' + esc(l.label) + '</span></div>' +
      '<p class="lp-count">' + t('lv_count', { n: fmt(l.count), total: fmt(cum) }) + '</p>' +
      '<p class="lp-can">' + esc(l.can) + '</p>' +
      (l.eq.length ? '<div class="req">' + l.eq.map(function (x) { return '<span class="chip">' + esc(x) + '</span>'; }).join('') + '</div>' : '') +
      '<h3>' + t('lv_words', { level: l.name }) + '</h3><p class="hint">' + esc(S.tap_hint) + '</p>' +
      '<ul class="wcs">' + words.map(function (w) { return card(w[0], w[1], false); }).join('') + '</ul>' +
      '<button type="button" class="tog lp-more">' + esc(S.more_words) + '</button>';
    $('lpanel').querySelector('.lp-more').onclick = function () { setLevel(k); };
    tabs($('ltabs'), k, setLevel);
  }
  setLevel(2);

  /* ---- the false-friends game ---- */
  var G, gi, gs;
  function gStart() { G = shuffle(C.game.slice()); gi = 0; gs = 0; gAsk(); }
  function gAsk() {
    var q = G[gi], opts = shuffle(q.o.map(function (o, j) { return { t: o, ok: j === q.a }; }));
    $('game').innerHTML =
      '<div class="ghead"><span>' + t('g_n', { i: gi + 1, n: G.length }) + '</span><span>' + t('g_score', { s: gs }) + '</span></div>' +
      '<p class="gq">' + esc(q.q) + '</p><p class="gask">' + esc(S.g_ask) + '</p><div class="gopts">' +
      opts.map(function (o) { return '<button type="button" class="opt" lang="en" dir="ltr" data-ok="' + (o.ok ? 1 : 0) + '">' + esc(o.t) + '</button>'; }).join('') +
      '</div><div id="gwhy" class="gwhy" hidden></div>';
  }
  $('game').addEventListener('click', function (e) {
    var b = e.target.closest('.gopts .opt');
    if (b && !b.disabled) {
      var ok = b.getAttribute('data-ok') === '1';
      if (ok) gs++;
      [].forEach.call(document.querySelectorAll('.gopts .opt'), function (x) {
        x.disabled = true; if (x.getAttribute('data-ok') === '1') x.classList.add('right');
      });
      if (!ok) b.classList.add('wrong');
      var last = gi === G.length - 1, w = $('gwhy');
      w.innerHTML = '<b>' + esc(ok ? S.g_ok : S.g_bad) + '</b> ' + esc(G[gi].w) +
        '<br><button type="button" class="go-btn g-next">' + esc(last ? S.g_final_btn : S.g_next) + '</button>';
      w.hidden = false;
      $('game').querySelector('.ghead span:last-child').textContent = t('g_score', { s: gs });
      return;
    }
    if (e.target.closest('.g-next')) {
      if (gi < G.length - 1) { gi++; gAsk(); return; }
      var n = G.length, v = gs >= n - 1 ? S.g_v4 : gs >= n * .66 ? S.g_v3 : gs >= n * .4 ? S.g_v2 : S.g_v1;
      $('game').innerHTML = '<div class="gend"><b>' + t('g_final', { s: gs, n: n }) + '</b><p>' + esc(v) +
        '</p><button type="button" class="tog g-again">' + esc(S.g_again) + '</button></div>';
      return;
    }
    if (e.target.closest('.g-again')) gStart();
  });
  gStart();

  /* ---- time to the next level ---- */
  var cf = $('cfrom'), ct = $('cto'), cd = $('cday');
  cf.innerHTML = '<option value="-1">' + esc(S.pre_calc) + '</option>' + NAMES.map(function (n, k) { return '<option value="' + k + '">' + n + '</option>'; }).join('');
  ct.innerHTML = NAMES.map(function (n, k) { return '<option value="' + k + '">' + n + '</option>'; }).join('');
  function dur(days) {
    if (days <= 60) return t('days', { n: days });
    var m = Math.round(days / 30.4);
    if (m < 24) return t('months', { n: m });
    var y = Math.round(days / 36.5) / 10;
    return t('years', { n: y.toLocaleString(C.locale), _n: y });
  }
  function calc() {
    var f = +cf.value, to = +ct.value, d = +cd.value, need = 0;
    $('cdayv').textContent = t('per_day_v', { n: d });
    if (to <= f) { $('cout').innerHTML = esc(S.calc_done); return; }
    for (var j = f + 1; j <= to; j++) need += LV[j].count;
    $('cout').innerHTML = t('calc_out', { n: fmt(need), level: NAMES[to], d: d, time: dur(Math.ceil(need / d)) });
  }
  function setCalc(f, to) { cf.value = String(f); ct.value = String(to); calc(); }
  cf.onchange = ct.onchange = cd.oninput = calc;
  setCalc(1, 2);
})();
