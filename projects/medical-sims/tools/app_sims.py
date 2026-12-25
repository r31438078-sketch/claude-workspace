"""Add the four simulations to the study app's content: python3 app_sims.py <v7 dir> <v8 dir>

Copies the v7 app files into the v8 dir, puts each simulation's 720p web copy, poster and captions under sim/,
and adds DATA.sims to content.json (after "videos"). Nothing else in content.json changes; the script checks that.
"""
import json, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DST = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])

# Quick check after each simulation: items that test what the video shows (checked against its labels).
QUIZ = {
    "sim-fever": [["card", "F01"], ["card", "F02"], ["card", "F04"], ["card", "F05"]],
    "sim-cough": [["mcq", "Q18"], ["card", "C60"], ["card", "C61"]],
    "sim-abd": [["mcq", "AQ33"], ["mcq", "AQ34"], ["card", "D39"]],
    "sim-fs": [["mcq", "FQ29"], ["mcq", "FQ01"], ["mcq", "FQ45"], ["mcq", "FQ07"]],
}
DLNAME = {"sim-fever": "Fever_simulation", "sim-cough": "Cough_simulation", "sim-abd": "Abdominal_pain_simulation",
          "sim-fs": "Febrile_seizure_simulation"}


def duration(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         check=True, capture_output=True, text=True).stdout
    return round(float(out), 2)


def main():
    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST)
    raw = (SRC / "content.json").read_text()
    data = json.loads(raw)
    mcq = {q["id"] for q in data["mcqs"]}
    card = {c["id"]: c for c in data["cards"]}
    specs = json.loads((ROOT / "tools" / "specs.json").read_text())
    (DST / "sim").mkdir()
    sims = []
    for sp in specs:
        sid, ch = sp["id"], sp["ch"]
        out = ROOT / "out" / sid
        timing = json.loads((ROOT / "audio" / sid / "timing.json").read_text())
        shutil.copy(out / f"{sid}-720.mp4", DST / "sim" / f"{ch}.mp4")
        shutil.copy(out / f"{sid}.jpg", DST / "sim" / f"{ch}.jpg")
        shutil.copy(out / f"{sid}.vtt", DST / "sim" / f"{ch}.vtt")
        for kind, i in QUIZ[sid]:
            assert (i in mcq) if kind == "mcq" else (i in card and card[i]["ch"] == ch), (sid, kind, i)
        assert len(sp["scenes"]) == len(timing["scenes"])
        full = sp["title"]
        sims.append({
            "id": sid, "ch": ch, "title": full, "short": full.split(": ", 1)[-1], "blurb": sp["blurb"],
            "src": f"sim/{ch}.mp4", "poster": f"sim/{ch}.jpg", "vtt": f"sim/{ch}.vtt",
            "dur": duration(DST / "sim" / f"{ch}.mp4"), "dlName": DLNAME[sid] + "_720p.mp4",
            "scenes": [{"n": k + 1, "title": sc["title"], "start": round(tm["start"], 2), "len": round(tm["len"], 2),
                        "objective": sc["objective"], "labels": sc["labels"], "audit": sc["audit"], "src": sc["src"]}
                       for k, (sc, tm) in enumerate(zip(sp["scenes"], timing["scenes"]))],
            "cues": [{"s": round(c["s"], 2), "e": round(c["e"], 2), "text": c["text"]}
                     for c in json.loads((out / f"{sid}.cues.json").read_text())],
            "quiz": QUIZ[sid],
        })
    audit = {a["id"] for a in data["audit"]}
    for s in sims:
        for sc in s["scenes"]:
            missing = [a for a in sc["audit"] if a not in audit]
            assert not missing, (s["id"], sc["title"], missing)
    new = {}
    for k, v in data.items():
        new[k] = v
        if k == "videos":
            new["sims"] = sims
    text = json.dumps(new, separators=(",", ":"), ensure_ascii=False)
    back = json.loads(text)
    assert {k: v for k, v in back.items() if k != "sims"} == data, "existing content changed"
    (DST / "content.json").write_text(text)
    for s in sims:
        print(s["id"], s["src"], s["dur"], "s,", len(s["scenes"]), "scenes,", len(s["cues"]), "cues, quiz", s["quiz"])
    print("content.json", len(raw), "->", len(text), "bytes")


if __name__ == "__main__":
    main()
