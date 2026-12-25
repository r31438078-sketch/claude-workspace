"""Febrile seizure: the first minutes. Seven scenes, cued to the spoken words.

No drug doses on screen (the app's Drug doses section has them). No interval is shown between
benzodiazepine doses 1 and 2 (the sources give none); the 5 minutes after dose 2 is Nelson's (FS-21)."""
import math
from sim_lib import INK, GRAPH, MUTE, RULE, RULE2, PAPER, f, tw

RED = "#C2452F"     # prohibition and blood only


def ahead(x2, y2, x1, y1, w, color):
    """Arrowhead polygon at (x2, y2) pointing away from (x1, y1)."""
    L = math.hypot(x2 - x1, y2 - y1) or 1.0
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    tx, ty = x2 + 1.5 * w * ux, y2 + 1.5 * w * uy
    bx, by = tx - 5 * w * ux, ty - 5 * w * uy
    hw = 2.5 * w
    return (f'<polygon points="{f(tx)},{f(ty)} {f(bx - uy * hw)},{f(by + ux * hw)} {f(bx + uy * hw)},{f(by - ux * hw)}" '
            f'fill="{color}"/>')


# ---------------------------------------------------------------- pictograms (u = scale; drawn about cx, cy)
def pic_side(S, name, cx, cy, u, opacity=0):
    S.g(name, opacity=opacity)
    S.path(None, f"M{f(cx - 120 * u)},{f(cy + 56 * u)} L{f(cx + 120 * u)},{f(cy + 56 * u)}", color=RULE2, width=6 * u)
    S.path(None, f"M{f(cx - 52 * u)},{f(cy + 22 * u)} L{f(cx + 22 * u)},{f(cy + 28 * u)}", color=INK, width=24 * u)
    S.el("circle", cx=cx - 82 * u, cy=cy + 16 * u, r=21 * u, fill=PAPER, stroke=INK, stroke_width=7 * u)
    S.path(None, f"M{f(cx + 20 * u)},{f(cy + 32 * u)} L{f(cx + 102 * u)},{f(cy + 40 * u)}", color=INK, width=13 * u)
    S.path(None, f"M{f(cx + 18 * u)},{f(cy + 24 * u)} L{f(cx + 54 * u)},{f(cy - 8 * u)} L{f(cx + 76 * u)},{f(cy + 36 * u)}", color=INK, width=14 * u)
    S.path(None, f"M{f(cx - 36 * u)},{f(cy + 16 * u)} L{f(cx - 26 * u)},{f(cy - 14 * u)} L{f(cx - 60 * u)},{f(cy - 4 * u)}", color=INK, width=11 * u)
    x1, y1, x2, y2 = cx - 70 * u, cy - 58 * u, cx + 64 * u, cy - 66 * u
    S.path(None, f"M{f(x1)},{f(y1)} C{f(cx - 34 * u)},{f(cy - 108 * u)} {f(cx + 24 * u)},{f(cy - 110 * u)} {f(x2)},{f(y2)}", color=S.acc, width=7 * u)
    S.add(ahead(x2, y2, cx + 24 * u, cy - 110 * u, 7 * u, S.acc))
    S.end()


def pic_head(S, name, cx, cy, u, opacity=0):
    """Head in profile (facing right) with a curved arrow: open the airway, gently extend the head."""
    S.g(name, opacity=opacity)
    S.path(None, f"M{f(cx - 26 * u)},{f(cy + 52 * u)} L{f(cx - 40 * u)},{f(cy + 112 * u)} M{f(cx + 30 * u)},{f(cy + 50 * u)} L{f(cx + 40 * u)},{f(cy + 108 * u)}",
           color=INK, width=8 * u)
    S.el("circle", cx=cx, cy=cy, r=60 * u, fill=PAPER, stroke=INK, stroke_width=8 * u)
    S.path(None, f"M{f(cx + 58 * u)},{f(cy + 4 * u)} L{f(cx + 72 * u)},{f(cy + 14 * u)} L{f(cx + 56 * u)},{f(cy + 22 * u)}", color=INK, width=7 * u)
    S.el("circle", cx=cx + 30 * u, cy=cy - 16 * u, r=6 * u, fill=INK)
    S.path(None, f"M{f(cx + 34 * u)},{f(cy + 32 * u)} L{f(cx + 50 * u)},{f(cy + 34 * u)}", color=INK, width=7 * u)
    x2, y2 = cx - 70 * u, cy - 50 * u
    S.path(None, f"M{f(cx + 54 * u)},{f(cy - 74 * u)} C{f(cx + 20 * u)},{f(cy - 104 * u)} {f(cx - 40 * u)},{f(cy - 96 * u)} {f(x2)},{f(y2)}", color=S.acc, width=7 * u)
    S.add(ahead(x2, y2, cx - 40 * u, cy - 96 * u, 7 * u, S.acc))
    S.end()


