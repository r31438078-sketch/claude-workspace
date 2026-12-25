"""Scene builder for the study app's simulation videos (HyperFrames projects).

Each scene is an SVG stage plus a GSAP timeline whose cues are the narration's line
start times (from audio/<sim>/timing.json), so every part appears when the voice names it.
Only property tweens are used (no callbacks): the renderer seeks with events suppressed.
"""
import html, json, math, pathlib, re, shutil, subprocess

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
INK, GRAPH, MUTE, RULE, RULE2 = "#17191C", "#454B53", "#80868E", "#E4E4DE", "#CBCBC3"
PAPER, GROUND, COLD = "#FFFFFF", "#F8F8F5", "#2B6CB0"
SANS, SERIF = "Atkinson Hyperlegible Next", "Literata"
CHAP = {  # accent, soft tint, chapter name, id prefix
    "fever": ("#C2452F", "#F7E4DF", "Fever", "fe"),
    "cough": ("#2B6CB0", "#E1EBF6", "Cough", "co"),
    "abd": ("#6B7D19", "#EEF1DD", "Abdominal pain", "ab"),
    "fs": ("#7048B6", "#EDE6F7", "Febrile seizures", "fs"),
}

# ---------------------------------------------------------------- text measuring
_CF = HERE / "measure-cache.json"
_cache = json.loads(_CF.read_text()) if _CF.exists() else {}
_missing = []


def tw(text, size=40, weight=600, fam=SANS):
    """Width of one line of text in px (exact after flush_measure; estimated before)."""
    k = f"{fam}|{weight}|{size}|{text}"
    if k in _cache:
        return _cache[k]
    if k not in _missing:
        _missing.append(k)
    return 0.53 * size * len(text) * (1.06 if fam == SERIF else 1.0)


def flush_measure():
    if not _missing:
        return False
    items = []
    for k in _missing:
        fam, w, s, t = k.split("|", 3)
        items.append([fam, int(w), float(s), t])
    out = subprocess.run(["node", str(HERE / "measure.cjs")], input=json.dumps(items),
                         capture_output=True, text=True, check=True).stdout
    for k, w in zip(_missing, json.loads(out)):
        _cache[k] = w
    _CF.write_text(json.dumps(_cache, indent=0))
    _missing.clear()
    return True


