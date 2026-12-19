# Lessons from Reel 01 (Santa's Roast, Dec 2026)

Each item: what went wrong or what the owner asked, and the rule it became.

| # | Version | Owner note / finding | Rule now in the skill |
|---|---|---|---|
| 1 | v1 review | Hook box covered the main face; poem text small and badly wrapped; gold signature unreadable on a light sweater; stamp past the right margin | Cards are compact, wrap with explicit `<br>`, sit on parchment/solid backgrounds, stay inside x 60-940 |
| 2 | v1 | Captions split "December / 5th", "Secret / Santa" | `GLUE` words + default small-word glue |
| 3 | v2 | Loudness -21 LUFS (VO default level) | Master the finished mix to -14 LUFS with one gain + limiter; VO/music balance unchanged |
| 4 | v2 (owner) | "These boxes appear on the faces of the characters" | Face-aware placement (place.py): YuNet every 0.1 s over each card's window, padded for hair/chin; card shrinks/moves to the nearest face-free spot |
| 5 | v3 | Placer measured already-scaled cards (double shrink) | Measure cards with transform reset |
| 6 | v3 (owner) | "Frames freeze at the start of every clip, then motion starts" | Grok clips start nearly still for 0.2-1.8 s: skip measured frozen start; continuous camera move on every shot; run punch-ins on from the same clip; slow a short clip slightly rather than show its frozen start |
| 7 | v4 | Hands and wreath patterns detected as faces blocked good spots | Keep only face detections that recur (>= 3 overlapping hits) |
| 8 | v4 | 3-line CTA card had no face-free space at a readable size | One-line CTA strip; the captions carry the full sentence |
| 9 | v4 (owner) | "PUBLISHED" ran outside the stamp border | Stamp border sizes to its text (inline-block + padding), never a fixed width |

Owner-approved defaults: keep VO exactly as recorded; captions bold white word-by-word, black
outline, key words gold, uppercase Avenir Next Condensed; music -25 dB; no SFX unless supplied.

## Reference reels (measured 19 Dec 2026, motion = mean abs RGB diff of 54x96 frames, 0.1 s apart)

| Reel | Role | Avg shot | Median motion | Near-still | Notes |
|---|---|---|---|---|---|
| TCR "Rome Survived Hannibal" (youtube.com/shorts/VMUK4YiPunc) | own | 6.0 s | 15.6 | 3.5 s | lively clips, long shots |
| TCR "Napoleon Was NOT Short" (youtube.com/shorts/ofmAyEk_Yhk) | own | 8.5 s | 7.5 | 2.0 s | same frozen-start problem |
| "Sixteen Days - Cincinnatus" (youtube.com/shorts/DCXG9UYzaIQ) | inspiration | 4.9 s | 6.6 | mixed | painterly stills + slow continuous camera drift, moves from frame 1 |
| "Born at the bottom of India" (youtube.com/shorts/unruy0aAsMI) | inspiration | 3.0 s | 14.2 | 0.4 s | fast cuts, every shot moving from frame 1 |
| Reel 01 v3 (before fix) | ours | 2.9 s | 3.7 | 5.1 s | frozen starts |
| Reel 01 v4 (approved) | ours | 2.9 s | 7.0 | 0.0 s | target met |

Take inspiration only (pacing, motion, continuity); never copy another channel's look.
