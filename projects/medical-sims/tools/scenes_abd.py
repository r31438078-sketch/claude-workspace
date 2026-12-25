"""Abdominal pain: why appendicitis pain moves. Nine scenes, cued to the spoken words.

Front view of the trunk: the patient's right is on the viewer's LEFT (marked on screen)."""
import math
from sim_lib import INK, GRAPH, MUTE, RULE, RULE2, PAPER, f, tw

PAIN = "#D0532F"        # pain (glows, sharp bursts)
ORG = "#F1E3DD"         # organ fill
ORG_E = "#A8968E"       # organ outline
INFL = "#EBA08C"        # inflamed organ
DUSK = "#A893A6"        # ischaemic
SKIN = "#F6EFEA"

UMB = (700, 640)                   # umbilicus
ASIS = (520, 830)                  # right anterior superior iliac spine
MCB = (ASIS[0] + (UMB[0] - ASIS[0]) / 3, ASIS[1] + (UMB[1] - ASIS[1]) / 3)   # McBurney's point
RIF = (round(MCB[0]), round(MCB[1]))
EPI = (700, 462)                   # epigastrium
APP = "M606,786 C620,812 636,834 662,848"     # appendix, base on the caecum's medial wall

SEGS = ["T7", "T8", "T9", "T10", "T11", "T12", "L1"]
CX0, CY0, CW, CH = 1180, 340, 56, 74


def seg_y(k, frac=0.5):
    return CY0 + k * CH + (CH - 4) * frac


def defs(S):
    S.defs.append(
        f'<radialGradient id="{S.i("glow")}"><stop offset="0" stop-color="{PAIN}" stop-opacity="0.6"/>'
        f'<stop offset="0.5" stop-color="{PAIN}" stop-opacity="0.28"/><stop offset="1" stop-color="{PAIN}" stop-opacity="0"/></radialGradient>')


def torso(S, show_at=None):
    """Trunk outline with costal margins, umbilicus, midline and inguinal lines."""
    op = 0 if show_at is not None else None
    S.g("torso", opacity=op)
    S.path(None, "M560,262 C500,300 482,400 490,520 C496,610 478,700 486,780 C492,850 520,920 580,960 L820,960 "
                 "C880,920 908,850 914,780 C922,700 904,610 910,520 C918,400 900,300 840,262 Z", color=GRAPH, width=5, fill=PAPER)
    S.path(None, "M700,395 C650,420 580,468 522,520", color=GRAPH, width=4)
    S.path(None, "M700,395 C750,420 820,468 878,520", color=GRAPH, width=4)
    S.path(None, "M700,395 L700,414", color=GRAPH, width=4)
    S.path(None, "M700,418 L700,620 M700,662 L700,930", color=RULE2, width=3, dash="6 9")
    S.el("circle", cx=UMB[0], cy=UMB[1], r=10, fill="none", stroke=GRAPH, stroke_width=3)
    S.path(None, f"M{ASIS[0]},{ASIS[1]} C570,870 630,905 668,934", color=GRAPH, width=3)
    S.path(None, f"M{1400 - ASIS[0]},{ASIS[1]} C830,870 770,905 732,934", color=GRAPH, width=3)
    S.end()
    S.text("sideR", 478, 292, "Patient's right", size=28, weight=600, fill=MUTE, anchor="end", opacity=op)
    S.text("sideL", 922, 292, "Patient's left", size=28, weight=600, fill=MUTE, opacity=op)
    if show_at is not None:
        S.show(["torso", "sideR", "sideL"], show_at, d=0.6)


def caecum(S, inflamed=True):
    S.g("cae")
    S.path(None, "M606,716 C640,712 676,702 716,688", color=ORG_E, width=22)      # terminal ileum
    S.path(None, "M606,716 C640,712 676,702 716,688", color=ORG, width=16)
    S.path(None, "M528,560 L528,764 C528,806 552,824 576,822 C602,820 614,800 614,772 L614,560 "
                 "C614,546 528,546 528,560 Z", color=ORG_E, width=3, fill=ORG)
    S.end()
    S.path("app", APP, color=PAIN if inflamed else ORG_E, width=14)
    S.path("appi", APP, color=INFL if inflamed else ORG, width=8)


