"""Step 2 - word timings for the captions.
usage: transcribe.py <plan.py>
Transcribes the VO with mlx-whisper (word timestamps), then aligns the timings onto the SCRIPT's
plain read-aloud text. Captions always use the script's words (Whisper mishears names, e.g.
"Porus" -> "Porras"); Whisper only supplies the timing. Writes <edit>/words.json."""
import os, re, sys, json, difflib, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan

p = load_plan(sys.argv[1])

def script_tokens(path):
    t = open(path).read()
    m = re.search(r"##[^\n]*plain[^\n]*\n(.*?)(?:\n---|\n## |\Z)", t, re.S | re.I)
    body = m.group(1) if m else t
    body = re.sub(r"\[[^\]]*\]", "", body)      # ElevenLabs tags like [warmly]
    body = re.sub(r"\([^)]*\)", "", body)       # stage notes in brackets
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    return body.split()

norm = lambda s: re.sub(r"[^a-z0-9\u0900-\u097f]", "", s.lower())
toks = script_tokens(p.SCRIPT)

wav = os.path.join(p.WORK, "vo16.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p.VO, "-ar", "16000", "-ac", "1", wav], check=True)
import mlx_whisper
r = mlx_whisper.transcribe(wav, path_or_hf_repo=getattr(p, "WHISPER_MODEL", "mlx-community/whisper-large-v3-turbo"),
                           word_timestamps=True, language=getattr(p, "LANGUAGE", None))
heard = [dict(w=x["word"].strip(), s=float(x["start"]), e=float(x["end"])) for s in r["segments"] for x in s["words"]]

# Align script tokens to heard words; unmatched script words get interpolated times.
sm = difflib.SequenceMatcher(a=[norm(t) for t in toks], b=[norm(h["w"]) for h in heard], autojunk=False)
times = [None] * len(toks)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        times[a + k] = (heard[b + k]["s"], heard[b + k]["e"])
known = [i for i, t in enumerate(times) if t]
for i in range(len(toks)):
    if times[i] is None:
        prv = max([k for k in known if k < i], default=None); nxt = min([k for k in known if k > i], default=None)
        s0 = times[prv][1] if prv is not None else 0.0
        s1 = times[nxt][0] if nxt is not None else s0 + 0.4
        span = [k for k in range(len(toks)) if (prv is None or k > prv) and (nxt is None or k < nxt)]
        j = span.index(i); step = (s1 - s0) / len(span)
        times[i] = (s0 + j * step, s0 + (j + 1) * step)

words = [dict(t=t, s=round(a, 2), e=round(b, 2)) for t, (a, b) in zip(toks, times)]
json.dump(words, open(os.path.join(p.EDIT, "words.json"), "w"), indent=0, ensure_ascii=False)
miss = len(toks) - len(known)
print(f"{len(toks)} script words, {len(heard)} heard, {len(known)} matched, {miss} interpolated")
if miss:
    print("interpolated (check these against the VO):", [toks[i] for i in range(len(toks)) if i not in known][:30])
print("VO ends at", words[-1]["e"], "s")
print(" ".join(f"{w['t']}@{w['s']}" for w in words))
