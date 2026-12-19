"""Step 5 - write <edit>/overlay.html: transparent 1080x1920 captions + motion graphics, driven by seek(t).
usage: build_overlay.py <plan.py>
Run it, then place.py (which measures the page), then run it again so placements.json is applied.

Graphic types (plan.GRAPHICS entries; every entry has id, type, a, b, pref=(x, y), zmax):
  hook       line1, line2                 big opener, visible from frame 1 (a=0)
  date       header, big, sub             tear-off calendar card, pops at a
  quote      tag, lines=[(text, t), ...]  parchment card, each line appears at its t; tag e.g. "(EXAMPLE)"
  signature  label, name, write_t         parchment card, handwritten name written on at write_t
  stamp      text                         red rubber stamp slams in at a
  cta        states=[(text, t, style)]    strip that switches text at each t; style "q" (bold caps) or "m" (script)
  label      text                         small bold card (place, person, fact)
Text may contain <br>. Keep each card short: placement shrinks big cards to fit between faces.
"""
import json, os, sys, html as H
sys.path.insert(0, os.path.dirname(__file__))
from common import load_plan

p = load_plan(sys.argv[1])
words = json.load(open(os.path.join(p.EDIT, "words.json")))
TOTAL = p.TOTAL
strip = lambda s: s.strip('"“”‘’')
gold = {strip(g) for g in p.GOLD}
# never end a caption chunk on these small words
glue = set(p.GLUE) | {"a", "an", "the", "The", "of", "to", "in", "In", "and", "And", "at", "on", "for", "with"}

# Caption chunks: <= 3 words / 17 letters, break after punctuation, never after a GLUE word.
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    nxt = words[i + 1]["t"] if i + 1 < len(words) else ""
    text = " ".join(words[j]["t"] for j in cur)
    brk = w["t"][-1] in ".,!?:;\"”" or len(text) + 1 + len(nxt) > 17 or len(cur) >= 3 or not nxt
    if brk and (w["t"] not in glue or not nxt):
        chunks.append(cur); cur = []
cap = []
for k, ch in enumerate(chunks):
    a = words[ch[0]]["s"]
    nxt = words[chunks[k + 1][0]]["s"] if k + 1 < len(chunks) else TOTAL
    cap.append({"a": a, "b": min(nxt, words[ch[-1]]["e"] + 0.6),
                "w": [{"t": strip(words[j]["t"]), "s": words[j]["s"], "g": strip(words[j]["t"]) in gold} for j in ch]})

def inner(g):
    t = g["type"]
    if t == "hook":
        return f'<div class="a">{g["line1"]}</div><div class="b">{g["line2"]}</div>'
    if t == "date":
        return f'<div class="h">{g["header"]}</div><div class="n">{g["big"]}</div><div class="s">{g.get("sub", "")}</div>'
    if t == "quote":
        tag = f'<div class="tag">{g["tag"]}</div>' if g.get("tag") else ""
        return tag + "".join(f'<div class="l" data-t="{tt}">{tx}</div>' for tx, tt in g["lines"])
    if t == "signature":
        return f'<div class="k">{g.get("label", "Signed,")}</div><div class="n">{g["name"]}</div>'
    if t == "stamp":
        return g["text"]
    if t == "cta":
        return "".join(f'<div class="{st}" data-t="{tt}">{tx}</div>' for tx, tt, st in g["states"])
    if t == "label":
        return g["text"]
    raise ValueError(f"unknown graphic type {t}")

PLACE_F = os.path.join(p.EDIT, "placements.json")
PLACE = json.load(open(PLACE_F)) if os.path.exists(PLACE_F) else {}
GR = [{k: v for k, v in g.items() if k in ("id", "type", "a", "b", "write_t")} for g in p.GRAPHICS]
body = "\n".join(f'<div class="W" id="w_{g["id"]}"><div id="{g["id"]}" class="L t-{g["type"]}">{inner(g)}</div></div>'
                 for g in p.GRAPHICS)

