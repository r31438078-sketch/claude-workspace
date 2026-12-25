"""Fever: the body's thermostat. Seven scenes keyed to the narration lines."""
import math
from sim_lib import INK, GRAPH, MUTE, RULE, RULE2, PAPER, COLD, SERIF, SANS, poly, temp_axes

BAND = "#ECEBE4"
SKIN = "#F2E6DE"


def pill(S, name, x, y, w=120, h=48):
    S.g(name)
    S.el("rect", x=x, y=y, width=w, height=h, rx=h / 2, fill=PAPER, stroke=INK, stroke_width=3)
    S.path(None, f"M{x + h / 2},{y} A{h / 2},{h / 2} 0 0 0 {x + h / 2},{y + h} L{x + w / 2},{y + h} L{x + w / 2},{y} Z", color=INK, width=3, fill=S.acc)
    S.end()


def dial(S, name, cx, cy, r, T0, label=True):
    """Thermostat dial 35-42 °C with an accent needle; returns rotation(T) for the needle group."""
    def ang(T):
        return math.radians(180 - (T - 35) / 7 * 180)

    def rot(T):
        return 90 - math.degrees(ang(T))
    S.g(name)
    S.path(None, f"M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}", color=GRAPH, width=6)
    for T in range(35, 43):
        a = ang(T)
        r1 = r - (26 if T % 1 == 0 else 14)
        S.el("line", x1=cx + r1 * math.cos(a), y1=cy - r1 * math.sin(a), x2=cx + r * math.cos(a), y2=cy - r * math.sin(a), stroke=GRAPH, stroke_width=4)
        if T in (36, 37, 38, 39, 40, 41):
            rr = r + 40
            S.text(None, cx + rr * math.cos(a), cy - rr * math.sin(a) + 12, str(T), size=34, weight=600, fill=GRAPH, anchor="middle")
    S.el("circle", cx=cx, cy=cy, r=18, fill=INK)
    S.end()
    # needle group drawn pointing straight up; rotated to T0
    S.g(name + "-n", transform=f"rotate({rot(T0):.2f} {cx} {cy})")
    S.el("line", x1=cx, y1=cy, x2=cx, y2=cy - r + 38, stroke=S.acc, stroke_width=9, stroke_linecap="round")
    S.end()
    return rot


def hook(S):
    # thermometer
    def Y(T):
        return 760 - (T - 36) * 88
    S.g("th")
    S.el("rect", x=330, y=290, width=70, height=500, rx=35, fill=PAPER, stroke=INK, stroke_width=4)
    S.el("circle", cx=365, cy=842, r=62, fill=S.acc, stroke=INK, stroke_width=4)
    S.el("rect", x=330 + 4, y=760, width=62, height=40, fill=PAPER)
    for T in range(36, 42):
        S.el("line", x1=410, y1=Y(T), x2=436, y2=Y(T), stroke=GRAPH, stroke_width=3)
        S.text(None, 450, Y(T) + 12, str(T), size=34, weight=600, fill=GRAPH)
    S.text(None, 450, 262, "°C", size=34, weight=600, fill=GRAPH)
    S.end()
    S.el("rect", "merc", x=347, y=Y(37), width=36, height=820 - Y(37), rx=6, fill=S.acc)
    # readout that steps like a digital thermometer
    vals = ["37.0", "37.5", "38.0", "38.5", "39.0"]
    for k, v in enumerate(vals):
        S.text(f"rd{k}", 560, 600, f"{v} °C", size=120, weight=620, fam=SERIF, fill=INK if k < 4 else S.acc)
    # observations
    S.g("obs1")
    S.text(None, 1080, 420, "Skin feels cold", size=48, weight=700, fill=COLD)
    S.el("rect", x=1080, y=450, width=660, height=110, rx=22, fill=SKIN, stroke=GRAPH, stroke_width=3)
    S.end()
    for k, y in enumerate((478, 505, 532)):
        S.el("line", f"v{k}", x1=1110, y1=y, x2=1710, y2=y, stroke=S.acc, stroke_width=12, stroke_linecap="round")
    S.g("obs2")
    S.text(None, 1080, 690, "Shivering", size=48, weight=700, fill=INK)
    S.end()
    zz = [(1080 + 30 * k, 770 + (-26 if k % 2 else 26)) for k in range(23)]
    S.path("zig", poly(zz), color=INK, width=6)
    rot = dial(S, "dial", 1410, 780, 260, 37)
    S.text("dlab", 1410, 860, "Hypothalamic set point", size=44, weight=700, anchor="middle", fill=INK)
    S.text("dlab2", 1410, 912, "the body's thermostat", size=38, weight=500, anchor="middle", fill=GRAPH)

    t0, t1 = S.at(0), S.at(1)
    S.fin("th", 0.3, d=0.6)
    S.fromto("merc", 0.3, "opacity:0", "opacity:1", d=0.4)
    S.show("rd0", 0.5)
    S.to("merc", t0 + 0.4, f"attr:{{y:{Y(39):.1f},height:{820 - Y(39):.1f}}}", d=3.4, ease="power1.inOut")
    for k in range(1, 5):
        S.set(f"rd{k}", 0, "opacity:0")
        S.set(f"rd{k}", t0 + 0.4 + 0.8 * k, "opacity:1")
        S.set(f"rd{k - 1}", t0 + 0.4 + 0.8 * k, "opacity:0")
    S.fin("obs1", t0 + 1.6)
    S.set(["v0", "v1", "v2"], 0, "opacity:0")
    S.show(["v0", "v1", "v2"], t0 + 1.6)
    S.to(["v0", "v1", "v2"], t0 + 2.3, "attr:{'stroke-width':4}", d=1.4)
    S.fin(["obs2", "zig"], t0 + 2.9)
    S.tl(f'tl.fromTo("{S.sel("zig")}",{{scaleY:0.5,transformOrigin:"50% 50%"}},{{scaleY:1.15,duration:0.14,ease:"sine.inOut",yoyo:true,repeat:13}},{t0 + 3.0:.3f});')
    S.hide(["obs1", "obs2", "zig", "v0", "v1", "v2"], t1 - 0.1, d=0.5)
    S.pop("dial", t1 + 0.3, d=0.6, s0=0.85)
    S.pop("dial-n", t1 + 0.5, d=0.6, s0=0.85)
    S.fin("dlab", t1 + 2.6)
    S.fin("dlab2", t1 + 2.9)


