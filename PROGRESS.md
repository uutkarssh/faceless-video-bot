# PROGRESS

## What this is
The faceless-video-bot repo: a fully cloud-based (GitHub Actions, Linux) pipeline that turns a
topic into a 1080x1920 30fps Hindi faceless short with heavy motion graphics, layered SFX and an
untouched ElevenLabs voice-over. First video: **history-of-computers** (96.5s).

## DONE (verified)
- [x] Kit extracted from skill.pdf into the repo; SqFace / face tracking / HDR / whisper /
      Mac-only tools removed; kept: Glitch.tsx, plan.py ideas, make_sfx synthesis, sfx_mix
      approach, frame-grid snapping, chunked render, dropped-frame repair, stills checking.
- [x] Voice: ElevenLabs multilingual_v2, voice "Brian" (deep male), 1245-char Hindi script ->
      `public/reels/history-of-computers/voice.mp3` (96.5s, UNTOUCHED, cached in git so the API
      is never called again) + word-level `transcript.json` from the character alignment.
      Used ~2.6k of the 10k free characters.
- [x] Script: 216 words, every fact verified (see sources.md).
- [x] New Remotion blocks (src/FgFx.tsx + src/FgBlocks.tsx): kinetic Hindi typography
      (slam/slide/rise/scale/blur per spoken word), giant year slams with RGB split, travelling
      vertical timeline (1822-2007), counters (17,000 tubes / 70,000 / 92 अरब), 11 line-draw SVG
      illustrations, Ken Burns photos with grain/scanlines/torn paper + credit lines, split
      screens, list pops, matrix code rain, neon grid, particles, whip pans, push-ins, glitch
      cuts (6), end card CTA. Fonts: Noto Sans Devanagari + Mukta (Devanagari-capable ONLY).
- [x] `tools/plan.py` (shot builder: frame-grid snap, back-to-back validation, min 0.7s,
      SFX recipe) + `work/history-of-computers/build.py`: 53 shots, 189 sounds, avg cut 1.82s.
- [x] `npx tsc -p .` — CLEAN.
- [x] 19 local check stills rendered + VLM-inspected: Devanagari correct (no tofu/matras
      missing), no overlaps, safe zones respected. Two suspected tiles re-checked at 75% scale:
      all fine.
- [x] tools: make_voice.py, fetch_media.py (Wikimedia/Openverse/Pexels/Pixabay/Pollinations
      with per-request retries), make_sfx.py (17 kit SFX + bass_hit + 98s music bed),
      sfx_mix.py (voice untouched, music ducks under voice, mix peak <= voice peak),
      render.sh (chunks, concurrency 2, join, mix, repair, check), repair_frames.py,
      stills.mjs, check_video.py, register.py.
- [x] Workflow `.github/workflows/make-video.yml` (workflow_dispatch topic+script, push on
      script.txt; caches node_modules + media; uploads final mp4 + stills + report artifacts).

## NOT DONE / next steps
- [ ] **PUSH + set repo secrets + trigger the first Actions run** (was next when budget ended).
- [ ] Retry the historical Wikimedia photos from here (they were rate-limited): re-run
      `python3 tools/fetch_media.py` — the plan auto-upgrades to real photos when present.
      Missing right now: eniac, babbage, difference_engine, ada, turing, enigma, vacuum_tube,
      transistor, intel4004, ibm_pc, apple2, berners_lee, first_website, iphone, abacus.
      (The render still works: those beats fall back to typography/SVG illustrations.)
- [ ] Watch the Actions run, download artifacts, LOOK at the still sheet, fix anything, re-run.
- [ ] Final QC (Step 7) on the rendered video: 1080x1920/30fps/duration/black frames/peaks —
      `tools/check_video.py` runs inside render.sh and its output is in the artifacts.

## FAILED / known issues
- Wikipedia/Commons API rate-limited this sandbox IP intermittently (429/403 burst throttle);
  the fetcher now spaces calls + retries, and Actions runs from a different IP.
- Openverse API: 429 throttled from this IP ("try again in 20390s") — skipped for now.
- Pollinations.ai: intermittent 402 (free quota) — only used as the last fallback.
- Commons full-text search: "cirrussearch-too-busy" (Commons-side outage) — the fetcher uses
  article lead images / page file lists instead of search.

## How to continue (agent)
1. Read this file. 2. `git status` should be clean; if not, commit. 3. Push to
   https://github.com/uutkarssh/faceless-video-bot (token in the user's message; use
   `git push https://x-access-token:$GH_TOKEN@github.com/uutkarssh/faceless-video-bot.git main`).
   4. Set repo secrets ELEVENLABS_API_KEY / PEXELS_API_KEY / PIXABAY_API_KEY via the GitHub API.
   5. Retry fetch_media.py. 6. Dispatch the workflow, poll the run, download artifacts, do the
   Step-7 QC, fix, re-run.
