"""Master the rendered simulations for the app: python3 master.py [--captions-only] [sim-id ...]

For each sim: narration loudness-normalised in two passes (-16 LUFS, -1.5 dBTP, 48 kHz) over the
untouched video stream (1080p), a 720p web copy, a poster, and VTT/SRT captions timed to the words.

Captions: the narration is re-cut into sentences and clauses across the TTS line breaks, so no caption is a
stray word; each caption fits two lines of 42 characters and is timed by the spoken words (faster-whisper word
timestamps aligned to the script, gaps interpolated within the narration line's own start and end).
"""
import difflib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTER_AT = {"sim-fever": 75.0, "sim-cough": 47.5, "sim-abd": 50.8, "sim-fs": 106.1}
LINE, MIN_PART = 42, 16


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def loudnorm_args(wav):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
               "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    return (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")


def tok(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def timed_words(timing, words):
    """Each script word with a start and end time: whisper words matched to the script, the rest interpolated."""
    cues = timing["cues"]
    nar = [[w, ci, None, None] for ci, c in enumerate(cues) for w in c["text"].split()]
    sm = difflib.SequenceMatcher(None, [tok(x[0]) for x in nar], [tok(x[0]) for x in words], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            n, (_, s, e) = nar[blk.a + k], words[blk.b + k]
            c = cues[n[1]]
            if c["s"] - 0.4 <= s <= c["e"] + 0.4:  # a match outside its own line is a false match
                n[2], n[3] = s, e
    last = 0.0
    for n in nar:  # keep times in order
        if n[2] is not None:
            if n[2] < last:
                n[2] = n[3] = None
            else:
                last = n[3]
    i = 0
    while i < len(nar):
        if nar[i][2] is not None:
            i += 1
            continue
        j = i
        while j < len(nar) and nar[j][2] is None:
            j += 1
        left = nar[i - 1][3] if i else cues[nar[i][1]]["s"]
        right = nar[j][2] if j < len(nar) else cues[nar[j - 1][1]]["e"]
        left = max(left, cues[nar[i][1]]["s"]) if i == 0 or nar[i - 1][1] != nar[i][1] else left
        right = max(right, left)
        lens = [len(nar[k][0]) + 1 for k in range(i, j)]
        tot, acc = sum(lens), 0
        for k, ln in zip(range(i, j), lens):
            nar[k][2] = left + (right - left) * acc / tot
            acc += ln
            nar[k][3] = left + (right - left) * acc / tot
        i = j
    return [(w, s, e) for w, _, s, e in nar]


SMALL = {"a", "an", "the", "at", "of", "to", "in", "on", "and", "or", "with", "by", "for", "from", "as", "is"}


def badbreak(left, right):
    """Penalty for a break between two words: keep a number with what follows, and small words with the next word."""
    p = 0
    if re.match(r"^\d[\d.,–-]*$", left):
        p += 25
    if left.lower() in SMALL:
        p += 8
    return p


def fits(words):
    s = " ".join(words)
    if len(s) <= LINE:
        return True
    return any(len(" ".join(words[:i])) <= LINE and len(" ".join(words[i:])) <= LINE for i in range(1, len(words)))


def split_caption(words):
    """Split a run of words into captions that each fit two lines, balanced, preferring clause breaks."""
    if fits(words):
        return [words]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if len(a) < MIN_PART or len(b) < MIN_PART:
            continue
        score = abs(len(a) - len(b)) + (0 if re.search(r"[,;:]$", words[i - 1]) else 40) + badbreak(words[i - 1], words[i])
        if best is None or score < best[0]:
            best = (score, i)
    i = best[1] if best else len(words) // 2
    return split_caption(words[:i]) + split_caption(words[i:])


def wrap(s):
    """Two balanced lines of at most LINE characters."""
    if len(s) <= LINE:
        return s
    words = s.split()
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        score = max(len(a), len(b)) + (0 if len(a) <= LINE and len(b) <= LINE else 100) + badbreak(words[i - 1], words[i]) \
            - (4 if re.search(r"[,;:]$", words[i - 1]) else 0)
        if best is None or score < best[0]:
            best = (score, a + "\n" + b)
    return best[1]


def captions(sid):
    timing = json.loads((ROOT / "audio" / sid / "timing.json").read_text())
    words = json.loads((ROOT / "audio" / sid / "words.json").read_text())
    tw = timed_words(timing, words)
    sentences, cur = [], []
    for k, (w, s, e) in enumerate(tw):
        cur.append(k)
        if re.search(r"[.?!]$", w):
            sentences.append(cur)
            cur = []
    if cur:
        sentences.append(cur)
    caps = []
    for sent in sentences:
        idx = {id(x): x for x in []}
        parts = split_caption([tw[k][0] for k in sent])
        pos = 0
        for p in parts:
            ks = sent[pos:pos + len(p)]
            pos += len(p)
            caps.append([tw[ks[0]][1], tw[ks[-1]][2], " ".join(p)])
    out = []
    for i, (a, b, t) in enumerate(caps):
        nxt = caps[i + 1][0] if i + 1 < len(caps) else b + 1.0
        b = max(b, min(a + 1.0, nxt - 0.05))  # at least a second on screen when there is room
        out.append((round(a, 3), round(min(b + 0.3, nxt - 0.02), 3), t))
    return out


def ts(t, sep):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def write_captions(sid, d):
    cues = captions(sid)
    (d / f"{sid}.vtt").write_text("WEBVTT\n\n" + "\n".join(
        f"{i + 1}\n{ts(a, '.')} --> {ts(b, '.')}\n{wrap(t)}\n" for i, (a, b, t) in enumerate(cues)))
    (d / f"{sid}.srt").write_text("\n".join(
        f"{i + 1}\n{ts(a, ',')} --> {ts(b, ',')}\n{wrap(t)}\n" for i, (a, b, t) in enumerate(cues)))
    (d / f"{sid}.cues.json").write_text(json.dumps([{"s": a, "e": b, "text": t} for a, b, t in cues], ensure_ascii=False))
    return cues


def main(args):
    only = "--captions-only" in args
    ids = [a for a in args if not a.startswith("--")] or ["sim-fever", "sim-cough", "sim-abd", "sim-fs"]
    for sid in ids:
        d = ROOT / "out" / sid
        if not only:
            src, wav = d / "render.mp4", ROOT / "audio" / sid / "narration.wav"
            m1080, m720, poster = d / f"{sid}-1080.mp4", d / f"{sid}-720.mp4", d / f"{sid}.jpg"
            af = loudnorm_args(wav) + ",aresample=48000,apad"
            run(["ffmpeg", "-y", "-hide_banner", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-af", af, "-ac", "2", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(m1080)])
            run(["ffmpeg", "-y", "-hide_banner", "-i", str(m1080), "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264",
                 "-preset", "slow", "-crf", "21", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "30", "-keyint_min", "30",
                 "-sc_threshold", "0", "-c:a", "copy", "-movflags", "+faststart", str(m720)])
            run(["ffmpeg", "-y", "-hide_banner", "-ss", str(POSTER_AT[sid]), "-i", str(m1080), "-frames:v", "1",
                 "-vf", "scale=1280:720:flags=lanczos", "-q:v", "3", str(poster)])
        cues = write_captions(sid, d)
        print(sid, "->", f"{len(cues)} captions" + ("" if only else ", masters, web copy and poster"), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
