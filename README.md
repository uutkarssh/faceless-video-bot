# faceless-video-bot

Turns a topic into a **faceless 9:16 Hindi short video** (1080x1920, 30 fps, 75-100 s) with
heavy motion graphics, layered sound effects and a documentary Hindi voice-over — rendered
**fully in the cloud** on GitHub Actions (no Mac, no camera, no face).

First video: **"History of Computers — कमरे से जेब तक" (96.5 s, Hindi)**.

---

## Where to find the video (no coding needed)

1. Open the repo on GitHub: https://github.com/uutkarssh/faceless-video-bot
2. Click **Actions** (top bar) → click the latest **make-video** run (green check).
3. Scroll down to **Artifacts** → download **history-of-computers-video** (unzip it —
   `history-of-computers_final.mp4` is your video; the `f_*.jpg` files are check stills).
4. Also there: **history-of-computers-media** (the photos used, with credits).

If the video is missing, open the run and read the red step — then just re-run
**Run workflow** (right side). Common hiccup: a flaky network download; re-running fixes it.

## What each part of the video shows

| time | you hear (Hindi) | you see |
|---|---|---|
| 0-3 s | साल 1946… | giant slam title + deep bass hit |
| 3-9 s | दुनिया का पहला computer ENIAC… | kinetic words, glitch cut, "30 टन" counter |
| 9-14 s | आपकी जेब का phone… | split screen ENIAC vs your phone, "करोड़ों गुना ताकतवर" |
| 14-23 s | ऐबेकस… Pascal | abacus line-drawing, 1642 year slam, gears |
| 23-36 s | Babbage, Ada Lovelace | 1822/1837 year slams, real photos (Ken Burns + grain), "पहली programmer!" |
| 36-43 s | Turing, Enigma | WW2 glitch cut, Turing photo, matrix code rain "Enigma", Enigma machine photo |
| 43-50 s | ENIAC numbers | real ENIAC photo, counters: 17,000 tubes → 70,000 resistors |
| 50-64 s | transistor, IC, 4004 | 1947 slam, transistor photo, छोटा/सस्ता/भरोसेमंद pops, chip drawing |
| 64-70 s | IBM PC, Apple, Microsoft | 1981 slam, real IBM PC + Apple II photos |
| 70-76 s | WWW | 1991 slam, Tim Berners-Lee photo, first-website screenshot |
| 76-84 s | iPhone, 92 अरब transistors | 2007 slam, phone B-roll, circuit macro, "92 अरब" counter |
| 84-90 s | AI, ChatGPT | AI network image, glitch "ChatGPT", server-room B-roll |
| 90-96 s | कमरे से जेब तक | the 1822→2007 timeline travels by, ENIAC-vs-phone split, FOLLOW button |

Sound: whoosh on every cut, slams on years/big words, glitch sounds, counter ticks, pops on
list items, risers before big years, a bass hit on the hook — and a quiet synthesized music bed
that ducks under the voice. **The voice-over file is never edited** — SFX are only added on top.

## Facts, photos and credits

- Every year, name and number is verified — see **sources.md**.
- Photo credits are stored in `public/reels/history-of-computers/media.json` and shown in
  small text at the bottom of each photo shot. Historic photos come from Wikimedia Commons
  (public domain / CC BY / CC BY-SA); modern B-roll from Pixabay; the music bed and all sound
  effects are synthesized inside the repo (no third-party rights).
- The voice is ElevenLabs (model eleven_multilingual_v2, voice "Brian" — deep, documentary).
  It is generated once, then cached in git, so re-renders never call the API again.

## How to make the NEXT video (simple path)

1. Edit **script.txt** in the repo (GitHub web editor works): write your new Hindi script,
   ~200-230 words, under ~1500 characters (free-plan limit).
2. Delete `public/reels/history-of-computers/voice.mp3` and `transcript.json`
   (this tells the bot to generate a fresh voice from the new script).
3. Commit → the **make-video** workflow starts automatically (it triggers on script.txt
   changes), or run it manually: **Actions → make-video → Run workflow**.
4. Download the new video from the run's Artifacts like above.

Notes for the next video:
- The shot plan lives in `work/history-of-computers/build.py` — for a new TOPIC you'd copy
  that file to `work/<new-slug>/build.py`, adjust the shot list + `media_spec.json`, and set
  `slug` in `config.json`. (Ask the bot to do this for you — it's a 10-minute job for it.)
- Free ElevenLabs plan: ~10,000 characters/month — each video uses ~1,300.

## How the pipeline works (the 1-paragraph version)

GitHub Actions checks out the repo, installs Node 20 + Python 3.11 + ffmpeg + Chrome,
generates the voice (or reuses the cached one), downloads only-licensed photos
(Wikimedia Commons → Openverse → Pexels → Pixabay → AI-generated fallback), builds the
shot plan (53 shots, every cut snapped to the frame grid, word-level timing from the voice),
renders check-stills, renders the video in sequential chunks (concurrency 2), mixes the
SFX + music over the untouched voice, repairs any dropped frames, runs a QC gate
(resolution/fps/duration/no black frames/no audio clipping) and uploads everything as
artifacts. Nothing over 50 MB is committed; the mp4 lives only in the artifacts.

## Repo map (for the curious)

```
script.txt                 the Hindi script (edit this for the next video)
config.json                voice settings (ElevenLabs voice id, model, slug)
sources.md                 every fact + its source link
work/<slug>/build.py       the shot plan for the reel (times come from the voice)
work/<slug>/media_spec.json  which photos to search for, per beat
src/FgBlocks.tsx           the motion-graphics blocks (kinetic Hindi text, timeline, counters…)
src/FgFx.tsx               backdrops, camera moves, film effects, line-draw illustrations
tools/make_voice.py        ElevenLabs voice + word timestamps (cached)
tools/fetch_media.py       licensed media fetcher (5 sources, never gives up)
tools/plan.py              plan builder + SFX recipe generator
tools/make_sfx.py          synthesizes all sound effects + the music bed
tools/sfx_mix.py           mixes voice + SFX + music (voice stays untouched)
tools/render.sh            chunked render → join → mix → repair → check
tools/check_video.py       the QC gate
.github/workflows/make-video.yml   the cloud pipeline
```

Remotion is free for individuals and small teams (https://www.remotion.dev/license).
Fonts: Noto Sans Devanagari + Mukta (SIL Open Font License) — Devanagari-capable, because
Inter/Anton would show empty boxes for Hindi.
