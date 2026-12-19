"""Sound effects + music bed for faceless reels (public/sfx/*.wav, public/music/bed.wav).
Synthesised with numpy — no downloads, no licences to worry about. The kit's 17 SFX already
exist in public/sfx/ (kept from the Square Explainer kit); this adds:
  - bass_hit.wav   the deep sub-drop for the hook
  - public/music/bed.wav   a quiet cinematic ambient bed (ducks under the voice in sfx_mix.py)
usage: python3 tools/make_sfx.py [bed_duration_seconds]
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "sfx"
MUS = ROOT / "public" / "music"
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def env(d, a=0.005, r=None, curve=3.0):
    x = t(d)
    r = r or d - a
    return np.minimum(1, x / max(a, 1e-4)) * np.clip(1 - (x - a) / r, 0, 1) ** curve


def lowpass(x, cutoff):
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k[i] * (x[i] - acc)
        y[i] = acc
    return y


def bass_hit(d=1.1):
    """deep sub drop: 85 -> 32 Hz sweep with a long decay + a soft thump noise layer"""
    x = t(d)
    f = 85 * (32 / 85) ** (x / d)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.004, curve=2.2)
    sub = 0.6 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR) * env(d, 0.02, curve=1.6)
    thump = lowpass(rng.uniform(-1, 1, len(x)), 900) * env(d, 0.001, 0.07, 5)
    y = body + sub + 0.4 * thump
    return y / (np.abs(y).max() + 1e-9) * 0.92


def music_bed(dur):
    """quiet cinematic pad: A-minor-ish sines with slow LFOs + air + a sparse low pulse.
    ~-26 dB by design; sfx_mix ducks it under the voice anyway."""
    x = t(dur)
    chords = [
        (110.0, 165.0, 220.0, 261.63),   # A2 E3 A3 C4
        (98.0, 146.8, 196.0, 246.9),     # G2 D3 G3 B3
    ]
    seg = 16.0
    y = np.zeros_like(x)
    for i in range(int(dur / seg) + 1):
        ch = chords[i % len(chords)]
        m = (x >= i * seg) & (x < (i + 1) * seg)
        if not m.any():
            continue
        fade = np.clip((x[m] - i * seg) / 3.0, 0, 1) * np.clip(((i + 1) * seg - x[m]) / 3.0, 0, 1)
        for k, f in enumerate(ch):
            y[m] += 0.16 * np.sin(2 * np.pi * f * x[m] + k) * fade * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * x[m] + k))
    # slow breathing amplitude + stereo-ish detune shimmer
    y *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.05 * x)
    # air
    air = lowpass(rng.uniform(-1, 1, len(x)), 700) * 0.012 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.03 * x))
    # sparse low pulse every 4 s (heartbeat of the bed)
    pulse = np.zeros_like(x)
    for beat in np.arange(2.0, dur, 4.0):
        i0 = int(beat * SR)
        n = min(int(0.5 * SR), len(x) - i0)
        if n > 0:
            pulse[i0:i0 + n] += 0.05 * np.sin(2 * np.pi * 55 * x[i0:i0 + n]) * env(0.5, 0.01, curve=3)
    y = y + air + pulse
    y /= (np.abs(y).max() + 1e-9) / 0.30  # peak -10 dB inside the file; mixer plays it at low volume
    return y


def write(name, y, directory=OUT):
    directory.mkdir(parents=True, exist_ok=True)
    st = np.stack([y, y], 1)
    with wave.open(str(directory / name), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{name:14} {len(y) / SR:6.2f}s  peak {np.abs(y).max():.2f} -> {directory / name}")


if __name__ == "__main__":
    if not (OUT / "bass_hit.wav").exists():
        write("bass_hit.wav", bass_hit())
    else:
        print("bass_hit.wav cached")
    dur = float(__import__("sys").argv[1]) if len(__import__("sys").argv) > 1 else 120.0
    write("bed.wav", music_bed(dur), MUS)
