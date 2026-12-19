"""Step 7 - self-review tools.
usage:
  review.py sheet  <video> <out.png> t1 t2 ...   contact sheet of frames, each labelled with its time
  review.py motion <video>                       cuts, shot lengths, motion per shot, near-still time
  review.py audio  <video>                       integrated loudness, peak
  review.py auto   <plan.py> <video>             all of the above; sheet at every shot start and graphic

Targets (Reel 01 + reference reels): near-still time 0 s; median motion >= 6 (Cincinnatus ref 6.6,
"Born in India" ref 14.2); shot starts as lively as the rest of the shot; loudness -14 LUFS +-0.5,
peak <= -1 dBFS. Motion is measured on 54x96 frames every 0.1 s (mean abs RGB difference), the same
metric used on the YouTube references, so numbers compare directly."""
import os, sys, io, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))

def sheet(vid, out, ts, W=270, H=480):
    cols = 10; rows = (len(ts) + cols - 1) // cols
    s = Image.new("RGB", (W * min(cols, len(ts)), H * rows), "black")
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Black.ttf", 22)
    for i, t in enumerate(ts):
        png = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", vid, "-frames:v", "1",
                              "-vf", f"scale={W}:{H}", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
        im = Image.open(io.BytesIO(png)).convert("RGB"); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 80, 30], fill="black"); d.text((4, 2), f"{t:.1f}", fill="yellow", font=font)
        s.paste(im, ((i % cols) * W, (i // cols) * H))
    s.save(out); print("sheet ->", out)

def motion(vid):
    cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS) or 30; step = max(1, round(fps / 10))
    prev = None; d = []; i = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if i % step == 0:
            g = cv2.resize(f, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32)
            if prev is not None: d.append(np.abs(g - prev).mean())
            prev = g
        i += 1
    d = np.array(d)
    cuts = [0] + [i + 1 for i, v in enumerate(d) if v > 28 and v > 3 * np.median(d[max(0, i - 5):i + 5])] + [len(d) + 1]
    segs = [((b - a) * .1, d[a:b - 1][:5].mean() if b - 1 > a else 0, d[a:b - 1].mean() if b - 1 > a else 0) for a, b in zip(cuts, cuts[1:])]
    L = [x[0] for x in segs]; still = (d < 1.0).sum() * .1; med = float(np.median(d))
    print(f"MOTION {len(d)/10:.1f}s | {len(segs)} hard cuts' shots | avg {np.mean(L):.2f}s (max {max(L):.1f}s)")
    print("  first 0.5 s / whole shot:", " ".join(f"{a:.0f}/{b:.0f}" for _, a, b in segs))
    print(f"  near-still {still:.1f}s {'OK' if still < 0.3 else '<< FIX: frozen frames'} | median motion {med:.1f} "
          f"{'OK' if med >= 6 else '<< low: stronger camera moves / livelier clips'}")
    slow = [i for i, (_, a, b) in enumerate(segs) if b > 2 and a < 0.4 * b]
    if slow: print("  shots that start much stiller than they continue (frozen-start look):", slow)

def audio(vid):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", vid, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr.split("Summary:")[-1]
    I = float(r.split("I:")[1].split("LUFS")[0]); pk = float(r.split("Peak:")[1].split("dBFS")[0])
    print(f"AUDIO {I:.1f} LUFS {'OK' if abs(I + 14) <= 0.5 else '<< target -14'} | peak {pk:.1f} dBFS {'OK' if pk <= -0.9 else '<< too hot'}")

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet": sheet(sys.argv[2], sys.argv[3], [float(t) for t in sys.argv[4:]])
    elif mode == "motion": motion(sys.argv[2])
    elif mode == "audio": audio(sys.argv[2])
    elif mode == "auto":
        from common import load_plan
        p = load_plan(sys.argv[2]); vid = sys.argv[3]
        ts = sorted({round(a + 0.1, 2) for a, *_ in p.SHOTS} | {round((g["a"] + g["b"]) / 2, 2) for g in p.GRAPHICS})
        sheet(vid, os.path.join(p.WORK, "review_sheet.png"), ts)
        motion(vid); audio(vid)