def pic_no(S, name, cx, cy, u, opacity=0):
    """Nothing in the mouth: a finger under a prohibition sign."""
    S.g(name, opacity=opacity)
    S.el("rect", x=cx - 18 * u, y=cy - 70 * u, width=36 * u, height=130 * u, rx=18 * u, fill=PAPER, stroke=GRAPH, stroke_width=7 * u,
         transform=f"rotate(-35 {f(cx)} {f(cy)})")
    S.el("circle", cx=cx, cy=cy, r=84 * u, fill="none", stroke=RED, stroke_width=14 * u)
    S.path(None, f"M{f(cx - 59 * u)},{f(cy - 59 * u)} L{f(cx + 59 * u)},{f(cy + 59 * u)}", color=RED, width=14 * u)
    S.end()


def pic_o2(S, name, cx, cy, u, opacity=0):
    S.g(name, opacity=opacity)
    S.el("circle", cx=cx, cy=cy, r=84 * u, fill=S.soft, stroke=S.acc, stroke_width=8 * u)
    S.add(f'<text class="sa" x="{f(cx - 8 * u)}" y="{f(cy + 34 * u)}" font-size="{f(96 * u)}" font-weight="700" fill="{INK}" '
          f'text-anchor="middle">O<tspan font-size="{f(54 * u)}" dy="{f(14 * u)}">2</tspan></text>')
    S.end()


def pic_glucose(S, name, cx, cy, u, opacity=0):
    """Finger-stick: a fingertip with a drop of blood."""
    S.g(name, opacity=opacity)
    S.path(None, f"M{f(cx - 34 * u)},{f(cy + 96 * u)} L{f(cx - 34 * u)},{f(cy + 6 * u)} C{f(cx - 34 * u)},{f(cy - 34 * u)} "
                 f"{f(cx + 34 * u)},{f(cy - 34 * u)} {f(cx + 34 * u)},{f(cy + 6 * u)} L{f(cx + 34 * u)},{f(cy + 96 * u)}",
           color=GRAPH, width=8 * u, fill=PAPER)
    S.path(None, f"M{f(cx - 16 * u)},{f(cy + 2 * u)} C{f(cx - 10 * u)},{f(cy - 10 * u)} {f(cx + 10 * u)},{f(cy - 10 * u)} {f(cx + 16 * u)},{f(cy + 2 * u)}",
           color=RULE2, width=5 * u)
    S.path(None, f"M{f(cx)},{f(cy - 96 * u)} C{f(cx + 8 * u)},{f(cy - 80 * u)} {f(cx + 22 * u)},{f(cy - 66 * u)} {f(cx + 22 * u)},{f(cy - 54 * u)} "
                 f"C{f(cx + 22 * u)},{f(cy - 40 * u)} {f(cx + 12 * u)},{f(cy - 32 * u)} {f(cx)},{f(cy - 32 * u)} "
                 f"C{f(cx - 12 * u)},{f(cy - 32 * u)} {f(cx - 22 * u)},{f(cy - 40 * u)} {f(cx - 22 * u)},{f(cy - 54 * u)} "
                 f"C{f(cx - 22 * u)},{f(cy - 66 * u)} {f(cx - 8 * u)},{f(cy - 80 * u)} {f(cx)},{f(cy - 96 * u)} Z",
           color=RED, width=3 * u, fill=RED)
    S.end()


def pic_bvm(S, name, cx, cy, u, opacity=0):
    """Bag-valve-mask: bag, valve, mask."""
    S.g(name, opacity=opacity)
    S.el("ellipse", cx=cx - 50 * u, cy=cy, rx=66 * u, ry=44 * u, fill=S.soft, stroke=S.acc, stroke_width=7 * u)
    S.el("rect", x=cx + 16 * u, y=cy - 14 * u, width=28 * u, height=28 * u, rx=4 * u, fill=PAPER, stroke=GRAPH, stroke_width=6 * u)
    S.path(None, f"M{f(cx + 44 * u)},{f(cy - 16 * u)} L{f(cx + 92 * u)},{f(cy - 44 * u)} L{f(cx + 92 * u)},{f(cy + 44 * u)} L{f(cx + 44 * u)},{f(cy + 16 * u)} Z",
           color=GRAPH, width=6 * u, fill=PAPER)
    S.end()


def wedge(cx, cy, r, m0, m1, per=10):
    """Dial sector from minute m0 to m1 on a dial of `per` minutes (0 at the top, clockwise)."""
    a0, a1 = 2 * math.pi * m0 / per, 2 * math.pi * m1 / per
    x0, y0 = cx + r * math.sin(a0), cy - r * math.cos(a0)
    x1, y1 = cx + r * math.sin(a1), cy - r * math.cos(a1)
    large = 1 if (a1 - a0) > math.pi else 0
    return f"M{f(cx)},{f(cy)} L{f(x0)},{f(y0)} A{f(r)},{f(r)} 0 {large} 1 {f(x1)},{f(y1)} Z"


