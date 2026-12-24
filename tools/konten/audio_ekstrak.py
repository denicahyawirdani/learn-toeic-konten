#!/usr/bin/env python3
"""Mengekstrak klip dari packs/audio.bin ke folder klip, agar generate.py hanya membuat klip BARU.

  python3 tools/konten/audio_ekstrak.py [packs/audio.bin] [folder-klip]
Format audio.bin: "LTA1", jumlah (4 byte), lalu tiap klip: kunci hex 12 karakter, offset (4 byte), panjang (4 byte).
"""
import os, struct, sys

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "packs/audio.bin"
    out = sys.argv[2] if len(sys.argv) > 2 else "build/audio-clips"
    b = open(src, "rb").read()
    if b[:4] != b"LTA1": print("bukan audio.bin LTA1"); return 1
    n = struct.unpack(">I", b[4:8])[0]
    os.makedirs(out, exist_ok=True)
    p = 8
    for _ in range(n):
        key = b[p:p + 12].decode("ascii"); off, ln = struct.unpack(">II", b[p + 12:p + 20]); p += 20
        open(os.path.join(out, key + ".opus"), "wb").write(b[off:off + ln])
    print(n, "klip diekstrak ke", out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
