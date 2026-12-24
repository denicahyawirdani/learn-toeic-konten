"""Menjalankan alat dari folder mana pun: jalur berkas di argumen dijadikan mutlak, lalu pindah ke akar repo (yang memuat packs/core.json).
Berkas yang belum ada (mis. masuk.json yang akan ditulis) juga dijadikan mutlak bila berekstensi berkas yang dipakai alat,
kecuali jalur packs/... dan tools/... yang memang ada di akar repo."""
import os, sys

EKSTENSI = (".json", ".txt", ".md", ".png")

def masuk_akar():
    akar = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    def mutlak(a):
        if a.startswith("-"): return a
        if os.path.exists(a): return os.path.abspath(a)
        if a.startswith(("packs/", "tools/")) and os.path.exists(os.path.join(akar, a)): return a
        return os.path.abspath(a) if a.lower().endswith(EKSTENSI) else a
    sys.argv = [sys.argv[0]] + [mutlak(a) for a in sys.argv[1:]]
    os.chdir(akar)
