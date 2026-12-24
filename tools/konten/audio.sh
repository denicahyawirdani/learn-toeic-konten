#!/usr/bin/env bash
# Membuat audio.bin untuk Set Dengar dan Soal LISTEN baru, hanya klip yang belum ada.
# Pemakaian: tools/konten/audio.sh
# Butuh: python3, ffmpeg, pip (kokoro-onnx soundfile numpy), akses unduh model (github.com).
set -euo pipefail
cd "$(dirname "$0")/.."/..
CLIPS="${CLIPS:-build/audio-clips}"
MODEL_DIR="${MODEL_DIR:-build/kokoro}"
python3 -c "import kokoro_onnx" 2>/dev/null || pip install -q kokoro-onnx soundfile numpy
mkdir -p "$MODEL_DIR"
U=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f "$MODEL_DIR/kokoro-v1.0.int8.onnx" ] || curl -sL -o "$MODEL_DIR/kokoro-v1.0.int8.onnx" "$U/kokoro-v1.0.int8.onnx"
[ -f "$MODEL_DIR/voices-v1.0.bin" ] || curl -sL -o "$MODEL_DIR/voices-v1.0.bin" "$U/voices-v1.0.bin"
python3 tools/konten/audio_ekstrak.py packs/audio.bin "$CLIPS"
python3 tools/audio/generate.py --model "$MODEL_DIR/kokoro-v1.0.int8.onnx" --voices "$MODEL_DIR/voices-v1.0.bin" --clips "$CLIPS"
