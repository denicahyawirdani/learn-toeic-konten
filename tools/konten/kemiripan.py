#!/usr/bin/env python3
"""Pagar anti-salin: bandingkan kalimat draf dengan teks sumber luar, satu lawan satu.

  python3 tools/konten/kemiripan.py draf.json sumber.txt [--ambang 0.75]
  python3 tools/konten/kemiripan.py bahan.json sumber.txt [--ambang 0.75]

Yang dibandingkan dengan tiap kalimat sumber: untuk draf Soal, prompt, say, context, pilihan, why, dan whyWrong;
untuk bahan.json, teks Bacaan, baris Set Dengar, semua teks Konsep dan ubah_konsep (tujuan, contoh, ringkas, cek, hint,
istilah, contoh Entri Grammar), ubah_soal (why, whyWrong, context), dan Entri Kata (id, use, diff, contoh). Teks 12 karakter atau kurang dilewati.
 Kalimat yang kemiripannya >= ambang dicetak; butir itu harus ditulis ulang dari nol.
Keluar dengan kode 1 bila ada yang mirip.
"""
import difflib, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import muat_json

def kalimat(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if len(s.strip()) > 12]

def kumpulkan(x):
    """Daftar (label, teks) dari draf Soal (daftar) atau bahan.json (objek)."""
    out = []
    def tambah(label, *teks): out.extend((label, t) for t in teks if isinstance(t, str) and t.strip())
    def datar(v):
        if isinstance(v, str): return [v]
        return [t for e in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else []) for t in datar(e)]
    def objek(v): return [e for e in v if isinstance(e, dict)] if isinstance(v, list) else []
    if isinstance(x, list):
        for n, it in enumerate(x, 1):
            if isinstance(it, dict): tambah(f"butir {n}", *datar([it.get(b) for b in ("prompt", "say", "context", "options", "why", "whyWrong")]))
        return out
    if not isinstance(x, dict): return out
    for r in objek(x.get("readings")): tambah(f"Bacaan {r.get('id')}", r.get("text"))
    for l in objek(x.get("listens")): tambah(f"Set Dengar {l.get('id')}", *[b.get("text") for b in objek(l.get("lines"))])
    for k in ("concepts", "ubah_konsep"):
        for c in objek(x.get(k)): tambah(f"Konsep {c.get('id')}", *datar([c.get(b) for b in ("tujuan", "ringkas", "contoh", "cek", "hint", "istilah", "gram", "gram_ex")]))
    for u in objek(x.get("ubah_soal")): tambah(f"ubah_soal {u.get('id')}", *datar([u.get(b) for b in ("why", "whyWrong", "context")]))
    for e in objek(x.get("dict")): tambah(f"Entri Kata {e.get('w')}", *datar([e.get(b) for b in ("id", "use", "diff", "ex")]))
    return out

def main():
    a = sys.argv[1:]; amb = 0.75
    if "--ambang" in a:
        i = a.index("--ambang")
        try: amb = float(a[i + 1])
        except (IndexError, ValueError): print(__doc__); return 2
        del a[i:i + 2]
    if len(a) != 2: print(__doc__); return 2
    teks = kumpulkan(muat_json(a[0]))
    if not teks: print("MASALAH tidak ada teks yang bisa dibandingkan; berkas harus draf Soal (daftar) atau bahan.json"); return 1
    sumber = kalimat(open(a[1]).read())
    bad = 0
    for label, t in teks:
        for k in kalimat(t) or ([t] if len(t) > 12 else []):
            for s in sumber:
                r = difflib.SequenceMatcher(None, k.lower(), s.lower()).ratio()
                if r >= amb: print(f"{label}: {r:.2f} mirip\n   draf  : {k}\n   sumber: {s}"); bad += 1
    print("selesai:", len(teks), "teks dibandingkan,", bad, "kalimat terlalu mirip")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
