# PROGRESS

## STATUS: FIRST VIDEO DELIVERED (run 50481757547, all checks green)

**"History of Computers — कमरे से जेब तक"** — 1080x1920, 30 fps, 96.5 s, Hindi.
- Rendered in GitHub Actions (7 sequential chunks, concurrency 2), SFX-mixed, no dropped
  frames to repair. Run: https://github.com/uutkarssh/faceless-video-bot/actions/runs/50481757547
- Artifacts: `history-of-computers-video` (final mp4 + 53 stills + check) and
  `history-of-computers-media` (photos + credits). Local copy: /home/z/my-project/download/.
- QC (tools/check_video.py, re-verified locally): 1080x1920 ✓, 30fps ✓, 96.5s = voice ✓,
  2895/2895 frames ✓, no black frames ✓, audio peak -5.7 dB (no clipping) ✓, mix peak below
  voice peak ✓. Visual check: all 53 render stills inspected (VLM) — Devanagari clean (matras,
  conjuncts, chandrabindu all correct), no overlaps, safe zones respected, photos era-correct.
- All 20 media assets are REAL and licensed (Wikimedia Commons PD/CC + Pixabay) and committed
  to the repo — future runs fetch nothing. Full credits: sources.md + media.json.

## Pipeline (all working end to end)
ElevenLabs voice (cached, untouched) → media fetcher (5 sources, licences stored) →
plan builder (53 shots, frame-grid snapped, word-level sync, 188 SFX events) → tsc clean →
stills (70% of every shot) → chunked render → join → SFX+music mix (voice untouched,
bed ducks, peaks under voice) → dropped-frame repair (none needed) → QC gate → artifacts.

## Known notes
- Turing's image is the CC-BY-SA slate statue (the article's lead image), not a photo —
  acceptable; swap by changing the `pick` hint in media_spec.json and re-fetching.
- Commons search API was down ("cirrussearch-too-busy") during the first builds; the fetcher
  uses article image lists instead, which worked (all 15 historical photos came through).
- check_video.py's blackdetect must use pure-black thresholds (dark navy bg would false-POSITIVE);
  ffmpeg subprocesses need stdin=DEVNULL in some sandboxes. Both fixed.

## For the NEXT video
1. Edit script.txt (Hindi, ≤1500 chars, ~200-230 words).
2. Delete public/reels/<slug>/voice.mp3 + transcript.json → forces a fresh voice.
3. Push → workflow runs on script.txt change (or Actions → make-video → Run workflow).
4. Copy work/history-of-computers/build.py + media_spec.json for a new slug and set
   `slug` in config.json (the bot can do this for you).
