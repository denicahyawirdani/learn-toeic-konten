#!/usr/bin/env python3
"""Memberi nomor bebas untuk Soal baru yang ID-nya dipakai Soal LAIN di branch lain (ID permanen, ADR-0002).

  python3 tools/konten/nomor_ulang.py <ref-pembanding>...            # --kering: laporkan saja (default)
  python3 tools/konten/nomor_ulang.py <ref-pembanding>... --tulis    # ganti ID di branch ini

Contoh: python3 tools/konten/nomor_ulang.py origin/main origin/claude/soal-kontras-60-1224 --tulis
Dijalankan di branch yang BELUM digabung dan belum pernah dirilis, sesudah branch Soal yang lebih lama digabung.
"Baru" = ID yang tidak ada di titik branch ini berpisah dari origin/main. Bentrok = ID sama, Soalnya beda
(prompt; untuk LISTEN Part 2 yang promptnya seragam: teks say; untuk REWRITE: pilihannya).
Nomor bebas = sesudah nomor tertinggi di branch ini, main, semua branch claude/*, dan ref pembanding.
ID diganti di packs/*.json dan review/konten/**/*.json. Audio tidak terpengaruh (klip dikunci oleh teks, bukan ID).
Keluar dengan kode 1 bila ada bentrok yang belum ditulis atau ref tidak terbaca.
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
import cabang
from aturan import muat_json
from tambah import PACK, kunci_kembar, nomor_tertinggi

def main():
    argv = sys.argv[1:]
    refs, op = [a for a in argv if not a.startswith("--")], {a for a in argv if a.startswith("--")}
    if not refs or op - {"--kering", "--tulis"} or len(op) > 1: print(__doc__); return 2
    bank = muat_json(PACK)["bank"]
    nama, dasar = cabang.paket_dasar()
    if not dasar: print("MASALAH pembanding origin/main tidak terbaca; jalankan: git fetch origin main"); return 1
    lain = {}
    for r in refs:
        p = cabang.paket_di(r)
        if not p: print(f"MASALAH {r}: ref tidak ada atau tidak memuat {PACK}; jalankan git fetch origin"); return 1
        lain[r] = {q["id"]: q for q in p["bank"]}
    lama = {q["id"] for q in dasar["bank"]}
    terpakai = {q["id"] for q in bank}.union(*lain.values(), *cabang.soal_di_cabang().values())
    ganti = {}
    for q in bank:
        if q["id"] in lama: continue
        r = next((r for r, soal in lain.items() if q["id"] in soal and not kunci_kembar(q) & kunci_kembar(soal[q["id"]])), None)
        if not r: continue
        m = re.fullmatch(r"(.+):(u?)(\d+)", q["id"])
        if not m: print(f"MASALAH {q['id']}: bentrok dengan {r}, tetapi bentuk ID-nya tidak bisa dinomori ulang"); return 1
        baru = f"{m[1]}:{m[2]}{nomor_tertinggi(m[1], m[2], terpakai) + 1}"
        terpakai.add(baru); ganti[q["id"]] = baru
        print(f"{q['id']} -> {baru}   (di {r} ID itu milik Soal lain)")
    print(f"{len(ganti)} bentrok dari {sum(q['id'] not in lama for q in bank)} Soal baru sejak {nama}")
    if not ganti: return 0
    if "--tulis" not in op: print("belum ditulis; tambahkan --tulis untuk mengganti ID"); return 1
    rx = re.compile('"(' + "|".join(map(re.escape, sorted(ganti, key=len, reverse=True))) + ')"')
    for f in sorted(glob.glob("packs/*.json") + glob.glob("review/konten/**/*.json", recursive=True)):
        with open(f) as fh: s = fh.read()
        t, n = rx.subn(lambda m: f'"{ganti[m[1]]}"', s)   # seluruh isi string harus sama dengan ID; format berkas tidak berubah
        if n:
            with open(f, "w") as fh: fh.write(t)
            print(f"{f}: {n} ID diganti")
    print("selesai; jalankan tools/konten/periksa.sh lalu commit")
    return 0

if __name__ == "__main__":
    sys.exit(main())
