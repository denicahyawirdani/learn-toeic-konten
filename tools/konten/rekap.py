#!/usr/bin/env python3
"""Rekap Konten di README.md (antara penanda REKAP). Hanya pustaka standar.

  python3 tools/konten/rekap.py            tulis ulang bagian rekap di README.md
  python3 tools/konten/rekap.py --periksa  gagal (kode 1) bila rekap di README tidak sama dengan isi packs/ sekarang

Dipanggil lengkap.py, jadi periksa.sh dan CI menolak PR yang mengubah Konten tetapi lupa memperbarui rekap.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import pensiun_kah

AWAL, AKHIR = "<!-- REKAP:mulai (dibuat tools/konten/rekap.py, jangan diedit tangan) -->", "<!-- REKAP:selesai -->"

def susun():
    d = json.load(open("packs/core.json"))
    bank = [q for q in d["bank"] if not pensiun_kah(q)]
    pensiun = len(d["bank"]) - len(bank)
    tpl = sum(len(t.get("rows", [])) for t in d["templates"])
    per = {}
    for q in bank: per[q["concept"]] = per.get(q["concept"], 0) + 1
    for t in d["templates"]: per[t["concept"]] = per.get(t["concept"], 0) + len(t.get("rows", []))
    ins = 0
    if os.path.exists("packs/insight.json"):
        i = json.load(open("packs/insight.json")).get("insight", {})
        ins = len(i.get("bab", i)) if isinstance(i, dict) else len(i)
    kam = len(json.load(open("packs/kamus.json")).get("dict", [])) if os.path.exists("packs/kamus.json") else 0
    L = [AWAL, "", "## Rekap Konten", "",
         f"- **{len(d['concepts'])} Konsep**, **{len(bank) + tpl} Soal** ({len(bank)} Soal bank + {tpl} baris Templat; {pensiun} Soal pensiun tidak dihitung).",
         f"- **{len(d['readings'])} Bacaan**, **{len(d['listens'])} set dengar**, **{len(d['scenes'])} Adegan**, **{len(d['dict'])} Entri Kata**, {len(d['gram'])} Entri Grammar.",
         f"- Insight: {ins} Bab. Kamus: {kam} entri (`kamus.json`).", "",
         "Kata kunci Ringkasan adalah bukti Pelajar menyebut inti Konsep: istilah Konsep dua bahasa, bukan kata sehari-hari (kriteria di skill `konten-penjelasan`).", "",
         "| Konsep | Soal | Kata kunci Ringkasan |", "|---|---:|---|"]
    for c in d["concepts"]:
        L.append(f"| `{c['id']}` | {per.get(c['id'], 0)} | {', '.join(c.get('kunci', []))} |")
    L += ["", AKHIR]
    return "\n".join(L)

def main(periksa):
    teks = open("README.md").read()
    baru = susun()
    if AWAL in teks and AKHIR in teks:
        hasil = re.sub(re.escape(AWAL) + ".*?" + re.escape(AKHIR), lambda _: baru, teks, flags=re.S)
    else:
        hasil = teks.rstrip("\n") + "\n\n" + baru + "\n"
    if periksa:
        if hasil != teks: print("MASALAH README.md: rekap Konten tidak sesuai packs/ ; jalankan python3 tools/konten/rekap.py"); return 1
        print("rekap README: OK"); return 0
    open("README.md", "w").write(hasil); print("rekap README ditulis"); return 0

if __name__ == "__main__": sys.exit(main("--periksa" in sys.argv))
