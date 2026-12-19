"""Step 5b - face-aware placement: shrink each graphic and put it where no face appears while it is on screen.
usage: place.py <plan.py>      (needs <work>/base.mp4 and <edit>/overlay.html)
Writes <edit>/placements.json; then re-run build_overlay.py to apply it.

How it works: YuNet finds faces every 0.1 s in each graphic's window (padded for hair and chin).
Detections that don't recur (hands, wreaths, patterns) are dropped. For scale zmax down to
zmax-0.30, the nearest face-free spot to the graphic's preferred centre is chosen, inside the
safe zone and outside the caption band. If none exists the report says so: then redesign the
card (shorter / one line) or change the shot framing - never accept a card over a face."""
import os, sys, json, asyncio
import cv2
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan, YUNET
from playwright.async_api import async_playwright

p = load_plan(sys.argv[1])
BASE = os.path.join(p.WORK, "base.mp4")
SAFE = dict(x0=60, x1=1080 - 140, y0=150, y1=1536)   # right margin clears like/comment buttons; bottom 20% free
CAPTION_BAND = getattr(p, "CAPTION_BAND", (1230, 1480))
PAD = 18
G = {g["id"]: g for g in p.GRAPHICS}

async def measure():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file://" + os.path.join(p.EDIT, "overlay.html")); await pg.evaluate("document.fonts.ready")
        sizes = await pg.evaluate("""ids => Object.fromEntries(ids.map(id => {
            const e = document.getElementById('w_' + id); e.style.transform = 'none'; const r = e.getBoundingClientRect();
            return [id, [Math.ceil(r.width), Math.ceil(r.height)]]; }))""", list(G))
        await b.close(); return sizes

def faces_in(a, b):
    det = cv2.FaceDetectorYN.create(YUNET, "", (540, 960), 0.6, 0.3, 50)
    cap = cv2.VideoCapture(BASE); boxes = []; t = a
    while t < b:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if ok:
            _, fs = det.detect(cv2.resize(f, (540, 960)))
            for r in ([] if fs is None else fs):
                x, y, w, h = (float(v) * 2 for v in r[:4])
                if w > 450: continue
                boxes.append((x - .35 * w, y - .45 * h, x + 1.35 * w, y + 1.2 * h))
        t += 0.1
    def iou(u, v):
        ix = max(0, min(u[2], v[2]) - max(u[0], v[0])); iy = max(0, min(u[3], v[3]) - max(u[1], v[1]))
        inter = ix * iy; un = (u[2]-u[0])*(u[3]-u[1]) + (v[2]-v[0])*(v[3]-v[1]) - inter
        return inter / un if un else 0
    return [u for u in boxes if sum(1 for v in boxes if v is not u and iou(u, v) > 0.3) >= 3]

hit = lambda u, v: u[0] < v[2] and v[0] < u[2] and u[1] < v[3] and v[1] < u[3]

def place(g, size, faces):
    px, py = g.get("pref", (500, 400)); zmax = g.get("zmax", 0.8)
    for z in [round(zmax - 0.05 * i, 2) for i in range(7)]:
        w, h = size[0] * z, size[1] * z; best = None
        for y in range(SAFE["y0"], int(SAFE["y1"] - h) + 1, 10):
            if hit((0, y, 1, y + h), (0, CAPTION_BAND[0], 1, CAPTION_BAND[1])): continue
            for x in range(SAFE["x0"], int(SAFE["x1"] - w) + 1, 10):
                box = (x - PAD, y - PAD, x + w + PAD, y + h + PAD)
                if any(hit(box, f) for f in faces): continue
                d = (x + w / 2 - px) ** 2 + (y + h / 2 - py) ** 2
                if best is None or d < best[0]: best = (d, x, y)
        if best: return dict(x=best[1], y=best[2], z=z), True
    z = zmax - 0.3
    return dict(x=int(px - size[0] * z / 2), y=int(py - size[1] * z / 2), z=z), False

sizes = asyncio.run(measure()); out = {}; bad = []
for gid, g in G.items():
    out[gid], ok = place(g, sizes[gid], faces_in(g["a"], g["b"]))
    small = out[gid]["z"] < 0.6
    print(f"{gid:10s} {g['type']:9s} size={sizes[gid]} -> x={out[gid]['x']} y={out[gid]['y']} scale={out[gid]['z']}"
          + ("" if ok else "  << NO FACE-FREE SPOT: shorten the card or reframe the shot")
          + ("  << small: consider a shorter/one-line card" if ok and small else ""))
    if not ok or small: bad.append(gid)
json.dump(out, open(os.path.join(p.EDIT, "placements.json"), "w"), indent=1)
print("placements.json written" + (f"; needs attention: {bad}" if bad else "; all graphics clear of faces"))
