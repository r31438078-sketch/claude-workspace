"""Word-level timings for a narration, so labels can appear on the spoken word.

Usage: <venv>/bin/python words.py sim-id [...]  ->  audio/<sim>/words.json  [[word, start, end], ...]
"""
import json, pathlib, sys
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from check_say import VOCAB

HERE = pathlib.Path(__file__).parent


def main(ids):
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    for sid in ids:
        d = HERE.parent / "audio" / sid
        audio, sr = sf.read(str(d / "narration.wav"), dtype="float32")
        assert sr == 24000
        x = np.arange(0, len(audio), 1.5)
        audio16 = np.interp(x, np.arange(len(audio)), audio).astype(np.float32)
        segs, _ = model.transcribe(audio16, language="en", word_timestamps=True, initial_prompt=VOCAB, beam_size=5)
        words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
        (d / "words.json").write_text(json.dumps(words))
        print(sid, len(words), "words", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
