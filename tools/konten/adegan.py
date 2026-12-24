#!/usr/bin/env python3
"""Merender Adegan (kisi warna 32x20) ke PNG agar bisa dilihat dan diperiksa dengan mata.

  python3 tools/konten/adegan.py render <berkas.json> <folder-keluaran> [--skala 16]
berkas.json: daftar Adegan, atau berkas bahan.json yang punya kunci "scenes", atau packs/core.json.
Tiap Adegan menjadi <folder>/<id tanpa 'scene:'>.png. Titik (.) = latar abu terang.
"""
import json, os, sys
from PIL import Image

def gambar(s, ukuran):
    """Gambar RGB sebuah Adegan pada ukuran piksel tertentu."""
    pal = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in s["palette"].items()}
    im = Image.new("RGB", (s["w"], s["h"]), (235, 235, 235))
    for y, row in enumerate(s["rows"]):
        for x, ch in enumerate(row):
            if ch in pal: im.putpixel((x, y), pal[ch])
    return im.resize(ukuran, Image.NEAREST)

def png_cocok(s, path):
    """True bila PNG di path memang hasil render kisi Adegan ini (bukan render versi lama)."""
    im = Image.open(path).convert("RGB")
    return im.size[0] % s["w"] == 0 and im.size[1] % s["h"] == 0 and im.tobytes() == gambar(s, im.size).tobytes()

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 3 or a[0] != "render": print(__doc__); return 2
    skala = int(sys.argv[sys.argv.index("--skala") + 1]) if "--skala" in sys.argv else 16
    raw = json.load(open(a[1]))
    scenes = raw if isinstance(raw, list) else raw.get("scenes", [])
    os.makedirs(a[2], exist_ok=True)
    for s in scenes:
        im = gambar(s, (s["w"] * skala, s["h"] * skala))
        p = os.path.join(a[2], s["id"].replace("scene:", "") + ".png"); im.save(p); print(p)
    return 0

if __name__ == "__main__":
    sys.exit(main())
