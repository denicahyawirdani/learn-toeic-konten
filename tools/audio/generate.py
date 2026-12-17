#!/usr/bin/env python3
"""Membuat klip audio listening dari paket konten dengan Kokoro (Apache-2.0), lalu membangun packs/audio.bin.

Pemakaian (dari akar repo):
  pip install kokoro-onnx soundfile numpy
  # unduh kokoro-v1.0.int8.onnx dan voices-v1.0.bin dari
  # https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
  python3 tools/audio/generate.py --model kokoro.onnx --voices voices.bin [--clips build/audio-clips]

Klip dikunci hash pembicara+teks (lihat Audio.key di Engine), jadi hanya baris yang belum punya klip yang dibuat ulang.
Perlu ffmpeg (libopus). Setelah selesai: content-tool audio-check packs/audio.bin packs/core.json harus OK.
"""
import argparse, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE = {"Woman": ("af_heart", 1.0), "Man": ("am_michael", 1.0), "Speaker": ("af_bella", 1.0), "Narrator": ("am_adam", 0.95)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--voices", required=True)
    ap.add_argument("--clips", default="build/audio-clips"); ap.add_argument("--out", default="packs/audio.bin")
    ap.add_argument("--tool", default="tools/content-tool/bin/content-tool"); ap.add_argument("--packs", nargs="+", default=["packs/core.json"])
    a = ap.parse_args()
    os.makedirs(a.clips, exist_ok=True)
    lines = subprocess.run([a.tool, "audio-lines", *a.packs], capture_output=True, text=True, check=True).stdout.splitlines()
    rows = [l.split("\t") for l in lines if l.strip()]
    k = Kokoro(a.model, a.voices)
    todo = [r for r in rows if not os.path.exists(os.path.join(a.clips, r[0] + ".opus"))]
    print(f"{len(rows)} baris, {len(todo)} perlu dibuat", flush=True)
    for n, (key, who, text) in enumerate(todo, 1):
        voice, speed = VOICE[who]
        audio, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        wav = os.path.join(a.clips, key + ".wav"); sf.write(wav, audio, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-c:a", "libopus", "-b:a", "24k", os.path.join(a.clips, key + ".opus")], check=True)
        os.remove(wav)
        if n % 25 == 0: print(f"{n}/{len(todo)}", flush=True)
    only = os.path.join(a.clips, ".keep"); 
    keep = {r[0] for r in rows}
    stray = [f for f in os.listdir(a.clips) if f.endswith(".opus") and f[:-5] not in keep]
    for f in stray: os.remove(os.path.join(a.clips, f))
    subprocess.run([a.tool, "audio-build", "--out", a.out, a.clips], check=True)
    subprocess.run([a.tool, "audio-check", a.out, *a.packs], check=True)

if __name__ == "__main__": main()
