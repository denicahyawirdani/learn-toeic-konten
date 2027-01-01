#!/usr/bin/env python3
"""Katalog Konten di README: bentuk soal (Format Tugas) yang sudah ada, Konsep, dan Insight, lengkap dengan jumlahnya.
Supaya penambah Konten tahu apa yang sudah ada dan apa yang bisa ditambah.

  katalog.py            cetak katalog lengkap (tidak mengubah apa pun)
  katalog.py --ringkas  cetak hanya total: jenis soal per Part, Format Tugas, Insight per Bab
  katalog.py --tulis    ganti bagian di antara penanda <!-- katalog:mulai --> dan <!-- katalog:selesai --> di README.md
  katalog.py --cek      keluar 1 bila bagian README tidak sama dengan hasil terkini

Wajib dijalankan dengan --tulis dan README.md ikut di-commit setiap kali Soal, Bacaan, Set Dengar, Adegan, Konsep, atau Insight berubah.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from collections import Counter, defaultdict
import peta

MULAI, SELESAI = "<!-- katalog:mulai -->", "<!-- katalog:selesai -->"
FORMAT = [("MCQ", "pilihan ganda (Clue→Function→Reason)"), ("WHY", "\"kenapa?\" (pilih alasan)"), ("ERROR", "cari kesalahan"),
          ("TYPE", "ketik jawaban"), ("REWRITE", "susun atau parafrase kalimat"), ("LISTEN", "dengar (pembeda atau dikte)")]

def bangun(pack="packs/core.json", insight="packs/insight.json", ringkas=False):
    d = json.load(open(pack))
    its = peta.ambil_item(d)
    per_f = Counter(i["f"] for i in its)
    per_k = defaultdict(Counter)
    for i in its: per_k[i["c"]][i["f"]] += 1
    L = []
    L.append(f"_Dibuat otomatis oleh `python3 tools/konten/katalog.py --tulis`; jangan diedit tangan._\n")
    L.append("### Jenis soal menurut Part TOEIC\n")
    jenis = Counter()
    for q in d["bank"]:
        if peta.pensiun_kah(q): continue
        jenis[str(q["part"]) if q.get("part") else "teks"] += 1
    for t in d["templates"]:
        jenis[str(t["part"]) if t.get("part") else "teks"] += len(t.get("rows", []))
    sets = Counter(str(x["part"]) for x in d.get("listens", []))
    bac = Counter(str(x["part"]) for x in d.get("readings", []))
    L.append("| Jenis | Soal | Sumber |\n|---|---|---|")
    L.append(f"| Soal teks mandiri (latihan Konsep: grammar, kosakata, kenapa, cari kesalahan, susun, ketik) | {jenis['teks']} | tanpa sumber, tiap Soal berdiri sendiri |")
    L.append(f"| Soal gambar (Part 1) | {jenis['1']} | {len(d.get('scenes', []))} Adegan (gambar kisi warna), {sets['1']} Set Dengar |")
    L.append(f"| Soal dengar tanya-jawab (Part 2) | {jenis['2']} | audio per Soal (TTS) |")
    L.append(f"| Soal dengar percakapan (Part 3) | {jenis['3']} | {sets['3']} Set Dengar |")
    L.append(f"| Soal dengar monolog (Part 4) | {jenis['4']} | {sets['4']} Set Dengar |")
    L.append(f"| Soal bacaan isian teks rumpang (Part 6) | {jenis['6']} | {bac['6']} Bacaan |")
    L.append(f"| Soal bacaan (Part 7) | {jenis['7']} | {bac['7']} Bacaan |\n")
    jb = Counter(x.get("kind", "?") for x in d.get("readings", []))
    L.append("Jenis Bacaan: " + ", ".join(f"{k} {v}" for k, v in jb.most_common()) + ".\n")
    L.append("### Bentuk soal (Format Tugas) yang sudah ada\n")
    L.append("| Format | Bentuk | Soal |\n|---|---|---|")
    for f, ket in FORMAT: L.append(f"| `{f}` | {ket} | {per_f.get(f, 0)} |")
    for f in sorted(set(per_f) - {x for x, _ in FORMAT}): L.append(f"| `{f}` | (lain) | {per_f[f]} |")
    L.append(f"| | **Total** | **{len(its)}** |\n")
    L.append(f"Selain Soal: {len(d.get('readings', []))} Bacaan, {len(d.get('listens', []))} Set Dengar, {len(d.get('scenes', []))} Adegan, {len(d['concepts'])} Konsep.\n")
    fs = [f for f, _ in FORMAT]
    if not ringkas:
        L.append("### Soal per Konsep\n")
        L.append("| Bab | Konsep (`id`) | Soal | " + " | ".join(fs) + " |\n|---|---|---|" + "---|" * len(fs))
        for c in d["concepts"]:
            k = per_k.get(c["id"], Counter())
            L.append(f"| {c.get('bab','')} | {c['name']} (`{c['id']}`) | {sum(k.values())} | " + " | ".join(str(k.get(f, 0)) or "0" for f in fs) + " |")
        L.append("")
    L.append("### Insight (buku bacaan, tanpa soal)\n")
    if os.path.exists(insight):
        ins = json.load(open(insight)).get("insight", [])
        tot_b = tot_p = 0
        if ringkas:
            L.append("| Bab | Bahasan | Halaman |\n|---|---|---|")
            for b in ins:
                n = sum(len(t["pages"]) for t in b["topics"]); tot_b += len(b["topics"]); tot_p += n
                L.append(f"| {b['title']} | {len(b['topics'])} | {n} |")
            L.append(f"| **Total: {len(ins)} Bab** | **{tot_b}** | **{tot_p}** |\n")
        else:
            L.append("| Bab | Bahasan (`id`) | Halaman | Latihan (`practice`) |\n|---|---|---|---|")
            for b in ins:
                for t in b["topics"]:
                    n = len(t["pages"]); tot_b += 1; tot_p += n
                    L.append(f"| {b['title']} | {t['title']} (`{t['id']}`) | {n} | {t.get('practice') or '-'} |")
            L.append(f"| | **Total: {len(ins)} Bab, {tot_b} Bahasan** | **{tot_p}** | |\n")
    else: L.append("Belum ada `packs/insight.json`.\n")
    if ringkas: return "\n".join(L) + "\n"
    L.append("### Cara menambah\n")
    L.append("- Lihat total kapan saja: perintah `/total-konten` (skill `total-konten`) atau `python3 tools/konten/katalog.py --ringkas`.")
    L.append("- Soal: `python3 tools/konten/peta.py` menunjukkan celah (Konsep <100 Soal, Format yang kurang). Format dan kolom di atas yang bernilai kecil paling butuh tambahan.")
    L.append("- Insight: tambah Bahasan baru ke Bab yang ada (id Bab/Bahasan yang sudah dirilis tidak boleh berubah) lewat skill `konten-insight`.")
    L.append("- Semua penambahan Konten oleh AI lewat skill di `.claude/skills/` (mulai `konten-inti`); setelah itu jalankan `katalog.py --tulis` dan ikutkan `README.md` di commit.")
    return "\n".join(L) + "\n"

def sisip(readme, isi):
    if MULAI not in readme or SELESAI not in readme:
        return readme.rstrip("\n") + f"\n\n## Katalog Konten\n\n{MULAI}\n{isi}{SELESAI}\n"
    a, b = readme.index(MULAI), readme.index(SELESAI)
    return readme[:a] + MULAI + "\n" + isi + readme[b:]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tulis", action="store_true"); ap.add_argument("--ringkas", action="store_true"); ap.add_argument("--cek", action="store_true")
    ap.add_argument("--readme", default="README.md"); ap.add_argument("--pack", default="packs/core.json"); ap.add_argument("--insight", default="packs/insight.json")
    a = ap.parse_args()
    if a.ringkas: print(bangun(a.pack, a.insight, True)); return
    isi = bangun(a.pack, a.insight)
    if not (a.tulis or a.cek): print(isi); return
    lama = open(a.readme).read(); baru = sisip(lama, isi)
    if a.cek:
        if lama != baru: print("README.md bagian katalog usang: jalankan python3 tools/konten/katalog.py --tulis dan commit README.md"); sys.exit(1)
        print("katalog README terkini"); return
    open(a.readme, "w").write(baru); print("README.md diperbarui")

if __name__ == "__main__": main()
