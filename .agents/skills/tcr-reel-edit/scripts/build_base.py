"""Step 4 - cut, reframe and join the shots into a silent 1080x1920 base video (<work>/base.mp4).
usage: build_base.py <plan.py>

Motion rules (learned on Reel 01, measured against reference reels):
- AI clips (Grok/Flow) start almost frozen for 0.2-1.8 s. Each clip's motion onset is measured and
  its frozen start is skipped. Never cut to frame 0 of a generated clip.
- Shots taken from the same clip run on continuously (action carries across punch-ins).
- If a clip is too short for all its shots it is slowed slightly (not below MIN_SPEED) rather than
  reusing its frozen start.
- Every shot gets a continuous camera move (push-in or pull-out + sideways drift, alternating),
  so no frame is ever static. Target: 0 s near-still, median motion >= 6 (review.py motion).
- Image shots ("S10.png") get the same camera move.
- WATERMARK_BOTTOM crops a bottom watermark (Grok = 0.031) out of every clip shot.
"""
import subprocess, os, sys
from collections import defaultdict
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan, probe

p = load_plan(sys.argv[1])
FPS = p.FPS
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")

def clip_path(c):
    if c.lower().endswith(IMG_EXT): return os.path.join(p.IMAGES, c)
    return os.path.join(p.CLIPS, c if os.path.splitext(c)[1] else c + ".mp4")

def motion_onset(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24; prev = None; m = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (88, 160)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None: m.append(np.abs(g - prev).mean())
        prev = g
    m = np.array(m); med = np.median(m); w = max(1, int(fps / 4))
    return next((round(i / fps, 2) for i in range(len(m) - w) if m[i:i + w].mean() >= 0.4 * med), 0.0)

# Where each clip's shots start, and at what speed.
need = defaultdict(float)
for a, b, clip, *_ in p.SHOTS:
    if not clip.lower().endswith(IMG_EXT): need[clip] += b - a
src_of, speed_of, limit_of = {}, {}, {}
for clip, n in need.items():
    w, h, dur = probe(clip_path(clip)); dur -= 0.04
    on = motion_onset(clip_path(clip)); avail = dur - on
    speed = max(p.MIN_SPEED, min(1.0, avail / n))
    start = max(0.0, dur - n * speed) if n * speed > avail else on
    src_of[clip], speed_of[clip] = start, speed
    crop_h = min(h, w * 16 / 9)
    limit_of[clip] = min(1.0, h * (1 - p.WATERMARK_BOTTOM) / crop_h)   # usable fraction of the 9:16 crop
    warn = "  << NOT ENOUGH FOOTAGE: frozen start will show, or add/reassign a shot" if n * p.MIN_SPEED > avail + 0.05 else ""
    print(f"{clip}: frozen start {on:.2f}s, needs {n:.2f}s of {dur:.2f}s -> start {start:.2f}s at {speed:.2f}x{warn}")

parts = []
for i, (a, b, clip, z, fx, fy, z0) in enumerate(p.SHOTS):
    n = round(b * FPS) - round(a * FPS)
    k = f"on/{max(1, n - 1)}"
    is_img = clip.lower().endswith(IMG_EXT)
    lim = 1.0 if is_img else limit_of[clip]
    if lim < 1: z = max(z, 1 / lim + 0.01)                  # zoom enough to keep the watermark out
    push = min(0.18, max(0.08, 0.05 * (b - a)))
    if z0:                                                   # opening zoom-out, then keeps drifting
        zexpr = f"{z0}+({z}-{z0})*(1-pow(1-min(on/{min(n - 1, 24)},1),3))-0.02*{k}"
    elif i % 2 == 0:
        zexpr = f"{z}+{push:.3f}*{k}"                        # push in
    else:
        zexpr = f"{z + push:.3f}-{push:.3f}*{k}"             # pull out, ends at base zoom
    drift = 0.18 if i % 2 == 0 else -0.18
    fxe = f"max(0,min(1,{fx}-{drift / 2}+{drift}*{k}))"
    ymax = "ih-ih/zoom" if lim >= 1 else f"ih*{lim:.4f}-ih/zoom-8"
    crop916 = "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'(iw-ow)/2':0"
    if is_img:
        inp = ["-loop", "1", "-framerate", str(FPS), "-i", clip_path(clip)]
        pre = f"{crop916},scale=2160:3840:flags=lanczos"
    else:
        s0, sp = src_of[clip], speed_of[clip]
        src_of[clip] = s0 + (b - a) * sp
        inp = ["-ss", f"{s0:.3f}", "-i", clip_path(clip)]
        pre = f"setpts=(PTS-STARTPTS)/{sp:.3f},fps={FPS},{crop916},scale=2160:3840:flags=lanczos"
    zp = (f"zoompan=z='{zexpr}':d=1:s=1080x1920:fps={FPS}:x='(iw-iw/zoom)*{fxe}'"
          f":y='min((ih-ih/zoom)*{fy},{ymax})'")
    out = os.path.join(p.WORK, f"shot{i:02d}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-vf",
                    f"{pre},{zp},setsar=1,tpad=stop_mode=clone:stop_duration=1", "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", out], check=True)
    parts.append(out)

lst = os.path.join(p.WORK, "list.txt")
with open(lst, "w") as f:
    f.writelines(f"file '{x}'\n" for x in parts)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                "-c", "copy", os.path.join(p.WORK, "base.mp4")], check=True)
print("base ->", os.path.join(p.WORK, "base.mp4"))
