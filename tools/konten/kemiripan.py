#!/usr/bin/env python3
"""Pagar anti-salin: bandingkan kalimat draf dengan teks sumber luar, satu lawan satu.

  python3 tools/konten/kemiripan.py draf.json sumber.txt [--ambang 0.75]

Tiap kalimat draf (prompt, say, dan pilihan yang berupa kalimat) dibandingkan dengan tiap kalimat
sumber. Kalimat yang kemiripannya >= ambang dicetak; butir itu harus ditulis ulang dari nol.
Keluar dengan kode 1 bila ada yang mirip.
"""
import difflib, json, re, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()

def kalimat(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if len(s.strip()) > 12]

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    amb = 0.75
    if "--ambang" in sys.argv: amb = float(sys.argv[sys.argv.index("--ambang") + 1]); a = [x for x in a if x != str(amb) and x != sys.argv[sys.argv.index("--ambang") + 1]]
    if len(a) != 2: print(__doc__); return 2
    draf = json.load(open(a[0])); sumber = kalimat(open(a[1]).read())
    bad = 0
    for n, it in enumerate(draf, 1):
        teks = [it.get("prompt", ""), it.get("say", "")] + list(it.get("options") or [])
        for t in teks:
            for k in kalimat(t) or ([t] if len(t) > 12 else []):
                for s in sumber:
                    r = difflib.SequenceMatcher(None, k.lower(), s.lower()).ratio()
                    if r >= amb:
                        print(f"butir {n}: {r:.2f} mirip\n   draf  : {k}\n   sumber: {s}"); bad += 1
    print("selesai:", bad, "kalimat terlalu mirip")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
