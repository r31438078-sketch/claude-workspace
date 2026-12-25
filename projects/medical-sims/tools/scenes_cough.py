"""Cough: the reflex, step by step. Eight scenes keyed to the narration lines."""
import math
import re
from sim_lib import INK, GRAPH, MUTE, RULE, RULE2, PAPER, poly, f, tw

LUNG = "#EFEFE9"
LUNG_IN = "#DCE8F5"     # air in
LUNG_P = "#BFD4EE"      # air trapped under pressure
MUCUS = "#EAD98F"
MUCUS_E = "#A8943E"
MUSCLE = "#EBDDD6"
MUSCLE_L = "#C9B3A8"
CELL = "#F4ECE7"
NUC = "#D9C9C0"

# local airway drawing (centre line x = 700) mapped onto the stage
X0, Y0, SC = 700, 342, 0.92


def T(x, y):
    return (X0 + (x - 700) * SC, Y0 + (y - 320) * SC)


def tp(d):
    """Map every absolute x,y pair of a path string through T."""
    return re.sub(r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)",
                  lambda m: "{:.1f},{:.1f}".format(*T(float(m.group(1)), float(m.group(2)))), d)


def mir(d):
    """Mirror a local path string about x = 700."""
    return re.sub(r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)",
                  lambda m: "{:g},{}".format(1400 - float(m.group(1)), m.group(2)), d)


def cubic(p, t):
    u = 1 - t
    x = u ** 3 * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t ** 3 * p[3][0]
    y = u ** 3 * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t ** 3 * p[3][1]
    dx = 3 * u * u * (p[1][0] - p[0][0]) + 6 * u * t * (p[2][0] - p[1][0]) + 3 * t * t * (p[3][0] - p[2][0])
    dy = 3 * u * u * (p[1][1] - p[0][1]) + 6 * u * t * (p[2][1] - p[1][1]) + 3 * t * t * (p[3][1] - p[2][1])
    return x, y, dx, dy


PHASES = ["Sense", "Signal", "Breathe in", "Close", "Compress", "Burst"]


def phase_strip(S, lit=(), done_upto=0, appear=None, y=240, size=30):
    """Six phase chips. lit: [(k, t), ...] in time order; chips below done_upto start as done."""
    x = 96
    for k, ph in enumerate(PHASES):
        op0 = 0 if appear is not None else None
        done = k < done_upto
        w = S.chip(f"ph{k}", x, y, ph, size=size, weight=700, fill=S.soft if done else PAPER, stroke=S.acc if done else RULE2,
                   tcol=INK if done else GRAPH, pad=20, opacity=op0)
        if k < len(PHASES) - 1:
            cx = x + w + 20
            S.path(f"pha{k}", f"M{cx - 5},{y - 9} L{cx + 4},{y} L{cx - 5},{y + 9}", color=MUTE, width=3,
                   opacity=0 if appear is not None else None)
        x += w + 40
    if appear is not None:
        names = []
        for k in range(len(PHASES)):
            names += [f"ph{k}"] + ([f"pha{k}"] if k < len(PHASES) - 1 else [])
        S.fin(names, appear, d=0.4, y=8, stagger=0.09)
    prev = None
    for k, t in lit:
        S.to(f"ph{k}-r", t, f'fill:"{S.acc}",stroke:"{S.acc}"', d=0.3)
        S.to(f"ph{k}-t", t, f'fill:"{PAPER}"', d=0.3)
        if prev is not None:
            S.to(f"ph{prev}-r", t, f'fill:"{S.soft}",stroke:"{S.acc}"', d=0.3)
            S.to(f"ph{prev}-t", t, f'fill:"{INK}"', d=0.3)
        prev = k