CSS = r"""
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
*{box-sizing:border-box}
.W{position:absolute;left:0;top:0;transform-origin:0 0}
.L{position:relative;opacity:0;white-space:nowrap}
#cap{position:absolute;left:90px;width:820px;bottom:470px;text-align:center;
  font:800 98px/1.04 "Avenir Next Condensed";text-transform:uppercase;color:#fff;letter-spacing:1px}
#cap span{display:inline-block;margin:0 10px;paint-order:stroke fill;-webkit-text-stroke:14px #000;text-shadow:0 6px 18px rgba(0,0,0,.55)}
#cap span.g{color:#FFC93C}
.t-hook{text-align:center;transform-origin:50% 50%;padding:0 20px}
.t-hook .a{font:800 118px/0.95 "Avenir Next Condensed";color:#fff;paint-order:stroke fill;-webkit-text-stroke:16px #000;text-shadow:0 8px 24px rgba(0,0,0,.6)}
.t-hook .b{display:inline-block;margin-top:10px;padding:8px 28px 2px;background:#C8102E;border:6px solid #FFC93C;border-radius:22px;
  font:800 112px/1 "Avenir Next Condensed";color:#FFE27A;transform:rotate(-3deg);box-shadow:0 14px 34px rgba(0,0,0,.55)}
.t-date{width:340px;border-radius:26px;overflow:hidden;background:#FFF8EC;box-shadow:0 18px 40px rgba(0,0,0,.55);transform-origin:50% 0;border:5px solid #FFC93C}
.t-date .h{background:#C8102E;color:#fff;font:800 58px/1 "Avenir Next Condensed";text-align:center;padding:16px 0 10px;letter-spacing:3px}
.t-date .n{font:800 200px/1 "Avenir Next Condensed";color:#2A1A12;text-align:center;padding:6px 0 0}
.t-date .s{white-space:normal;font:italic 600 34px/1.1 Georgia;color:#C8102E;text-align:center;padding:0 16px 22px}
.t-quote{padding:46px 54px 40px;background:#FBF1DC;border-radius:18px;border:6px double #B8862B;box-shadow:0 22px 50px rgba(0,0,0,.6)}
.t-quote .tag{position:absolute;right:26px;top:-34px;background:#C8102E;color:#fff;font:800 40px/1 "Avenir Next Condensed";
  padding:12px 22px 8px;border-radius:12px;letter-spacing:1px;box-shadow:0 8px 18px rgba(0,0,0,.4)}
.t-quote .l{font:italic 58px/1.2 Georgia;color:#2A1A12;opacity:0}
.t-quote .l+.l{margin-top:18px}
.t-signature{text-align:center;background:#FBF1DC;border:6px double #B8862B;border-radius:18px;padding:26px 40px 6px;box-shadow:0 22px 50px rgba(0,0,0,.6)}
.t-signature .k{font:italic 52px/1 Georgia;color:#7A1F1F}
.t-signature .n{display:inline-block;font:bold 140px/1.3 "Snell Roundhand";color:#1B2A5A;padding:0 30px}
.t-stamp{display:inline-block;text-align:center;border:12px solid #D21F2B;border-radius:24px;color:#D21F2B;font:900 100px/1 Rockwell;
  padding:26px 34px 14px 40px;letter-spacing:4px;background:rgba(255,245,230,.18);transform-origin:50% 50%}
.t-cta{text-align:center;background:#FFF8EC;border:6px solid #C8102E;border-radius:28px;padding:16px 34px 10px;box-shadow:0 18px 40px rgba(0,0,0,.5)}
.t-cta .q{font:800 72px/1.05 "Avenir Next Condensed";color:#C8102E;text-transform:uppercase}
.t-cta .m{font:bold 92px/1.1 "Snell Roundhand";color:#C8102E}
.t-label{background:#C8102E;color:#fff;font:800 64px/1 "Avenir Next Condensed";padding:16px 30px 10px;border-radius:16px;
  border:5px solid #FFC93C;box-shadow:0 12px 30px rgba(0,0,0,.5);text-transform:uppercase}
""" + getattr(p, "EXTRA_CSS", "")