def _tok(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def esc(s):
    return html.escape(s, quote=False)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


# ---------------------------------------------------------------- scene builder
class Scene:
    def __init__(self, sim, sc, tm, n_scenes):
        self.sim, self.sc, self.tm = sim, sc, tm
        self.ch = sim["ch"]
        self.acc, self.soft, self.chname, pre = CHAP[self.ch]
        self.p = f"{pre}{sc['n']}"
        self.t = [l["s"] for l in tm["lines"]]
        self.e = [l["e"] for l in tm["lines"]]
        self.L = tm["len"]
        self.n_scenes = n_scenes
        self.svg, self.defs, self.js, self.html = [], [], [], []
        self.arrows = set()
        self.words = []  # (normalised word, start, end) in scene time, from audio/<sim>/words.json
        wf = ROOT / "audio" / sim["id"] / "words.json"
        if wf.exists():
            st = tm["start"]
            for w, s0, e0 in json.loads(wf.read_text()):
                if st - 0.05 <= s0 < st + tm["len"]:
                    self.words.append((_tok(w), round(s0 - st, 3), round(e0 - st, 3)))

    def cue(self, phrase, nth=0, off=0.0, end=False):
        """Scene time at which the narration says `phrase` (its start, or its end with end=True)."""
        toks = [t for t in (_tok(x) for x in phrase.split()) if t]
        W = self.words
        hits = [i for i in range(len(W) - len(toks) + 1) if all(W[i + j][0] == toks[j] for j in range(len(toks)))]
        if len(hits) <= nth:
            raise ValueError(f"{self.p}: {phrase!r} not in narration: {' '.join(w for w, _, _ in W)}")
        i = hits[nth]
        return round((W[i + len(toks) - 1][2] if end else W[i][1]) + off, 3)

    # ids and selectors
    def i(self, name):
        return f"{self.p}-{name}"

    def sel(self, names):
        if isinstance(names, str):
            names = [names]
        return ",".join("#" + self.i(n) for n in names)

    # raw markup
    def add(self, s):
        self.svg.append(s)

    def el(self, tag, name=None, inner=None, **kw):
        a = " ".join(f'{k.rstrip("_").replace("_", "-")}="{f(v)}"' for k, v in kw.items() if v is not None)
        idp = f' id="{self.i(name)}"' if name else ""
        s = f"<{tag}{idp} {a}>{inner}</{tag}>" if inner is not None else f"<{tag}{idp} {a}/>"
        self.add(s)
        return s

    def g(self, name=None, **kw):
        a = " ".join(f'{k.rstrip("_").replace("_", "-")}="{f(v)}"' for k, v in kw.items() if v is not None)
        idp = f' id="{self.i(name)}"' if name else ""
        self.add(f"<g{idp} {a}>")

    def end(self):
        self.add("</g>")

    def text(self, name, x, y, s, size=40, weight=600, fill=INK, anchor="start", fam=SANS, lh=1.2, opacity=None, italic=False):
        lines = s.split("\n")
        style = "font-style:italic;" if italic else ""
        if len(lines) == 1:
            inner = esc(s)
        else:
            inner = "".join(f'<tspan x="{f(x)}" dy="{0 if j == 0 else lh}em">{esc(l)}</tspan>' for j, l in enumerate(lines))
        fam_cls = "se" if fam == SERIF else "sa"
        idp = f' id="{self.i(name)}"' if name else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<text{idp} class="{fam_cls}" x="{f(x)}" y="{f(y)}" font-size="{f(size)}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}"{op} style="{style}">{inner}</text>')
        return max(tw(l, size, weight, fam) for l in lines)

    def chip(self, name, x, y, s, size=36, weight=700, fill=None, stroke=None, tcol=None, pad=22, h=None, anchor="start", r=None, opacity=None):
        """Rounded label box; (x, y) is the left (or centre) of the box's vertical middle."""
        w = tw(s, size, weight) + 2 * pad
        h = h or size * 1.9
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        fill = fill or PAPER
        stroke = stroke or self.acc
        tcol = tcol or INK
        self.g(name, opacity=opacity)
        self.el("rect", (name + "-r") if name else None, x=x0, y=y - h / 2, width=w, height=h, rx=r if r is not None else h / 2, fill=fill, stroke=stroke, stroke_width=3)
        self.text((name + "-t") if name else None, x0 + w / 2, y + size * 0.35, s, size=size, weight=weight, fill=tcol, anchor="middle")
        self.end()
        return w

    def arrow_defs(self):
        a = self.acc
        self.defs.append(
            f'<marker id="{self.i("ah")}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            f'<marker id="{self.i("aha")}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{a}"/></marker>')

    def arrow(self, name, d, color=INK, width=5, accent=False, draw=True, dash=None):
        """Arrow = shaft path (<name>-s) + separate head (<name>-h) in a group <name>.
        The head is its own polygon so it can appear when the shaft finishes drawing."""
        import re
        nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", d)]
        pts = list(zip(nums[0::2], nums[1::2]))
        x2, y2 = pts[-1]
        k = len(pts) - 2
        while k > 0 and abs(pts[k][0] - x2) < 1e-6 and abs(pts[k][1] - y2) < 1e-6:
            k -= 1
        x1, y1 = pts[k]
        L = math.hypot(x2 - x1, y2 - y1) or 1.0
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        tx, ty = x2 + 1.5 * width * ux, y2 + 1.5 * width * uy
        bx, by = tx - 5 * width * ux, ty - 5 * width * uy
        hw = 2.5 * width
        head = f"{f(tx)},{f(ty)} {f(bx - uy * hw)},{f(by + ux * hw)} {f(bx + uy * hw)},{f(by - ux * hw)}"
        hcol = self.acc if accent else color
        cls = ' class="dr"' if (draw and not dash) else ""
        pl = ' pathLength="100"' if (draw and not dash) else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<g id="{self.i(name)}"><path id="{self.i(name + "-s")}"{cls}{pl} d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{da}/>'
                 f'<polygon id="{self.i(name + "-h")}" points="{head}" fill="{hcol}"/></g>')
        if draw and not dash:
            self.arrows.add(name)

    def path(self, name, d, color=INK, width=5, fill="none", draw=False, opacity=None, dash=None, cap="round", extra=""):
        cls = ' class="dr"' if draw else ""
        pl = ' pathLength="100"' if draw else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        idp = f' id="{self.i(name)}"' if name else ""
        self.add(f'<path{idp}{cls}{pl} d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="{cap}" stroke-linejoin="round"{op}{da} {extra}/>')

    # ---- tweens (all property tweens; times are seconds from the scene start)
    def tl(self, s):
        self.js.append(s)

    def at(self, i, off=0.0):
        return round(self.t[i] + off, 3)

    def fin(self, names, t, d=0.6, y=14, stagger=0.0, ease="power2.out"):
        self.tl(f'tl.fromTo("{self.sel(names)}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"{ease}",stagger:{stagger}}},{t:.3f});')

    def show(self, names, t, d=0.5, stagger=0.0):
        self.tl(f'tl.fromTo("{self.sel(names)}",{{opacity:0}},{{opacity:1,duration:{d},ease:"power1.out",stagger:{stagger}}},{t:.3f});')

    def pop(self, names, t, d=0.5, stagger=0.0, s0=0.6):
        self.tl(f'tl.fromTo("{self.sel(names)}",{{opacity:0,scale:{s0},transformOrigin:"50% 50%"}},'
                f'{{opacity:1,scale:1,duration:{d},ease:"back.out(1.7)",stagger:{stagger}}},{t:.3f});')

    def hide(self, names, t, d=0.4, to=0.0):
        self.tl(f'tl.to("{self.sel(names)}",{{opacity:{to},duration:{d},ease:"power1.in"}},{t:.3f});')

    def draw(self, names, t, d=1.0, ease="power1.inOut", stagger=0.0):
        if isinstance(names, str):
            names = [names]
        targets = [n + "-s" if n in self.arrows else n for n in names]
        self.tl(f'tl.to("{self.sel(targets)}",{{strokeDashoffset:0,duration:{d},ease:"{ease}",autoRound:false,stagger:{stagger}}},{t:.3f});')
        for j, n in enumerate(names):
            if n in self.arrows:
                th = t + j * stagger + d * 0.82
                self.tl(f'tl.fromTo("{self.sel(n + "-h")}",{{opacity:0}},{{opacity:1,duration:{max(0.08, d * 0.18):.3f},ease:"power1.out"}},{th:.3f});')

    def to(self, names, t, props, d=0.8, ease="power2.inOut"):
        self.tl(f'tl.to("{self.sel(names)}",{{{props},duration:{d},ease:"{ease}"}},{t:.3f});')

    def fromto(self, names, t, a, b, d=0.8, ease="power2.inOut"):
        self.tl(f'tl.fromTo("{self.sel(names)}",{{{a}}},{{{b},duration:{d},ease:"{ease}"}},{t:.3f});')

    def set(self, names, t, props):
        self.tl(f'tl.set("{self.sel(names)}",{{{props}}},{t:.3f});')

    def initial_hidden(self, names):
        """Elements that only appear later: set hidden at 0 (fromTo calls do this too)."""
        self.tl(f'tl.set("{self.sel(names)}",{{opacity:0}},0);')

    # ---- output
    def composition(self, last=False):
        n, N = self.sc["n"], self.n_scenes
        title = esc(self.sc["title"])
        L = self.L
        fade_out = max(0.0, L - 0.42)
        fade_js = "" if last else f'tl.to("#{self.p}-w", {{opacity:0, duration:0.38, ease:"power1.in"}}, {fade_out:.3f});'
        defs = "".join(self.defs)
        body = "\n".join(self.svg)
        js = "\n".join(self.js)
        return f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden}}
    #{self.p}-w{{position:absolute;inset:0}}
    #{self.p}-title{{position:absolute;left:96px;top:118px;width:1500px;font-family:'{SERIF}',serif;font-weight:620;font-size:58px;line-height:1.1;color:{INK};letter-spacing:-0.01em;margin:0}}
    #{self.p}-stage{{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible}}
    #{self.p}-stage .sa{{font-family:'{SANS}',sans-serif}}
    #{self.p}-stage .se{{font-family:'{SERIF}',serif}}
    #{self.p}-stage .dr{{stroke-dasharray:100 120;stroke-dashoffset:110}}
  </style>
  <div id="root" data-composition-id="{self.p}" data-width="1920" data-height="1080">
    <div id="{self.p}-w">
      <h2 id="{self.p}-title">{title}</h2>
      <svg id="{self.p}-stage" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg" data-layout-allow-overflow>
        <defs>{defs}</defs>
{body}
      </svg>
    </div>
  </div>
  <script>
    (function () {{
      var tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#{self.p}-w", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, 0);
      tl.fromTo("#{self.p}-title", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.6, ease:"power2.out"}}, 0.15);
{js}
      {fade_js}
      window.__timelines["{self.p}"] = tl;
    }})();
  </script>
