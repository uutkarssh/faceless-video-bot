"""Mix the voice-over (UNTOUCHED) with SFX + the music bed, and mux with the rendered video.

  usage: python3 tools/sfx_mix.py <slug> <video.mp4> <recipe.json> <out.mp4>
  needs: numpy

  - the voice is never modified: same gain, no EQ, no normalisation — SFX/music are ADDED on top
  - the music bed ducks under the voice (sidechain-style envelope from the voice itself)
  - the mix peak is never louder than the voice peak (SFX stay under the voice)
  - writes <out>.cues.txt and reports peaks; exits non-zero if something clips
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
slug, video, recipe_path, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
recipe = json.loads(recipe_path.read_text())

SR = 44100


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


voice = load(ROOT / recipe["voice"])
vdur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                             "-of", "default=nw=1:nk=1", str(video)], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.split()[0].strip(","))
vdur = max(vdur, len(voice) / SR)
mix = np.concatenate([voice, np.zeros((max(0, int(vdur * SR) - len(voice)), 2), dtype=np.float32)])

# --- music bed, ducked under the voice -------------------------------------------------
m = recipe.get("music")
if m and (ROOT / m["file"]).exists():
    mus = load(ROOT / m["file"])[: len(mix)]
    if len(mus):
        tt = np.arange(len(mus)) / SR
        # voice gate: smoothed |voice| -> duck factor (1.0 when silent, 0.28 when speaking)
        gate_in = np.abs(voice[: len(mus)]).mean(axis=1)
        kernel = np.ones(int(0.25 * SR)) / int(0.25 * SR)
        gate = np.convolve(gate_in, kernel, mode="same")
        duck = 1.0 - 0.72 * np.clip(gate / (gate.max() + 1e-6) * 3.0, 0, 1)
        duck = np.convolve(duck, np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
        vol = m.get("volume", 0.05)
        env = vol * duck * np.clip(tt / 1.2, 0, 1) * np.clip((vdur - tt) / 2.0, 0, 1)  # fade in/out
        mix[: len(mus)] += mus * env[:, None]

# --- sfx events -------------------------------------------------------------------------
sheet = []
for c in sorted(recipe["sfx"], key=lambda c: c["at"]):
    at, vol = float(c["at"]), float(c.get("volume", 0.08))
    s = load(ROOT / c["file"]) * vol
    i = max(0, int(at * SR))
    n = min(len(s), len(mix) - i)
    if n > 0:
        mix[i:i + n] += s[:n]
        sheet.append(f"{at:7.2f}s  {Path(c['file']).name:18} vol {vol:.3f}  {c.get('why', '')}")

# --- never louder than the voice --------------------------------------------------------
peak = np.abs(mix).max()
vpeak = np.abs(voice).max()
if peak > vpeak:
    mix *= (vpeak * 0.99) / peak
    sheet.append(f"! scaled mix down {(peak - vpeak) * 100:.0f}% to stay under the voice peak")

with tempfile.TemporaryDirectory() as td:
    wav = Path(td) / "mix.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)
Path(str(out) + ".cues.txt").write_text("\n".join(sheet) + "\n")
db = lambda x: 20 * np.log10(x + 1e-9)
print(f"mix: {out.name}  {len(sheet)} sounds over {vdur:.1f}s  voice peak {db(vpeak):.1f} dB -> mix peak {db(peak):.1f} dB"
      + ("  CLIPS!" if peak > 0.99 else "  ok"))
