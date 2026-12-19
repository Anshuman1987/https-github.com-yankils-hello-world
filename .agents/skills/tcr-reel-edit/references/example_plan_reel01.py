"""APPROVED EXAMPLE - Reel 01 "Santa's Roast" (Dutch Sinterklaas), English, 52 s, final v4.
Inputs: 10 Grok clips (704x1280, 6 s, 24 fps, Grok watermark bottom-right), 10 PNG stills (1080x1920),
ElevenLabs VO 51.7 s, BG music 55 s. The owner approved: pacing, continuous motion, graphics off faces,
-14 LUFS, captions style."""

REEL_NAME = "Reel_01_Santa_Roast"
VO = "SANTA'S ROAST_VO.mp3"
MUSIC = "BG_Music.mp3"
SCRIPT = "Santa-Roast-Reel-Script.md"
CLIPS = "Clicps/Video"
IMAGES = "Clicps/Images"
LANGUAGE = "en"

TOTAL = 52.0
MUSIC_DB = -25.0
MUSIC_FADE = 1.5
WATERMARK_BOTTOM = 0.031

SHOTS = [
    (0.00,  1.28, "S01",     1.30, 0.45, 0.45, 1.55),  # hook: fast zoom-out, title on frame 1
    (1.28,  4.32, "S01",     1.06, 0.50, 0.50, None),  # hard cut wide on "Santa's gifts"
    (4.32,  6.70, "S10.png", 1.30, 0.50, 0.85, None),  # "Every December 5th" (still + camera move)
    (6.70,  9.08, "S07",     1.25, 0.95, 0.30, None),  # "Sinterklaas, their Santa" - tight on him
    (9.08, 13.14, "S02",     1.06, 0.50, 0.50, None),  # leave work early
    (13.14, 15.26, "S03",    1.06, 0.50, 0.50, None),  # names drawn
    (15.26, 17.02, "S03",    1.06, 0.50, 0.50, None),  # Like Secret Santa
    (17.02, 19.72, "S03",    1.30, 0.45, 0.55, None),  # punch-in on "damage"
    (19.72, 22.46, "S04",    1.06, 0.50, 0.50, None),  # hide a gift inside
    (22.46, 24.24, "S04",    1.30, 0.55, 0.60, None),  # punch-in on "surprise"
    (24.24, 27.04, "S05",    1.06, 0.50, 0.50, None),  # write a poem
    (27.04, 30.26, "S05",    1.30, 0.50, 0.45, None),  # punch-in: flaws, accent
    (30.26, 33.66, "S06",    1.06, 0.50, 0.50, None),  # For example: Dear Jan
    (33.66, 36.32, "S06",    1.25, 0.60, 0.00, None),  # punch-in, framed so the card misses Jan
    (36.32, 39.34, "S07",    1.06, 0.50, 0.50, None),  # Signed: Sinterklaas
    (39.34, 40.88, "S08",    1.30, 0.50, 0.55, None),  # read out loud (tight)
    (40.88, 42.64, "S08",    1.06, 0.50, 0.50, None),  # in front of everyone (wide reveal)
    (42.64, 46.00, "S09",    1.06, 0.50, 0.50, None),  # naughty or nice
    (46.00, 47.32, "S09",    1.25, 0.55, 0.55, None),  # punch-in: He publishes it
    (47.32, 52.00, "S10",    1.06, 0.50, 0.50, None),  # CTA + Merry Christmas
]

GOLD = {"Netherlands,", "roasts", "December", "5th,", "Sinterklaas,", "roasted.",
        "Secret", "Santa,", "damage", "surprise.", "habits.", "flaws.", "accent.",
        "Sinterklaas.", "alibi.", "everyone.", "publishes", "roast", "Merry", "Christmas,"}
GLUE = {"December", "Secret", "Merry"}
CAPTION_HIDE = [(31.30, 35.80)]       # poem card shows these words

GRAPHICS = [
    dict(id="hook", type="hook", a=0.0, b=4.32, line1="SANTA", line2="ROASTS YOU", pref=(500, 330), zmax=0.8),
    dict(id="cal", type="date", a=4.55, b=6.70, header="DECEMBER", big="5", sub="Sinterklaas evening",
         pref=(500, 380), zmax=0.75),
    dict(id="poem", type="quote", a=30.95, b=35.95, tag="(EXAMPLE)",
         lines=[("“Dear Jan,<br>you’re five minutes away.", 31.30), ("You’ve said it<br>every single day.”", 33.62)],
         pref=(500, 420), zmax=0.8),
    dict(id="sig", type="signature", a=36.30, b=39.30, label="Signed,", name="Sinterklaas", write_t=36.90,
         pref=(500, 1000), zmax=0.75),
    dict(id="stamp", type="stamp", a=46.25, b=47.32, text="PUBLISHED", pref=(520, 1000), zmax=0.85),
    dict(id="cta", type="cta", a=47.30, b=52.0,
         states=[("Comment your family’s roast", 47.30, "q"), ("Merry Christmas!", 49.78, "m")],
         pref=(500, 320), zmax=0.8),
]
