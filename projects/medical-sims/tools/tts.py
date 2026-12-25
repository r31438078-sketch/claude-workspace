"""Synthesise the narration with Kokoro (af_heart, 0.95x), one sentence at a time,
with real pauses, and write per-video WAVs plus exact timings for scenes and captions.

Usage: <venv>/bin/python tts.py [sim-id ...]
Writes ../audio/<sim>/narration.wav (24 kHz mono) and ../audio/<sim>/timing.json.
"""
import json, pathlib, sys, re
import numpy as np
import soundfile as sf
from kokoro import KPipeline

HERE = pathlib.Path(__file__).parent
SR = 24000
VOICE, SPEED = "af_heart", 0.95
LEAD_FIRST, LEAD = 0.9, 0.45     # silence before the first line of the first / other scenes
TAIL = 0.9                        # extra silence at the end of each scene
GAP_STOP, GAP_COMMA = 0.42, 0.24  # pauses after a sentence / after a clause line


def trim(a, thr=0.008, keep=0.04):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    k = int(keep * SR)
    return a[max(0, idx[0] - k): min(len(a), idx[-1] + k)]


def chunks(text, limit=84):
    """Split a subtitle into caption chunks of <= limit chars, preferring punctuation breaks."""
    words, out, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > limit:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    # rebalance two chunks so the second is not a tiny orphan
    if len(out) == 2 and len(out[1]) < 22:
        ws = text.split(); best = None
        for i in range(1, len(ws)):
            a, b = " ".join(ws[:i]), " ".join(ws[i:])
            if len(a) <= limit and len(b) <= limit:
                score = abs(len(a) - len(b)) - (12 if re.search(r"[,;:]$", a) else 0)
                if best is None or score < best[0]:
                    best = (score, [a, b])
        if best:
            out = best[1]
    return out


def main(ids):
    specs = json.loads((HERE / "specs.json").read_text())
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    for sim in specs:
        if ids and sim["id"] not in ids:
            continue
        outdir = HERE.parent / "audio" / sim["id"]
        outdir.mkdir(parents=True, exist_ok=True)
        pieces, t, scenes, cues = [], 0.0, [], []
        for si, sc in enumerate(sim["scenes"]):
            s0 = t
            lead = LEAD_FIRST if si == 0 else LEAD
            pieces.append(np.zeros(int(lead * SR), np.float32)); t += lead
            lines = []
            for li, ln in enumerate(sc["lines"]):
                text = ln.get("say") or ln["sub"]
                audio = np.concatenate([np.asarray(r.audio, dtype=np.float32) for r in pipe(text, voice=VOICE, speed=SPEED)])
                audio = trim(audio)
                st, dur = t, len(audio) / SR
                pieces.append(audio); t += dur
                lines.append({"s": round(st - s0, 3), "e": round(t - s0, 3), "sub": ln["sub"]})
                # captions: proportional split of the line's time by characters
                parts = chunks(ln["sub"]); tot = sum(len(p) for p in parts); cs = st
                for p in parts:
                    ce = cs + dur * len(p) / tot
                    cues.append({"s": round(cs, 3), "e": round(ce, 3), "text": p}); cs = ce
                last = li == len(sc["lines"]) - 1
                gap = GAP_COMMA if re.search(r"[,;:]$", ln["sub"].strip()) else GAP_STOP
                if last:
                    gap += TAIL
                pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
            scenes.append({"n": sc["n"], "key": sc["key"], "start": round(s0, 3), "len": round(t - s0, 3), "lines": lines})
            print(f"{sim['id']} scene {sc['n']} {sc['key']}: {t - s0:.1f}s", flush=True)
        wav = np.concatenate(pieces)
        sf.write(outdir / "narration.wav", wav, SR, subtype="PCM_16")
        timing = {"id": sim["id"], "total": round(t, 3), "scenes": scenes, "cues": cues,
                  "voice": f"Kokoro {VOICE} {SPEED}x"}
        (outdir / "timing.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False))
        print(f"== {sim['id']}: {t:.1f}s, {len(cues)} caption cues", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