def airway(S):
    """Schematic chest: wall, lungs, diaphragm, abdominal muscles and airway tree. Returns key stage points."""
    P = {}
    # chest wall with intercostal muscle marks
    L1 = [(600, 470), (420, 480), (340, 600), (335, 760)]
    L2 = [(335, 760), (332, 880), (360, 940), (400, 950)]
    R1 = [(1400 - x, y) for x, y in L1]
    R2 = [(1400 - x, y) for x, y in L2]
    for side, (a, b) in (("L", (L1, L2)), ("R", (R1, R2))):
        d = "M{},{} C{},{} {},{} {},{} C{},{} {},{} {},{}".format(*[c for p in (a[0], a[1], a[2], a[3], b[1], b[2], b[3]) for c in p])
        S.path(f"wall{side}", tp(d), color=GRAPH, width=5)
    k = 0
    for seg, ts in ((L1, (0.3, 0.55, 0.8)), (L2, (0.25, 0.6)), (R1, (0.3, 0.55, 0.8)), (R2, (0.25, 0.6))):
        for t in ts:
            x, y, dx, dy = cubic(seg, t)
            n = math.hypot(dx, dy)
            nx, ny = -dy / n, dx / n
            # oblique mark across the wall
            a0 = T(x - nx * 16 - dx / n * 9, y - ny * 16 - dy / n * 9)
            a1 = T(x + nx * 16 + dx / n * 9, y + ny * 16 + dy / n * 9)
            S.el("line", f"ic{k}", x1=a0[0], y1=a0[1], x2=a1[0], y2=a1[1], stroke=MUSCLE_L, stroke_width=7, stroke_linecap="round")
            P[f"ic{k}"] = T(x, y)
            k += 1
    P["n_ic"] = k
    # lungs (behind the tree)
    lung = "M660,555 C590,520 430,570 400,720 C385,800 395,880 420,915 C470,875 600,860 655,885 C668,780 672,660 660,555 Z"
    S.path("lungL", tp(lung), color=GRAPH, width=3, fill=LUNG)
    S.path("lungR", tp(mir(lung)), color=GRAPH, width=3, fill=LUNG)
    # diaphragm and abdominal muscles
    S.path("dia", tp("M395,945 C450,860 620,860 700,905 C780,860 950,860 1005,945"), color=GRAPH, width=6)
    x0, y0 = T(430, 965)
    x1, y1 = T(970, 1000)
    S.g("abd")
    S.el("rect", "abdr", x=x0, y=y0, width=x1 - x0, height=y1 - y0, rx=(y1 - y0) / 2, fill=MUSCLE, stroke=GRAPH, stroke_width=3)
    for j in range(1, 18):
        xx = x0 + (x1 - x0) * j / 18
        S.el("line", x1=xx, y1=y0 + 6, x2=xx, y2=y1 - 6, stroke=MUSCLE_L, stroke_width=2.5)
    S.end()
    P["abd"] = ((x0 + x1) / 2, y1)
    # airway tree: outline strokes, then lumen strokes
    tree = [("M700,405 L700,625", 56), ("M700,600 L600,700", 40), ("M700,600 L800,700", 40),
            ("M600,700 L510,770", 26), ("M600,700 L600,800", 26), ("M800,700 L890,770", 26), ("M800,700 L800,800", 26),
            ("M510,770 L450,820", 16), ("M510,770 L520,850", 16), ("M600,800 L565,870", 16), ("M600,800 L635,860", 16),
            ("M890,770 L950,820", 16), ("M890,770 L880,850", 16), ("M800,800 L835,870", 16), ("M800,800 L765,860", 16)]
    S.g("tree")
    for d, w in tree:
        S.path(None, tp(d), color=GRAPH, width=(w + 7) * SC)
    for d, w in tree:
        S.path(None, tp(d), color=PAPER, width=w * SC, extra='data-lumen="1"')
    for yy in (445, 470, 495, 520, 545, 570):
        a, b = T(676, yy), T(724, yy)
        S.el("line", x1=a[0], y1=a[1], x2=b[0], y2=b[1], stroke=RULE2, stroke_width=3)
    S.end()
    # larynx
    S.add(f'<polygon id="{S.i("lx")}" points="{" ".join("{:.1f},{:.1f}".format(*T(x, y)) for x, y in ((652, 322), (748, 322), (731, 430), (669, 430)))}" fill="{PAPER}"/>')
    for (xa, ya), (xb, yb) in (((652, 322), (669, 430)), ((748, 322), (731, 430))):
        a, b = T(xa, ya), T(xb, yb)
        S.el("line", x1=a[0], y1=a[1], x2=b[0], y2=b[1], stroke=GRAPH, stroke_width=5 * SC + 1, stroke_linecap="round")
    # vocal cords and epiglottis
    S.add(f'<polygon id="{S.i("cordL")}" points="{" ".join("{:.1f},{:.1f}".format(*T(x, y)) for x, y in ((661, 360), (661, 386), (689, 373)))}" fill="{GRAPH}"/>')
    S.add(f'<polygon id="{S.i("cordR")}" points="{" ".join("{:.1f},{:.1f}".format(*T(x, y)) for x, y in ((739, 360), (739, 386), (711, 373)))}" fill="{GRAPH}"/>')
    S.path("epi", tp("M652,322 C636,290 616,268 594,256 C624,256 656,282 663,318 Z"), color=GRAPH, width=4, fill=PAPER)
    P["hinge"] = T(652, 322)
    P["epi"] = T(640, 300)
    P["larynx"] = T(700, 345)
    P["cords"] = T(700, 373)
    P["top"] = T(700, 322)
    P["carina"] = T(700, 622)
    P["brL"] = T(600, 700)
    P["brR"] = T(800, 700)
    P["cord_dx"] = 11 * SC
    # secretions and a foreign particle in a right-hand bronchus of the drawing
    bx, by = T(845, 735)
    S.el("circle", "blob", cx=bx, cy=by, r=12, fill=MUCUS, stroke=MUCUS_E, stroke_width=2.5)
    sx, sy = T(828, 722)
    S.add(f'<polygon id="{S.i("speck")}" points="{f(sx - 5)},{f(sy - 4)} {f(sx + 4)},{f(sy - 6)} {f(sx + 6)},{f(sy + 3)} {f(sx - 2)},{f(sy + 6)}" fill="{INK}"/>')
    P["blob"] = (bx, by)
    P["speck"] = (sx, sy)
    return P


