"""QC gate for the final video: 1080x1920, 30 fps, duration matches the voice, no black frames,
audio not clipping. usage: python3 tools/check_video.py <final.mp4> <voice.mp3>"""
import json
import re
import subprocess
import sys
from pathlib import Path

video, voice = Path(sys.argv[1]), Path(sys.argv[2])
fails, notes = [], []


def probe(args):
    return subprocess.run(["ffprobe", "-v", "error", "-of", "csv=p=0", *args, str(video)], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()


wh = probe(["-select_streams", "v:0", "-show_entries", "stream=width,height"]).split(",")
w, h = (wh + ["0", "0"])[:2]
fr = probe(["-select_streams", "v:0", "-show_entries", "stream=r_frame_rate"])
fps = round(eval(fr)) if "/" in fr else float(fr)
dur = float(probe(["-show_entries", "format=duration"]))
vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)],
                            capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout)

if (int(w), int(h)) != (1080, 1920):
    fails.append(f"resolution {w}x{h} != 1080x1920")
if abs(fps - 30) > 0.01:
    fails.append(f"fps {fps} != 30")
if not (vdur - 0.4 <= dur <= vdur + 1.6):
    fails.append(f"duration {dur:.2f}s vs voice {vdur:.2f}s (mismatch)")

# frame count = duration x fps
count = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
                        "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()
if count and abs(int(count) - round(dur * fps)) > 2:
    fails.append(f"frame count {count} != {round(dur * fps)} (dropped frames?)")
else:
    notes.append(f"{count} frames")

# black frames (glitch cuts are brief and not pure black; anything >= 0.08s of black is a fail)
black = subprocess.run(["ffmpeg", "-i", str(video), "-vf", "blackdetect=d=0.05:pic_th=0.999:pix_th=0.016", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
blacks = re.findall(r"black_start:(\d+\.\d+)", black)
if blacks:
    fails.append(f"black frames at {', '.join(blacks[:8])}s")
else:
    notes.append("no black frames")

# audio peak
vol = subprocess.run(["ffmpeg", "-i", str(video), "-af", "volumedetect", "-f", "null", "-"],
                     capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
m = re.search(r"max_volume:\s*(-?\d+\.?\d*)", vol)
if m:
    mv = float(m.group(1))
    notes.append(f"audio peak {mv:.1f} dB")
    if mv > -0.05:
        fails.append(f"audio clipping (max_volume {mv} dB)")

status = "PASS" if not fails else "FAIL"
print(json.dumps({"file": str(video), "status": status, "fails": fails,
                  "checks": {"w": int(w), "h": int(h), "fps": fps, "duration": round(dur, 2),
                             "voice_duration": round(vdur, 2), "notes": notes}}, ensure_ascii=False, indent=1))
sys.exit(0 if not fails else 1)
