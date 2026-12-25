"""Build the study app's v8 (video first) from the v7 index.html.

Usage: python3 -I patch_v8.py <v7 index.html> <v8 index.html>
Every edit must match exactly once, or nothing is written. v8.js goes in just before the boot lines,
v8.css at the end of the stylesheet. Medical text is not touched.
"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
src, dst = map(pathlib.Path, sys.argv[1:3])
s = src.read_text(encoding="utf-8")

EDITS = [
    # navigation: Watch comes second, on phones and in the sidebar
    ("const MOBILE = [['home', 'Home', 'home'], ['learn', 'Learn', 'book'], ['practice', 'Practice', 'target'], ['videos', 'Videos', 'video'], ['doubt', 'Ask', 'spark'], ['me', 'Me', 'user']];",
     "const MOBILE = [['home', 'Home', 'home'], ['videos', 'Watch', 'video'], ['learn', 'Learn', 'book'], ['practice', 'Practice', 'target'], ['doubt', 'Ask', 'spark'], ['me', 'Me', 'user']];"),
    ("['Study', ['home', 'learn', 'practice', 'cards', 'images', 'videos']]",
     "['Study', ['home', 'videos', 'learn', 'practice', 'cards', 'images']]"),
    ("const NAV_LABEL = { practice: 'Practice', sx: 'Symptom search' };",
     "const NAV_LABEL = { practice: 'Practice', sx: 'Symptom search', videos: 'Watch' };"),
    ("image: 'images', video: 'videos', me: 'tracker'", "image: 'images', video: 'videos', sim: 'videos', me: 'tracker'"),
    ("videos: 'videos', video: 'videos', doubt: 'doubt'", "videos: 'videos', video: 'videos', sim: 'videos', doubt: 'doubt'"),
    ("      case 'video': node = pVideo(parts[1]); break;\n",
     "      case 'video': node = pVideo(parts[1]); break;\n      case 'sim': node = pSim(parts[1]); break;\n"),
    # home opens with what to watch
    ("    h('h1', { class: 'home-h1' }, greet + ', Doctor'),\n    h('div', { class: 'today' }, revise, cont),",
     "    h('h1', { class: 'home-h1' }, greet + ', Doctor'),\n    watchHome(),\n    h('div', { class: 'today' }, revise, cont),"),
    ("    tool('video', 'Videos', DATA.videos.length + ' narrated', 'videos'),",
     "    tool('video', 'Watch', plural(SIMS.length, 'simulation') + ', ' + plural(DATA.videos.length, 'lesson'), 'videos'),"),
    # chapter: its videos above the topics; the Videos tab shows both
    ("    tabs, h('div', { style: 'margin-top:12px' }, body), disclaimer());",
     "    tab === 'topics' ? watchStrip(c) : null, tabs, h('div', { style: 'margin-top:12px' }, body), disclaimer());"),
    ("['practice', 'Practice'], ['video', 'Video'], ['quality', 'Verification']]",
     "['practice', 'Practice'], ['video', 'Videos'], ['quality', 'Verification']]"),
    # topic: watch the scene that teaches it
    ("      VID[t.ch] ? h('button', { class: 'btn sm', onclick: () => go('video/' + t.ch) }, ic('play'), 'Video') : null,\n", ""),
    ("    tabs, body,\n    h('div', { class: 'row', style: 'margin-top:16px;justify-content:space-between' },",
     "    topicWatch(t), tabs, body,\n    h('div', { class: 'row', style: 'margin-top:16px;justify-content:space-between' },"),
    # recently viewed, Me, search
    ("  if (r.type === 'video' && VID[r.id]) return navItem('video', CHAP[r.id].title + ' — narrated video', 'Video · ' + when, 'video/' + r.id);",
     "  if (r.type === 'video' && VE[r.id]) return navItem('video', VE[r.id].title, 'Narrated lesson · ' + when, 'video/' + r.id);\n"
     "  if (r.type === 'sim' && VE['sim-' + r.id]) return navItem('video', VE['sim-' + r.id].full, 'Simulation · ' + when, 'sim/' + r.id);"),
    ("    h('div', { class: 'list', style: 'margin-top:14px' },\n      navItem('bm', 'Bookmarks',",
     "    h('div', { class: 'list', style: 'margin-top:14px' },\n      navItem('video', 'Watch', vWatched() + ' of ' + VL.length + ' videos watched', 'videos'),\n      navItem('bm', 'Bookmarks',"),
    ("  INDEX = INDEX || buildIndex();", "  INDEX = INDEX || buildIndex().concat(videoIndex());"),
    ("if (e.ty.startsWith('Note')) sc += 1;", "if (e.ty.startsWith('Note')) sc += 1; if (e.v) sc += 1;"),
]
for a, b in EDITS:
    n = s.count(a)
    if n != 1:
        sys.exit(f"edit target found {n} times: {a[:90]!r}")
    s = s.replace(a, b)

# the chapter's Videos tab: both of its videos
pat = re.compile(r"(  \} else if \(tab === 'video'\) \{\n)    body = VID\[id\] \? .*?: h\('div', \{ class: 'card empty' \}, 'No video yet\.'\);\n", re.S)
s, n = pat.subn(lambda m: m.group(1) + "    body = watchStrip(c) || h('div', { class: 'card empty' }, 'No video yet.');\n", s)
if n != 1:
    sys.exit(f"video tab body found {n} times")

boot = "/* ---------------- boot ---------------- */\napplyTheme();"
css_end = "</style></head>"
for k in (boot, css_end):
    if s.count(k) != 1:
        sys.exit(f"anchor found {s.count(k)} times: {k!r}")
js = (HERE / "v8.js").read_text(encoding="utf-8")
css = (HERE / "v8.css").read_text(encoding="utf-8")
if "</script" in js.lower() or "</style" in css.lower():
    sys.exit("closing tag inside the inserted code")
s = s.replace(boot, js.rstrip() + "\n\n" + boot)
s = s.replace(css_end, css.rstrip() + "\n" + css_end)
dst.write_text(s, encoding="utf-8")
print(f"wrote {dst} ({len(s):,} characters, {len(EDITS) + 1} edits, +{len(js):,} JS, +{len(css):,} CSS)")
