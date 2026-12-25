"""Listen back to each narration with faster-whisper and flag lines whose words
don't match the subtitle (a sign of mispronunciation).

Usage: <venv>/bin/python check_say.py sim-id [...]
"""
import json, pathlib, re, sys, difflib
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = pathlib.Path(__file__).parent
VOCAB = ("cough, pharynx, pyrogens, endotoxin, myeloid, endothelial, IL-1, IL-6, TNF, OVLT, circumventricular, PGE2, EP3, cAMP, "
         "cyclooxygenase, antipyretics, defervescence, NSAIDs, hyperthermia, carina, vagus, superior laryngeal, "
         "nucleus tractus solitarius, epiglottis, intercostal, mmHg, mucociliary, cilia, pharynx, ACE inhibitors, "
         "bradykinin, ARBs, ischaemia, parietal, peritoneum, epigastrium, T7, T9, T10, T11, periumbilical, iliac fossa, "
         "McBurney's, Rovsing's, psoas, obturator, retrocaecal, mesenteric adenitis, Meckel's diverticulitis, aneurysm, "
         "tonic-clonic, status epilepticus, benzodiazepine, bag-valve-mask, cannula, fosphenytoin, valproate, levetiracetam, "
         "mitochondrial")

NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
       "8": "eight", "9": "nine", "10": "ten", "11": "eleven", "12": "twelve", "15": "fifteen", "18": "eighteen",
       "20": "twenty", "24": "twenty four", "30": "thirty", "38": "thirty eight", "50": "fifty", "60": "sixty",
       "100": "hundred", "200": "two hundred", "300": "three hundred"}


def norm(text):
    t = text.lower().replace("°c", " degrees").replace("%", " percent").replace("–", " to ")
    t = re.sub(r"(\d)\.(\d)", r"\1 point \2", t)
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    out = []
    for w in t.split():
        w = w.strip("'")
        if w.endswith("'s"):
            w = w[:-2]
        out.extend(NUM.get(w, w).split())
    return [w for w in out if w not in {"a", "the", "and", "of", "one"}]


def main(ids):
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    for sid in ids:
        d = HERE.parent / "audio" / sid
        timing = json.loads((d / "timing.json").read_text())
        audio, sr = sf.read(str(d / "narration.wav"), dtype="float32")
        try:
            from scipy.signal import resample_poly
            audio16 = resample_poly(audio, 2, 3).astype(np.float32)
        except ImportError:
            x = np.arange(0, len(audio), 1.5)
            audio16 = np.interp(x, np.arange(len(audio)), audio).astype(np.float32)
        assert sr == 24000
        segs, _ = model.transcribe(audio16, language="en", word_timestamps=True,
                                   initial_prompt=VOCAB, beam_size=5)
        words = [w for s in segs for w in s.words]
        print(f"===== {sid}", flush=True)
        bad = 0
        for sc in timing["scenes"]:
            for ln in sc["lines"]:
                s0, e0 = sc["start"] + ln["s"] - 0.15, sc["start"] + ln["e"] + 0.15
                heard = " ".join(w.word for w in words if w.start >= s0 and w.end <= e0)
                a, b = norm(ln["sub"]), norm(heard)
                r = difflib.SequenceMatcher(a=a, b=b).ratio()
                if r < 0.93:
                    bad += 1
                    diff = [f"-{x}" for x in a if x not in b] + [f"+{x}" for x in b if x not in a]
                    print(f"  [{r:.2f}] scene {sc['n']} '{ln['sub']}'\n         heard: '{heard.strip()}'\n         diff: {' '.join(diff)}", flush=True)
        print(f"  {bad} line(s) to review", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
