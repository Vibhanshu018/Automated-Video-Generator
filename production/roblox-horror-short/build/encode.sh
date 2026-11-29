#!/usr/bin/env bash
# Encode the finished frame sequence + mastered audio into the deliverables.
# Usage: ./build/encode.sh [frames_dir]
set -euo pipefail
cd "$(dirname "$0")/.."
FFMPEG=${FFMPEG:-/tmp/ffm/node_modules/@ffmpeg-installer/linux-x64/ffmpeg}
FRAMES=${1:-frames/final}
AUD=assets/audio/master_norm.wav
OUT=out

mkdir -p "$OUT"

# 0. make sure the loudness master exists
if [[ ! -f "$AUD" ]]; then
  "$FFMPEG" -hide_banner -y -i assets/audio/mix_stereo.wav \
    -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -ac 2 "$AUD"
fi

echo "→ MP4 (1080x1920, H.264 High, CRF 25 + light temporal denoise, faststart)"
"$FFMPEG" -hide_banner -y \
  -framerate 30 -i "$FRAMES/%05d.jpg" \
  -i "$AUD" \
  -vf "hqdn3d=2.0:2.0:4.0:4.0" \
  -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p -profile:v high -level 4.2 \
  -maxrate 12M -bufsize 24M \
  -x264-params "keyint=60:min-keyint=30:scenecut=0" \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest -movflags +faststart \
  -metadata title="I Joined a Roblox Server With Only One Player..." \
  "$OUT/horror_short_1080x1920.mp4"

echo "→ poster / cover frame"
"$FFMPEG" -hide_banner -y -i "$OUT/horror_short_1080x1920.mp4" \
  -ss 00:00:01.15 -frames:v 1 -q:v 2 "$OUT/thumbnail.jpg"
"$FFMPEG" -hide_banner -y -i "$OUT/horror_short_1080x1920.mp4" \
  -ss 00:00:42.90 -frames:v 1 -q:v 2 "$OUT/scare_frame.jpg"
"$FFMPEG" -hide_banner -y -i "$OUT/horror_short_1080x1920.mp4" \
  -ss 00:00:15.00 -frames:v 1 -q:v 2 "$OUT/cover_one_player.jpg"

echo "→ probes"
"$FFMPEG" -hide_banner -i "$OUT/horror_short_1080x1920.mp4" 2>&1 | grep -E "Duration|Stream"
echo "done → $OUT/horror_short_1080x1920.mp4"
