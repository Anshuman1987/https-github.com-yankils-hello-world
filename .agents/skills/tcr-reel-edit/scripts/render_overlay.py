"""Step 5c - render overlay.html to transparent PNG frames in <work>/ov/.
usage: render_overlay.py <plan.py>                 all frames (~35 s for a 52 s reel)
       render_overlay.py <plan.py> t1 t2 ...       test stills only -> <work>/stills/tNN.NN.png"""
import os, sys, asyncio, shutil
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan
from playwright.async_api import async_playwright

p = load_plan(sys.argv[1])
stills = [float(x) for x in sys.argv[2:]]
out = os.path.join(p.WORK, "stills" if stills else "ov")
if not stills: shutil.rmtree(out, ignore_errors=True)
os.makedirs(out, exist_ok=True)
N = round(p.TOTAL * p.FPS)
jobs = [(f"{out}/t{t:05.2f}.png", t) for t in stills] or [(f"{out}/{i:05d}.png", i / p.FPS) for i in range(N)]

async def worker(browser, chunk):
    pg = await browser.new_page(viewport={"width": 1080, "height": 1920})
    await pg.goto("file://" + os.path.join(p.EDIT, "overlay.html"))
    await pg.evaluate("document.fonts.ready")
    for path, t in chunk:
        await pg.evaluate(f"seek({t})")
        await pg.screenshot(path=path, omit_background=True)

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        await asyncio.gather(*(worker(b, jobs[i::4]) for i in range(4)))
        await b.close()
asyncio.run(main())
print(f"{len(jobs)} frames -> {out}")