def dial(S, name, cx, cy, r, per=10, labels=True):
    S.g(name)
    S.el("circle", cx=cx, cy=cy, r=r, fill=PAPER, stroke=GRAPH, stroke_width=5)
    for m in range(per):
        a = 2 * math.pi * m / per
        x0, y0 = cx + (r - 22) * math.sin(a), cy - (r - 22) * math.cos(a)
        x1, y1 = cx + r * math.sin(a), cy - r * math.cos(a)
        S.el("line", x1=x0, y1=y0, x2=x1, y2=y1, stroke=GRAPH, stroke_width=4)
        if labels:
            S.text(None, cx + (r + 38) * math.sin(a), cy - (r + 38) * math.cos(a) + 11, str(m), size=32, weight=700, fill=GRAPH, anchor="middle")
    S.end()


def parts(S, base, x, y, words, size=36, weight=700, fill=INK):
    """One line of text made of separately timed parts; returns their names."""
    names = []
    for k, w in enumerate(words):
        nm = f"{base}p{k}"
        S.text(nm, x, y, w, size=size, weight=weight, fill=fill)
        names.append(nm)
        x += tw(w, size, weight) + 0.3 * size
    return names


# ---------------------------------------------------------------- scenes
def who(S):
    AX0, AX1, AY = 200, 1700, 440

    def AXX(yr):
        return AX0 + (AX1 - AX0) * yr / 6
    S.g("axis", opacity=0)
    S.path(None, f"M{AX0},{AY} L{AX1},{AY}", color=GRAPH, width=4)
    for yr in range(7):
        S.el("line", x1=AXX(yr), y1=AY, x2=AXX(yr), y2=AY + 14, stroke=GRAPH, stroke_width=3)
        S.text(None, AXX(yr), AY + 52, str(yr), size=30, weight=600, fill=GRAPH, anchor="middle")
    S.text(None, AX1, AY + 96, "Age (years)", size=30, weight=600, fill=GRAPH, anchor="end")
    S.end()
    S.el("rect", "band", x=AXX(0.5), y=AY - 70, width=AXX(5) - AXX(0.5), height=56, rx=12, fill=S.soft, stroke=S.acc, stroke_width=3)
    S.el("rect", "peak", x=AXX(1), y=AY - 70, width=AXX(1.5) - AXX(1), height=56, fill=S.acc, opacity=0)
    S.text("bandL", AXX(2.9), AY - 96, "6 months to 5 years", size=38, weight=700, anchor="middle")
    S.text("peakL", AXX(1.25), AY - 96, "Peak 12–18 months", size=34, weight=700, fill=S.acc, anchor="middle")
    S.text("def", 200, 612, "By definition", size=34, weight=700, fill=GRAPH)
    TX = 250
    S.g("thermo", opacity=0)
    S.el("rect", x=TX - 18, y=650, width=36, height=262, rx=18, fill=PAPER, stroke=GRAPH, stroke_width=4)
    for T, yy in ((37, 820), (38, 760), (39, 700)):
        S.el("line", x1=TX + 18, y1=yy, x2=TX + 36, y2=yy, stroke=GRAPH, stroke_width=3)
        S.text(None, TX + 46, yy + 10, str(T), size=28, weight=700 if T == 38 else 600, fill=INK if T == 38 else GRAPH)
    S.el("circle", cx=TX, cy=920, r=34, fill=S.acc, stroke=GRAPH, stroke_width=4)
    S.end()
    S.el("rect", "merc", x=TX - 9, y=740, width=18, height=180, rx=9, fill=S.acc)
    S.text("tT", 400, 792, "Temperature", size=34, weight=600, fill=GRAPH)
    S.text("tV", 400, 856, "38 °C or more", size=52, weight=700, fill=S.acc)
    for k, y in enumerate((772, 872)):
        S.g(f"x{k}", opacity=0)
        S.el("circle", cx=990, cy=y - 12, r=24, fill=PAPER, stroke=GRAPH, stroke_width=3)
        S.path(None, f"M{980},{y - 22} L{1000},{y - 2} M{1000},{y - 22} L{980},{y - 2}", color=GRAPH, width=4)
        S.end()
    r1 = parts(S, "r1", 1034, 772, ["No CNS infection", "or metabolic cause"])
    r2 = parts(S, "r2", 1034, 872, ["No earlier", "afebrile seizure"])
    S.show("axis", 0.3, d=0.6)
    t0, t1 = S.cue("six"), S.cue("years")
    S.fromto("band", t0, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=max(0.6, t1 - t0 + 0.3))
    S.fin("bandL", t1)
    S.show("peak", S.cue("peak"), d=0.4)
    S.fin("peakL", S.cue("12"))
    S.fin("def", S.cue("definition"))
    S.show("thermo", S.cue("definition", off=0.3), d=0.5)
    t = S.cue("temperature")
    S.fromto("merc", t, "scaleY:0,transformOrigin:'50% 100%'", "scaleY:1", d=max(0.6, S.cue("38") - t + 0.2), ease="power1.inOut")
    S.fin("tT", t)
    S.fin("tV", S.cue("38"))
    t = S.cue("no infection")
    S.pop("x0", t, s0=0.6)
    S.fin(r1[0], t)
    S.fin(r1[1], S.cue("metabolic"))
    t = S.cue("no earlier")
    S.pop("x1", t, s0=0.6)
    S.fin(r2[0], t)
    S.fin(r2[1], S.cue("without"))