</template>
"""


FONT_FACES = f"""
@font-face{{font-family:'{SANS}';font-weight:400 800;font-display:block;src:url('assets/fonts/atkinson-latin.woff2') format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:'{SANS}';font-weight:400 800;font-display:block;src:url('assets/fonts/atkinson-latin-ext.woff2') format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:'{SERIF}';font-weight:500 700;font-display:block;src:url('assets/fonts/literata-latin.woff2') format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:'{SERIF}';font-weight:500 700;font-display:block;src:url('assets/fonts/literata-latin-ext.woff2') format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}}
"""


def chrome_composition(sim, timing):
    acc, soft, chname, pre = CHAP[sim["ch"]]
    pid = f"{pre}c"
    scenes = timing["scenes"]
    N = len(scenes)
    bars, js = [], []
    bw, gap = 64, 12
    for k, sc in enumerate(scenes):
        x = 96 + k * (bw + gap)
        bars.append(f'<div id="{pid}-b{k}" class="bar" style="left:{x}px"></div>')
        js.append(f'tl.set("#{pid}-b{k}",{{backgroundColor:"{acc}"}},{sc["start"]:.3f});')
        if k + 1 < N:
            js.append(f'tl.set("#{pid}-b{k}",{{backgroundColor:"{GRAPH}"}},{scenes[k + 1]["start"]:.3f});')
    return f"""<template>
  <style>
    #root{{position:absolute;inset:0;overflow:hidden;font-family:'{SANS}',sans-serif}}
    #{pid}-chap{{position:absolute;left:96px;top:52px;display:flex;align-items:center;gap:16px;font-size:30px;font-weight:700;color:{acc}}}
    #{pid}-sq{{width:20px;height:20px;border-radius:4px;background:{acc}}}
    #{pid}-sim{{color:{GRAPH};font-weight:500}}
    #{pid}-badge{{position:absolute;right:96px;top:46px;font-size:28px;font-weight:600;color:{GRAPH};border:2px solid {RULE2};border-radius:999px;padding:6px 20px}}
    .bar{{position:absolute;top:1018px;width:{bw}px;height:7px;border-radius:4px;background:{RULE}}}
  </style>
  <div id="root" data-composition-id="{pid}" data-width="1920" data-height="1080">
    <div id="{pid}-chap"><div id="{pid}-sq"></div><span>{esc(chname)}</span><span id="{pid}-sim">{esc(sim['title'].split(':', 1)[1].strip()) if ':' in sim['title'] else ''}</span></div>
    <div id="{pid}-badge">Schematic simulation, not to scale</div>
    {''.join(bars)}
  </div>
  <script>
    (function () {{
      var tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#{pid}-chap,#{pid}-badge", {{opacity:0}}, {{opacity:1, duration:0.6}}, 0.1);
      {chr(10).join(js)}
      window.__timelines["{pid}"] = tl;
    }})();
  </script>
