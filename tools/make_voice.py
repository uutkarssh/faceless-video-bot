"""Generate the Hindi voice-over with ElevenLabs (with-timestamps) and save word timings.

  usage: python3 tools/make_voice.py [script.txt] [--test]
  needs: ELEVENLABS_API_KEY in the environment, requests (pip install requests)

  - model eleven_multilingual_v2, voice from config.json (voice_id)
  - endpoint: /v1/text-to-speech/{voice_id}/with-timestamps
  - character alignment -> word times -> public/reels/<slug>/transcript.json
    {"words": [{"text": ..., "start": ..., "end": ...}]}
  - audio saved as public/reels/<slug>/voice.mp3, NEVER modified afterwards
    (no speed-up, no cuts; the mixer only adds SFX on top)
  - CACHED: if voice.mp3 + transcript.json already exist, no API call is made.
  - prints HTTP status + error text on failure and exits non-zero.
"""
import base64
import json
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config.json").read_text())
SLUG = CFG["slug"]
OUT = ROOT / "public" / "reels" / SLUG
API = "https://api.elevenlabs.io/v1"
KEY = __import__("os").environ.get("ELEVENLABS_API_KEY", "")

PUNCT = "।!?,.;:\"'()[]—–-"


def clean_word(w: str) -> str:
    return w.strip(PUNCT + " \n\t")


def alignment_to_words(alignment: dict) -> list:
    """turn character-level alignment into word-level times; spaces carry null times."""
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    words, cur, cs, ce = [], "", None, None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"text": clean_word(cur), "start": round(cs, 3), "end": round(ce, 3)})
                cur, cs, ce = "", None, None
        else:
            cur += ch
            if s is not None:
                cs = s if cs is None else cs
            if e is not None:
                ce = e if ce is None else max(ce, e)
    if cur:
        words.append({"text": clean_word(cur), "start": round(cs, 3), "end": round(ce, 3)})
    return [w for w in words if w["text"]]


def synth(text: str) -> dict:
    r = requests.post(
        f"{API}/text-to-speech/{CFG['voice_id']}/with-timestamps",
        headers={"xi-api-key": KEY, "Content-Type": "application/json"},
        json={
            "text": text,
            "model_id": CFG["model_id"],
            "voice_settings": CFG["voice_settings"],
        },
        timeout=300,
    )
    if r.status_code != 200:
        print(f"ElevenLabs error HTTP {r.status_code}: {r.text[:500]}")
        sys.exit(1)
    return r.json()


def main() -> None:
    script_path = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ROOT / "script.txt"
    text = script_path.read_text().strip()
    print(f"script: {len(text)} chars, {len(text.split())} words")

    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "voice.mp3").exists() and (OUT / "transcript.json").exists() and "--test" not in sys.argv:
        w = json.loads((OUT / "transcript.json").read_text())["words"]
        print(f"cached: voice.mp3 + transcript.json ({len(w)} words, {w[-1]['end']:.2f}s) — no API call")
        return

    if "--test" in sys.argv:  # tiny probe so we never burn the full script on a bad setup
        text = "यह एक छोटा परीक्षण है।"
        print("TEST MODE: short probe sentence")

    data = synth(text)
    audio = base64.b64decode(data["audio_base64"])
    words = alignment_to_words(data["alignment"])

    if "--test" in sys.argv:
        print(f"test OK: {len(audio)} bytes, {len(words)} words, last word ends {words[-1]['end']:.2f}s")
        print("first words:", [w["text"] for w in words[:6]])
        return

    (OUT / "voice.mp3").write_bytes(audio)
    (OUT / "transcript.json").write_text(json.dumps({"words": words}, ensure_ascii=False, indent=1))
    print(f"saved voice.mp3 ({len(audio) / 1024:.0f} KB) + transcript.json: {len(words)} words, {words[-1]['end']:.2f}s")


if __name__ == "__main__":
    main()
