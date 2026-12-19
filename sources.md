# Facts and sources — "History of Computers" (Hindi)

Every year, name and number spoken in the video was checked against a reliable source.
Nothing was invented. Links verified 2026-12-19.

## The script, fact by fact

| spoken (Hindi) | fact | source |
|---|---|---|
| साल 1946, दुनिया का पहला electronic computer ENIAC | ENIAC unveiled Feb 1946, first general-purpose electronic computer | [Penn Today](https://penntoday.upenn.edu/news/worlds-first-general-purpose-computer-turns-75), [Wikipedia: ENIAC](https://en.wikipedia.org/wiki/ENIAC) |
| पूरा कमरा जितना बड़ा | footprint 1,800 sq ft (167 m²) | [Penn Today](https://penntoday.upenn.edu/news/worlds-first-general-purpose-computer-turns-75) |
| 30 टन भारी | weighed 30 short tons (~27,000 kg) | [Penn Today](https://penntoday.upenn.edu/news/worlds-first-general-purpose-computer-turns-75) |
| जेब का phone उससे करोड़ों गुना ताकतवर | conservative order-of-magnitude claim: ENIAC ~5,000 additions/sec vs a modern smartphone at tera-OPS ⇒ ≥ millions of times | [Wikipedia: ENIAC](https://en.wikipedia.org/wiki/ENIAC) (5,000 operations/sec) |
| ऐबेकस से गणना | abacus used for calculation for thousands of years | [Wikipedia: Abacus](https://en.wikipedia.org/wiki/Abacus) |
| 1642 में Pascal की पहली mechanical calculator | Pascaline built 1642 by Blaise Pascal | [Wikipedia: Pascal's calculator](https://en.wikipedia.org/wiki/Pascal%27s_calculator) |
| 1822 में Babbage ने Difference Engine का idea | Difference Engine proposed to the Royal Astronomical Society in 1822 | [Wikipedia: Difference engine](https://en.wikipedia.org/wiki/Difference_engine) |
| 1837 में Analytical Engine | Analytical Engine designed from 1837 | [Wikipedia: Analytical Engine](https://en.wikipedia.org/wiki/Analytical_Engine) |
| Ada Lovelace — पहली program/programmer | her 1843 Note G is widely considered the first published computer program | [Wikipedia: Ada Lovelace](https://en.wikipedia.org/wiki/Ada_Lovelace) |
| Alan Turing ने Enigma code तोड़ा | Turing worked at Bletchley Park on breaking Enigma, WW2 | [Wikipedia: Alan Turing](https://en.wikipedia.org/wiki/Alan_Turing) |
| 17 हज़ार से ज़्यादा vacuum tubes | 17,468 vacuum tubes | [Penn Today](https://penntoday.upenn.edu/news/worlds-first-general-purpose-computer-turns-75) |
| 70 हज़ार resistors | 70,000 resistors (also 10,000 capacitors, 1,500 relays) | [Penn Today](https://penntoday.upenn.edu/news/worlds-first-general-purpose-computer-turns-75) |
| 1947 में Bell Labs में transistor | point-contact transistor, December 1947, Bardeen & Brattain, Bell Labs | [Computer History Museum](https://www.computerhistory.org/siliconengine/invention-of-the-point-contact-transistor/), [Wikipedia: History of the transistor](https://en.wikipedia.org/wiki/History_of_the_transistor) |
| 1958 में integrated circuit | Jack Kilby, Texas Instruments, 1958 | [Wikipedia: Integrated circuit](https://en.wikipedia.org/wiki/Integrated_circuit) |
| 1971 में Intel 4004 | released November 15, 1971; first commercially available microprocessor | [Wikipedia: Intel 4004](https://en.wikipedia.org/wiki/Intel_4004) |
| 1981 में IBM PC | IBM Personal Computer model 5150, August 1981 | [Wikipedia: IBM Personal Computer](https://en.wikipedia.org/wiki/IBM_Personal_Computer) |
| Apple / घर-घर | Apple II (1977) among first highly successful personal computers | [Wikipedia: Apple II](https://en.wikipedia.org/wiki/Apple_II) |
| Microsoft का software हर जगह | MS-DOS shipped on the IBM PC from 1981 | [Wikipedia: MS-DOS](https://en.wikipedia.org/wiki/MS-DOS) |
| 1991 में Tim Berners-Lee की WWW | first website put online at info.cern.ch in 1991 | [CERN](https://home.cern/science/computing/birth-of-the-web), [info.cern.ch](http://info.cern.ch) |
| 2007 में iPhone | announced January 9, 2007; released June 2007 | [Wikipedia: iPhone (1st generation)](https://en.wikipedia.org/wiki/IPhone_(1st_generation)) |
| 92 अरब से ज़्यादा transistors | Apple M3 Max: 92 billion transistors | [Apple Newsroom, Oct 30 2023](https://www.apple.com/newsroom/2023/10/apple-unveils-m3-m3-pro-and-m3-max-the-most-advanced-chips-for-a-personal-computer/) |
| ChatGPT जैसे tools करोड़ों लोग | ~100 million users within two months of launch (Jan 2023) | widely reported (UBS estimate); conservative "करोड़ों" |
| 80 साल में कमरे से जेब तक | 1946 → 2026 = 80 years | arithmetic |

## Voice
- ElevenLabs, model `eleven_multilingual_v2`, voice "Brian — Deep, Resonant and Comforting"
  (`nPczCjzI2devNBz1zQrb`), Hindi text. The mp3 is stored untouched in
  `public/reels/history-of-computers/voice.mp3`; word timings come from the ElevenLabs
  character-level alignment (`transcript.json`) — no whisper, no speed change, no cuts.

## Media credits
See `public/reels/history-of-computers/media.json` for the machine-readable list (file, source
page, licence, author). Summary at render time:
- Historical photos: Wikimedia Commons (public domain / CC), credited on screen at the bottom of
  each photo shot and in `media.json`.
- Modern B-roll & photos: Pixabay Content License (free, no attribution required) — credits
  stored in `media.json` and shown on screen: Ayajiw, blickpixel, TheDigitalArtist, lazarosv,
  Coverr-Free-Footage.
- Music bed & all SFX: synthesised in this repo (`tools/make_sfx.py`), no third-party rights.
- If Pollinations.ai images are used (fallback only): "AI-generated image (Pollinations.ai)".
  NOTE: AI images are never used for real people's faces.

## Notes / caveats
- Wikimedia Commons and Openverse were heavily rate-limited from the build machine during the
  first build; several historical photos may be missing from the first render (the plan falls
  back to kinetic typography and line-draw illustrations for those beats). Re-running
  `python3 tools/fetch_media.py` (locally or in GitHub Actions) fills them in when the APIs
  are reachable — the plan automatically switches to the real photo once it exists.