JS = r"""
const $=id=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=p=>1-Math.pow(1-cl(p),3);
const back=p=>{p=cl(p);const c=1.7;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const win=(t,a,b,fi=.18,fo=.18)=>t<a||t>b?0:Math.min(cl((t-a)/fi),cl((b-t)/fo));
for(const [id,q] of Object.entries(PL)){const w=$('w_'+id);if(w){w.style.left=q.x+'px';w.style.top=q.y+'px';w.style.transform=`scale(${q.z})`}}
const ANIM={
 hook:(e,g,t)=>{e.style.opacity=t<g.b-.22?(t>=g.a?1:0):cl((g.b-t)/.22);e.style.transform=`scale(${1.12-0.12*eo((t-g.a)/.35)})`},
 date:(e,g,t)=>{e.style.opacity=win(t,g.a,g.b,.12,.15);e.style.transform=`scale(${0.6+0.4*back((t-g.a)/.35)})`},
 quote:(e,g,t)=>{e.style.opacity=win(t,g.a,g.b,.2,.25);e.style.transform=`rotate(-1.5deg) translateY(${(1-eo((t-g.a)/.35))*60}px)`;
   e.querySelectorAll('.l').forEach(l=>l.style.opacity=cl((t-+l.dataset.t)/.2))},
 signature:(e,g,t)=>{e.style.opacity=win(t,g.a,g.b,.15,.2);e.style.transform='rotate(1.5deg)';
   e.querySelector('.n').style.clipPath=`inset(0 ${100-100*eo((t-(g.write_t??g.a+.4))/.75)}% 0 0)`},
 stamp:(e,g,t)=>{e.style.opacity=t<g.a?0:win(t,g.a,g.b,.04,.12);e.style.transform=`rotate(-12deg) scale(${2.2-1.2*cl((t-g.a)/.16)})`},
 cta:(e,g,t)=>{e.style.opacity=win(t,g.a,g.b,.2,.3);const s=[...e.children];let cur=s[0];
   s.forEach(c=>{if(t>=+c.dataset.t)cur=c});s.forEach(c=>c.style.display=c===cur?'block':'none');
   const since=t-(+cur.dataset.t);cur.style.transform=cur===s[0]?'none':`scale(${0.7+0.3*back(since/.35)})`;
   e.style.transform=`translateY(${(1-eo((t-g.a)/.35))*-50}px)`},
 label:(e,g,t)=>{e.style.opacity=win(t,g.a,g.b,.12,.15);e.style.transform=`scale(${0.7+0.3*back((t-g.a)/.3)})`},
};
window.seek=function(t){
  for(const g of GR){ANIM[g.type]($(g.id),g,t)}
  let h='';
  if(!D.hide.some(([a,b])=>t>=a&&t<b)){for(const ch of D.cap){if(t>=ch.a&&t<ch.b){
    for(const w of ch.w){if(t<w.s)continue;const s=1.18-0.18*eo((t-w.s)/.12);
      h+=`<span class="${w.g?'g':''}" style="transform:scale(${s})">${w.t}</span>`}}}}
  $('cap').innerHTML=h;
};
seek(0);
"""

page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{body}
<div id="cap"></div>
<script>const D={json.dumps({"cap": cap, "hide": p.CAPTION_HIDE}, ensure_ascii=False)};
const GR={json.dumps(GR)};const PL={json.dumps(PLACE)};
{JS}</script></body></html>"""
open(os.path.join(p.EDIT, "overlay.html"), "w").write(page)
print(f"overlay.html: {len(cap)} caption chunks, {len(p.GRAPHICS)} graphics, placements {'applied' if PLACE else 'NOT yet (run place.py, then this again)'}")
for c in cap:
    print(f"  {c['a']:6.2f}-{c['b']:6.2f}  " + " ".join(('*' if w['g'] else '') + w['t'] for w in c['w']))
