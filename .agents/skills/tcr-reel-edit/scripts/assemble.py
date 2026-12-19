"""Step 6 - overlay graphics on the base video, mix VO + music, master loudness, write the MP4.
usage: assemble.py <plan.py> [version]     -> <reel>/Output/<REEL_NAME>_v<version>.mp4 (default: next free)

Audio rules: clip audio is never used. VO at its recorded level; music at MUSIC_DB (default -25 dB)
under it, faded over the last MUSIC_FADE s. The finished mix is then lifted by ONE fixed gain to
TARGET_LUFS (-14, Shorts/Reels) with a -1.5 dBFS limiter, so the VO/music balance is unchanged."""
import os, sys, glob, re, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan

p = load_plan(sys.argv[1])
os.makedirs(p.OUTPUT, exist_ok=True)
if len(sys.argv) > 2:
    ver = sys.argv[2]
else:
    nums = [int(m.group(1)) for f in glob.glob(os.path.join(p.OUTPUT, f"{p.REEL_NAME}_v*.mp4"))
            if (m := re.search(r"_v(\d+)\.mp4$", f))]
    ver = str(max(nums, default=0) + 1)
out = os.path.join(p.OUTPUT, f"{p.REEL_NAME}_v{ver}.mp4")
T, LIMIT = p.TOTAL, 0.84

audio = (f"[vo_in]aresample=48000,apad,atrim=0:{T}[vo];"
         f"[mu_in]aresample=48000,atrim=0:{T},volume={p.MUSIC_DB}dB,afade=t=out:st={T - p.MUSIC_FADE}:d={p.MUSIC_FADE}[mu];"
         f"[vo][mu]amix=inputs=2:normalize=0:duration=first")

def lufs(path, af="anull"):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"{af},ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])

mix = os.path.join(p.WORK, "mix.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p.VO, "-i", p.MUSIC, "-filter_complex",
                audio.replace("[vo_in]", "[0:a]").replace("[mu_in]", "[1:a]") + "[a]", "-map", "[a]", mix], check=True)
gain = p.TARGET_LUFS - lufs(mix)
for _ in range(3):
    got = lufs(mix, f"volume={gain:.2f}dB,alimiter=limit={LIMIT}:level=false")
    if abs(got - p.TARGET_LUFS) < 0.3: break
    gain += p.TARGET_LUFS - got

fc = (f"[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];"
      + audio.replace("[vo_in]", "[2:a]").replace("[mu_in]", "[3:a]")
      + f",volume={gain:.2f}dB,alimiter=limit={LIMIT}:level=false[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(p.WORK, "base.mp4"),
                "-framerate", str(p.FPS), "-i", os.path.join(p.WORK, "ov", "%05d.png"), "-i", p.VO, "-i", p.MUSIC,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(T),
                "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-r", str(p.FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
print(f"loudness gain {gain:+.1f} dB -> {got:.1f} LUFS")
print("->", out)