def stomach(S, name="sto", opacity=None):
    S.path(name, "M820,470 C862,462 902,492 900,542 C898,592 866,624 818,626 C780,628 742,610 732,590 "
                 "C726,574 742,564 758,570 C800,586 846,572 852,534 C856,502 846,486 826,484 Z",
           color=ORG_E, width=3, fill=ORG, opacity=opacity)


def cord(S, opacity=0):
    S.g("cord", opacity=opacity)
    S.text(None, CX0 + CW / 2, CY0 - 22, "Spinal cord", size=30, weight=700, anchor="middle")
    for k, sg in enumerate(SEGS):
        y = CY0 + k * CH
        S.el("rect", f"sg{k}", x=CX0, y=y, width=CW, height=CH - 4, rx=10, fill=PAPER, stroke=GRAPH, stroke_width=3)
        S.text(None, CX0 + CW + 16, y + CH / 2 + 8, sg, size=30, weight=700, fill=GRAPH)
    S.end()


def light_segs(S, ks, t):
    S.to([f"sg{k}" for k in ks], t, f'fill:"{S.soft}",stroke:"{S.acc}"', d=0.4)


def glow(S, name, cx, cy, rx, ry, opacity=0):
    S.el("ellipse", name, cx=cx, cy=cy, rx=rx, ry=ry, fill=f"url(#{S.i('glow')})", opacity=opacity)


def burst(S, name, cx, cy, r=26, opacity=0):
    pts = []
    for k in range(16):
        a = math.pi * k / 8 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.42
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    S.g(name, opacity=opacity)
    S.add(f'<polygon points="{" ".join(pts)}" fill="{PAIN}" stroke="{PAIN}" stroke-width="2" stroke-linejoin="round"/>')
    S.end()


def lab_l(S, name, y, text, target=None, size=34, fill=INK):
    """Label in the left column (right-aligned at x 470) with an optional leader to a target."""
    S.text(name, 470, y, text, size=size, weight=700, anchor="end", fill=fill)
    if target:
        S.path(name + "L", f"M478,{y - 10} L{f(target[0])},{f(target[1])}", color=GRAPH, width=2.5)


def pulse(S, name, t, n=3, s1=1.08, d=0.5):
    S.tl(f'tl.fromTo("{S.sel(name)}",{{scale:1,transformOrigin:"50% 50%"}},{{scale:{s1},duration:{d},yoyo:true,repeat:{n * 2 - 1},ease:"sine.inOut"}},{t:.3f});')


def migration(S, name):
    S.arrow(name, f"M{UMB[0] - 16},{UMB[1] + 20} C672,700 640,722 {RIF[0] + 36},{RIF[1] - 22}", color=PAIN, width=6)


# ---------------------------------------------------------------- scenes
def three(S):
    defs(S)
    torso(S, show_at=0.1)
    t = S.cue("kinds")
    for k, (nm, lab) in enumerate([("vis", "Visceral"), ("par", "Parietal"), ("ref", "Referred")]):
        y = 430 + k * 100
        if nm == "vis":
            glow(S, nm + "i", 1112, y - 12, 34, 34, opacity=None)
        elif nm == "par":
            burst(S, nm + "i", 1112, y - 12, r=24, opacity=None)
        else:
            S.g(nm + "i")
            S.el("circle", cx=1092, cy=y - 2, r=7, fill=PAIN)
            S.path(None, f"M1096,{y - 10} C1104,{y - 44} 1132,{y - 44} 1136,{y - 22}", color=GRAPH, width=4)
            S.add(f'<polygon points="1128,{y - 26} 1144,{y - 26} 1137,{y - 12}" fill="{GRAPH}"/>')
            S.end()
        S.text(nm, 1170, y + 4, lab, size=46, weight=700)
        S.fin([nm + "i", nm], t + 0.45 * k, stagger=0.1)
    S.text("all", 1092, 760, "Appendicitis shows all three", size=40, weight=700, fill=S.acc)
    S.fin("all", S.cue("appendicitis"))


