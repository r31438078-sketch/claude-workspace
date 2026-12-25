/* =====================================================================
   v8 (25 Dec 2026): video first.
   Four short simulations (DATA.sims) join the four narrated lessons (DATA.videos).
   - Watch page: each chapter's simulation, then its lesson, with what has been watched.
   - One player for both kinds: captions on or off (simulations; the lessons have subtitles in the
     picture), speed, scenes, resume, transcript, an end screen, a quick check from the app's own
     questions and cards, and up next.
   - Home opens with Continue watching or Watch next; chapter pages open with their videos;
     topic pages link to the scene that teaches them; search finds scenes.
   State in S, synced like the rest: vpos (resume, s), vw (watched: f furthest fraction, d done,
   t last), vq (quick check: n, ok, t), vpref (cc, rate). Later declarations of pVideo and
   pVideoList replace the earlier ones.
   ===================================================================== */
Object.assign(ICON, {
  pause: '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>',
  cc: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M10.5 10.2a2.2 2.2 0 1 0 0 3.6"/><path d="M17 10.2a2.2 2.2 0 1 0 0 3.6"/></svg>',
  back10: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3.5 3.5v4.2h4.2"/></svg>',
  fwd10: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><path d="M20.5 3.5v4.2h-4.2"/></svg>',
  close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>'
});
const SIMS = DATA.sims || [];
const SIM = Object.fromEntries(SIMS.map(s => [s.ch, s]));
const NUMDOSE = /\d[\d.,]*\s*(?:mg|mcg|µg|g|mL|ml|units?|IU|PE)\b|\/kg\b/i; // the quick checks test ideas; doses stay in Drug doses
const LESSON_QUIZ = { fever: [['card', 'F01'], ['card', 'F02'], ['card', 'F16'], ['card', 'F18'], ['card', 'F33']] }; // no MCQs in this chapter yet
const RATES = [0.75, 1, 1.25, 1.5, 1.75, 2];
const put = (el, ...kids) => { el.replaceChildren(); return add(el, kids); }; // like replaceChildren, but flattens arrays and skips nulls
const smooth = () => (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');

/* one question per scene, in the order the lesson teaches, at most five spread across it */
function lessonQuiz(ch, scenes) {
  const used = new Set(), pick = [];
  scenes.forEach(sc => {
    const ids = new Set(sc.audit || []);
    const q = DATA.mcqs.find(x => x.ch === ch && !used.has(x.id) && (x.ids || []).some(i => ids.has(i)) && !NUMDOSE.test(x.stem + ' ' + x.opts.join(' ')));
    if (q) { used.add(q.id); pick.push(['mcq', q.id]); }
  });
  return pick.length <= 5 ? pick : [0, 1, 2, 3, 4].map(i => pick[Math.round(i * (pick.length - 1) / 4)]);
}
function simEntry(s) {
  const t = s.short.charAt(0).toUpperCase() + s.short.slice(1);
  return { key: 'sim-' + s.ch, kind: 'sim', ch: s.ch, route: 'sim/' + s.ch, title: t, name: CHAP[s.ch].title + ' simulation', full: s.title, blurb: s.blurb, poster: s.poster, src: s.src,
    vtt: s.vtt, dur: s.dur, scenes: s.scenes, cues: s.cues, dlName: s.dlName, quiz: s.quiz || [] };
}
function lessonEntry(v) {
  const T = v.timing; let off = 0;
  const scenes = v.scenes.map((s, i) => {
    const st = off; off += T.scenes[i].len;
    return { n: s.n, title: s.title, start: st, len: T.scenes[i].len, labels: s.labels || [], audit: s.audit || [], src: s.src || [] };
  });
  const c = CHAP[v.ch], t = c.title + ' in ' + Math.max(1, Math.round(T.total / 60)) + ' minutes';
  return { key: v.ch, kind: 'lesson', ch: v.ch, route: 'video/' + v.ch, title: t, name: t, full: t, blurb: c.summary, poster: v.poster, src: v.src, vtt: null,
    dur: T.total, scenes, cues: T.cues, dlName: v.dlName, quiz: LESSON_QUIZ[v.ch] || lessonQuiz(v.ch, scenes), V: v };
}
const VL = [];
CHAPS.forEach(c => { if (SIM[c.id]) VL.push(simEntry(SIM[c.id])); if (VID[c.id]) VL.push(lessonEntry(VID[c.id])); });
const VE = Object.fromEntries(VL.map(e => [e.key, e]));
const vKind = e => e.kind === 'sim' ? CHAP[e.ch].title + ' simulation' : 'Narrated lesson';

/* ---------- watched state ---------- */
function vs() { S.vpos = S.vpos || {}; S.vw = S.vw || {}; S.vq = S.vq || {}; S.vpref = S.vpref || {}; return S; }
function vStat(e) {
  vs(); const w = S.vw[e.key] || {}, p = S.vpos[e.key] || 0;
  const pos = p > 5 && p < e.dur - 5 ? p : 0;
  return { f: w.d ? 1 : Math.min(1, Math.max(w.f || 0, pos / e.dur)), done: !!w.d, pos, t: w.t || 0, q: S.vq[e.key] || null };
}
function vNote(e, t, ended) {
  vs(); const w = S.vw[e.key] = S.vw[e.key] || {};
  w.f = Math.max(w.f || 0, Math.min(1, t / (e.dur || 1))); w.t = Date.now();
  if (ended || w.f >= 0.95) w.d = w.d || Date.now();
  S.vpos[e.key] = ended ? 0 : Math.round(t);
}
const vWatched = () => VL.filter(e => vStat(e).done).length;
function vContinue() {
  return VL.map(e => [e, vStat(e)]).filter(([, s]) => s.pos && !s.done).sort((a, b) => b[1].t - a[1].t).map(x => x[0])[0] || null;
}
function vNextAfter(e) {
  const i = VL.indexOf(e);
  for (let k = 1; k < VL.length; k++) { const n = VL[(i + k) % VL.length]; if (!vStat(n).done) return n; }
  return VL.length > 1 ? VL[(i + 1) % VL.length] : null;
}
let VPEND = null; // where the next player should start, and whether to play
function watchAt(key, t, play) { const e = VE[key]; if (!e) return; VPEND = { key, t: t == null ? null : t, play: play !== false }; go(e.route); }

/* ---------- cards and rails ---------- */
function vThumbBits(e, st) {
  return [h('img', { src: e.poster, alt: '', loading: 'lazy', decoding: 'async' }), h('span', { class: 'vdur' }, fmt(e.dur)),
    st.f > 0.01 ? h('span', { class: 'vprog' }, h('i', { style: 'width:' + Math.max(3, Math.round(st.f * 100)) + '%' })) : null];
}
function vcard(e, o) {
  o = o || {}; const st = vStat(e);
  const sub = st.done ? [h('span', { class: 'vok' }, ic('check'), 'Watched'), st.q ? h('span', null, 'Quick check ' + st.q.ok + ' of ' + st.q.n) : null]
    : st.pos ? h('span', null, 'Resume at ' + fmt(st.pos)) : h('span', null, plural(e.scenes.length, 'scene'));
  return h('button', { class: 'vcard ' + chCls(CHAP[e.ch]), onclick: () => watchAt(e.key, null, true) },
    h('span', { class: 'vthumb' }, vThumbBits(e, st)),
    h('span', { class: 'vmeta' }, h('span', { class: 'vkind' }, h('i', { class: 'dot', 'aria-hidden': 'true' }), o.kind || vKind(e)),
      h('span', { class: 'vtitle' }, e.title), h('span', { class: 'vsub' }, sub)));
}
function vHero(e, label) {
  const st = vStat(e), playIt = () => watchAt(e.key, null, true);
  return h('section', { class: 'vhero ' + chCls(CHAP[e.ch]), 'aria-label': label },
    h('button', { class: 'vthumb', onclick: playIt, 'aria-label': (st.pos ? 'Resume ' : 'Play ') + e.full },
      vThumbBits(e, st), h('span', { class: 'vplay', 'aria-hidden': 'true' }, h('span', null, ic('play')))),
    h('div', { class: 'vbody' },
      h('div', { class: 'klabel' }, label),
      h('div', { class: 'vkind' }, h('i', { class: 'dot', 'aria-hidden': 'true' }), vKind(e)),
      h('h2', null, e.title),
      h('p', null, e.blurb),
      h('div', { class: 'row vhero-act' },
        h('button', { class: 'btn pri', onclick: playIt }, ic('play'), st.pos ? 'Resume at ' + fmt(st.pos) : 'Play'),
        h('button', { class: 'btn', onclick: () => go('videos') }, 'All videos'))));
}
function watchHome() {
  if (!VL.length) return null;
  const cont = vContinue(), hero = cont || VL.find(x => !vStat(x).done) || VL[0];
  const rest = VL.filter(x => x !== hero), queue = rest.filter(x => !vStat(x).done).concat(rest.filter(x => vStat(x).done)).slice(0, 4);
  return h('div', { class: 'whome' }, vHero(hero, cont ? 'Continue watching' : 'Watch next'),
    h('div', { class: 'h2row' }, h('h2', null, 'Up next'), h('button', { class: 'linkbtn', onclick: () => go('videos') }, 'All ' + VL.length + ' videos')),
    h('div', { class: 'vrail' }, queue.map(x => vcard(x))));
}
function watchStrip(c) {
  const es = VL.filter(e => e.ch === c.id); if (!es.length) return null;
  return h('section', { class: 'wstrip', 'aria-label': 'Videos for this chapter' },
    h('div', { class: 'vgrid' }, es.map(e => vcard(e, { kind: e.kind === 'sim' ? 'Simulation' : 'Narrated lesson' }))));
}
/* the scene that teaches most of a topic's verified statements, in each of its chapter's videos */
function topicWatch(t) {
  const ids = new Set(t.sections.flatMap(s => s.bullets).flatMap(b => b.ids || []));
  const out = [];
  VL.filter(e => e.ch === t.ch).forEach(e => {
    let best = null;
    e.scenes.forEach(s => { const n = (s.audit || []).filter(a => ids.has(a)).length; if (n && (!best || n > best.n)) best = { n, s }; });
    if (best) out.push([e, best.s]);
  });
  if (!out.length) return null;
  return h('div', { class: 'twatch' }, h('div', { class: 'klabel' }, 'Prefer to watch?'),
    h('div', { class: 'twl' }, out.map(([e, s]) => h('button', { class: 'twi ' + chCls(CHAP[e.ch]), onclick: () => watchAt(e.key, s.start + 0.05, true) },
      h('span', { class: 'twthumb' }, h('img', { src: e.poster, alt: '', loading: 'lazy' }), h('span', { class: 'vplay', 'aria-hidden': 'true' }, h('span', null, ic('play')))),
      h('span', { class: 'twt' }, h('b', null, s.title), h('span', { class: 'small' }, vKind(e) + ', from ' + fmt(s.start)))))));
}
function videoIndex() {
  return VL.flatMap(e => e.scenes.map(s => {
    const said = e.cues.filter(q => q.s >= s.start - 0.5 && q.s < s.start + s.len).map(q => q.text).join(' ');
    return { ty: 'Video · ' + vKind(e) + ' · ' + fmt(s.start), tx: s.title + '. ' + (s.labels || []).join('. ') + (said ? ' ' + said : ''), r: e.route,
      fn: () => watchAt(e.key, s.start + 0.05, true), v: 1 };
  }));
}

/* ---------- Watch page ---------- */
function pVideoList() {
  const cont = vContinue();
  return h('div', { class: 'vlist' }, pageHead('Watch', 'Short simulations show how it works. Narrated lessons cover the whole chapter. Each video ends with a quick check.'),
    h('div', { class: 'small vcount' }, vWatched() + ' of ' + VL.length + ' videos watched'),
    cont ? vHero(cont, 'Continue watching') : null,
    CHAPS.filter(c => VL.some(e => e.ch === c.id)).map(c => {
      const es = VL.filter(e => e.ch === c.id), w = es.filter(e => vStat(e).done).length;
      return h('section', { class: 'vsec ' + chCls(c) },
        h('div', { class: 'vsec-h' }, chGlyph(c), h('h2', null, c.title), h('span', { class: 'small' }, w + ' of ' + es.length + ' watched'),
          h('button', { class: 'linkbtn', onclick: () => go('chapter/' + c.id) }, 'Open the chapter')),
        es.map(e => vcard(e, { kind: e.kind === 'sim' ? 'Simulation' : 'Narrated lesson' })));
    }), disclaimer());
}

/* ---------- quick check: the app's own MCQs (recorded like any other attempt) and flashcards (recall) ---------- */
function quickCheck(e) {
  const items = (e.quiz || []).map(([t, id]) => t === 'mcq' ? (MCQ[id] ? { t, x: MCQ[id] } : null) : (CARD[id] ? { t, x: CARD[id] } : null)).filter(Boolean);
  if (!items.length) return null;
  const st = { i: 0, res: items.map(() => null), pick: null, shown: false };
  const box = h('section', { class: 'card qcheck', tabindex: '-1', 'aria-label': 'Quick check' });
  const dots = () => h('div', { class: 'qdots', 'aria-hidden': 'true' }, items.map((_, k) => h('i', { class: st.res[k] === true ? 'ok' : st.res[k] === false ? 'no' : k === st.i ? 'cur' : '' })));
  const srcs = x => (x.src || []).length ? h('details', { class: 'srcd' }, h('summary', null, 'Sources (' + x.src.length + ')'), h('div', { class: 'srcs' }, x.src.map(refNode))) : null;
  const finish = () => {
    const ok = st.res.filter(r => r === true).length; vs(); S.vq[e.key] = { n: items.length, ok, t: Date.now() }; save();
    const next = vNextAfter(e), hasMcq = DATA.mcqs.some(q => q.ch === e.ch);
    put(box, h('div', { class: 'qhead' }, h('div', { class: 'klabel' }, 'Quick check'), dots()),
      h('p', { class: 'qscore' }, ok + ' of ' + items.length + ' right'),
      h('p', { class: 'small', style: 'margin:0 0 14px' }, ok === items.length ? 'All correct.' : 'Replay the scenes you missed, or practise more of this chapter.'),
      h('div', { class: 'row' },
        next ? h('button', { class: 'btn pri', onclick: () => watchAt(next.key, null, true) }, ic('play'), 'Next: ' + next.name) : null,
        hasMcq ? h('button', { class: 'btn', onclick: () => startTest({ ch: [e.ch], n: 10, mode: 'tutor' }) }, ic('target'), 'Practise 10 MCQs')
          : h('button', { class: 'btn', onclick: () => go('session?mode=chapter&ch=' + e.ch) }, ic('cards'), 'Revise this chapter\'s cards'),
        h('button', { class: 'btn ghost', onclick: () => { st.i = 0; st.res = items.map(() => null); st.pick = null; st.shown = false; draw(); } }, 'Try again')));
  };
  const draw = () => {
    if (st.i >= items.length) { finish(); return; }
    const it = items[st.i], x = it.x, answered = st.res[st.i] != null;
    const nextBtn = h('button', { class: 'btn pri', onclick: () => { st.i++; st.pick = null; st.shown = false; draw(); box.focus({ preventScroll: true }); } },
      st.i + 1 < items.length ? 'Next question' : 'See my score');
    let body;
    if (it.t === 'mcq') {
      body = [x.img && IMG[x.img] ? h('img', { class: 'qimg', src: IMG[x.img].plain || IMG[x.img].src, alt: 'Question image', loading: 'lazy' }) : null,
        h('p', { class: 'qstem' }, x.stem),
        h('div', { class: 'opts' }, x.opts.map((o, k) => h('button', {
          class: 'opt' + (st.pick == null ? '' : k === x.ans ? ' right' : k === st.pick ? ' wrong' : ''), disabled: st.pick != null ? true : null,
          onclick: () => { st.pick = k; st.res[st.i] = k === x.ans; recordMcq(x.id, k === x.ans); draw(); }
        }, h('span', { class: 'ol' }, LETTERS[k]), h('span', null, o)))),
        st.pick != null ? h('div', { class: 'qwhy' }, h('b', null, st.pick === x.ans ? 'Correct. ' : 'Not quite. '), x.explain, srcs(x)) : null,
        st.pick != null ? h('div', { class: 'row', style: 'margin-top:14px' }, nextBtn) : null];
    } else {
      body = [h('p', { class: 'qstem' }, x.front),
        !st.shown ? h('div', { class: 'row', style: 'margin-top:14px' }, h('button', { class: 'btn pri', onclick: () => { st.shown = true; draw(); } }, 'Show the answer'))
          : [h('div', { class: 'qans' }, h('b', null, md(x.ans)), x.why ? h('div', { class: 'small', style: 'margin-top:6px' }, md(x.why)) : null, srcs(x)),
            answered ? h('div', { class: 'row', style: 'margin-top:14px' }, nextBtn)
              : h('div', { class: 'row', style: 'margin-top:14px' }, h('span', { class: 'small' }, 'Did you know it?'),
                h('button', { class: 'btn', onclick: () => { st.res[st.i] = true; draw(); } }, ic('check'), 'I knew it'),
                h('button', { class: 'btn', onclick: () => { st.res[st.i] = false; draw(); } }, 'Not yet'))]];
    }
    put(box, h('div', { class: 'qhead' }, h('div', { class: 'klabel' }, 'Question ' + (st.i + 1) + ' of ' + items.length), dots()), body);
  };
  draw();
  box.qn = items.length;
  return box;
}

/* ---------- the player ---------- */
function pSim(ch) { const e = VE['sim-' + ch]; return e ? pWatch(e) : pVideoList(); }
function pVideo(ch) { const e = VE[ch]; return e ? pWatch(e) : pVideoList(); }
function pWatch(e) {
  vs(); const pref = S.vpref, c = CHAP[e.ch], st0 = vStat(e);
  try { touch(e.kind === 'sim' ? 'sim' : 'video', e.ch); } catch (x) { }
  const pend = VPEND && VPEND.key === e.key ? VPEND : null; VPEND = null;
  const vid = h('video', { class: 'vid', controls: true, playsinline: true, preload: 'metadata', poster: e.poster, src: e.src });
  let track = null;
  /* the player's own captions (used in full screen) are built from the same cues, so no caption file has to load */
  if (e.vtt) {
    try {
      track = vid.addTextTrack('captions', 'English', 'en');
      const Cue = window.VTTCue || window.TextTrackCue;
      e.cues.forEach(q => track.addCue(new Cue(q.s, q.e, q.text)));
      track.mode = 'disabled';
    } catch (x) { track = null; }
  }
  const ER = exactResume(vid);
  const vErr = h('div', { class: 'notice warn', hidden: true, style: 'margin-top:10px' }, 'The video could not be loaded in this view. Reload the page, or download the video below.');
  vid.addEventListener('error', () => { vErr.hidden = false; });
  const dur = () => (isFinite(vid.duration) && vid.duration) || e.dur;
  const seek = t => { try { ER.seek(); vid.currentTime = Math.max(0, Math.min(dur() - 0.2, t)); } catch (x) { } };
  const play = () => { const p = vid.play(); if (p && p.catch) p.catch(() => { }); };
  const toggle = () => { if (vid.paused || vid.ended) play(); else vid.pause(); };

  /* captions: drawn under the picture so they never cover a label; the player's own captions in full screen */
  let cc = !!(e.vtt && pref.cc), capI = -2;
  const capT = h('span');
  const cap = h('div', { class: 'vcap', hidden: !cc }, capT);
  const cueAt = t => { for (let k = 0; k < e.cues.length; k++) { const q = e.cues[k]; if (t >= q.s && t < q.e) return k; if (q.s > t) break; } return -1; };
  const drawCap = () => { if (!cc) return; const i = cueAt(vid.currentTime); if (i !== capI) { capI = i; capT.textContent = i >= 0 ? e.cues[i].text : ''; } };
  const fsOn = () => { const f = document.fullscreenElement || document.webkitFullscreenElement; return !!f && (f === vid || f.contains(vid)); };
  const syncTrack = native => { if (track) try { track.mode = cc && native ? 'showing' : 'disabled'; } catch (x) { } };
  const onFs = () => syncTrack(fsOn());
  document.addEventListener('fullscreenchange', onFs); document.addEventListener('webkitfullscreenchange', onFs);
  vid.addEventListener('webkitbeginfullscreen', () => syncTrack(true)); vid.addEventListener('webkitendfullscreen', () => syncTrack(false));
  let ccBtn = null;
  const setCC = on => {
    cc = on; pref.cc = on; save(); cap.hidden = !on; capI = -2; drawCap(); onFs();
    if (ccBtn) { ccBtn.setAttribute('aria-pressed', on ? 'true' : 'false'); ccBtn.lastChild.textContent = on ? 'Captions on' : 'Captions off'; }
  };
  if (e.vtt) ccBtn = h('button', { class: 'btn sm vcc', 'aria-pressed': cc ? 'true' : 'false', onclick: () => setCC(!cc) }, ic('cc'), h('span', null, cc ? 'Captions on' : 'Captions off'));

  /* speed, remembered for every video */
  const rate0 = RATES.includes(+pref.rate) ? +pref.rate : 1;
  const speed = h('select', { class: 'input sm', 'aria-label': 'Playback speed' }, RATES.map(r => h('option', { value: String(r), selected: r === rate0 ? true : null }, r + '×')));
  const applyRate = r => { try { vid.defaultPlaybackRate = r; vid.playbackRate = r; } catch (x) { } };
  speed.addEventListener('change', () => { const r = +speed.value; applyRate(r); pref.rate = r; save(); });
  vid.addEventListener('loadedmetadata', () => applyRate(+speed.value));
  applyRate(rate0);

  const pbtn = h('button', { class: 'btn pri vplaybtn' });
  const showState = () => { const p = vid.paused || vid.ended; put(pbtn, ic(p ? 'play' : 'pause'), p ? 'Play' : 'Pause'); };
  showState(); pbtn.addEventListener('click', toggle);
  ['play', 'playing', 'pause', 'ended', 'emptied'].forEach(ev => vid.addEventListener(ev, showState));
  const tlabel = h('span', { class: 'vtime' }, '0:00 / ' + fmt(e.dur));
  const bar = h('div', { class: 'vbar' }, pbtn,
    h('button', { class: 'btn sm', 'aria-label': 'Back 10 seconds', onclick: () => seek(vid.currentTime - 10) }, ic('back10'), '10 s'),
    h('button', { class: 'btn sm', 'aria-label': 'Forward 10 seconds', onclick: () => seek(vid.currentTime + 10) }, ic('fwd10'), '10 s'),
    ccBtn, h('span', { class: 'vrate' }, speed), tlabel);

  /* scenes */
  const scBtns = e.scenes.map((s, i) => h('button', { class: 'vsc', onclick: () => { seek(s.start + 0.05); play(); } },
    h('span', { class: 'n' }, String(i + 1)), h('span', { class: 't' }, s.title), h('span', { class: 'tm' }, fmt(s.start))));
  const scList = h('ol', { class: 'vscenes', 'aria-label': 'Scenes' }, scBtns.map(b => h('li', null, b)));
  const scPanel = h('section', { class: 'card vnow', 'aria-live': 'off' });
  const drawScene = i => {
    const s = e.scenes[i]; if (!s) return;
    scBtns.forEach((b, k) => { b.classList.toggle('on', k === i); if (k === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    const li = scBtns[i].parentNode;
    if (scList.scrollWidth > scList.clientWidth + 2 && (li.offsetLeft < scList.scrollLeft || li.offsetLeft + li.offsetWidth > scList.scrollLeft + scList.clientWidth))
      scList.scrollTo({ left: Math.max(0, li.offsetLeft - 16), behavior: smooth() });
    put(scPanel, h('div', { class: 'klabel' }, 'In this scene, ' + (i + 1) + ' of ' + e.scenes.length),
      h('h3', { class: 'vnow-t' }, s.title),
      (s.labels || []).length ? h('ul', null, s.labels.map(l => h('li', null, l))) : null,
      (s.audit || []).length ? h('div', { class: 'vnow-a' }, h('span', { class: 'small' }, 'Verified basis'), s.audit.map(a => h('button', { class: 'aud-link', onclick: () => go('audit/' + a) }, a))) : null,
      (s.src || []).length ? h('details', { class: 'srcd' }, h('summary', null, 'Sources (' + s.src.length + ')'), h('div', { class: 'srcs' }, s.src.map(refNode))) : null);
  };
  const sceneAt = t => { let i = 0; e.scenes.forEach((s, k) => { if (t >= s.start - 0.01) i = k; }); return i; };
  let curS = 0; drawScene(0);

  /* transcript */
  const trItems = e.cues.map(q => h('button', { class: 'vtr', onclick: () => { seek(q.s + 0.01); play(); } }, h('span', { class: 'ts' }, fmt(q.s)), h('span', null, q.text)));
  const tr = h('div', { class: 'vtrans' }, trItems);
  const trBox = h('details', { class: 'sec vtrbox' }, h('summary', null, h('span', null, 'Transcript')), h('div', { class: 'body' }, tr));
  let trI = -1;
  const drawTr = t => {
    if (!trBox.open) return; const i = cueAt(t); if (i === trI) return;
    if (trItems[trI]) trItems[trI].classList.remove('on'); trI = i;
    const el = trItems[i]; if (!el) return; el.classList.add('on');
    if (el.offsetTop < tr.scrollTop || el.offsetTop > tr.scrollTop + tr.clientHeight - 48) tr.scrollTop = el.offsetTop - 48;
  };

  /* quick check, end screen, up next */
  const next = vNextAfter(e);
  const qc = quickCheck(e);
  const endBox = h('div', { class: 'vend', hidden: true });
  const showEnd = () => {
    put(endBox, 
      h('button', { class: 'iconbtn vx', 'aria-label': 'Close', onclick: () => { endBox.hidden = true; } }, ic('close')),
      h('div', { class: 'vend-k' }, 'Finished: ' + e.title),
      h('div', { class: 'vend-row' },
        qc ? h('button', { class: 'btn pri', onclick: () => { endBox.hidden = true; qc.scrollIntoView({ behavior: smooth(), block: 'start' }); qc.focus({ preventScroll: true }); } }, 'Take the quick check (' + qc.qn + ')') : null,
        next ? h('button', { class: 'btn', onclick: () => watchAt(next.key, null, true) }, ic('play'), 'Next: ' + next.name) : null,
        h('button', { class: 'btn', onclick: () => { endBox.hidden = true; seek(0); play(); } }, ic('back10'), 'Watch again')));
    endBox.hidden = false;
  };

  /* progress: every 10 s to this device, on pause and at the end to the account */
  let lastSave = 0, raf = 0;
  const onTime = () => {
    const t = vid.currentTime; tlabel.textContent = fmt(t) + ' / ' + fmt(dur());
    const si = sceneAt(t); if (si !== curS) { curS = si; drawScene(si); }
    drawCap(); drawTr(t);
    if (Math.abs(t - lastSave) > 10 && t > 1) { lastSave = t; vNote(e, t); try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (x) { } }
  };
  vid.addEventListener('timeupdate', onTime); vid.addEventListener('seeked', onTime);
  const loop = () => { drawCap(); raf = vid.paused ? 0 : requestAnimationFrame(loop); };
  vid.addEventListener('play', () => { endBox.hidden = true; if (!raf) raf = requestAnimationFrame(loop); });
  const remember = () => { try { if (vid.currentTime > 1 && !vid.ended) { vNote(e, vid.currentTime); save(); } } catch (x) { } };
  vid.addEventListener('pause', remember);
  vid.addEventListener('ended', () => { vNote(e, dur(), true); save(); showEnd(); });

  /* resume where it was left, or start where a link asked */
  const resumeNote = h('div', { class: 'vresume', hidden: true });
  let started = false;
  const start = () => {
    if (started) return; started = true;
    const asked = pend && pend.t != null, t = asked ? pend.t : st0.pos;
    if (t) {
      seek(t);
      if (!asked) {
        put(resumeNote, h('span', null, 'Resumed at ' + fmt(t) + '.'),
          h('button', { class: 'linkbtn', onclick: () => { resumeNote.hidden = true; seek(0); play(); } }, 'Start from the beginning'));
        resumeNote.hidden = false;
      }
    }
    if (pend && pend.play) play();
  };
  if (vid.readyState >= 1) start(); else vid.addEventListener('loadedmetadata', start, { once: true });

  const onKey = ev => {
    if (/^(TEXTAREA|INPUT|SELECT|BUTTON|SUMMARY|A)$/.test(ev.target.tagName) || document.activeElement === vid || ev.metaKey || ev.ctrlKey || ev.altKey) return;
    const k = ev.key;
    if (k === ' ' || k === 'k' || k === 'K') { ev.preventDefault(); toggle(); }
    else if (k === 'ArrowLeft' || k === 'j' || k === 'J') { ev.preventDefault(); seek(vid.currentTime - (k === 'ArrowLeft' ? 5 : 10)); }
    else if (k === 'ArrowRight' || k === 'l' || k === 'L') { ev.preventDefault(); seek(vid.currentTime + (k === 'ArrowRight' ? 5 : 10)); }
    else if ((k === 'c' || k === 'C') && e.vtt) { ev.preventDefault(); setCC(!cc); }
    else if (k === '>' || k === '<') {
      ev.preventDefault(); const i = RATES.indexOf(+speed.value), j = Math.max(0, Math.min(RATES.length - 1, i + (k === '>' ? 1 : -1)));
      speed.value = String(RATES[j]); speed.dispatchEvent(new Event('change')); toast('Speed ' + RATES[j] + '×');
    }
  };
  document.addEventListener('keydown', onKey);
  cleanup = () => {
    document.removeEventListener('keydown', onKey); document.removeEventListener('fullscreenchange', onFs); document.removeEventListener('webkitfullscreenchange', onFs);
    if (raf) cancelAnimationFrame(raf); remember(); try { vid.pause(); } catch (x) { }
  };

  const facts = e.kind === 'sim'
    ? ['Schematic simulation, not to scale', 'AI narration', 'Built from ' + plural(new Set(e.scenes.flatMap(s => s.audit || [])).size, 'verified statement')]
    : [e.V.voice, 'Subtitles in the picture', plural(e.scenes.length, 'scene')];
  const head = h('div', { class: 'vhead' },
    h('div', { class: 'srcline' }, chGlyph(c, true), h('span', null, vKind(e)), h('span', { class: 'tag' }, fmt(e.dur))),
    h('h1', null, e.title), h('p', { class: 'lede' }, e.blurb),
    h('div', { class: 'vfacts' }, facts.filter(Boolean).map(f => h('span', null, f))));
  const dls = h('div', { class: 'row' }, h('button', { class: 'btn', onclick: () => fetchAndSave(e.src, e.dlName) }, ic('dl'), 'Download the video (MP4)'),
    e.kind === 'lesson' && e.V.pkg ? h('button', { class: 'btn', onclick: () => buildPackage(e.ch) }, ic('dl'), 'Production package (ZIP)') : null);
  return h('div', { class: 'vpage ' + chCls(c) }, backbar('Watch', 'videos'),
    h('div', { class: 'vlay' },
      h('div', { class: 'vmain' }, h('div', { class: 'vscreen' }, h('div', { class: 'vframe' }, vid, endBox), cap), bar, resumeNote, vErr, head, scPanel),
      h('aside', { class: 'vside' }, h('div', { class: 'klabel vside-k' }, 'Scenes'), scList)),
    qc ? [h('h2', null, 'Quick check'), qc] : null,
    next ? [h('h2', null, 'Up next'), h('div', { class: 'vgrid vnext' }, vcard(next))] : null,
    trBox,
    e.kind === 'sim'
      ? h('div', { class: 'notice', style: 'margin-top:18px' }, 'A schematic simulation, not to scale, built only from verified statements: each scene above lists its basis and sources. The narration is an AI voice. Doses are not shown in the video; they are in Drug doses.')
      : h('details', { class: 'sec', style: 'margin-top:18px' }, h('summary', null, h('span', null, 'About this video')), h('div', { class: 'body' }, h('p', { class: 'small', style: 'margin:0' }, e.V.platform))),
    h('h2', null, 'Download'), dls,
    e.kind === 'lesson' ? lessonExtras(e) : null,
    disclaimer());
}
/* the narrated lessons keep their storyboard and production notes */
function lessonExtras(e) {
  const V = e.V, T = V.timing;
  const scenes = h('div', { class: 'scenes' }, V.scenes.map((s, i) => h('details', { class: 'scene' },
    h('summary', null, h('span', { class: 'num' }, String(s.n).padStart(2, '0')), h('span', null, s.title), h('span', { class: 'small', style: 'margin-left:auto' }, fmt(T.scenes[i].len))),
    h('div', { class: 'bd' },
      s.sim ? h('span', { class: 'sim' }, 'Educational simulation: fictional patient') : null,
      field('1 · Scene', 'Scene ' + s.n + ' — ' + s.title), field('2 · Duration', fmt(T.scenes[i].len) + ' (' + T.scenes[i].len.toFixed(1) + ' s)'), field('3 · Educational objective', s.objective),
      field('4 · Exact narration', s.narration.map(n => n.sub).join(' ')), field('5 · Visual description', s.visual), field('6 · 3D animation instructions', s.anim3d),
      field('7 · Camera angles & movements', s.camera), field('8 · Visual effects', s.vfx), h('div', { class: 'k' }, '9 · On-screen text & medical labels'), h('ul', null, (s.labels || []).map(l => h('li', null, l))),
      field('10 · Transition', s.transition), field('Sound design', (s.sfx || '') + ' Music: ' + (s.music || '')),
      h('div', { class: 'k' }, 'Verified basis'), h('div', { class: 'small' }, (s.audit || []).join(' · ')), h('div', { class: 'srcs' }, (s.src || []).map(refNode))))));
  return [h('h2', null, 'Storyboard and production package'), V.pkg ? h('p', { class: 'small' }, 'The ZIP holds the specification, scene-by-scene storyboard (all 10 fields), narration script, image credits and SRT/VTT subtitles.') : null, scenes,
    V.sound ? [h('h3', null, 'Sound design'), h('div', { class: 'card tight small', style: 'line-height:1.55' }, Object.entries(V.sound).map(([k, v]) => h('div', null, h('b', null, k + ': '), v)))] : null,
    V.editing ? [h('h3', null, 'Editing directions'), h('ul', { class: 'small', style: 'line-height:1.6' }, V.editing.map(x => h('li', null, x)))] : null];
}

