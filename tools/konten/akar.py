"""Menjalankan alat dari folder mana pun: jalur berkas di argumen dijadikan mutlak, lalu pindah ke akar repo (yang memuat packs/core.json)."""
import os, sys

def masuk_akar():
    akar = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    sys.argv = [sys.argv[0]] + [os.path.abspath(a) if (not a.startswith("-") and os.path.exists(a)) else a for a in sys.argv[1:]]
    os.chdir(akar)
