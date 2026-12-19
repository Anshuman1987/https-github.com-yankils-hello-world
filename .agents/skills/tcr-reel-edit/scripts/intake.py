"""Step 1 - check a reel folder before editing.
usage: intake.py <reel_dir>
Prints every media file with size/length, each clip's motion onset (how long it starts frozen),
and writes contact sheets to <reel>/_edit/intake/: clips.png (mid frames), corners.png
(bottom-right corners, to spot watermarks such as "Grok"), images.png."""
import os, sys, glob, subprocess, io
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from common import probe

reel = os.path.abspath(sys.argv[1])
out = os.path.join(reel, "_edit", "intake"); os.makedirs(out, exist_ok=True)
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Black.ttf", 20)

def onset(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24; prev = None; m = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (88, 160)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None: m.append(np.abs(g - prev).mean())
        prev = g
    m = np.array(m); med = np.median(m); w = max(1, int(fps / 4))
    return next((round(i / fps, 2) for i in range(len(m) - w) if m[i:i + w].mean() >= 0.4 * med), 0.0)

def frame(path, t, vf):
    png = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", path, "-frames:v", "1",
                          "-vf", vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")

def sheet(tiles, name, w, h):
    s = Image.new("RGB", (w * min(10, len(tiles)), h * ((len(tiles) + 9) // 10)), "black")
    for i, (label, im) in enumerate(tiles):
        im = im.resize((w, h)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 120, 26], fill="black")
        d.text((4, 1), label, fill="yellow", font=font); s.paste(im, ((i % 10) * w, (i // 10) * h))
    s.save(os.path.join(out, name)); return os.path.join(out, name)

media = sorted(f for f in glob.glob(os.path.join(reel, "**", "*"), recursive=True)
               if os.path.isfile(f) and not any(part.startswith("_") or part == "Output"
                                         for part in os.path.relpath(f, reel).split(os.sep)[:-1]))
print("FILES")
for f in media:
    rel = os.path.relpath(f, reel)
    if f.lower().endswith((".mp4", ".mov", ".mp3", ".wav", ".m4a", ".png", ".jpg", ".jpeg", ".webp")):
        w, h, d = probe(f) if not f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else (*Image.open(f).size, 0)
        print(f"  {rel:45s} {f'{w}x{h}' if w else '':>10s} {f'{d:6.2f}s' if d else ''}")
    else:
        print(f"  {rel}")

clips = [f for f in media if f.lower().endswith((".mp4", ".mov"))]
images = [f for f in media if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
if clips:
    print("\nCLIP MOTION (seconds the clip starts nearly frozen -> skipped automatically by build_base)")
    for c in clips:
        print(f"  {os.path.basename(c):12s} frozen start {onset(c):.2f}s")
    print("\nsheets:", sheet([(os.path.basename(c)[:8], frame(c, probe(c)[2] / 2, "scale=270:-2")) for c in clips], "clips.png", 216, 384))
    print("sheets:", sheet([(os.path.basename(c)[:8], frame(c, probe(c)[2] / 2, "crop=iw*0.35:ih*0.1:iw*0.65:ih*0.9")) for c in clips],
                           "corners.png", 246, 70), " <- look for watermarks")
if images:
    print("sheets:", sheet([(os.path.basename(i)[:8], Image.open(i).convert("RGB")) for i in images], "images.png", 216, 384))