def lung_state(S, t, fill, scale, d=0.8):
    S.to(["lungL", "lungR"], t, f'fill:"{fill}",scale:{scale},transformOrigin:"50% 60%"', d=d)


def leader(S, name, x1, y1, x2, y2):
    S.path(name, f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}", color=GRAPH, width=2.5)


# ---------------------------------------------------------------- scenes
def reflex(S):
    P = airway(S)
    t0, t1 = S.at(0), S.at(1)
    S.text("big", 1110, 440, "Cough is a\nprotective reflex", size=56, weight=700)
    S.text("cl", 1110, 640, "It clears secretions and\nforeign material", size=40, weight=700, fill=S.acc)
    bx, by = P["blob"]
    leader(S, "cll", 1100, 630, bx + 16, by - 4)
    phase_strip(S, appear=t1 + 0.1)
    S.show(["wallL", "wallR", "lungL", "lungR", "dia", "abd"], 0.1, d=0.6)
    S.show(["tree", "lx", "cordL", "cordR", "epi"] + [f"ic{k}" for k in range(P["n_ic"])], 0.3, d=0.6)
    S.pop(["blob", "speck"], t0 + 0.6, s0=0.3)
    S.fin("big", t0 + 0.3)
    S.fin("cl", t0 + 2.4)
    S.show("cll", t0 + 2.6)
    S.tl(f'tl.fromTo("{S.sel("blob")}",{{scale:1}},{{scale:1.25,transformOrigin:"50% 50%",duration:0.35,yoyo:true,repeat:3,ease:"sine.inOut"}},{t0 + 2.8:.3f});')


def arc(S):
    P = airway(S)
    t0, t1, t2 = S.at(0), S.at(1), S.at(2)
    phase_strip(S, lit=[(0, t0 + 0.1), (1, t1)])
    # sensors
    sens = [("sLx", P["larynx"], 2.0), ("sCa", P["carina"], 2.7), ("sBl", P["brL"], 3.7), ("sBr", P["brR"], 3.7)]
    for nm, (x, y), _ in sens:
        S.el("circle", nm, cx=x, cy=y, r=15, fill="none", stroke=S.acc, stroke_width=5)
        S.el("circle", nm + "p", cx=x, cy=y, r=15, fill="none", stroke=S.acc, stroke_width=3)
    lx, ly = P["larynx"]
    cx, cy = P["carina"]
    blx, bly = P["brL"]
    S.text("tLx", 330, ly + 12, "Larynx", size=34, weight=700, anchor="end")
    leader(S, "lLx", 338, ly + 2, lx - 17, ly)
    S.text("tCa", 330, 560, "Carina", size=34, weight=700, anchor="end")
    leader(S, "lCa", 338, 552, cx - 14, cy - 4)
    S.text("tBr", 330, bly + 12, "Bronchi", size=34, weight=700, anchor="end")
    leader(S, "lBr", 338, bly + 2, blx - 17, bly)
    # brainstem
    S.g("bs")
    S.el("rect", "bsr", x=1180, y=300, width=600, height=150, rx=26, fill=PAPER, stroke=GRAPH, stroke_width=4)
    S.text(None, 1210, 352, "Brainstem", size=38, weight=700)
    S.end()
    S.text("nts", 1210, 412, "Nucleus tractus solitarius", size=40, weight=700, fill=S.acc)
    # nerves (with travelling impulses)
    sln = f"M{f(lx + 16)},{f(ly + 2)} C850,{f(ly + 10)} 1000,388 1178,388"
    bx_, by_ = P["brR"]
    vag = f"M{f(bx_ + 16)},{f(by_ + 2)} C950,{f(by_ + 8)} 1180,670 1330,590 C1420,540 1450,490 1450,452"
    vag2 = f"M{f(cx + 15)},{f(cy - 2)} C780,{f(cy - 8)} 860,{f(cy + 20)} 930,{f(by_ + 6)}"
    for nm, d in (("sln", sln), ("vag", vag), ("vag2", vag2)):
        S.path(nm, d, color=S.acc, width=5, draw=True)
        S.path(nm + "i", d, color=S.acc, width=11, extra='pathLength="100" stroke-dasharray="0.4 9" opacity="0"')
    S.text("tSln", 760, 350, "Superior laryngeal nerve", size=34, weight=700, fill=GRAPH)
    S.text("tVag", 1090, 740, "Vagus nerve", size=34, weight=700, fill=GRAPH)
    for nm, (x, y), dt in sens:
        S.pop(nm, t0 + dt, s0=0.3)
        S.tl(f'tl.fromTo("{S.sel(nm + "p")}",{{scale:1,opacity:0.9,transformOrigin:"50% 50%"}},{{scale:2.2,opacity:0,duration:0.9,repeat:2,ease:"power1.out"}},{t0 + dt:.3f});')
    S.fin(["tLx", "lLx"], t0 + 2.0)
    S.fin(["tCa", "lCa"], t0 + 2.7)
    S.fin(["tBr", "lBr"], t0 + 3.7)
    S.fin("bs", t1 - 0.2)
    S.draw("vag2", t1 + 0.3, d=0.5)
    S.draw("vag", t1 + 0.6, d=1.6)
    S.draw("sln", t1 + 3.4, d=1.2)
    S.fin("tVag", t1 + 1.6)
    S.fin("tSln", t1 + 3.9)
    for nm, tt in (("vag2", t1 + 1.0), ("vag", t1 + 1.6), ("sln", t1 + 4.2)):
        S.set(nm + "i", tt, "opacity:1")
        S.tl(f'tl.fromTo("{S.sel(nm + "i")}",{{strokeDashoffset:0}},{{strokeDashoffset:-38,duration:3.2,ease:"none"}},{tt:.3f});')
    S.to("bsr", t2 + 0.6, f'fill:"{S.soft}",stroke:"{S.acc}"', d=0.6)
    S.fin("nts", t2 + 0.9)
    # the cough sequence it drives
    for j, k in enumerate(range(2, 6)):
        S.tl(f'tl.fromTo("{S.sel(f"ph{k}")}",{{y:0}},{{y:-8,duration:0.18,yoyo:true,repeat:1,ease:"sine.inOut"}},{t2 + 2.2 + j * 0.25:.3f});')


