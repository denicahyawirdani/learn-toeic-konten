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
# Unduh ke berkas sementara dulu: unduhan gagal atau terputus tidak boleh meninggalkan model rusak yang dianggap sudah ada.
unduh() {
  [ -s "$MODEL_DIR/$1" ] && return 0
  local tmp="$MODEL_DIR/$1.part"
  if ! curl -fL -sS -o "$tmp" "$U/$1"; then
    rm -f "$tmp"; echo "GAGAL mengunduh $U/$1" >&2; return 1
  fi
  mv "$tmp" "$MODEL_DIR/$1"
}
unduh kokoro-v1.0.int8.onnx
unduh voices-v1.0.bin
python3 tools/konten/audio_ekstrak.py packs/audio.bin "$CLIPS"
python3 tools/audio/generate.py --model "$MODEL_DIR/kokoro-v1.0.int8.onnx" --voices "$MODEL_DIR/voices-v1.0.bin" --clips "$CLIPS"
