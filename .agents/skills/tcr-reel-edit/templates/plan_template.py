"""Edit plan for ONE reel. Copy to <reel>/_edit/plan.py and fill in.
Times are seconds on the VO timeline (take them from words.json after transcribe.py).
See references/example_plan_reel01.py for a complete, approved example."""

REEL_NAME = "Reel_02_Topic"            # output file: Output/<REEL_NAME>_vN.mp4
VO = "VO.mp3"                          # paths relative to the reel folder
MUSIC = "BG_Music.mp3"
SCRIPT = "script.md"                   # must contain a "## Plain read-aloud version" section (captions use it)
CLIPS = "Clicps/Video"
IMAGES = "Clicps/Images"
LANGUAGE = "en"                        # whisper language ("hi" for Hindi)

TOTAL = 52.0                           # VO length + ~0.3 s tail for the music fade
MUSIC_DB = -25.0                       # from context.md
MUSIC_FADE = 1.5
WATERMARK_BOTTOM = 0.031               # Grok clips: bottom 3.1% holds the watermark; 0 if none

# SHOTS: (start, end, clip, zoom, focus_x, focus_y, zoom_from)
#  - a visual change every <= 3-4 s; first shot must move in the first 1-2 s (use zoom_from on shot 1)
#  - clip = "S01" (video) or "S10.png" (sharp still, gets a camera move)
#  - same clip may appear in consecutive shots (punch-in): footage continues, no repeat
#  - zoom 1.06 = wide, 1.25-1.30 = punch-in; focus 0..1 = where the crop sits (x: left..right, y: top..bottom)
#  - the source start point is chosen automatically (frozen starts skipped)
SHOTS = [
    (0.00, 1.28, "S01", 1.30, 0.45, 0.45, 1.55),   # hook: fast zoom-out
    (1.28, 4.30, "S01", 1.06, 0.50, 0.50, None),
]

# Caption words shown in gold (proper nouns, numbers, the punchline words). Match script spelling.
GOLD = {"Netherlands,"}
# Extra words a caption chunk must not end on (keep "December 5th", "Secret Santa" together).
GLUE = {"December"}
# Hide captions while a card repeats the same words (e.g. a quote card): [(start, end)]
CAPTION_HIDE = []

# GRAPHICS: see scripts/build_overlay.py for the types. pref = preferred centre (x, y) on the
# 1080x1920 frame; zmax = largest scale. place.py moves/shrinks each one off faces automatically.
GRAPHICS = [
    dict(id="hook", type="hook", a=0.0, b=4.30, line1="SANTA", line2="ROASTS YOU", pref=(500, 330), zmax=0.8),
]