def inspire(S):
    P = airway(S)
    t0 = S.at(0)
    phase_strip(S, lit=[(2, t0 - 0.2)], done_upto=2)
    # air coming in
    tx, ty = P["top"]
    for j in range(8):
        S.el("circle", f"air{j}", cx=tx - 12 + (j % 3) * 12, cy=ty - 20, r=6, fill=S.acc, opacity=0)
    for j in range(8):
        tj = t0 + 0.1 + j * 0.16
        S.tl(f'tl.fromTo("{S.sel(f"air{j}")}",{{y:0,opacity:0}},{{opacity:1,y:40,duration:0.25,ease:"none"}},{tj:.3f});')
        S.tl(f'tl.to("{S.sel(f"air{j}")}",{{y:280,duration:0.9,ease:"none"}},{tj + 0.25:.3f});')
        S.tl(f'tl.to("{S.sel(f"air{j}")}",{{y:330,opacity:0,duration:0.25,ease:"none"}},{tj + 1.15:.3f});')
    lung_state(S, t0 + 0.3, LUNG_IN, 1.06, d=2.0)
    S.to("dia", t0 + 0.3, "y:16", d=2.0)
    # gauge
    gx, gy0, gy1 = 1290, 360, 860

    def GY(v):
        return gy1 - v / 3.0 * (gy1 - gy0)
    S.g("gauge")
    S.el("rect", x=gx, y=gy0, width=110, height=gy1 - gy0, rx=18, fill=PAPER, stroke=GRAPH, stroke_width=4)
    for v in (0, 1, 2, 3):
        S.el("line", x1=gx - 16, y1=GY(v), x2=gx, y2=GY(v), stroke=GRAPH, stroke_width=3)
        S.text(None, gx - 26, GY(v) + 12, f"{v} L", size=32, weight=600, fill=GRAPH, anchor="end")
    S.end()
    S.el("rect", "lvl", x=gx + 6, y=gy1 - 6, width=98, height=0, rx=10, fill=S.acc)
    S.el("line", "mk", x1=gx - 6, y1=GY(2.5), x2=gx + 126, y2=GY(2.5), stroke=S.acc, stroke_width=5, stroke_dasharray="12 8")
    S.text("gl", gx + 150, GY(2.5) - 8, "About 2.5 L of air\nbreathed in", size=40, weight=700)
    S.fin("gauge", 0.2, d=0.5)
    S.to("lvl", t0 + 0.3, f"attr:{{y:{GY(2.5):.1f},height:{gy1 - 6 - GY(2.5):.1f}}}", d=2.2, ease="power2.out")
    S.show("mk", t0 + 2.0, d=0.3)
    S.fin("gl", t0 + 2.0)