def normal(S):
    x0, y0, w, h = 280, 300, 1100, 600

    def Y(T):
        return y0 + h - (T - 36.0) / 2.0 * h

    def X(hr):
        return x0 + w * hr / 24

    S.add(f'<rect id="{S.i("band")}" x="{x0}" y="{Y(37.5):.1f}" width="{w}" height="{Y(36.5) - Y(37.5):.1f}" fill="{BAND}"/>')
    temp_axes(S, "ax", x0, y0, w, h, 36.0, 38.0, [36, 37, 38])
    S.g("xt")
    for hr, lab in ((8, "8 a.m."), (16, "4 p.m.")):
        S.el("line", x1=X(hr), y1=y0 + h, x2=X(hr), y2=y0 + h + 12, stroke=GRAPH, stroke_width=3)
        S.text(None, X(hr), y0 + h + 50, lab, size=34, weight=600, fill=GRAPH, anchor="middle")
    S.text(None, x0 + w, y0 + h + 50, "one day", size=32, weight=500, fill=MUTE, anchor="end")
    S.end()
    S.text("blab", 1420, 552, "Normal core\ntemperature\n36.5–37.5 °C", size=40, weight=700, fill=GRAPH)

    def T(hr):
        if 8 <= hr <= 16:
            return 37 - 0.3 * math.cos(math.pi * (hr - 8) / 8)
        hh = (hr - 16) % 24
        return 37 + 0.3 * math.cos(math.pi * hh / 16)
    pts = [(X(k / 4), Y(T(k / 4))) for k in range(0, 97)]
    S.path("curve", poly(pts), color=INK, width=6, draw=True)
    S.el("circle", "dmin", cx=X(8), cy=Y(36.7), r=13, fill=INK)
    S.el("circle", "dmax", cx=X(16), cy=Y(37.3), r=13, fill=INK)
    S.text("lmin", X(8) + 26, Y(36.7) + 52, "lowest", size=36, weight=700)
    S.text("lmax", X(16) + 26, Y(37.3) - 22, "highest", size=36, weight=700)
    S.el("line", "e365", x1=x0, y1=Y(36.5), x2=x0 + w, y2=Y(36.5), stroke=GRAPH, stroke_width=4)
    S.el("line", "e375", x1=x0, y1=Y(37.5), x2=x0 + w, y2=Y(37.5), stroke=GRAPH, stroke_width=4)
    S.add(f'<rect id="{S.i("fz")}" x="{x0}" y="{y0}" width="{w}" height="{Y(37.7) - y0:.1f}" fill="{S.soft}"/>')
    S.text("fzl", x0 + 30, y0 + 52, "fever", size=36, weight=700, fill=S.acc)
    S.path("thr", f"M{x0},{Y(37.7):.1f} L{x0 + w},{Y(37.7):.1f}", color=S.acc, width=6, dash="18 12")
    S.text("tlab", 1420, Y(37.7) - 12, "Fever (adult, oral):\nabove 37.7 °C", size=40, weight=700, fill=S.acc)

    t0, t1, t2 = S.at(0), S.at(1), S.at(2)
    S.fin("ax", t0, d=0.7)
    S.show("band", t0 + 0.8, d=0.8)
    S.fin("blab", t0 + 1.4)
    S.fromto(["e365"], t0 + 3.3, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=0.9)
    S.fromto(["e375"], t0 + 4.9, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=0.9)
    S.fin("xt", t1, d=0.5)
    S.draw("curve", t1 + 0.3, d=3.2)
    S.pop(["dmin", "lmin"], t1 + 1.5)
    S.pop(["dmax", "lmax"], t1 + 2.8)
    S.fromto("thr", t2 + 0.2, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=1.0)
    S.fin("tlab", t2 + 1.0)
    S.show(["fz", "fzl"], t2 + 3.0, d=0.9)


