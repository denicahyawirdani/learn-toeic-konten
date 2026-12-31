#!/usr/bin/env python3
"""Memeriksa kelengkapan Konten yang saling bergantung (tidak dicek validator):
- Bacaan Part 6: tiap kosong [n] punya tepat satu Soal; Bacaan Part 7: minimal 2 Soal.
- Set Dengar Part 3 dan 4: minimal 2 Soal; Part 1: minimal 1 Soal.
- Adegan dipakai oleh satu Set Dengar Part 1.
- Konsep: jumlah Soal (bank + baris Templat) dilaporkan; peringatan bila < 100.
Soal yang sudah pensiun tidak dihitung di mana pun.
Keluar kode 1 bila ada MASALAH. Peringatan tidak menggagalkan.
"""
import json, re, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import pensiun_kah
d = json.load(open("packs/core.json"))
bank = [q for q in d["bank"] if not pensiun_kah(q)]
errs, warn = [], []
by = {}
for q in bank:
    for k in ("reading", "listen"):
        if q.get(k): by.setdefault(q[k], []).append(q)
for r in d["readings"]:
    qs = by.get(r["id"], [])
    if r["part"] == 6:
        n = len(re.findall(r"\[\d+\]", r["text"]))
        got = sorted(int(m.group(1)) for q in qs for m in [re.search(r"\[(\d+)\]", q["prompt"])] if m)
        if got != list(range(1, n + 1)): errs.append(f"Bacaan {r['id']}: kosong 1..{n} harus punya tepat satu Soal tiap nomor; ada {got}")
    elif len(qs) < 2: errs.append(f"Bacaan {r['id']}: Part 7 butuh ≥ 2 Soal (ada {len(qs)})")
for l in d["listens"]:
    n = len(by.get(l["id"], []))
    if l["part"] in (3, 4) and n < 2: errs.append(f"Set Dengar {l['id']}: butuh ≥ 2 Soal (ada {n})")
    if l["part"] == 1 and n < 1: errs.append(f"Set Dengar {l['id']}: butuh ≥ 1 Soal (ada {n})")
used = {l.get("scene") for l in d["listens"] if l.get("scene")}
for s in d["scenes"]:
    if s["id"] not in used: errs.append(f"Adegan {s['id']}: tidak dipakai Set Dengar Part 1")
cnt = {}
for q in bank: cnt[q["concept"]] = cnt.get(q["concept"], 0) + 1
for t in d["templates"]: cnt[t["concept"]] = cnt.get(t["concept"], 0) + len(t.get("rows", []))
for c in d["concepts"]:
    if cnt.get(c["id"], 0) < 100: warn.append(f"Konsep {c['id']}: {cnt.get(c['id'], 0)} Soal (< 100)")
# Kata kunci Ringkasan: bukti Pelajar menyebut inti Konsep, jadi harus istilah, bukan kata sehari-hari (skill konten-penjelasan).
SEHARI = set("""rencana janji perkiraan hasil paket arti tipe konteks foto keadaan waktu kata kerja benda sifat contoh jawaban pilihan soal tujuan
  kegiatan kejadian bentuk fungsi posisi orang barang tempat gagasan petunjuk rincian informasi subjek objek pelaku jumlah akar penghubung rujukan
  the a an is are am be to of and or in on at for it that this""".split())
def _kata(s): return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()
for c in d["concepts"]:
    ks = c.get("kunci", [])
    for k in ks:
        alt = [_kata(x) for x in k.split(" / ")]
        if all(len(x) == 1 and x[0] in SEHARI for x in alt): errs.append(f"Konsep {c['id']}: kata kunci \"{k}\" kata sehari-hari; pakai istilah Konsep (frasa dua kata atau istilah Inggris), lihat konten-penjelasan")
# Salin judul, frasa termuat, dan kata kunci tak ada di teks diperiksa validator (Summaries.problems), jadi ikut periksa.sh dan CI.
import rekap
if rekap.main(True): errs.append("README.md: rekap Konten kedaluwarsa (jalankan python3 tools/konten/rekap.py)")
for e in errs: print("MASALAH", e)
for w in warn: print("peringatan", w)
print("kelengkapan:", "OK" if not errs else f"{len(errs)} masalah", f"({len(warn)} peringatan)")
sys.exit(1 if errs else 0)