def compress(S):
    P = airway(S)
    t0, t1, t2 = S.at(0), S.at(1), S.at(2)
    phase_strip(S, lit=[(3, t0), (4, t1)], done_upto=3)
    S.set(["lungL", "lungR"], 0, f'fill:"{LUNG_IN}",scale:1.06,transformOrigin:"50% 60%"')
    S.set("dia", 0, "y:16")
    hx, hy = P["hinge"]
    dx = P["cord_dx"]
    # line 0: close
    S.tl(f'tl.to("{S.sel("epi")}",{{rotation:128,svgOrigin:"{hx:.1f} {hy:.1f}",duration:0.6,ease:"power2.inOut"}},{t0 + 0.2:.3f});')
    S.to("cordL", t0 + 1.0, f"x:{dx:.1f}", d=0.4)
    S.to("cordR", t0 + 1.0, f"x:{-dx:.1f}", d=0.4)
    ex, ey = P["top"]
    S.text("tEpi", 790, 318, "Epiglottis closes", size=36, weight=700)
    leader(S, "lEpi", 784, 308, ex + 30, ey + 3)
    cx, cy = P["cords"]
    S.text("tCrd", 790, 400, "Vocal cords close", size=36, weight=700)
    leader(S, "lCrd", 784, 390, cx + 6, cy)
    S.fin(["tEpi", "lEpi"], t0 + 0.4)
    S.fin(["tCrd", "lCrd"], t0 + 1.2)
    S.text("trap", 790, 446, "air trapped", size=32, weight=600, fill=S.acc)
    S.fin("trap", t0 + 2.0)
    # line 1: muscles contract
    ics = [f"ic{k}" for k in range(P["n_ic"])]
    S.to(ics, t1 + 0.3, f'stroke:"{S.acc}",strokeWidth:11', d=0.4)
    S.to("abdr", t1 + 0.3, f'fill:"{S.soft}",stroke:"{S.acc}"', d=0.4)
    S.to("abd", t1 + 0.3, 'y:-10,scaleX:0.93,transformOrigin:"50% 50%"', d=0.6)
    S.to("dia", t1 + 0.3, "y:-14", d=0.8)
    lung_state(S, t1 + 0.4, LUNG_P, 1.0, d=1.2)
    # inward arrows on the chest wall
    for nm, (ax, ay), sgn in (("inL", P["ic1"], 1), ("inR", P["ic6"], -1)):
        S.arrow(nm, f"M{f(ax - sgn * 78)},{f(ay)} L{f(ax - sgn * 18)},{f(ay)}", color=S.acc, width=6, accent=True)
    S.draw(["inL", "inR"], t1 + 0.4, d=0.5)
    S.text("tIc", 1090, 566, "Internal intercostal\nmuscles contract", size=36, weight=700)
    S.text("tAb", 1004, 946, "Abdominal muscles\ncontract", size=36, weight=700)
    S.fin("tIc", t1 + 0.6)
    S.fin("tAb", t1 + 1.6)
    # line 2: pressure dial
    dcx, dcy, r = 1610, 850, 175

    def ang(v):
        return math.radians(180 - v / 300 * 180)
    S.g("dial")
    S.path(None, f"M{dcx - r},{dcy} A{r},{r} 0 0 1 {dcx + r},{dcy}", color=GRAPH, width=6)
    for v in range(0, 301, 50):
        a = ang(v)
        r1 = r - (26 if v % 100 == 0 else 14)
        S.el("line", x1=dcx + r1 * math.cos(a), y1=dcy - r1 * math.sin(a), x2=dcx + r * math.cos(a), y2=dcy - r * math.sin(a), stroke=GRAPH, stroke_width=4)
        if v % 100 == 0:
            S.text(None, dcx + (r + 40) * math.cos(a), dcy - (r + 40) * math.sin(a) + 12, str(v), size=32, weight=600, fill=GRAPH, anchor="middle")
    S.text(None, dcx, dcy - r - 78, "Pressure in the lungs", size=36, weight=700, anchor="middle")
    S.text(None, dcx + 34, dcy - 14, "mmHg", size=28, weight=600, fill=MUTE)
    S.end()
    a1, a2 = ang(100), ang(300)
    S.path("band", f"M{dcx + (r - 13) * math.cos(a1):.1f},{dcy - (r - 13) * math.sin(a1):.1f} A{r - 13},{r - 13} 0 0 1 {dcx + (r - 13) * math.cos(a2):.1f},{dcy - (r - 13) * math.sin(a2):.1f}",
           color=S.soft, width=20, cap="butt")
    S.g("needle")
    S.el("line", x1=dcx, y1=dcy, x2=dcx, y2=dcy - r + 34, stroke=S.acc, stroke_width=8, stroke_linecap="round")
    S.el("circle", cx=dcx, cy=dcy, r=15, fill=INK)
    S.end()
    S.text("rd", dcx, dcy + 72, "100 mmHg or more", size=40, weight=700, fill=S.acc, anchor="middle")
    S.text("hr", dcx, dcy + 120, "Harrison's: up to 300", size=34, weight=600, fill=GRAPH, anchor="middle")
    S.fin(["dial", "needle"], t2 - 0.2, d=0.5)
    S.tl(f'tl.fromTo("{S.sel("needle")}",{{rotation:-90,svgOrigin:"{dcx} {dcy}"}},{{rotation:-24,svgOrigin:"{dcx} {dcy}",duration:2.0,ease:"power2.out"}},{t2 + 0.6:.3f});')
    S.show("band", t2 + 2.0, d=0.6)
    S.fin("rd", t2 + 2.2)
    S.fin("hr", t2 + 4.4)
    S.tl(f'tl.to("{S.sel("needle")}",{{rotation:85,svgOrigin:"{dcx} {dcy}",duration:0.9,ease:"power1.inOut",yoyo:true,repeat:1}},{t2 + 4.5:.3f});')