def visceral(S):
    defs(S)
    torso(S)
    tubes = [("st", "Stretch", 1080), ("sp", "Spasm", 1330), ("is", "Ischaemia", 1580)]
    for nm, lab, x in tubes:
        S.text(nm + "l", x + 100, 380, lab, size=36, weight=700, anchor="middle")
        S.el("rect", nm, x=x, y=440, width=200, height=64, rx=32, fill=ORG, stroke=GRAPH, stroke_width=4)
    S.arrow("stU", "M1180,434 L1180,410", color=S.acc, width=5, accent=True)
    S.arrow("stD", "M1180,510 L1180,534", color=S.acc, width=5, accent=True)
    for j, x in enumerate((1380, 1430, 1480)):
        S.el("line", f"ring{j}", x1=x, y1=436, x2=x, y2=508, stroke=S.acc, stroke_width=6, stroke_linecap="round", opacity=0)
    S.path("ves", "M1680,600 C1680,560 1680,540 1680,508", color=PAIN, width=7)
    S.text("hol", 1080, 610, "Stretch, spasm or ischaemia\nof a hollow organ", size=36, weight=700)
    S.text("dull", 1080, 744, "Dull, cramping, poorly localised", size=40, weight=700, fill=S.acc)
    S.text("mid", 1080, 806, "Felt in the midline", size=40, weight=700)
    glow(S, "g", UMB[0], 640, 128, 250)
    S.fin([f"{nm}l" for nm, *_ in tubes], 0.3, stagger=0.12)
    S.show(["st", "sp", "is", "ves"], 0.3, d=0.5)
    t = S.cue("stretch")
    S.to("st", t, 'scaleY:1.45,transformOrigin:"50% 50%"', d=0.7)
    S.draw(["stU", "stD"], t + 0.1, d=0.4)
    t = S.cue("spasm")
    S.show([f"ring{j}" for j in range(3)], t, d=0.2)
    for nm in ("sp", [f"ring{j}" for j in range(3)]):
        S.tl(f'tl.fromTo("{S.sel(nm)}",{{scaleY:1,transformOrigin:"50% 50%"}},{{scaleY:0.55,duration:0.32,yoyo:true,repeat:5,ease:"sine.inOut"}},{t + 0.1:.3f});')
    t = S.cue("ischemia")
    S.to("is", t, f'fill:"{DUSK}"', d=1.0)
    S.to("ves", t, "opacity:0.15", d=1.0)
    S.fin("hol", S.cue("hollow", off=-0.2))
    t = S.cue("dull")
    S.show("g", t, d=1.0)
    pulse(S, "g", t + 0.4, n=4, s1=1.07, d=0.5)
    S.fin("dull", t + 0.2)
    S.fin("mid", S.cue("felt"))