def pyrogen(S):
    yc = 560
    # A: exogenous pyrogen
    S.g("A")
    for (x, y, a) in ((205, 520, -20), (290, 585, 15), (200, 625, 40)):
        S.el("rect", x=x - 50, y=y - 20, width=100, height=40, rx=20, fill="#E9E9E3", stroke=GRAPH, stroke_width=3, transform=f"rotate({a} {x} {y})")
    S.end()
    S.g("Adots")
    for (x, y) in ((262, 515), (318, 548), (250, 675), (160, 575), (340, 630)):
        S.el("circle", cx=x, cy=y, r=7, fill=S.acc)
    S.end()
    S.text("Al", 250, 742, "Exogenous pyrogen", size=40, weight=700, anchor="middle")
    S.text("Al2", 250, 790, "e.g. endotoxin", size=36, weight=500, fill=GRAPH, anchor="middle")
    S.arrow("aAB", f"M350,{yc} L555,{yc}")
    # B: myeloid and endothelial cells
    S.g("B")
    S.el("circle", cx=690, cy=505, r=64, fill=PAPER, stroke=GRAPH, stroke_width=4)
    S.el("ellipse", cx=680, cy=510, rx=30, ry=21, fill="#D7D7CF")
    S.el("rect", x=600, y=598, width=200, height=58, rx=29, fill=PAPER, stroke=GRAPH, stroke_width=4)
    S.el("ellipse", cx=700, cy=627, rx=28, ry=13, fill="#D7D7CF")
    S.end()
    S.text("Bl", 700, 742, "Myeloid and", size=40, weight=700, anchor="middle")
    S.text("Bl2", 700, 790, "endothelial cells", size=40, weight=700, anchor="middle")
    S.arrow("aBC", f"M830,{yc} L1015,{yc}")
    S.text("cyt", 900, 440, "IL-1, IL-6, TNF", size=40, weight=700, fill=S.acc, anchor="middle")
    for k in range(8):
        S.el("circle", f"p{k}", cx=760 + (k % 4) * 14, cy=520 + (k // 4) * 70 + (k % 2) * 10, r=10, fill=S.acc)
    # C: OVLT
    S.g("C")
    S.el("rect", x=1040, y=470, width=270, height=180, rx=26, fill=S.soft, stroke=GRAPH, stroke_width=4)
    S.text(None, 1140, 578, "OVLT", size=50, weight=620, fam=SERIF, anchor="middle")
    S.el("rect", x=1250, y=495, width=36, height=130, rx=8, fill=PAPER, stroke=GRAPH, stroke_width=3)
    S.end()
    S.el("rect", "pge", x=1254, y=621, width=28, height=0, rx=4, fill=S.acc)
    S.text("pgl", 1268, 465, "PGE2", size=34, weight=700, fill=S.acc, anchor="middle")
    S.text("Cl", 1175, 742, "Endothelium of the OVLT", size=40, weight=700, anchor="middle")
    S.text("Cl2", 1175, 790, "a circumventricular organ", size=36, weight=500, fill=GRAPH, anchor="middle")
    S.text("Cl3", 1175, 845, "PGE2 rises", size=40, weight=700, fill=S.acc, anchor="middle")
    S.arrow("aCD", f"M1330,{yc} L1470,{yc}")
    # D: EP3 receptor, cAMP, set point
    S.g("D")
    S.el("line", x1=1490, y1=600, x2=1650, y2=600, stroke=GRAPH, stroke_width=4)
    S.el("line", x1=1490, y1=614, x2=1650, y2=614, stroke=GRAPH, stroke_width=4)
    S.path(None, "M1570,600 L1570,548 M1570,548 L1543,510 M1570,548 L1597,510", color=S.acc, width=9)
    S.end()
    S.el("circle", "dock", cx=1490, cy=470, r=11, fill=S.acc)
    S.g("camp")
    for (x, y) in ((1540, 655), (1575, 676), (1610, 652)):
        S.el("circle", cx=x, cy=y, r=9, fill=INK)
    S.text(None, 1575, 722, "cAMP", size=34, weight=700, anchor="middle")
    S.end()
    S.g("sp")
    S.el("line", x1=1760, y1=650, x2=1760, y2=430, stroke=GRAPH, stroke_width=4)
    for T, y in ((37, 640), (38, 540), (39, 440)):
        S.el("line", x1=1748, y1=y, x2=1772, y2=y, stroke=GRAPH, stroke_width=3)
        S.text(None, 1786, y + 12, str(T), size=32, weight=600, fill=GRAPH)
    S.text(None, 1760, 398, "Set point", size=34, weight=700, anchor="middle")
    S.end()
    S.path("spm", "M1722,640 L1746,628 L1746,652 Z", color=S.acc, width=2, fill=S.acc)
    S.text("Dl", 1600, 800, "EP3 receptor", size=40, weight=700, anchor="middle")
    S.text("Dl2", 1600, 848, "set point goes up", size=40, weight=700, fill=S.acc, anchor="middle")

    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    S.pop("A", t0 + 0.2, s0=0.7)
    S.show("Adots", t0 + 0.9)
    S.fin(["Al", "Al2"], t0 + 1.0, stagger=0.25)
    S.draw("aAB", t1, d=0.6)
    S.pop("B", t1 + 0.5, s0=0.75)
    S.fin(["Bl", "Bl2"], t1 + 1.0, stagger=0.2)
    parts = [f"p{k}" for k in range(8)]
    S.fromto(parts, t1 + 3.0, "opacity:0,x:0", "opacity:1,x:60,stagger:0.08", d=0.8)
    S.fin("cyt", t1 + 3.2)
    S.draw("aBC", t2, d=0.6)
    S.to(parts, t2 + 0.2, "x:310,stagger:0.07", d=1.6, ease="power1.inOut")
    S.pop("C", t2 + 0.6, s0=0.8)
    S.hide(parts, t2 + 2.0, d=0.5)
    S.fin(["Cl", "Cl2"], t2 + 1.2, stagger=0.3)
    S.fin("pgl", t2 + 5.3)
    S.to("pge", t2 + 5.3, "attr:{y:503,height:118}", d=1.2, ease="power2.out")
    S.fin("Cl3", t2 + 5.6)
    S.draw("aCD", t3, d=0.5)
    S.pop("D", t3 + 0.4, s0=0.8)
    S.fromto("dock", t3 + 0.9, "opacity:0,x:-40,y:0", "opacity:1,x:80,y:42", d=1.0, ease="power2.out")
    S.show("camp", t3 + 2.6)
    S.fin("sp", t3 + 3.6)
    S.set("spm", 0, "opacity:0")
    S.show("spm", t3 + 3.8, d=0.3)
    S.to("spm", t3 + 4.9, "y:-200", d=1.4, ease="power2.inOut")
    S.fin(["Dl", "Dl2"], t3 + 4.9, stagger=0.35)


def chase(S):
    x0, y0, w, h = 200, 300, 860, 560

    def Y(T):
        return y0 + h - (T - 36.5) / 3.0 * h
    temp_axes(S, "ax", x0, y0, w, h, 36.5, 39.5, [37, 38, 39], xlab="time")
    xs = 330
    body = [(x0, Y(37)), (xs, Y(37))] + [(x, Y(39 - 2 * math.exp(-(x - xs) / 170))) for x in range(xs, x0 + w + 1, 10)]
    gap = [(xs, Y(39)), (x0 + w, Y(39))] + list(reversed(body[1:]))
    S.path("gap", poly(gap) + " Z", color="none", width=0, fill=S.soft)
    S.path("sp", f"M{x0},{Y(37):.1f} L{xs},{Y(37):.1f} L{xs},{Y(39):.1f} L{x0 + w},{Y(39):.1f}", color=S.acc, width=7, dash="20 12")
    S.text("spl", x0 + w, Y(39) - 22, "Set point", size=38, weight=700, fill=S.acc, anchor="end")
    S.path("body", poly(body), color=INK, width=7, draw=True)
    S.text("bl", x0 + w, Y(39) + 72, "Blood temperature", size=38, weight=700, anchor="end")
    S.text("gl", 560, 730, "Blood cooler than\nthe set point", size=38, weight=700, fill=GRAPH)
    S.path("gll", "M552,712 L392,560", color=GRAPH, width=3)
    # effectors
    S.text("e1", 1160, 345, "Skin vessels constrict", size=42, weight=700)
    S.el("rect", "blood", x=1170, y=412, width=640, height=86, fill=S.acc, opacity=0.85)
    S.el("line", "w1", x1=1160, y1=410, x2=1820, y2=410, stroke=GRAPH, stroke_width=6)
    S.el("line", "w2", x1=1160, y1=500, x2=1820, y2=500, stroke=GRAPH, stroke_width=6)
    S.text("e1b", 1160, 568, "conserve heat: the skin feels cold", size=38, weight=700, fill=COLD)
    S.text("e2", 1160, 668, "Muscles shiver", size=42, weight=700)
    S.g("mus")
    S.el("rect", x=1160, y=700, width=660, height=84, rx=42, fill="#EBDDD6", stroke=GRAPH, stroke_width=4)
    for k in range(1, 21):
        S.el("line", x1=1160 + 31 * k + 8, y1=712, x2=1160 + 31 * k + 8, y2=772, stroke="#C9B3A8", stroke_width=3)
    S.end()
    S.text("e2b", 1160, 840, "produce heat", size=38, weight=700, fill=S.acc)
    S.text("done", 640, Y(39) - 70, "Temperature reaches the new set point", size=38, weight=700, anchor="middle")

    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    S.fin("ax", 0.2, d=0.5)
    S.show(["sp", "spl"], 0.3, d=0.5)
    S.tl(f'tl.to("{S.sel("body")}",{{strokeDashoffset:66,duration:2.2,ease:"power1.inOut",autoRound:false}},{t0 + 0.3:.3f});')
    S.show(["gap", "bl"], t0 + 1.0, d=0.6)
    S.fin(["gl", "gll"], t0 + 1.6)
    S.fin("e1", t1)
    S.show(["blood", "w1", "w2"], t1 + 0.2)
    S.to("w1", t1 + 1.0, "attr:{y1:438,y2:438}", d=1.4)
    S.to("w2", t1 + 1.0, "attr:{y1:472,y2:472}", d=1.4)
    S.to("blood", t1 + 1.0, "attr:{y:440,height:30}", d=1.4)
    S.fin("e1b", t1 + 2.0)
    S.tl(f'tl.to("{S.sel("body")}",{{strokeDashoffset:42,duration:3.0,ease:"none",autoRound:false}},{t1:.3f});')
    S.fin(["e2", "mus"], t2)
    S.tl(f'tl.fromTo("{S.sel("mus")}",{{x:-5}},{{x:5,duration:0.09,ease:"sine.inOut",yoyo:true,repeat:15}},{t2 + 0.5:.3f});')
    S.fin("e2b", t2 + 0.8)
    S.tl(f'tl.to("{S.sel("body")}",{{strokeDashoffset:0,duration:3.0,ease:"power1.out",autoRound:false}},{t3 - 0.6:.3f});')
    S.hide(["gap", "gl", "gll"], t3 + 1.6, d=1.0)
    S.fin("done", t3 + 2.0)


def antipyretic(S):
    # pathway (left)
    S.g("cox")
    S.el("rect", x=110, y=320, width=380, height=96, rx=20, fill=PAPER, stroke=INK, stroke_width=4)
    S.text(None, 300, 381, "Cyclooxygenase", size=38, weight=700, anchor="middle")
    S.end()
    S.arrow("ap", "M500,368 L590,368")
    S.g("pg")
    S.el("rect", x=600, y=320, width=280, height=96, rx=20, fill=S.soft, stroke=INK, stroke_width=4)
    S.text(None, 740, 381, "Brain PGE2", size=38, weight=700, anchor="middle")
    S.end()
    S.g("blk")
    S.el("line", x1=520, y1=338, x2=572, y2=398, stroke=S.acc, stroke_width=10, stroke_linecap="round")
    S.el("line", x1=572, y1=338, x2=520, y2=398, stroke=S.acc, stroke_width=10, stroke_linecap="round")
    S.end()
    pill(S, "pill", 120, 452)
    S.text("pl", 262, 490, "Antipyretic inhibits cyclooxygenase", size=38, weight=700)
    S.text("pf", 740, 290, "falls", size=38, weight=700, fill=S.acc, anchor="middle")
    # aches (left, middle)
    S.g("joint")
    S.path(None, "M140,700 L330,640", color=GRAPH, width=26)
    S.path(None, "M330,640 L520,700", color=GRAPH, width=26)
    S.el("circle", cx=330, cy=640, r=30, fill=PAPER, stroke=GRAPH, stroke_width=6)
    S.end()
    S.g("ache")
    for a in (200, 240, 280, 320, 340):
        r1, r2 = 56, 92
        ar = math.radians(a)
        S.el("line", x1=330 + r1 * math.cos(ar), y1=640 + r1 * math.sin(ar), x2=330 + r2 * math.cos(ar), y2=640 + r2 * math.sin(ar), stroke=S.acc, stroke_width=7, stroke_linecap="round")
    S.end()
    S.text("al", 575, 630, "Tissue PGE2:\nmuscle and\njoint aches", size=38, weight=700)
    S.text("ar", 575, 790, "relieved", size=38, weight=700, fill=S.acc)
    # graph (right)
    x0, y0, w, h = 1080, 300, 740, 440

    def Y(T):
        return y0 + h - (T - 36.5) / 3.0 * h
    temp_axes(S, "ax", x0, y0, w, h, 36.5, 39.5, [37, 38, 39], xlab="time")
    xd = 1220
    S.path("sp1", f"M{x0},{Y(39):.1f} L{xd},{Y(39):.1f}", color=S.acc, width=7, dash="20 12")
    S.path("sp2", f"M{xd},{Y(39):.1f} L{xd},{Y(37):.1f} L{x0 + w},{Y(37):.1f}", color=S.acc, width=7, dash="20 12")
    S.text("spl", x0 + w, Y(37) - 18, "Set point", size=36, weight=700, fill=S.acc, anchor="end")
    S.path("b1", f"M{x0},{Y(39) + 1:.1f} L{xd},{Y(39) + 1:.1f}", color=INK, width=7)
    body = [(x, Y(37 + 2 * math.exp(-(x - xd) / 130))) for x in range(xd, x0 + w + 1, 10)]
    S.path("b2", poly(body), color=INK, width=7, draw=True)
    S.g("drops")
    for (x, y) in ((1310, 470), (1370, 520), (1430, 470)):
        S.path(None, f"M{x},{y - 28} C{x + 16},{y - 6} {x + 18},{y + 6} {x},{y + 14} C{x - 18},{y + 6} {x - 16},{y - 6} {x},{y - 28} Z", color=COLD, width=4, fill="#DCE8F5")
    S.end()
    S.text("dl", 1480, 470, "Sweats as\nthe fever breaks", size=38, weight=700, fill=COLD)
    # card (bottom)
    S.g("card")
    S.el("rect", x=110, y=862, width=1710, height=104, rx=22, fill=PAPER, stroke=RULE2, stroke_width=3)
    S.text(None, 150, 928, "Paracetamol is preferred: aspirin and NSAIDs affect platelets and the gut", size=38, weight=700)
    S.end()
    S.el("line", "ul", x1=150, y1=944, x2=550, y2=944, stroke=S.acc, stroke_width=5, stroke_linecap="round")

    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    S.fin(["cox", "pg"], 0.3, d=0.6, stagger=0.2)
    S.draw("ap", 0.7, d=0.4)
    S.fin(["ax", "sp1", "b1"], 0.5, d=0.6)
    S.fin("pill", t0 + 0.4, y=0)
    S.fromto("pill", t0 + 0.4, "x:-60", "x:0", d=0.8, ease="power2.out")
    S.fin("pl", t0 + 0.9)
    S.pop("blk", t0 + 3.2, d=0.4)
    S.to("pg", t0 + 3.5, "opacity:0.4", d=0.8)
    S.fin("pf", t0 + 3.7)
    S.show(["sp2", "spl"], t0 + 5.0, d=0.6)
    S.draw("b2", t1 - 0.4, d=2.6, ease="power1.out")
    S.pop("drops", t1 + 0.4, stagger=0.15)
    S.fin("dl", t1 + 0.6)
    S.fin(["joint", "ache"], t2, stagger=0.2)
    S.fin("al", t2 + 0.5)
    S.tl(f'tl.fromTo("{S.sel("ache")}",{{scale:0.9,transformOrigin:"330px 640px"}},{{scale:1.08,duration:0.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{t2 + 0.6:.3f});')
    S.to("ache", t2 + 4.4, "opacity:0", d=0.8)
    S.fin("ar", t2 + 4.6)
    S.fin("card", t3 + 0.2)
    S.fromto("ul", t3 + 2.2, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=0.8)


def hyper(S):
    x0, y0, w, h = 200, 300, 900, 560

    def Y(T):
        return y0 + h - (T - 36.5) / 5.0 * h
    temp_axes(S, "ax", x0, y0, w, h, 36.5, 41.5, [37, 38, 39, 40, 41], xlab="time")
    S.path("sp", f"M{x0},{Y(37):.1f} L{x0 + w},{Y(37):.1f}", color=S.acc, width=7, dash="20 12")
    S.text("spl", x0 + w, Y(37) - 22, "Set point unchanged", size=38, weight=700, fill=S.acc, anchor="end")
    xs, xp = 300, 720
    rise = [(x0, Y(37)), (xs, Y(37))] + [(x, Y(37 + 3.4 * (1 - math.exp(-(x - xs) / 150)))) for x in range(xs, xp + 1, 10)]
    tp = 37 + 3.4 * (1 - math.exp(-(xp - xs) / 150))
    fall = [(x, Y(38 + (tp - 38) * math.exp(-(x - xp) / 160))) for x in range(xp, x0 + w + 1, 10)]
    S.path("gap", poly(rise[1:] + list(reversed([(x, Y(37)) for x, _ in rise[1:]]))) + " Z", color="none", width=0, fill=S.soft)
    S.path("r", poly(rise), color=INK, width=7, draw=True)
    S.path("fl", poly(fall), color=INK, width=7, draw=True)
    S.text("rl", 330, Y(40.6), "Temperature above\nthe set point", size=38, weight=700)
    # right column
    S.g("nop")
    S.el("rect", x=1190, y=300, width=96, height=40, rx=20, fill="#E9E9E3", stroke=GRAPH, stroke_width=3)
    S.el("line", x1=1180, y1=345, x2=1296, y2=295, stroke=S.acc, stroke_width=7, stroke_linecap="round")
    S.text(None, 1316, 334, "No pyrogens", size=40, weight=700)
    S.end()
    S.chip("c1", 1190, 430, "Heat exposure", size=38)
    S.chip("c2", 1190, 525, "Drugs that impair heat loss", size=38)
    S.g("nod")
    pill(S, None, 1192, 608, w=110, h=44)
    S.el("line", x1=1180, y1=660, x2=1312, y2=596, stroke=S.acc, stroke_width=7, stroke_linecap="round")
    S.text(None, 1330, 643, "Antipyretics do not work", size=38, weight=700)
    S.end()
    S.chip("cool", 1190, 740, "Cool the patient", size=42, fill=S.acc, stroke=S.acc, tcol=PAPER)
    S.text("fat", 1190, 830, "It can be rapidly fatal", size=36, weight=600, fill=GRAPH)
    S.g("skin1")
    S.el("rect", x=1190, y=300, width=620, height=190, rx=24, fill="#F6DED6", stroke=S.acc, stroke_width=4)
    S.text(None, 1222, 378, "Heat stroke", size=42, weight=700, fill=S.acc)
    S.text(None, 1222, 438, "skin hot and dry", size=38, weight=600)
    S.end()
    S.g("skin2")
    S.el("rect", x=1190, y=520, width=620, height=190, rx=24, fill="#E1EBF6", stroke=COLD, stroke_width=4)
    S.text(None, 1222, 598, "Rising fever", size=42, weight=700, fill=COLD)
    S.text(None, 1222, 658, "skin can be cold", size=38, weight=600)
    S.end()

    t0, t1, t2, t3 = S.at(0), S.at(1), S.at(2), S.at(3)
    S.fin("ax", 0.2, d=0.5)
    S.show("sp", t0 + 0.2, d=0.6)
    S.fin("spl", t0 + 0.6)
    S.fin("nop", t0 + 2.2)
    S.pop(["c1", "c2"], t1 + 0.2, stagger=1.4, s0=0.8)
    S.draw("r", t1 + 0.6, d=3.0, ease="power1.inOut")
    S.show("gap", t1 + 1.2, d=1.2)
    S.fin("rl", t1 + 2.8)
    S.fin("nod", t2 + 0.6)
    S.pop("cool", t2 + 2.8, s0=0.8)
    S.draw("fl", t2 + 3.2, d=1.8)
    S.fin("fat", t2 + 1.4)
    S.hide(["nop", "c1", "c2", "nod", "cool", "fat"], t3 - 0.2, d=0.4)
    S.fin("skin1", t3 + 0.6)
    S.fin("skin2", t3 + 2.4)


def take(S):
    def mini(name, x0, y0, w, h, fever):
        def Y(T):
            return y0 + h - (T - 36.5) / 3.5 * h
        S.g(name)
        S.path(None, f"M{x0},{y0} L{x0},{y0 + h} L{x0 + w},{y0 + h}", color=GRAPH, width=3)
        if fever:
            S.path(None, f"M{x0},{Y(37)} L{x0 + 120},{Y(37)} L{x0 + 120},{Y(39)} L{x0 + 430},{Y(39)} L{x0 + 430},{Y(37)} L{x0 + w},{Y(37)}", color=S.acc, width=6, dash="16 10")
            body = [(x0, Y(37)), (x0 + 120, Y(37))] + [(x, Y(39 - 2 * math.exp(-(x - x0 - 120) / 90))) for x in range(int(x0 + 120), int(x0 + 431), 10)]
            body += [(x, Y(37 + (2 - 2 * math.exp(-310 / 90)) * math.exp(-(x - x0 - 430) / 80))) for x in range(int(x0 + 430), int(x0 + w + 1), 10)]
        else:
            S.path(None, f"M{x0},{Y(37)} L{x0 + w},{Y(37)}", color=S.acc, width=6, dash="16 10")
            body = [(x0, Y(37)), (x0 + 120, Y(37))] + [(x, Y(37 + 2.9 * (1 - math.exp(-(x - x0 - 120) / 110)))) for x in range(int(x0 + 120), int(x0 + 431), 10)]
            tp = 37 + 2.9 * (1 - math.exp(-310 / 110))
            body += [(x, Y(37.6 + (tp - 37.6) * math.exp(-(x - x0 - 430) / 90))) for x in range(int(x0 + 430), int(x0 + w + 1), 10)]
        S.path(None, poly(body), color=INK, width=6)
        S.end()
    S.g("L")
    S.text(None, 130, 330, "Fever", size=56, weight=620, fam=SERIF, fill=S.acc)
    S.end()
    mini("Lg", 130, 380, 740, 300, True)
    S.text("Lt", 130, 770, "Set point raised:", size=42, weight=700)
    S.text("Lt2", 130, 822, "antipyretics lower it", size=42, weight=700, fill=S.acc)
    S.g("R")
    S.text(None, 1030, 330, "Hyperthermia", size=56, weight=620, fam=SERIF)
    S.end()
    mini("Rg", 1030, 380, 740, 300, False)
    S.text("Rt", 1030, 770, "Set point normal:", size=42, weight=700)
    S.text("Rt2", 1030, 822, "cool the patient", size=42, weight=700, fill=S.acc)
    S.el("line", "div", x1=950, y1=300, x2=950, y2=840, stroke=RULE2, stroke_width=3)
    t0, t1 = S.at(0), S.at(1)
    S.fin(["L", "Lg"], t0, stagger=0.2)
    S.fin(["Lt", "Lt2"], t0 + 1.2, stagger=0.3)
    S.show("div", t1 - 0.2)
    S.fin(["R", "Rg"], t1, stagger=0.2)
    S.fin(["Rt", "Rt2"], t1 + 1.2, stagger=0.3)


SCENES = {"hook": hook, "normal": normal, "pyrogen": pyrogen, "chase": chase, "antipyretic": antipyretic, "hyper": hyper, "take": take}