def burst(S):
    P = airway(S)
    t0, t1 = S.at(0), S.at(1)
    phase_strip(S, lit=[(5, t0 - 0.1)], done_upto=5)
    hx, hy = P["hinge"]
    dx = P["cord_dx"]
    # start: closed and compressed
    S.set(["lungL", "lungR"], 0, f'fill:"{LUNG_P}"')
    S.tl(f'tl.set("{S.sel("epi")}",{{rotation:128,svgOrigin:"{hx:.1f} {hy:.1f}"}},0);')
    S.set("cordL", 0, f"x:{dx:.1f}")
    S.set("cordR", 0, f"x:{-dx:.1f}")
    ics = [f"ic{k}" for k in range(P["n_ic"])]
    S.set(ics, 0, f'stroke:"{S.acc}",strokeWidth:11')
    S.set("abdr", 0, f'fill:"{S.soft}",stroke:"{S.acc}"')
    S.set("abd", 0, 'y:-10,scaleX:0.93,transformOrigin:"50% 50%"')
    S.set("dia", 0, "y:-14")
    # line 0: open and burst
    S.to("cordL", t0 + 0.3, "x:0", d=0.15, ease="power3.out")
    S.to("cordR", t0 + 0.3, "x:0", d=0.15, ease="power3.out")
    S.tl(f'tl.to("{S.sel("epi")}",{{rotation:0,svgOrigin:"{hx:.1f} {hy:.1f}",duration:0.25,ease:"power3.out"}},{t0 + 0.32:.3f});')
    tx, ty = P["top"]
    cx, cy = P["carina"]
    for j in range(28):
        x = tx - 14 + (j % 5) * 7
        y0 = cy - 30 - (j * 37) % 160
        S.el("line", f"st{j}", x1=x, y1=y0, x2=x, y2=y0 + 34, stroke=S.acc, stroke_width=5, stroke_linecap="round", opacity=0)
        tj = t0 + 0.35 + (j % 14) * 0.06 + (j // 14) * 0.62
        nm = S.sel(f"st{j}")
        trav = y0 - 300
        S.tl(f'tl.fromTo("{nm}",{{y:0,opacity:0}},{{opacity:1,y:{-trav * 0.15:.1f},duration:0.06,ease:"none"}},{tj:.3f});')
        S.tl(f'tl.to("{nm}",{{y:{-trav * 0.85:.1f},duration:0.26,ease:"none"}},{tj + 0.06:.3f});')
        S.tl(f'tl.to("{nm}",{{y:{-trav:.1f},opacity:0,duration:0.08,ease:"none"}},{tj + 0.32:.3f});')
    S.arrow("out", f"M{f(tx + 70)},{f(ty + 8)} L{f(tx + 70)},{f(ty - 46)}", color=S.acc, width=7, accent=True)
    S.draw("out", t0 + 0.4, d=0.3)
    lung_state(S, t0 + 0.5, LUNG, 1.0, d=1.6)
    S.to(ics, t0 + 0.6, f'stroke:"{MUSCLE_L}",strokeWidth:7', d=1.0)
    S.to("abdr", t0 + 0.6, f'fill:"{MUSCLE}",stroke:"{GRAPH}"', d=1.0)
    S.to("abd", t0 + 0.6, "y:0,scaleX:1", d=1.0)
    S.to("dia", t0 + 0.6, "y:0", d=1.0)
    S.text("tOp", 790, 400, "Cords open suddenly", size=36, weight=700)
    leader(S, "lOp", 784, 390, P["cords"][0] + 14, P["cords"][1])
    S.text("tAir", 860, 318, "Air bursts out at very high velocity", size=36, weight=700, fill=S.acc)
    S.fin(["tOp", "lOp"], t0 + 0.4)
    S.fin("tAir", t0 + 1.6)
    # line 1: secretions carried out
    bx, by = P["blob"]
    sx, sy = P["speck"]
    route = [P["brR"], P["carina"], (tx, ty + 40), (tx, ty - 60)]
    for nm, (ox, oy) in (("blob", (bx, by)), ("speck", (sx, sy))):
        tt = t1 + 0.2 + (0.05 if nm == "speck" else 0)
        for (px, py), d in zip(route, (0.35, 0.35, 0.6, 0.35)):
            S.tl(f'tl.to("{S.sel(nm)}",{{x:{px - ox:.1f},y:{py - oy:.1f},duration:{d},ease:"none"}},{tt:.3f});')
            tt += d
        S.to(nm, t1 + 1.75, "opacity:0", d=0.25)
    S.text("tSec", 1060, 470, "Secretions and foreign\nmaterial carried out", size=36, weight=700)
    S.fin("tSec", t1 + 0.4)


def cilia(S):
    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    yM0, yM1, yC, yB = 430, 505, 512, 800      # mucus top/bottom, cilia tips, cell base
    ycell = 572
    n_cells, cw, x0 = 8, 200, 160
    # cells
    S.g("cells")
    for k in range(n_cells):
        x = x0 + k * cw
        S.el("rect", x=x + 3, y=ycell, width=cw - 6, height=yB - ycell, rx=14, fill=CELL, stroke=GRAPH, stroke_width=3)
        S.el("ellipse", cx=x + cw / 2, cy=yB - 70, rx=38, ry=26, fill=NUC)
    S.end()
    cil = []
    for k in range(n_cells):
        for j in range(9):
            x = x0 + k * cw + 24 + j * 19
            S.el("line", f"c{k}_{j}", x1=x, y1=ycell, x2=x, y2=yC, stroke=GRAPH, stroke_width=4, stroke_linecap="round")
            cil.append(f"c{k}_{j}")
    # mucus blanket
    top = [(x, yM0 + 8 * math.sin(x / 70)) for x in range(140, 1781, 20)]
    S.path("mucus", poly(top) + f" L1780,{yM1} L140,{yM1} Z", color=MUCUS_E, width=3, fill=MUCUS)
    S.text("muL", 170, 330, "Mucus traps particles", size=40, weight=700)
    parts = []
    for j, (x, y) in enumerate(((620, 300), (760, 250), (880, 320), (1010, 270), (1130, 310), (700, 360), (950, 380))):
        S.el("circle", f"p{j}", cx=x, cy=y, r=8, fill=INK)
        parts.append(f"p{j}")
    # labels
    S.path("br", f"M{x0 + cw + 12},{yB + 14} L{x0 + cw + 12},{yB + 28} L{x0 + 2 * cw - 12},{yB + 28} L{x0 + 2 * cw - 12},{yB + 14}", color=GRAPH, width=3)
    S.text("brl", x0 + 1.5 * cw, yB + 78, "About 200 cilia per cell", size=38, weight=700, anchor="middle")
    S.text("beat", 900, yB + 78, "Each cilium beats 10–20 times a second", size=38, weight=700)
    S.text("slow", 900, yB + 124, "Beating shown slowed down", size=30, weight=600, fill=MUTE)
    S.arrow("dir", f"M1000,{yM0 - 30} L1720,{yM0 - 30}", color=S.acc, width=6, accent=True)
    S.text("ph", 1000, yM0 - 58, "towards the pharynx", size=34, weight=700, fill=S.acc)
    S.text("rate", 1000, 250, "A few mm a minute,", size=40, weight=700, fill=S.acc)
    S.text("rate2", 1000, 298, "then swallowed or coughed out", size=36, weight=700)
    # timeline
    S.fin("cells", 0.3, d=0.6)
    S.show(cil, 0.8, d=0.4, stagger=0.004)
    S.fromto("mucus", t0 + 1.2, "opacity:0,y:-20", "opacity:1,y:0", d=0.8)
    S.fin("muL", t1 - 0.1)
    S.tl(f'tl.fromTo("{S.sel(parts)}",{{opacity:0,y:-60}},{{opacity:1,y:(i)=>[166,222,140,200,154,114,88][i],duration:0.9,ease:"power2.in",stagger:0.08}},{t1 + 0.1:.3f});')
    # beating: a wave along the row, slowed down
    S.tl(f'tl.fromTo("{S.sel(cil)}",{{rotation:-26,transformOrigin:"50% 100%"}},{{rotation:26,transformOrigin:"50% 100%",duration:0.42,ease:"sine.inOut",yoyo:true,repeat:23,stagger:0.03}},{t2 - 0.2:.3f});')
    S.draw("br", t2 + 0.6, d=0.5)
    S.fin("brl", t2 + 0.8)
    S.fin(["beat", "slow"], t2 + 2.6, stagger=0.4)
    S.draw("dir", t2 + 3.6, d=0.8)
    S.fin("ph", t2 + 4.0)
    S.to(parts, t2 + 0.5, "x:220", d=t3 + 4.0 - t2, ease="none")
    S.fin(["rate", "rate2"], t3 + 0.6, stagger=0.4)


def acei(S):
    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    gx, gy, sp = 190, 330, 48
    S.text("gt", gx - 14, gy - 50, "ACE inhibitor users", size=38, weight=700)
    dots = []
    for k in range(100):
        r_, c_ = divmod(k, 10)
        S.el("circle", f"d{k}", cx=gx + c_ * sp, cy=gy + r_ * sp, r=16, fill=RULE)
        dots.append(f"d{k}")
    S.g("leg")
    S.el("circle", cx=gx + 2, cy=gy + 10 * sp + 26, r=14, fill=S.acc)
    S.text(None, gx + 30, gy + 10 * sp + 38, "5 in 100", size=34, weight=700)
    S.el("circle", cx=gx + 222, cy=gy + 10 * sp + 26, r=14, fill="#9DBEE3")
    S.text(None, gx + 250, gy + 10 * sp + 38, "up to 30 in 100", size=34, weight=700)
    S.end()
    S.text("pct", gx - 14, gy + 10 * sp + 104, "Cough in 5–30% of users", size=40, weight=700, fill=S.acc)
    # right column
    S.chip("nd", 830, 330, "Not dose-related", size=36)
    S.chip("bk", 1200, 330, "Linked to bradykinin", size=36)
    S.g("s1")
    S.el("rect", x=830, y=420, width=960, height=150, rx=22, fill=PAPER, stroke=S.acc, stroke_width=4)
    S.text(None, 862, 478, "Unexplained chronic cough on an ACE inhibitor:", size=34, weight=600, fill=GRAPH)
    S.text(None, 862, 534, "Stop the drug, whenever it was started", size=40, weight=700, fill=S.acc)
    S.end()
    S.arrow("a12", "M1310,578 L1310,634")
    S.g("s2")
    S.el("rect", x=830, y=650, width=960, height=150, rx=22, fill=PAPER, stroke=GRAPH, stroke_width=3)
    S.text(None, 862, 708, "No better after a month off:", size=34, weight=600, fill=GRAPH)
    S.text(None, 862, 764, "the drug is unlikely to be the cause", size=40, weight=700)
    S.end()
    S.chip("arb", 830, 880, "ARBs don't cause cough", size=38, fill=S.soft)
    S.el("line", "ul1", x1=862, y1=548, x2=1580, y2=548, stroke=S.acc, stroke_width=4, stroke_linecap="round")
    S.text("mo", 1760, 700, "1 month off", size=28, weight=600, fill=MUTE, anchor="end")
    S.el("rect", "mob", x=1560, y=716, width=200, height=14, rx=7, fill=RULE)
    S.el("rect", "mof", x=1560, y=716, width=200, height=14, rx=7, fill=GRAPH)
    S.fin("gt", 0.3)
    S.show(dots, 0.4, d=0.3, stagger=0.006)
    S.to(dots[:5], t0 + 1.7, f'fill:"{S.acc}"', d=0.3, ease="power1.out")
    S.to(dots[5:30], t0 + 2.6, 'fill:"#9DBEE3"', d=0.4, ease="power1.out")
    S.fin("leg", t0 + 2.9)
    S.fin("pct", t0 + 3.2)
    S.pop("nd", t1 + 0.3, s0=0.8)
    S.pop("bk", t1 + 1.6, s0=0.8)
    S.fin("s1", t2 + 0.2)
    S.fromto("ul1", t2 + 2.6, "opacity:1,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=1.2)
    S.draw("a12", t3 + 0.1, d=0.4)
    S.fin("s2", t3 + 0.4)
    S.show(["mo", "mob"], t3 + 0.9, d=0.4)
    S.fromto("mof", t3 + 1.1, "opacity:1,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=1.8, ease="none")
    S.pop("arb", t3 + 4.3, s0=0.8)


def take(S):
    t0, t1 = S.at(0), S.at(1)
    size, y = 40, 430
    widths = []
    for ph in PHASES:
        widths.append(tw(ph, size, 700) + 2 * 24)
    total = sum(widths) + 56 * (len(PHASES) - 1)
    x = (1920 - total) / 2
    for k, ph in enumerate(PHASES):
        S.chip(f"k{k}", x, y, ph, size=size, weight=700, fill=PAPER, stroke=RULE2, tcol=GRAPH, pad=24)
        if k < len(PHASES) - 1:
            cx = x + widths[k] + 28
            S.path(f"ka{k}", f"M{cx - 6},{y - 11} L{cx + 5},{y} L{cx - 6},{y + 11}", color=MUTE, width=3.5)
        x += widths[k] + 56
    S.fin([f"k{k}" for k in range(6)] + [f"ka{k}" for k in range(5)], 0.2, d=0.4, stagger=0.04)
    for k in range(6):
        S.to(f"k{k}-r", t0 + k * 0.46, f'fill:"{S.acc}",stroke:"{S.acc}"', d=0.25)
        S.to(f"k{k}-t", t0 + k * 0.46, f'fill:"{PAPER}"', d=0.25)
    # mini escalator
    xs, cw, yc, yb = 660, 200, 640, 760
    S.g("esc")
    for k in range(3):
        S.el("rect", x=xs + k * cw + 3, y=yc, width=cw - 6, height=yb - yc, rx=12, fill=CELL, stroke=GRAPH, stroke_width=3)
    S.path(None, f"M{xs - 10},{yc - 92} L{xs + 3 * cw + 10},{yc - 92} L{xs + 3 * cw + 10},{yc - 58} L{xs - 10},{yc - 58} Z", color=MUCUS_E, width=3, fill=MUCUS)
    S.end()
    cl = []
    for k in range(3):
        for j in range(9):
            x = xs + k * cw + 24 + j * 19
            S.el("line", f"m{k}_{j}", x1=x, y1=yc, x2=x, y2=yc - 52, stroke=GRAPH, stroke_width=4, stroke_linecap="round")
            cl.append(f"m{k}_{j}")
    S.text("el", 960, 850, "Between coughs: the mucociliary escalator", size=40, weight=700, anchor="middle")
    S.fin(["esc"] + cl, t1, d=0.5)
    S.tl(f'tl.fromTo("{S.sel(cl)}",{{rotation:-24,transformOrigin:"50% 100%"}},{{rotation:24,transformOrigin:"50% 100%",duration:0.42,ease:"sine.inOut",yoyo:true,repeat:9,stagger:0.03}},{t1 + 0.3:.3f});')
    S.fin("el", t1 + 0.6)


SCENES = {"reflex": reflex, "arc": arc, "inspire": inspire, "compress": compress, "burst": burst, "cilia": cilia, "acei": acei, "take": take}
