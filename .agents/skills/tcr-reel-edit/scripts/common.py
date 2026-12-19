"""Shared helpers: load a reel's plan.py and resolve its paths."""
import importlib.util, os, subprocess, json

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YUNET = os.path.join(SKILL, "assets", "yunet.onnx")


def load_plan(path):
    """Import <reel>/_edit/plan.py and fill in defaults and derived paths."""
    path = os.path.abspath(path)
    spec = importlib.util.spec_from_file_location("plan", path)
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    p.EDIT = os.path.dirname(path)
    p.REEL = getattr(p, "REEL", os.path.dirname(p.EDIT))
    p.WORK = getattr(p, "WORK", os.path.join(p.EDIT, "work"))
    p.OUTPUT = getattr(p, "OUTPUT", os.path.join(p.REEL, "Output"))
    for k in ("VO", "MUSIC", "SCRIPT", "CLIPS", "IMAGES"):
        v = getattr(p, k, None)
        if v and not os.path.isabs(v):
            setattr(p, k, os.path.join(p.REEL, v))
    defaults = dict(FPS=30, MUSIC_DB=-25.0, MUSIC_FADE=1.5, TARGET_LUFS=-14.0, MIN_SPEED=0.85,
                    WATERMARK_BOTTOM=0.0, GOLD=set(), GLUE=set(), CAPTION_HIDE=[], GRAPHICS=[])
    for k, v in defaults.items():
        if not hasattr(p, k):
            setattr(p, k, v)
    os.makedirs(p.WORK, exist_ok=True)
    return p


def probe(path):
    """Width, height, duration of a media file."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    j = json.loads(out)
    s = (j.get("streams") or [{}])[0]
    return s.get("width"), s.get("height"), float(j["format"]["duration"])