def parietal(S):
    defs(S)
    torso(S)
    x0, x1 = 1080, 1780
    S.g("wall")
    S.el("rect", x=x0, y=330, width=x1 - x0, height=46, fill=SKIN, stroke=GRAPH, stroke_width=3)
    S.el("rect", x=x0, y=376, width=x1 - x0, height=84, fill="#EBDDD6", stroke=GRAPH, stroke_width=3)
    for k in range(4, 23):
        xx = x0 + k * (x1 - x0) / 23
        S.el("line", x1=xx, y1=384, x2=xx, y2=452, stroke="#C9B3A8", stroke_width=2.5)
    S.path(None, f"M{x0},466 L{x1},466", color=GRAPH, width=4)
    S.el("ellipse", cx=1520, cy=584, rx=150, ry=46, fill=ORG, stroke=ORG_E, stroke_width=3)
    S.text(None, x0 + 20, 362, "Skin", size=28, weight=700)
    S.text(None, x0 + 20, 426, "Muscle", size=28, weight=700)
    S.text(None, x0, 514, "Parietal peritoneum", size=30, weight=700)
    S.text(None, 1520, 594, "bowel", size=28, weight=600, fill=MUTE, anchor="middle")
    S.end()
    S.path("inf", "M1300,466 L1660,466", color=PAIN, width=12)
    S.text("infL", 1080, 700, "Inflamed peritoneum", size=40, weight=700, fill=PAIN)
    burst(S, "b", RIF[0], RIF[1], r=28)
    lab_l(S, "shp", 720, "Sharp and\nwell localised", target=(RIF[0] - 26, RIF[1] - 12))
    lab_l(S, "mov", 900, "Worse on\nmovement")
    S.fin("wall", 0.3, d=0.6)
    t = S.cue("inflamed")
    S.fromto("inf", t, "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=0.8)
    S.tl(f'tl.fromTo("{S.sel("inf")}",{{strokeWidth:12}},{{strokeWidth:18,duration:0.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{t + 0.9:.3f});')
    S.fin("infL", S.cue("peritoneum"))
    S.pop("b", S.cue("sharp"), s0=0.3)
    S.fin(["shp", "shpL"], S.cue("well"))
    S.fin("mov", S.cue("worse"))
    t = S.cue("movement")
    S.tl(f'tl.to("{S.sel(["torso", "b"])}",{{x:12,duration:0.25,yoyo:true,repeat:3,ease:"sine.inOut"}},{t:.3f});')
    S.tl(f'tl.to("{S.sel("b")}",{{scale:1.5,transformOrigin:"50% 50%",duration:0.25,yoyo:true,repeat:3,ease:"sine.inOut"}},{t:.3f});')


def referred(S):
    defs(S)
    torso(S)
    cord(S)
    stomach(S, opacity=0)
    S.el("ellipse", "epi", cx=EPI[0], cy=EPI[1], rx=96, ry=46, fill=PAIN, opacity=0)
    S.el("ellipse", "epiO", cx=EPI[0], cy=EPI[1], rx=96, ry=46, fill="none", stroke=PAIN, stroke_width=3, stroke_dasharray="8 6", opacity=0)
    lab_l(S, "far", 452, "Felt at a distant\nskin area", target=(EPI[0] - 98, EPI[1] - 6))
    S.path("brk", f"M1308,{CY0 + 4} L1322,{CY0 + 4} L1322,{CY0 + 3 * CH - 8} L1308,{CY0 + 3 * CH - 8}", color=S.acc, width=4)
    S.text("same", 1346, CY0 + 70, "Same spinal\nsegments", size=36, weight=700, fill=S.acc)
    S.path("som", f"M{CX0},{f(seg_y(1, 0.3))} C1050,{f(seg_y(1, 0.3))} 900,470 {EPI[0] + 98},{EPI[1] + 4}", color=S.acc, width=4, dash="10 8")
    S.text("somL", 960, 418, "skin fibres", size=28, weight=600, fill=MUTE)
    S.path("vis", f"M902,548 C1000,548 1100,{f(seg_y(1, 0.75))} {CX0},{f(seg_y(1, 0.75))}", color=S.acc, width=5, draw=True)
    S.text("visL", 960, 600, "visceral fibres", size=28, weight=600, fill=MUTE)
    S.text("stoL", 820, 668, "Stomach", size=30, weight=700, anchor="middle")
    S.text("ex", 1346, 610, "Stomach: epigastrium,\nT7–T9", size=36, weight=700)
    S.fin("cord", 0.3, d=0.6)
    t = S.cue("distant")
    S.to("epi", t, "opacity:0.28", d=0.6)
    S.show("epiO", t, d=0.6)
    S.fin(["far", "farL"], S.cue("skin"))
    t = S.cue("same")
    light_segs(S, [0, 1, 2], t)
    S.show("brk", t + 0.1, d=0.4)
    S.fin("same", t + 0.3)
    S.fromto("som", S.cue("spinal"), "opacity:0", "opacity:1", d=0.6)
    S.fin("somL", S.cue("segments"))
    S.show(["sto", "stoL"], S.cue("stomach"), d=0.5)
    t = S.cue("refers")
    S.draw("vis", t, d=1.0)
    S.fin("visL", t + 0.4)
    S.tl(f'tl.fromTo("{S.sel("epi")}",{{opacity:0.28}},{{opacity:0.55,duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"}},{S.cue("epigastrium"):.3f});')
    S.fin("ex", S.cue("T7"))


def early(S):
    defs(S)
    torso(S)
    cord(S, opacity=None)
    caecum(S, inflamed=True)
    lab_l(S, "apx", 900, "Appendix", target=(626, 830))
    S.path("vis", f"M662,848 C820,890 1060,{f(seg_y(3, 0.8))} {CX0},{f(seg_y(3, 0.8))}", color=S.acc, width=5, draw=True)
    S.path("som", f"M{CX0},{f(seg_y(3, 0.3))} C1060,{f(seg_y(3, 0.3))} 930,{UMB[1]} {UMB[0] + 122},{UMB[1]}", color=S.acc, width=4, dash="10 8")
    S.text("ent", 1346, seg_y(3) - 10, "Visceral fibres enter\nthe cord at T10–T11", size=34, weight=700, fill=S.acc)
    glow(S, "g", UMB[0], UMB[1], 120, 112)
    lab_l(S, "first", 430, "First pain:\naching,\nperiumbilical", target=(640, 580))
    S.chip("an", 1346, 790, "Anorexia", size=32)
    S.chip("na", 1346 + tw("Anorexia", 32, 700) + 64, 790, "Nausea", size=32)
    S.chip("lf", 1346, 864, "Low fever", size=32)
    w1 = S.chip("o1", 1346, 946, "1  Pain", size=32, fill=PAIN, stroke=PAIN, tcol=PAPER)
    S.arrow("o12", f"M{1346 + w1 + 10},946 L{1346 + w1 + 48},946", color=GRAPH, width=4)
    S.chip("o2", 1346 + w1 + 62, 946, "2  Vomiting", size=32, fill=PAPER, stroke=GRAPH)
    t = S.cue("appendicitis")
    S.pop(["app", "appi"], t, s0=0.7)
    S.fin(["apx", "apxL"], t + 0.3)
    S.draw("vis", S.cue("visceral"), d=1.4)
    t = S.cue("T10")
    light_segs(S, [3, 4], t)
    S.fin("ent", t)
    S.fromto("som", S.cue("first"), "opacity:0", "opacity:1", d=0.6)
    t = S.cue("aching")
    S.show("g", t - 0.3, d=0.9)
    pulse(S, "g", t + 0.3, n=3, s1=1.08, d=0.5)
    S.fin(["first", "firstL"], t)
    S.pop("an", S.cue("anorexia"), s0=0.8)
    S.pop("na", S.cue("nausea"), s0=0.8)
    S.pop("lf", S.cue("low"), s0=0.8)
    S.pop("o1", S.cue("pain comes"), s0=0.8)
    S.draw("o12", S.cue("before"), d=0.3)
    S.pop("o2", S.cue("vomiting"), s0=0.8)


def late(S):
    defs(S)
    torso(S)
    caecum(S, inflamed=True)
    glow(S, "g", UMB[0], UMB[1], 120, 112, opacity=1)
    S.el("ellipse", "pp", cx=RIF[0] + 8, cy=RIF[1] + 18, rx=84, ry=76, fill=PAIN, opacity=0)
    S.el("ellipse", "ppO", cx=RIF[0] + 8, cy=RIF[1] + 18, rx=84, ry=76, fill="none", stroke=PAIN, stroke_width=4, opacity=0)
    lab_l(S, "ppL", 640, "Parietal peritoneum\ninflamed", target=(RIF[0] - 60, RIF[1] - 34))
    migration(S, "mig")
    burst(S, "b", RIF[0], RIF[1], r=30)
    lab_l(S, "shp", 880, "Pain becomes sharp,\nlocalises to the\nright iliac fossa", target=(RIF[0] - 32, RIF[1] + 10))
    bx0, bx1, by = 1080, 1720, 620

    def BX(v):
        return bx0 + (bx1 - bx0) * v / 100
    S.text("mg", bx0, 520, "Migration seen in", size=36, weight=700)
    S.text("mg2", bx0, 570, "50–60% of patients", size=44, weight=700, fill=PAIN)
    S.g("bar")
    S.el("rect", x=bx0, y=by, width=bx1 - bx0, height=26, rx=13, fill=RULE)
    for v in (0, 50, 100):
        S.el("line", x1=BX(v), y1=by + 34, x2=BX(v), y2=by + 46, stroke=GRAPH, stroke_width=3)
        S.text(None, BX(v), by + 82, f"{v}%", size=30, weight=600, fill=GRAPH, anchor="middle")
    S.end()
    S.el("rect", "rng", x=BX(50), y=by - 6, width=BX(60) - BX(50), height=38, rx=8, fill=PAIN)
    S.text("rngL", BX(60) + 12, by + 82, "60%", size=30, weight=700, fill=PAIN)
    t = S.cue("parietal")
    S.to("pp", t, "opacity:0.16", d=0.6)
    S.show("ppO", t, d=0.6)
    S.fin(["ppL", "ppLL"], S.cue("inflamed"))
    t = S.cue("becomes")
    S.draw("mig", t, d=1.2)
    S.to("g", t, f'x:{RIF[0] - UMB[0]},y:{RIF[1] - UMB[1]},scale:0.3,transformOrigin:"50% 50%",opacity:0', d=1.4, ease="power2.in")
    t = S.cue("sharp")
    S.pop("b", t + 0.2, s0=0.3)
    S.tl(f'tl.to("{S.sel("b")}",{{scale:1.25,transformOrigin:"50% 50%",duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{t + 1.4:.3f});')
    S.fin(["shp", "shpL"], S.cue("localizes"))
    t = S.cue("migration")
    S.fin(["mg", "mg2"], t, stagger=0.3)
    S.fin("bar", S.cue("seen"))
    S.fromto("rng", S.cue("50"), "opacity:0,scaleX:0,transformOrigin:'0% 50%'", "opacity:1,scaleX:1", d=0.6)
    S.fin("rngL", S.cue("60"))


def mini_caecum(S, name, x, y, kind):
    """Small caecum with the appendix behind it (retrocaecal) or hanging into the pelvis (pelvic)."""
    S.g(name)
    if kind == "retro":    # appendix drawn first, then the caecum over it, partly see-through
        S.path(None, f"M{x + 46},{y + 102} C{x + 56},{y + 70} {x + 54},{y + 34} {x + 44},{y + 6}", color=PAIN, width=11)
    S.path(None, f"M{x},{y} L{x},{y + 70} C{x},{y + 104} {x + 22},{y + 116} {x + 40},{y + 113} "
                 f"C{x + 60},{y + 109} {x + 66},{y + 90} {x + 63},{y + 70} L{x + 63},{y} Z",
           color=ORG_E, width=3, fill=ORG, extra='fill-opacity="0.82"')
    if kind != "retro":
        S.path(None, f"M{x + 50},{y + 108} C{x + 74},{y + 136} {x + 104},{y + 146} {x + 136},{y + 146}", color=PAIN, width=11)
    S.end()


def signs(S):
    defs(S)
    torso(S)
    caecum(S, inflamed=True)
    S.g("tgt", opacity=0)
    for r_ in (34, 20):
        S.el("circle", cx=RIF[0], cy=RIF[1], r=r_, fill="none", stroke=PAIN, stroke_width=3)
    S.el("circle", cx=RIF[0], cy=RIF[1], r=6, fill=PAIN)
    S.end()
    lab_l(S, "tL", 720, "McBurney's\npoint", target=(RIF[0] - 36, RIF[1] - 8))
    x0 = 1060
    S.chip("c1", x0, 360, "McBurney's point tenderness", size=34)
    S.chip("c2", x0, 438, "Rovsing's sign", size=34)
    S.chip("c3", x0 + tw("Rovsing's sign", 34, 700) + 64, 438, "Positive cough test", size=34)
    S.chip("c4", x0, 516, "Guarding", size=34)
    mini_caecum(S, "m1", x0 + 30, 582, "retro")
    mini_caecum(S, "m2", x0 + 390, 582, "pelvic")
    S.text("m1L", x0, 772, "Psoas sign", size=32, weight=700)
    S.text("m1L2", x0, 812, "retrocaecal appendix", size=30, weight=600, fill=GRAPH)
    S.text("m2L", x0 + 360, 772, "Obturator sign", size=32, weight=700)
    S.text("m2L2", x0 + 360, 812, "pelvic appendix", size=30, weight=600, fill=GRAPH)
    l1, l2 = "High fever with rigors in the first 24 h:", "appendicitis unlikely"
    cw = max(tw(l1, 32, 600), tw(l2, 38, 700)) + 56
    S.g("card")
    S.el("rect", x=x0, y=846, width=cw, height=114, rx=20, fill=PAPER, stroke=PAIN, stroke_width=4)
    S.text(None, x0 + 28, 892, l1, size=32, weight=600, fill=GRAPH)
    S.end()
    S.text("cl2", x0 + 28, 940, l2, size=38, weight=700, fill=PAIN)
    t = S.cue("McBurney's")
    S.pop("tgt", t, s0=0.5)
    S.tl(f'tl.to("{S.sel("tgt")}",{{scale:1.18,transformOrigin:"50% 50%",duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"}},{t + 0.6:.3f});')
    S.pop("c1", t, s0=0.8)
    S.fin(["tL", "tLL"], S.cue("tenderness"))
    S.pop("c2", S.cue("rovsing's"), s0=0.8)
    S.pop("c3", S.cue("positive"), s0=0.8)
    S.pop("c4", S.cue("guarding"), s0=0.8)
    S.fin(["m1", "m1L"], S.cue("psoas"), stagger=0.15)
    S.fin(["m2", "m2L"], S.cue("obturator"), stagger=0.15)
    S.fin("m1L2", S.cue("retrocecal"))
    S.fin("m2L2", S.cue("pelvic"))
    S.fin("card", S.cue("high"))
    S.fin("cl2", S.cue("makes"))
    S.tl(f'tl.fromTo("{S.sel("cl2")}",{{scale:1}},{{scale:1.06,transformOrigin:"0% 50%",duration:0.3,yoyo:true,repeat:1,ease:"sine.inOut"}},{S.cue("unlikely"):.3f});')


def ddx(S):
    defs(S)
    torso(S)
    S.el("ellipse", "reg", cx=UMB[0], cy=UMB[1], rx=118, ry=104, fill=S.soft, stroke=S.acc, stroke_width=3, stroke_dasharray="9 7", opacity=0)
    lab_l(S, "regL", 600, "Periumbilical", target=(UMB[0] - 120, UMB[1] - 14))
    S.path("ao", "M700,430 L700,646 M700,646 C690,690 664,720 640,760 M700,646 C710,690 736,720 760,760", color="#D8B9B0", width=16)
    S.el("ellipse", "an", cx=700, cy=575, rx=30, ry=44, fill="#E7C3B8", stroke=PAIN, stroke_width=4, opacity=0)
    lab_l(S, "aoL", 470, "Aorta", target=(690, 470), size=30, fill=GRAPH)
    x0 = 1060
    S.text("h1", x0, 352, "Periumbilical pain:", size=34, weight=700, fill=GRAPH)
    S.chip("k0", x0, 416, "Early appendicitis", size=34)
    S.chip("k1", x0 + tw("Early appendicitis", 34, 700) + 64, 416, "Gastroenteritis", size=34)
    S.chip("k2", x0, 494, "Small-bowel obstruction", size=34)
    S.chip("k3", x0, 572, "Ruptured aortic aneurysm (elderly)", size=34, stroke=PAIN)
    S.text("h2", x0, 692, "Can mimic appendicitis:", size=34, weight=700, fill=GRAPH)
    S.chip("m0", x0, 756, "Mesenteric adenitis", size=34, fill=S.soft)
    S.chip("m1", x0, 834, "Meckel's diverticulitis", size=34, fill=S.soft)
    t = S.cue("periumbilical")
    S.show("reg", t, d=0.6)
    S.fin(["regL", "regLL"], t + 0.2)
    S.fin("h1", S.cue("not"))
    S.pop("k0", S.cue("appendicitis"), s0=0.8)
    S.pop("k1", S.cue("gastroenteritis"), s0=0.8)
    S.pop("k2", S.cue("small"), s0=0.8)
    S.fin(["ao", "aoL", "aoLL"], S.cue("elderly"))
    t = S.cue("ruptured")
    S.pop("an", t, s0=0.4)
    S.pop("k3", t, s0=0.8)
    t = S.cue("mesenteric")
    S.fin("h2", t - 0.3)
    S.pop("m0", t, s0=0.8)
    S.pop("m1", S.cue("diverticulitis", off=-0.4), s0=0.8)
    S.to(["m0-r", "m1-r"], S.cue("mimic"), f'stroke:"{PAIN}"', d=0.4)


def take(S):
    defs(S)
    torso(S)
    caecum(S, inflamed=True)
    glow(S, "g", UMB[0], UMB[1], 120, 112)
    S.text("v1", 980, 600, "First: visceral pain,", size=40, weight=700)
    S.text("v2", 980, 650, "around the navel", size=40, weight=700, fill=PAIN)
    S.path("vL", f"M972,612 L{UMB[0] + 124},{UMB[1] - 4}", color=GRAPH, width=2.5)
    migration(S, "mig")
    burst(S, "b", RIF[0], RIF[1], r=30)
    lab_l(S, "p1", 860, "Then: parietal pain,\nright iliac fossa", target=(RIF[0] - 32, RIF[1] + 8), size=34)
    S.tl(f'tl.fromTo("{S.sel(["app", "appi"])}",{{scale:1}},{{scale:1.15,transformOrigin:"50% 50%",duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"}},{S.cue("source"):.3f});')
    t = S.cue("first")
    S.show("g", t, d=0.8)
    pulse(S, "g", t + 0.4, n=2, s1=1.08, d=0.45)
    S.fin(["v1", "v2", "vL"], S.cue("visceral"), stagger=0.15)
    S.draw("mig", S.cue("then"), d=1.0)
    t = S.cue("parietal")
    S.pop("b", t + 0.3, s0=0.3)
    S.fin(["p1", "p1L"], t + 0.5)
    S.tl(f'tl.to("{S.sel("b")}",{{scale:1.2,transformOrigin:"50% 50%",duration:0.35,yoyo:true,repeat:3,ease:"sine.inOut"}},{S.cue("peritoneum"):.3f});')


SCENES = {"three": three, "visceral": visceral, "parietal": parietal, "referred": referred, "early": early,
          "late": late, "signs": signs, "ddx": ddx, "take": take}