</template>
"""


def write_project(sim, timing, scene_fns, out_dir):
    """Build the scenes, measure text, and write a HyperFrames project."""
    acc, soft, chname, pre = CHAP[sim["ch"]]
    N = len(sim["scenes"])
    for attempt in range(3):
        scenes = []
        for sc, tm in zip(sim["scenes"], timing["scenes"]):
            S = Scene(sim, sc, tm, N)
            S.arrow_defs()
            scene_fns[sc["key"]](S)
            scenes.append(S)
        if not flush_measure():
            break
    out = pathlib.Path(out_dir)
    if out.exists():
        for p in ["compositions", "index.html"]:
            q = out / p
            if q.is_dir():
                shutil.rmtree(q)
            elif q.exists():
                q.unlink()
    (out / "compositions").mkdir(parents=True, exist_ok=True)
    (out / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for fnt in (ROOT / "assets" / "fonts").glob("*.woff2"):
        shutil.copy(fnt, out / "assets" / "fonts" / fnt.name)
    shutil.copy(ROOT / "audio" / sim["id"] / "narration.wav", out / "assets" / "narration.wav")
    total = round(timing["total"] + 0.6, 2)
    hosts = []
    for k, (S, tm) in enumerate(zip(scenes, timing["scenes"])):
        last = k == len(scenes) - 1
        (out / "compositions" / f"{S.p}.html").write_text(S.composition(last=last))
        dur = (total - tm["start"]) if last else tm["len"]
        hosts.append(f'      <div id="{S.p}" class="clip" data-composition-id="{S.p}" data-composition-src="compositions/{S.p}.html" '
                     f'data-start="{tm["start"]:.3f}" data-duration="{dur:.3f}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="1920" data-height="1080"></div>')
    pid = f"{pre}c"
    (out / "compositions" / f"{pid}.html").write_text(chrome_composition(sim, timing))
    index = f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{FONT_FACES}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {GROUND}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #paper {{ position: absolute; inset: 0; background: {GROUND}; }}
      .clip {{ z-index: 2; }}
      #{pid} {{ z-index: 3; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
      <div id="paper"></div>
{chr(10).join(hosts)}
      <div id="{pid}" class="clip" data-composition-id="{pid}" data-composition-src="compositions/{pid}.html" data-start="0" data-duration="{total}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
      <audio id="voice" class="clip" src="assets/narration.wav" data-start="0" data-duration="{timing['total']:.3f}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    (out / "index.html").write_text(index)
    if not (out / "hyperframes.json").exists():
        (out / "hyperframes.json").write_text(json.dumps({
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}, indent=2))
    return scenes


# ---------------------------------------------------------------- shared drawings
def temp_axes(S, name, x0, y0, w, h, tmin, tmax, ticks, label_size=32, unit=" °C", xlab=None):
    """Draw temperature axes; return Y(temp) and the tick label ids."""
    def Y(T):
        return y0 + h - (T - tmin) / (tmax - tmin) * h
    S.g(name)
    S.path(None, f"M{x0},{y0 - 10} L{x0},{y0 + h} L{x0 + w},{y0 + h}", color=GRAPH, width=3)
    for T in ticks:
        S.el("line", x1=x0 - 12, y1=Y(T), x2=x0, y2=Y(T), stroke=GRAPH, stroke_width=3)
        S.text(None, x0 - 22, Y(T) + label_size * 0.35, f"{T:g}{unit}", size=label_size, weight=500, fill=GRAPH, anchor="end")
    if xlab:
        S.text(None, x0 + w, y0 + h + 48, xlab, size=32, weight=500, fill=GRAPH, anchor="end")
    S.end()
    return Y


def poly(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
