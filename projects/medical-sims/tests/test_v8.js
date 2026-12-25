// End-to-end check of the video-first build (v8), served locally with byte ranges.
const { chromium, devices } = require('playwright');
const fs = require('fs');
// Settings: APP_URL (the served test folder), CONTENT_JSON (that folder's content.json), SHOTS_DIR (where screenshots go).
const BASE = process.env.APP_URL || 'http://127.0.0.1:8788/index.html';
const OUT = process.env.SHOTS_DIR || 'shots';
const CONTENT = JSON.parse(fs.readFileSync(process.env.CONTENT_JSON || 'content.json', 'utf8'));
fs.mkdirSync(OUT, { recursive: true });
const results = [];
const ok = (name, cond, extra) => { results.push((cond ? 'PASS ' : 'FAIL ') + name + (extra !== undefined ? '  ' + JSON.stringify(extra) : '')); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function newPage(browser, opts) {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
  page.on('pageerror', e => errs.push('uncaught: ' + String(e.stack || e).slice(0, 500)));
  page.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  return { ctx, page, errs };
}
const state = page => page.evaluate(() => JSON.parse(localStorage.getItem('nc_state_v1') || '{}'));
const vt = page => page.evaluate(() => { const v = document.querySelector('video'); return v ? { t: v.currentTime, paused: v.paused, rate: v.playbackRate, dur: v.duration, ended: v.ended, rs: v.readyState } : null; });
async function waitT(page, pred, ms = 15000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const v = await vt(page); if (v && pred(v)) return v; await sleep(200); }
  return await vt(page);
}