def looks(S):
    S.defs.append(f'<radialGradient id="{S.i("pg")}"><stop offset="0" stop-color="{S.acc}" stop-opacity="0.5"/>'
                  f'<stop offset="1" stop-color="{S.acc}" stop-opacity="0"/></radialGradient>')
    # brain seen from above: both hemispheres light up (generalized)
    S.g("brain")
    for side in (-1, 1):
        x = 300 + side * 6
        S.path(f"h{side + 1}", f"M{x},272 C{x + side * 70},268 {x + side * 112},324 {x + side * 112},400 "
                               f"C{x + side * 112},478 {x + side * 70},530 {x},528 Z", color=GRAPH, width=4, fill=PAPER)
        for dy in (-60, 0, 60):
            S.path(None, f"M{x + side * 24},{400 + dy} C{x + side * 50},{390 + dy} {x + side * 70},{410 + dy} {x + side * 92},{398 + dy}", color=RULE2, width=3)
    S.end()
    S.el("ellipse", "glw", cx=300, cy=400, rx=170, ry=170, fill=f"url(#{S.i('pg')})", opacity=0)
    S.text("gen", 480, 372, "Generalized,", size=52, weight=700, fill=S.acc)
    S.text("tc", 480, 432, "usually tonic-clonic", size=40, weight=700)
    x = 480
    onset = []
    for k, s in enumerate(["Loss of consciousness", "Sometimes a cry", "Eyes roll up"]):
        w = S.chip(f"o{k}", x, 520, s, size=32)
        onset.append(f"o{k}")
        x += w + 24
    # illustrative movement trace
    pts, marks = [], {}

    def add(x, y):
        pts.append((x, y))
    for xx in range(200, 331, 10):
        add(xx, 820 + 6 * math.sin(xx * 0.35))
    marks["pre"] = len(pts)
    add(420, 680)
    marks["onset"] = len(pts)
    for xx in range(430, 701, 10):
        add(xx, 682 + 3 * math.sin(xx * 0.9))
    marks["tonic"] = len(pts)
    xx, per = 700.0, 30.0
    while xx + per <= 1240:
        add(xx + per * 0.22, 690)
        add(xx + per, 800)
        xx += per
        per *= 1.17
    add(1240, 800)
    marks["clonic"] = len(pts)
    add(1262, 842)
    for xx in range(1280, 1521, 20):
        add(xx, 842 + 2 * math.sin(xx * 0.5))
    marks["drowsy"] = len(pts)
    for xx in range(1530, 1761, 10):
        add(xx, 820 + 6 * math.sin(xx * 0.35))
    cum = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(x1 - x0, y1 - y0))

    def pc(k):
        return 100 * cum[k - 1] / cum[-1]
    S.path("tr", "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), color=S.acc, width=5, draw=True)
    S.text("ill", 1760, 612, "Movement, illustrative", size=28, weight=600, fill=GRAPH, anchor="end")
    phases = [("Onset", 375), ("Tonic", 560), ("Clonic", 970), ("Drowsy", 1380), ("Normal", 1640)]
    for k, (s, cx) in enumerate(phases):
        S.chip(f"ph{k}", cx, 912, s, size=30, anchor="middle", stroke=GRAPH)
    S.text("st", 560, 652, "stiffening", size=32, weight=700, anchor="middle")
    S.text("rj", 850, 652, "rhythmic jerks", size=32, weight=700, anchor="middle")
    S.text("ss", 1120, 652, "slow and stop", size=32, weight=700, anchor="middle")
    S.text("dr", 1262, 700, "Short drowsy period;", size=32, weight=700)
    S.text("nm", 1262, 746, "normal within minutes", size=32, weight=700)

    def drawto(p, t, d):
        S.tl(f'tl.to("{S.sel("tr")}",{{strokeDashoffset:{100 - p:.3f},duration:{d:.3f},ease:"none",autoRound:false}},{t:.3f});')
    S.fin("ill", 0.4)
    drawto(pc(marks["pre"]), 0.5, 0.8)
    t = S.cue("generalized")
    S.to(["h0", "h2"], t, f'fill:"{S.soft}",stroke:"{S.acc}"', d=0.5)
    S.show("glw", t, d=0.5)
    S.tl(f'tl.to("{S.sel("glw")}",{{scale:1.12,transformOrigin:"50% 50%",duration:0.45,yoyo:true,repeat:3,ease:"sine.inOut"}},{t + 0.5:.3f});')
    S.fin("gen", t)
    S.fin("tc", S.cue("usually"))
    t = S.cue("begins")
    drawto(pc(marks["onset"]), t, 0.5)
    S.pop("ph0", t, s0=0.8)
    S.pop("o0", S.cue("loss"), s0=0.8)
    S.pop("o1", S.cue("sometimes"), s0=0.8)
    S.pop("o2", S.cue("upward"), s0=0.8)
    t0, t1 = S.cue("tonic stiffening"), S.cue("rhythmic")
    drawto(pc(marks["tonic"]), t0, t1 - t0)
    S.pop("ph1", t0, s0=0.8)
    S.fin("st", S.cue("stiffening"))
    t2 = S.cue("stop", end=True)
    drawto(pc(marks["clonic"]), t1, t2 - t1)
    S.pop("ph2", t1, s0=0.8)
    S.fin("rj", t1 + 0.2)
    S.fin("ss", S.cue("slow"))
    t = S.cue("short")
    drawto(pc(marks["drowsy"]), t, 1.2)
    S.pop("ph3", S.cue("drowsy"), s0=0.8)
    S.fin("dr", S.cue("drowsy"))
    t = S.cue("back")
    drawto(100, t, 1.0)
    S.pop("ph4", S.cue("normal"), s0=0.8)
    S.fin("nm", S.cue("normal"))


def clock(S):
    cx, cy, r = 520, 612, 250
    dial(S, "dial", cx, cy, r)
    S.path("w02", wedge(cx, cy, r - 4, 0, 2), color="none", width=0, fill=S.soft, opacity=0)
    S.path("w5", wedge(cx, cy, r - 4, 5, 10), color="none", width=0, fill=S.acc, opacity=0)
    a5 = 2 * math.pi * 5 / 10
    S.path("m5", f"M{cx},{cy} L{f(cx + r * math.sin(a5))},{f(cy - r * math.cos(a5))}", color=S.acc, width=8, opacity=0)
    S.el("line", "hand", x1=cx, y1=cy, x2=cx, y2=cy - (r - 40), stroke=INK, stroke_width=10, stroke_linecap="round")
    S.el("circle", cx=cx, cy=cy, r=16, fill=INK)
    S.text("fast", cx, cy + r + 76, "Minutes; clock speeded up", size=28, weight=600, fill=GRAPH, anchor="middle")
    S.text("a1", 900, 440, "Tonic-clonic seizures usually", size=36, weight=600, fill=GRAPH)
    S.text("a2", 900, 506, "stop within 1–2 minutes", size=52, weight=700)
    S.text("b1", 900, 704, "Beyond 5 minutes:", size=40, weight=700, fill=S.acc)
    S.text("b2", 900, 772, "treat as status epilepticus", size=52, weight=700, fill=S.acc)

    def rot(t, deg, d, ease="power1.inOut"):
        S.tl(f'tl.to("{S.sel("hand")}",{{rotation:{deg},svgOrigin:"{cx} {cy}",duration:{d:.3f},ease:"{ease}"}},{t:.3f});')
    S.set("hand", 0, f'rotation:0,svgOrigin:"{cx} {cy}"')
    S.fin("fast", 0.5)
    t0, t1 = S.cue("most"), S.cue("minutes")
    rot(t0, 54, t1 - t0)
    t = S.cue("within")
    S.show("w02", t, d=0.6)
    S.fin(["a1", "a2"], S.cue("stops"), stagger=0.4)
    t0, t1 = S.cue("but"), S.cue("five")
    rot(t0, 180, t1 - t0 + 0.2)
    S.show("m5", t1, d=0.3)
    S.fin("b1", S.cue("beyond"))
    t = S.cue("five", off=0.4)
    rot(t, 236, 2.2, ease="none")
    S.to("w5", t, "opacity:0.85", d=1.2)
    S.fin("b2", S.cue("treated"))


def first5(S):
    yr = [330, 446, 562, 678, 794, 910]
    S.el("rect", "focus", x=728, y=yr[0] - 50, width=1100, height=100, rx=18, fill=S.soft, opacity=0)
    rows = [["Side", "(recovery) position"], ["Clear an open mouth;", "gently extend the head"],
            ["Nothing in the mouth,", "not even a finger"], ["Airway,", "breathing,", "circulation;", "oxygen"],
            ["Finger-stick glucose", "at once"], ["Bag-valve-mask ready", "before any benzodiazepine"]]
    names = []
    for k, (y, words) in enumerate(zip(yr, rows)):
        S.g(f"n{k}", opacity=0)
        S.el("circle", f"nc{k}", cx=772, cy=y - 12, r=27, fill=PAPER, stroke=S.acc, stroke_width=3)
        S.text(f"nt{k}", 772, y - 1, str(k + 1), size=30, weight=700, fill=S.acc, anchor="middle")
        S.end()
        names.append(parts(S, f"r{k}", 826, y, words, size=36, fill=RED if k == 2 else INK))
    pics = ["pk0", "pk1", "pk2", "pk3", "pk4", "pk5"]
    PX, PY, U = 380, 620, 1.55
    pic_side(S, "pk0", PX, PY, U)
    pic_head(S, "pk1", PX, PY - 10, U)
    pic_no(S, "pk2", PX, PY, U)
    pic_o2(S, "pk3", PX, PY, U)
    pic_glucose(S, "pk4", PX, PY + 20, U)
    pic_bvm(S, "pk5", PX - 20, PY, U * 1.15)
    cues = [[S.cue("turn"), S.cue("side"), S.cue("recovery")],
            [S.cue("if"), S.cue("if", off=0.3), S.cue("gently")],
            [S.cue("do not"), S.cue("do not", off=0.3), S.cue("even")],
            [S.cue("secure"), S.cue("airway breathing"), S.cue("breathing"), S.cue("circulation"), S.cue("oxygen")],
            [S.cue("check"), S.cue("check", off=0.3), S.cue("once")],
            [S.cue("keep"), S.cue("keep", off=0.3), S.cue("before")]]
    for k, c in enumerate(cues):
        t = c[0]
        if k == 0:
            S.show("focus", t, d=0.4)
        else:
            S.to("focus", t, f"y:{yr[k] - yr[0]}", d=0.5)
            S.hide(pics[k - 1], t, d=0.3)
            S.to(f"nc{k - 1}", t, f'fill:"{S.acc}"', d=0.3)
            S.to(f"nt{k - 1}", t, f'fill:"{PAPER}"', d=0.3)
        S.pop(f"n{k}", t, s0=0.7)
        S.pop(pics[k], t + 0.15, s0=0.85)
        for nm, tc in zip(names[k], c[1:]):
            S.fin(nm, tc)
    for w in ("protect", "injury"):
        S.tl(f'tl.to("{S.sel("pk0")}",{{scale:1.07,transformOrigin:"50% 50%",duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{S.cue(w):.3f});')
    S.tl(f'tl.to("{S.sel("pk3")}",{{scale:1.08,transformOrigin:"50% 50%",duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{S.cue("nasal"):.3f});')
    S.to("nc5", S.cue("given"), f'fill:"{S.acc}"', d=0.3)
    S.to("nt5", S.cue("given"), f'fill:"{PAPER}"', d=0.3)


def at5(S):
    S.defs.append(f'<clipPath id="{S.i("cw")}"><rect x="124" y="780" width="552" height="150" rx="10"/></clipPath>')
    w1 = S.chip("c1", 120, 336, "Seizure 5 min or more", size=34)
    S.text("or", 140, 396, "or", size=28, weight=700, fill=GRAPH)
    w2 = S.chip("c2", 120, 446, "Still convulsing on arrival", size=34)
    bx = 120 + max(w1, w2) + 20
    S.path("brk", f"M{f(bx)},336 L{f(bx + 22)},336 L{f(bx + 22)},446 L{f(bx)},446", color=GRAPH, width=4)
    S.arrow("a0", f"M{f(bx + 26)},391 L{f(bx + 120)},391", color=GRAPH, width=5)
    sw = S.chip("se", bx + 146, 391, "Treat as status epilepticus", size=38, fill=S.acc, tcol=PAPER, r=14)
    w = S.chip("bz", 120, 610, "Benzodiazepine", size=36)
    S.arrow("a1", f"M{f(130 + w)},610 L{f(190 + w)},610", color=GRAPH, width=5)
    d1x = 270 + w
    S.g("d1")
    S.el("circle", cx=d1x, cy=610, r=56, fill=S.soft, stroke=S.acc, stroke_width=4)
    S.text(None, d1x, 620, "Dose 1", size=28, weight=700, anchor="middle")
    S.end()
    d2x = d1x + 330
    S.arrow("a2", f"M{f(d1x + 62)},610 L{f(d2x - 74)},610", color=GRAPH, width=5)
    S.text("still", (d1x + d2x) / 2 - 6, 580, "if still seizing", size=30, weight=700, fill=GRAPH, anchor="middle")
    S.g("d2")
    S.el("circle", cx=d2x, cy=610, r=56, fill=S.soft, stroke=S.acc, stroke_width=4)
    S.text(None, d2x, 620, "Dose 2", size=28, weight=700, anchor="middle")
    S.end()
    S.path("cap", f"M{f(d2x + 90)},552 L{f(d2x + 90)},668", color=S.acc, width=10)
    S.text("most", d2x + 124, 600, "At most", size=36, weight=600, fill=GRAPH)
    S.text("two", d2x + 124, 650, "two doses", size=44, weight=700, fill=S.acc)
    # breathing monitor
    S.g("mon", opacity=0)
    S.el("rect", x=120, y=772, width=560, height=166, rx=14, fill=PAPER, stroke=GRAPH, stroke_width=3)
    S.end()
    wave = "M124,856 " + " ".join(
        f"C{124 + k * 160 + 40},{856 - 46} {124 + k * 160 + 80},{856 - 46} {124 + k * 160 + 80},856 "
        f"C{124 + k * 160 + 120},{856 + 46} {124 + k * 160 + 160},{856 + 46} {124 + (k + 1) * 160},856" for k in range(8))
    S.add(f'<g clip-path="url(#{S.i("cw")})">')
    S.path("wave", wave, color=S.acc, width=5, opacity=0)
    S.add("</g>")
    S.text("wb", 730, 828, "Watch breathing:", size=38, weight=700)
    S.text("rd", 730, 876, "respiratory depression", size=34, weight=600, fill=GRAPH)
    S.text("sp", 730, 924, "support when needed", size=34, weight=600, fill=GRAPH)
    dw = tw("Doses: the Drug doses section", 34, 700) + 44
    S.chip("dz", 1824 - dw, 610, "Doses: the Drug doses section", size=34, fill=PAPER, stroke=GRAPH)
    S.pop("c1", S.cue("five"), s0=0.8)
    S.fin("or", S.cue("or the child"))
    S.pop("c2", S.cue("arrives"), s0=0.8)
    t = S.cue("treat")
    S.show("brk", t, d=0.3)
    S.draw("a0", t + 0.1, d=0.4)
    S.pop("se", S.cue("status"), s0=0.8)
    S.pop("bz", S.cue("give"), s0=0.8)
    t = S.cue("benzodiazepine")
    S.draw("a1", t, d=0.3)
    S.pop("d1", t + 0.2, s0=0.6)
    t = S.cue("second")
    S.draw("a2", t, d=0.5)
    S.fin("still", S.cue("if the seizure"))
    S.pop("d2", S.cue("follow"), s0=0.6)
    t = S.cue("no more")
    S.fromto("cap", t, "opacity:0,scaleY:0,transformOrigin:'50% 50%'", "opacity:1,scaleY:1", d=0.4)
    S.fin(["most", "two"], t, stagger=0.25)
    t = S.cue("every")
    S.show("mon", t, d=0.4)
    S.show("wave", t, d=0.4)
    S.tl(f'tl.fromTo("{S.sel("wave")}",{{x:0}},{{x:-640,duration:{S.L - t:.3f},ease:"none"}},{t:.3f});')
    t = S.cue("depress")
    S.tl(f'tl.to("{S.sel("wave")}",{{scaleY:0.3,transformOrigin:"50% 50%",duration:1.2,ease:"power1.inOut"}},{t:.3f});')
    S.fin(["wb", "rd"], t, stagger=0.3)
    S.fin("sp", S.cue("support"))
    S.pop("dz", S.cue("doses", nth=1), s0=0.8)
    S.to("dz-r", S.cue("section"), f'stroke:"{S.acc}",fill:"{S.soft}"', d=0.4)


def second(S):
    S.g("d2")
    S.el("circle", cx=220, cy=372, r=56, fill=S.soft, stroke=S.acc, stroke_width=4)
    S.text(None, 220, 382, "Dose 2", size=28, weight=700, anchor="middle")
    S.end()
    S.path("ln", "M282,372 L686,372", color=GRAPH, width=5, draw=True)
    S.text("fm", 484, 344, "5 min", size=40, weight=700, anchor="middle")
    S.text("af", 484, 418, "after the second dose", size=30, weight=600, fill=GRAPH, anchor="middle")
    S.chip("sl", 706, 372, "One second-line drug, IV", size=38, fill=S.acc, tcol=PAPER, r=14)
    S.text("opt", 220, 506, "Second-line options (Nelson):", size=30, weight=700, fill=GRAPH)
    x = 220
    for k, s in enumerate(["Fosphenytoin", "Valproate", "Levetiracetam"]):
        w = S.chip(f"k{k}", x, 572, s, size=36)
        if k == 1:
            vx = x + w / 2
        x += w + 28
    S.path("vlead", f"M{f(vx)},606 L{f(vx)},640", color=RED, width=3)
    l1, l2 = "Valproate: avoid under 2 years", "and in liver or mitochondrial disease"
    cw = max(tw(l1, 32, 700), tw(l2, 32, 600)) + 56
    S.g("vc")
    S.el("rect", x=vx - 120, y=640, width=cw, height=114, rx=18, fill=PAPER, stroke=RED, stroke_width=4)
    S.text(None, vx - 92, 686, l1, size=32, weight=700, fill=RED)
    S.end()
    S.text("vc2", vx - 92, 730, l2, size=32, weight=600, fill=GRAPH)
    for k in range(10):
        S.el("circle", f"dot{k}", cx=230 + k * 54, cy=880, r=21, fill=PAPER, stroke=GRAPH, stroke_width=3)
    S.text("half", 800, 870, "About half stop", size=40, weight=700, fill=S.acc)
    S.text("half2", 800, 914, "with a second-line drug", size=30, weight=600, fill=GRAPH)
    pw = tw("Persistent seizures: intensive care", 34, 700) + 44
    S.chip("ic", 1824 - pw, 880, "Persistent seizures: intensive care", size=34, stroke=GRAPH)
    S.show("d2", 0.3, d=0.4)
    S.draw("ln", S.cue("five"), d=0.9)
    S.fin("fm", S.cue("minutes"))
    S.fin("af", S.cue("after"))
    S.pop("sl", S.cue("give"), s0=0.8)
    S.to("sl-r", S.cue("intravenously"), 'scale:1.04,transformOrigin:"50% 50%"', d=0.3)
    S.fin("opt", S.cue("such"))
    S.pop("k0", S.cue("such", off=0.5), s0=0.8)
    S.pop("k1", S.cue("valproate"), s0=0.8)
    S.pop("k2", S.cue("valproate", off=0.9), s0=0.8)
    t = S.cue("valproate", nth=1)
    S.to("k1-r", t, f'stroke:"{RED}"', d=0.3)
    S.show("vlead", t, d=0.3)
    S.fin("vc", t + 0.2)
    S.fin("vc2", S.cue("liver"))
    t = S.cue("about")
    S.show([f"dot{k}" for k in range(10)], t, d=0.4, stagger=0.04)
    t = S.cue("half")
    S.to([f"dot{k}" for k in range(5)], t + 0.2, f'fill:"{S.acc}",stroke:"{S.acc}"', d=0.4)
    S.fin(["half", "half2"], t, stagger=0.3)
    t = S.cue("seizures")
    S.pop("ic", t, s0=0.8)
    S.to("ic-r", S.cue("intensive"), f'stroke:"{S.acc}",fill:"{S.soft}"', d=0.4)


def take(S):
    X0, X5, X1, Y = 160, 1200, 1760, 600
    S.el("rect", "seg", x=X0, y=Y - 10, width=X5 - X0, height=20, rx=10, fill=S.soft, stroke=S.acc, stroke_width=3)
    S.path("rest", f"M{X5},{Y} L{X1},{Y}", color=GRAPH, width=5, dash="10 10")
    S.text("h1", X0, 360, "First minutes", size=44, weight=700)
    items = [("side", "Side", pic_side, 0.55), ("airway", "Airway", pic_head, 0.55), ("oxygen", "Oxygen", pic_o2, 0.56),
             ("glucose", "Glucose", pic_glucose, 0.55)]
    xs = [300, 560, 820, 1060]
    for k, ((cue, lab, fn, u), x) in enumerate(zip(items, xs)):
        fn(S, f"i{k}", x, 470, u)
        S.text(f"l{k}", x, Y + 62, lab, size=32, weight=700, anchor="middle")
    S.path("m5", f"M{X5},{Y - 70} L{X5},{Y + 30}", color=S.acc, width=8)
    S.text("t5", X5, Y + 70, "5 min", size=36, weight=700, fill=S.acc, anchor="middle")
    S.text("h2", X5 + 40, 360, "At 5 minutes", size=44, weight=700, fill=S.acc)
    S.chip("se", X5 + 40, 450, "Treat as status epilepticus", size=38, fill=S.acc, tcol=PAPER, r=14)
    S.show(["seg", "rest"], 0.3, d=0.5)
    S.fin("h1", S.cue("first"))
    for k, (cue, *_r) in enumerate(items):
        t = S.cue(cue)
        S.pop(f"i{k}", t, s0=0.7)
        S.fin(f"l{k}", t + 0.1)
    t = S.cue("five")
    S.fromto("m5", t, "opacity:0,scaleY:0,transformOrigin:'50% 100%'", "opacity:1,scaleY:1", d=0.4)
    S.fin(["t5", "h2"], t, stagger=0.2)
    S.pop("se", S.cue("treat"), s0=0.8)


SCENES = {"who": who, "looks": looks, "clock": clock, "first5": first5, "at5": at5, "second": second, "take": take}
