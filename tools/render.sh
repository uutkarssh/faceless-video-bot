#!/bin/bash
# Final render: sequential chunks (never in parallel), join, SFX mix over the untouched voice,
# repair of randomly dropped frames, then checks.
#   usage: bash tools/render.sh <slug>
# Output: out/<slug>_final.mp4  (1080x1920, 30 fps, H.264 + AAC)
set -e -o pipefail
SLUG=$1
cd "$(dirname "$0")/.."
PY=python3
ID="FG-${SLUG//_/-}"
FPS=$($PY -c "import json;print(json.load(open('src/reels/$SLUG/editPlan.json'))['meta']['fps'])")
DUR=$($PY -c "import json;print(json.load(open('src/reels/$SLUG/editPlan.json'))['meta']['durationSec'])")
LAST=$($PY -c "print(round($DUR*$FPS)-1)")
CHUNK=${CHUNK_FRAMES:-450}
GL=${REMOTION_GL:-swangle}
mkdir -p out work/$SLUG
$PY tools/register.py
$PY tools/make_sfx.py $DUR
npx remotion browser ensure
: > out/.${SLUG}_parts.txt
for ((a=0; a<=LAST; a+=CHUNK)); do
  b=$(( a+CHUNK-1 < LAST ? a+CHUNK-1 : LAST ))
  for try in 1 2; do
    npx remotion render $ID out/.${SLUG}_$a.mp4 --frames=$a-$b --muted --concurrency=${CONCURRENCY:-2} \
      --jpeg-quality=100 --codec=h264 --crf=16 --pixel-format=yuv420p --timeout=120000 --gl=$GL \
      > work/$SLUG/render_$a.log 2>&1 && break
    [ $try = 2 ] && { echo "render failed at frame $a (see work/$SLUG/render_$a.log)"; exit 1; }
    echo "retrying chunk $a"
  done
  echo "file '.${SLUG}_$a.mp4'" >> out/.${SLUG}_parts.txt
  echo "rendered frames $a-$b"
done
ffmpeg -v error -y -f concat -safe 0 -i out/.${SLUG}_parts.txt -c copy out/.${SLUG}_raw.mp4
$PY tools/sfx_mix.py $SLUG out/.${SLUG}_raw.mp4 work/$SLUG/sfx.json out/.${SLUG}_sfx.mp4
npx remotion bundle --out-dir=work/$SLUG/bundle > work/$SLUG/bundle.log 2>&1
$PY tools/repair_frames.py $ID work/$SLUG/bundle out/.${SLUG}_raw.mp4 out/.${SLUG}_sfx.mp4 out/${SLUG}_final.mp4 ""
$PY tools/check_video.py out/${SLUG}_final.mp4 public/reels/$SLUG/voice.mp3 | tee work/$SLUG/check.txt
rm -rf work/$SLUG/bundle out/.${SLUG}_[0-9]*.mp4   # bundles copy all of public/ (GBs): always clean up
echo "done: out/${SLUG}_final.mp4"