(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });

  /* ---------------- desktop ---------------- */
  {
    const { ctx, page, errs } = await newPage(browser, { viewport: { width: 1280, height: 860 } });
    await page.goto(BASE); await page.waitForSelector('.vhero', { timeout: 20000 }); await sleep(600);
    await page.screenshot({ path: OUT + '/d-home.png' });
    await page.screenshot({ path: OUT + '/d-home-full.png', fullPage: true });
    ok('home hero says Watch next', /Watch next/.test(await page.textContent('.vhero')));
    ok('home rail has 4 cards', (await page.$$('.vrail .vcard')).length === 4);
    const side = await page.$$eval('#side .navitem, #side button, nav button', els => els.map(e => e.textContent.trim()).filter(Boolean).slice(0, 8));
    const hi = side.findIndex(x => x === 'Home');
    ok('sidebar lists Watch right after Home', hi >= 0 && side[hi + 1] === 'Watch', side);

    await page.click('.vhero .btn.pri');
    await page.waitForFunction(() => location.hash === '#sim-fever', null, { timeout: 8000 });
    let v = await waitT(page, x => x.t > 1.5 && !x.paused);
    ok('simulation plays from the home button', v && v.t > 1.5 && !v.paused, v);
    await page.screenshot({ path: OUT + '/d-sim-playing.png' });

    await page.click('.vcc'); await sleep(1500);
    const cap = await page.textContent('.vcap');
    ok('captions bar shows the spoken line', !!cap && cap.trim().length > 3, cap);
    ok('caption choice remembered', (await state(page)).vpref.cc === true);

    await page.selectOption('.vrate select', '1.5'); await sleep(300);
    v = await vt(page); ok('speed 1.5x applied', v.rate === 1.5, v.rate);

    const scenes = await page.$$('.vsc');
    await scenes[2].click(); await sleep(1200);
    v = await vt(page);
    const nowT = await page.textContent('.vnow-t');
    const onIdx = await page.$$eval('.vsc', b => b.findIndex(x => x.classList.contains('on')));
    ok('scene button seeks and the scene panel follows', onIdx === 2 && /Pyrogens/.test(nowT), { t: v.t, nowT, onIdx });
    await page.screenshot({ path: OUT + '/d-sim-scene3-cc.png' });

    await page.click('.vhead h1'); await page.keyboard.press('k'); await sleep(400);
    v = await vt(page); ok('k pauses', v.paused, v);
    await page.keyboard.press('k'); await sleep(600);
    v = await vt(page); ok('k plays again', !v.paused, v);

    await page.evaluate(() => { const x = document.querySelector('video'); x.currentTime = x.duration - 1.2; });
    v = await waitT(page, x => x.ended, 12000);
    await sleep(500);
    const endVisible = await page.isVisible('.vend');
    ok('end screen appears when the video ends', v.ended && endVisible, v);
    await page.screenshot({ path: OUT + '/d-sim-end.png' });
    const st1 = await state(page);
    ok('marked as watched', !!(st1.vw && st1.vw['sim-fever'] && st1.vw['sim-fever'].d), st1.vw);

    await page.click('.vend .btn.pri'); await sleep(900);
    ok('quick check button scrolls to the check', await page.evaluate(() => { const r = document.querySelector('.qcheck').getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; }));
    for (let i = 0; i < 6; i++) {
      const showBtn = await page.$('.qcheck button:has-text("Show the answer")');
      if (showBtn) {
        await showBtn.click(); await sleep(150);
        if (i === 0) await page.screenshot({ path: OUT + '/d-qcheck-answer.png' });
        const pick = await page.$(i % 2 ? '.qcheck button:has-text("Not yet")' : '.qcheck button:has-text("I knew it")');
        if (pick) { await pick.click(); await sleep(150); }
      }
      const opt = await page.$('.qcheck .opt:not([disabled])'); if (opt) { await opt.click(); await sleep(150); }
      const nxt = await page.$('.qcheck button:has-text("Next question"), .qcheck button:has-text("See my score")'); if (nxt) { await nxt.click(); await sleep(150); }
      if (await page.$('.qscore')) break;
    }
    const score = await page.textContent('.qscore').catch(() => null);
    ok('quick check finishes with a score', /of 4 right/.test(score || ''), score);
    await page.screenshot({ path: OUT + '/d-qcheck-score.png' });
    ok('quick check saved', (await state(page)).vq['sim-fever'].n === 4, (await state(page)).vq);

    await page.click('.qcheck .btn.pri'); // Next: Fever lesson
    await page.waitForFunction(() => location.hash === '#video-fever', null, { timeout: 8000 });
    v = await waitT(page, x => x.t > 1 && !x.paused);
    ok('Next button opens and plays the fever lesson', v && v.t > 1, v);
    ok('lesson keeps its storyboard', (await page.$$('.scene')).length === 11);
    ok('lesson has no caption toggle (subtitles are in the picture)', !(await page.$('.vcc')));
    await page.evaluate(() => { const x = document.querySelector('video'); x.currentTime = 100; });
    await sleep(800); await page.evaluate(() => document.querySelector('video').pause()); await sleep(400);
    await page.screenshot({ path: OUT + '/d-lesson.png' });

    await page.goto(BASE + '#videos'); await page.waitForSelector('.vlist'); await sleep(500);
    const count = await page.textContent('.vcount');
    ok('Watch page counts what was watched', /1 of 8 videos watched/.test(count), count);
    ok('Watch page offers Continue watching for the lesson', /Continue watching/.test(await page.textContent('.vlist')));
    await page.screenshot({ path: OUT + '/d-watch.png', fullPage: true });

    await page.goto(BASE + '#video-fever'); await page.waitForSelector('.vresume', { state: 'visible', timeout: 8000 }).catch(() => null);
    v = await waitT(page, x => x.t > 90, 6000);
    const rs = await page.textContent('.vresume').catch(() => '');
    ok('lesson resumes where it was left', v.t > 95 && v.t < 110 && /Resumed at 1:4\d/.test(rs), { t: v.t, rs });

    // topic page: watch the scene that teaches it
    const simAbd = CONTENT.sims.find(x => x.ch === 'abd'), simIds = new Set(simAbd.scenes.flatMap(x => x.audit || []));
    const topic = CONTENT.topics.find(t => t.ch === 'abd' && t.sections.flatMap(x => x.bullets).some(bl => (bl.ids || []).some(i => simIds.has(i)))).id;
    await page.goto(BASE + '#topic-' + topic); await page.waitForSelector('.topichead, h1'); await sleep(400);
    const tw = await page.$$('.twi');
    ok('topic page offers scenes to watch', tw.length >= 1, { topic, n: tw.length });
    await page.screenshot({ path: OUT + '/d-topic.png' });
    if (tw.length) {
      const label = await tw[0].textContent();
      await tw[0].click(); await page.waitForFunction(() => /^#(sim|video)-abd$/.test(location.hash), null, { timeout: 8000 });
      v = await waitT(page, x => x.t > 0.5);
      const want = await page.evaluate(() => { const b = document.querySelector('.vsc.on .tm'); return b ? b.textContent : null; });
      ok('topic link opens the video at that scene', v.t > 0.3, { label, t: v.t, sceneStart: want });
    }

    await page.goto(BASE + '#chapter-fs'); await page.waitForSelector('.chead'); await sleep(300);
    ok('chapter page leads with its two videos', (await page.$$('.wstrip .vcard')).length === 2);
    await page.screenshot({ path: OUT + '/d-chapter.png' });
    await page.goto(BASE + '#chapter-fs-video'); await sleep(500);
    ok('chapter Videos tab shows both', (await page.$$('.wstrip .vcard')).length === 2 && /Videos/.test(await page.textContent('.tabs')));

    await page.goto(BASE + '#search'); await page.waitForSelector('input[type=search]');
    await page.fill('input[type=search]', 'set point'); await sleep(700);
    const hits = await page.$$eval('.hit .ty', x => x.map(e => e.textContent));
    ok('search finds video scenes', hits.some(t => t.startsWith('Video')), hits.slice(0, 5));
    await page.screenshot({ path: OUT + '/d-search.png' });

    // dark theme player
    await page.evaluate(() => { document.documentElement.setAttribute('data-theme', 'dark'); });
    await page.goto(BASE + '#sim-cough'); await page.waitForSelector('.vpage'); await sleep(1200);
    await page.evaluate(() => { document.documentElement.setAttribute('data-theme', 'dark'); const x = document.querySelector('video'); x.currentTime = 30; });
    await sleep(1200);
    await page.screenshot({ path: OUT + '/d-sim-dark.png' });

    ok('no page errors (desktop)', errs.length === 0, errs);
    await ctx.close();
  }

  /* ---------------- phone ---------------- */
  {
    const { ctx, page, errs } = await newPage(browser, { ...devices['Pixel 7'] });
    await page.goto(BASE); await page.waitForSelector('.vhero', { timeout: 20000 }); await sleep(600);
    await page.screenshot({ path: OUT + '/m-home.png' });
    await page.screenshot({ path: OUT + '/m-home-full.png', fullPage: true });
    const nav = await page.$$eval('#nav button, nav.mob button, .mnav button', els => els.map(e => e.textContent.trim()));
    ok('phone bar: Watch is second', nav.length >= 2 && /Watch/.test(nav[1]), nav);
    ok('phone page is not wider than the screen', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1 && innerWidth < 500), await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth]));
    ok('rail scrolls sideways on phones', await page.evaluate(() => { const r = document.querySelector('.vrail'); return r.scrollWidth > r.clientWidth; }));

    await page.goto(BASE + '#sim-fs'); await page.waitForSelector('.vpage'); await sleep(1500);
    await page.evaluate(() => { const x = document.querySelector('video'); x.muted = true; x.play(); });
    let v = await waitT(page, x => x.t > 1);
    await page.click('.vcc'); await sleep(1200);
    await page.screenshot({ path: OUT + '/m-sim.png' });
    await page.screenshot({ path: OUT + '/m-sim-full.png', fullPage: true });
    ok('player page is not wider than the screen', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1 && innerWidth < 500), await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth]));
    const carousel = await page.evaluate(() => { const l = document.querySelector('.vscenes'); return { sw: l.scrollWidth, cw: l.clientWidth }; });
    ok('scene list scrolls sideways on phones', carousel.sw > carousel.cw, carousel);
    const sc = await page.$$('.vsc'); await sc[4].click(); await sleep(1500);
    const left = await page.evaluate(() => document.querySelector('.vscenes').scrollLeft);
    ok('current scene stays in view', left > 100, left);
    await page.evaluate(() => { const x = document.querySelector('video'); x.currentTime = x.duration - 1; });
    v = await waitT(page, x => x.ended, 10000); await sleep(500);
    await page.screenshot({ path: OUT + '/m-sim-end.png' });
    const endBox = await page.evaluate(() => { const e = document.querySelector('.vend'), f = document.querySelector('.vframe'); const a = e.getBoundingClientRect(), b = f.getBoundingClientRect(); const btns = [...e.querySelectorAll('.btn')].map(x => x.getBoundingClientRect()); return { fits: btns.every(r => r.top >= b.top - 1 && r.bottom <= b.bottom + 1), h: b.height, n: btns.length }; });
    ok('end screen buttons fit the phone frame', endBox.fits, endBox);
    await page.goto(BASE + '#videos'); await page.waitForSelector('.vlist'); await sleep(500);
    await page.screenshot({ path: OUT + '/m-watch-full.png', fullPage: true });
    ok('no page errors (phone)', errs.length === 0, errs);
    await ctx.close();
  }
  await browser.close();
  console.log(results.join('\n'));
})().catch(e => { console.error('TEST CRASH', e); console.log(results.join('\n')); process.exit(1); });
