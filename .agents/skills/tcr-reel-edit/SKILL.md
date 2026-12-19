---
name: tcr-reel-edit
description: Edit a faceless 9:16 TCR (The Curious Recap) reel / YouTube Short from a reel folder of AI clips (Grok/Flow), still images, an ElevenLabs voiceover, background music, a script and context.md, into a finished 1080x1920 MP4 with word-synced captions, motion graphics placed off faces, continuous motion and -14 LUFS audio, then self-review and score it. Use when the user says "edit this reel", "run tcr-reel-edit", gives a Reels/Reel_XX folder, or asks for a new version of a reel edit. Not for long-form 16:9 videos (that is a separate skill built from this one).
---

# TCR reel edit

You are the editor. The owner supplies a reel folder; you deliver an MP4, a scorecard and a short
list of what you would improve. Work like a professional editor: ask when something is genuinely
unclear, look at your own frames before showing anything, and never hand over a version you
have not checked.

All the creative decisions for one reel live in **one file**, `<reel>/_edit/plan.py`. The scripts in
`scripts/` turn that plan into video. Re-running after a change takes about 2 minutes.

## Setup (once per machine)

Python env `~/miniforge3/envs/tcr` with: `ffmpeg` (conda-forge), `mlx-whisper`, `playwright`
(+ `python -m playwright install chromium`), `opencv-python`, `pillow`, `numpy`. macOS fonts used:
Avenir Next Condensed, Georgia, Snell Roundhand, Rockwell, Kohinoor Devanagari (Hindi).
Run every script as `~/miniforge3/envs/tcr/bin/python -I <skill>/scripts/<script>.py ...`
(`ffmpeg`/`ffprobe` must be on PATH, e.g. linked into `~/.local/bin`). If anything is missing,
install it into that env and say so.

## Expected reel folder

```
Reels/Reel_XX/
  Clicps/Video/S01.mp4 ...   AI clips, one per beat (6 s each is typical)
  Clicps/Images/S01.png ...  the matching stills, 1080x1920 (sharp; used for camera-move shots)
  <VO>.mp3                   ElevenLabs voiceover (never re-level or retime it)
  BG_Music.mp3
  <script>.md                must contain "## Plain read-aloud version" (captions use these words)
  context.md                 hook, facts and hedges, audio rules, video rules, beat list
```
Outputs go to `Reel_XX/Output/<REEL_NAME>_vN.mp4`; working files to `Reel_XX/_edit/`.

## Workflow

1. **Intake.** `scripts/intake.py <reel>`. Read context.md and the script fully. Look at
   `_edit/intake/clips.png`, `images.png` and `corners.png` (watermarks). Report: files found,
   resolutions, durations, VO length vs target length, watermarks, clips that start frozen,
   anything missing. Ask only what changes the edit (e.g. VO longer than target: keep as is or
   tighten pauses? caption style if none agreed?). Defaults the owner already approved: keep the
   VO exactly as recorded; captions = bold white word-by-word, black outline, key words gold.
2. **Plan file.** Copy `templates/plan_template.py` to `<reel>/_edit/plan.py`, fill the paths.
3. **Transcribe.** `scripts/transcribe.py <plan>` -> `_edit/words.json` (script words + VO timings).
   It reports unmatched words; check them.
4. **Shot list.** Using words.json and the clip sheets, map every script beat to a clip. Fill
   `SHOTS`, `GOLD`, `GLUE`, `CAPTION_HIDE`, `GRAPHICS` (study `references/example_plan_reel01.py`).
   Rules in "Editing rules" below.
5. **Base video.** `scripts/build_base.py <plan>`. Read its per-clip report; a "NOT ENOUGH
   FOOTAGE" warning means reassign shots or use the clip's PNG for one shot.
6. **Graphics.** `build_overlay.py <plan>` -> `place.py <plan>` -> `build_overlay.py <plan>` again.
   If place.py reports "NO FACE-FREE SPOT" or a scale under 0.6, shorten the card (one line) or
   change that shot's framing, then repeat. Test stills: `render_overlay.py <plan> 12.3 30.5` ->
   `_edit/work/stills/`, composite over `work/base.mp4` and look.
