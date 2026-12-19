"""Find single dropped frames (one frame much darker than BOTH neighbours, neighbours alike),
re-render each as a still from the bundle, and rebuild the video with them in place.
usage: python3 tools/repair_frames.py <comp id> <bundle dir> <video.mp4 (no audio)> <audio-source.mp4> <out.mp4> "<exclude ranges a-b,...>"
"""
import re
import subprocess
import sys
from pathlib import Path

comp, bundle, video, asrc, out, excl = sys.argv[1:7]
num, den = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", video], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip().split("/")
FPS = round(int(num) / int(den))
ex = [tuple(float(x) for x in r.split("-")) for r in excl.split(",") if r]
tmp = Path(video).parent / ("." + Path(out).stem + "_repair")
tmp.mkdir(exist_ok=True)
luma = tmp / "luma.txt"
subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                f"scale=108:192,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file={luma}", "-f", "null", "-"],
               check=True)
y = [float(m) for m in re.findall(r"YAVG=([\d.]+)", luma.read_text())]


def odd(i):
    m = (y[i - 1] + y[i + 1]) / 2
    return (y[i] < 0.8 * min(y[i - 1], y[i + 1]) and abs(y[i - 1] - y[i + 1]) < 4) or (abs(y[i - 1] - y[i + 1]) < 1.0 and abs(y[i] - m) > 2.0)


bad = [i for i in range(1, len(y) - 1) if odd(i) and not any(a <= i / FPS <= b for a, b in ex)]
print("dropped frames:", bad)
if not bad:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", asrc, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    sys.exit(0)
ins, fc, last = [], [], "0:v"
for k, f in enumerate(bad):
    png = tmp / f"f{f}.png"
    subprocess.run(["npx", "remotion", "still", bundle, comp, str(png), f"--frame={f}", "--gl=swangle",
                    "--timeout=120000"], check=True, capture_output=True)
    ins += ["-i", str(png)]
    nxt = f"v{k}"
    fc.append(f"[{last}][{k + 1}:v]overlay=enable='eq(n\\,{f})'[{nxt}]")
    last = nxt
fc.append(f"[{last}]format=yuv420p[vout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, *ins, "-i", asrc, "-filter_complex", ";".join(fc),
                "-map", "[vout]", "-map", f"{len(bad) + 1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", out], check=True)
print(f"repaired {len(bad)} frames -> {out}")