7. **Render.** `render_overlay.py <plan>` then `assemble.py <plan>` -> `Output/<REEL_NAME>_vN.mp4`.
8. **Self-review (mandatory).** `review.py auto <plan> <mp4>`, then LOOK at
   `_edit/work/review_sheet.png` and zoom into every graphic. Check the list in "Review
   checklist". Fix and re-render until clean. Only then deliver.
9. **Deliver.** Send the MP4; reply with what is in it, what you fixed during review, a scorecard
   (Hook, Pacing, Captions, Sync, Audio, Story clarity, Ending, Overall, each /10 with one line),
   and 1-3 next improvements. You cannot hear audio: say the mix was checked by measurement and
   ask the owner to listen once.
10. **Iterate.** Apply the owner's notes in plan.py (or the card CSS), re-run from the step that
    the change affects, deliver vN+1. Delete superseded versions only once the owner approves.

## Editing rules (hard)

Pacing and motion (from Reel 01 and measured reference reels, see references/lessons.md):
- A visual change every 3-4 s at most (hard cut, punch-in, or card). Average shot ~3 s.
- Movement in the first 1-2 s; title text visible on frame 1. Use `zoom_from` on shot 1.
- Never show a frozen frame. AI clips start nearly still for 0.2-1.8 s; build_base skips it.
  Every shot has a continuous push/pull + drift. Target from review: near-still 0 s, median
  motion >= 6.
- Consecutive shots from one clip continue its action (punch-in = same moment, tighter framing).
- Don't use the same clip twice for different beats; use its PNG with a camera move instead.

Frame and text:
- 1080x1920, 30 fps, H.264 (crf 16), AAC 320k.
- Nothing in the bottom 20% (y > 1536) or the right 140 px (like/comment buttons). Captions sit
  at y 1230-1480.
- **Graphics never cover a face.** place.py enforces it; if a card can't fit, redesign it shorter.
  Prefer small cards: they are accents, the picture carries the reel.
- Card text must fit inside its own border (check stamps and wide words at full resolution).
- Crop out generator watermarks (`WATERMARK_BOTTOM`), never blur them.
- Label invented examples on screen ("(EXAMPLE)" tag) and keep the script's hedges.
- Captions use the script's exact words, never Whisper's spelling. Hide captions while a card
  shows the same words. Keep phrases like "December 5th" together (`GLUE`).
- Hindi: captions and cards need a Devanagari font (Kohinoor Devanagari); test one frame first.

Audio:
- Never use clip audio. VO untouched. Music at the context.md level (default -25 dB) under the VO,
  faded over the last 1.5 s. Master to -14 LUFS with one fixed gain + limiter (assemble.py).
- No SFX unless the owner provides or approves them.

Variety (YouTube inauthentic-content risk): don't reuse the same hook layout, card set and
colours on every reel. Rotate graphic types, card colours and hook styles between reels; note in
the delivery what is new.

## Review checklist

- [ ] Frame 1 has the hook text and visible movement.
- [ ] No graphic over any face, at any time (check every graphic window on the sheet).
- [ ] No text outside its card, nothing past the right margin or in the bottom 20%.
- [ ] Captions match the script word for word, gold words correct, no caption chunk ends on "the/of/a".
- [ ] review.py motion: near-still 0.0 s, median >= 6, no "frozen-start" shots listed.
- [ ] review.py audio: -14 +-0.5 LUFS, peak <= -1 dBFS.
- [ ] Length = VO + tail; video and audio streams present; 1080x1920 30 fps.
- [ ] Every beat in context.md is on screen; invented content labelled; no forbidden topics shown.

## Files

- `scripts/` intake, transcribe, build_base, build_overlay, place, render_overlay, assemble, review, common
- `templates/plan_template.py` start point for each reel
- `references/example_plan_reel01.py` the approved Reel 01 plan (all graphic types in use)
- `references/lessons.md` what the owner corrected on Reel 01 and why; reference reel measurements
- `assets/yunet.onnx` face detector (MIT, see assets/NOTICE.md)

When the long-form skill is built, reuse: transcribe (word timing + script alignment), frozen-start
skipping and camera moves, face-aware placement, loudness mastering and review.py. Change: 16:9
frame, safe zones, pacing targets (longer shots, chapters), caption style.
