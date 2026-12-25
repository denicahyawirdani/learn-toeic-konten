#!/usr/bin/env python3
"""Menerapkan aturan tambah.py dan bahan.py ke Konten yang baru atau berubah di branch ini, DAN meminta bukti tinjauannya,
supaya suntingan langsung ke packs/core.json yang tidak lewat alat ketahuan. Dijalankan oleh periksa.sh dan CI; hanya membaca.

  python3 tools/konten/periksa_baru.py

Pembandingnya packs/core.json di titik branch ini berpisah dari origin/main (atau main; CI pull request mengisi KONTEN_PEMBANDING
dengan branch tujuannya). Konten lama yang tidak disentuh tidak dinilai.
Aturan isi: butir Soal (diff 850-1550, nomor V, whyWrong, ERROR, "ditinjau manusia"), kembar, bentuk dan keberadaan ID,
bidang Konsep yang tidak boleh diubah, dan semua aturan bahan.py.
Soal lama yang hanya berubah di why, whyWrong, atau context (ubah_soal) dinilai pada bidang itu saja. `concept` yang berubah (ubah_tag)
hanya sah dengan bukti tinjauan tag; tanpa itu pelanggaran. Bila bidang lain
berubah, dicetak peringatan: soalnya sendiri tidak boleh diedit, hanya dipensiunkan (status dan retired dikecualikan).
Bukti tinjauan (bukti.py): isi yang sekarang harus cocok dengan stempel di review/konten/** dan tiap stempel harus punya hasil
peninjau yang lolos di folder yang sama. Pensiun dan credits dikecualikan.
BATAS: alat tidak bisa membuktikan bahwa hasil tinjauan benar-benar ditulis peninjau. Orang yang berniat bisa memalsukan stempel
beserta hasilnya, tetapi tidak lagi tanpa jejak: berkasnya ada di PR dan bisa dibaca manusia. Kebenaran bahasa, Templat, Kelompok
Pembeda, dan paket selain core.json juga tidak dinilai di sini.
Keluar dengan kode 1 bila ada pelanggaran atau pembandingnya tidak terbaca.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
import bahan, bukti, cabang
from bukti import jadi_draf
from aturan import UBAH_SOAL, indeks_bahan, muat_json, pensiun_kah
from tambah import PACK, Kembar, periksa_alasan, periksa_butir

def id_benar(q):
    dasar = q.get("reading") or q.get("listen")
    pola = re.escape(dasar) + r":\d+" if dasar else re.escape(str(q.get("concept"))) + r":u\d+"
    return re.fullmatch(pola, str(q.get("id"))) is not None

def tanpa_pensiun(q): return {k: v for k, v in q.items() if k not in ("retired", "status")}

def bidang_beda(q, lama):
    a, b = tanpa_pensiun(q), tanpa_pensiun(lama)
    return {k for k in set(a) | set(b) if a.get(k) != b.get(k)}

def pindah_sah(q, d):
    """Soal baru di branch ini yang lalu dipindah Konsepnya lewat ubah_tag: ID-nya sah menyebut Konsep asal."""
    asal = str(q.get("id")).rpartition(":u")[0]
    try: return id_benar({**q, "concept": asal}) and asal in {c["id"] for c in d["concepts"]} and bukti.Bukti(bukti.muat_folder(), indeks_bahan(d)).tag(q)[0]
    except (KeyError, ValueError): return False

def periksa_soal(d, dasar):
    """(jumlah baru, jumlah berubah, masalah)"""
    errs, lama = [], {q["id"]: q for q in dasar["bank"]}
    ids = [q["id"] for q in d["bank"]]
    errs += [f"Soal {i}: ID dipakai lebih dari sekali" for i in sorted({i for i in ids if ids.count(i) > 1})] if len(set(ids)) != len(ids) else []
    errs += [f"Soal {i}: hilang dari bank; ID permanen, pensiunkan lewat bahan.py, jangan dihapus" for i in lama if i not in set(ids)]
    baru = [q for q in d["bank"] if q["id"] not in lama]
    ubah = [q for q in d["bank"] if q["id"] in lama and tanpa_pensiun(q) != tanpa_pensiun(lama[q["id"]])]
    errs += [f"Soal {q['id']}: retired tanpa status \"retired\"; app hanya membaca status, pensiunkan lewat bahan.py" for q in d["bank"] if q != lama.get(q["id"]) and q.get("retired") and q.get("status") != "retired"]
    concepts, readings, listens = {c["id"] for c in d["concepts"]}, {r["id"]: r for r in d["readings"]}, {l["id"]: l for l in d["listens"]}
    dinilai = {q["id"] for q in baru + ubah}
    kembar = Kembar([q for q in d["bank"] if q["id"] not in dinilai and not pensiun_kah(q)], d["templates"])
    for q in ubah + baru:
        beda = bidang_beda(q, lama[q["id"]]) if q["id"] in lama else set()
        inti = sorted(beda - {"concept", *UBAH_SOAL})   # concept dinilai lewat bukti tinjauan tag (bukti.py)
        if inti: print(f"peringatan: Soal lama {q['id']}: {', '.join(inti)} berubah dibanding main; hanya {', '.join(UBAH_SOAL)} yang boleh diubah (ubah_soal), dan concept (ubah_tag). Kembalikan, atau pensiunkan dan buat Soal baru")
        if pensiun_kah(q): continue
        if q["id"] not in lama and not id_benar(q) and not pindah_sah(q, d): errs.append(f"Soal {q['id']}: bentuk ID bukan <Konsep>:u<N> atau <Bacaan/Set Dengar>:<N>; ID diberi oleh tambah.py")
        if "concept" in beda and q["concept"] not in concepts: errs.append(f"Soal {q['id']}: Konsep '{q['concept']}' tidak ada"); continue
        if beda == {"concept"}: kembar.tambah(q, q["id"]); continue
        try: m = periksa_alasan(q) if q["id"] in lama and not inti else periksa_butir(jadi_draf(q, lama.get(q["id"], {})), concepts, readings, listens) or kembar.cek(q)
        except (AttributeError, IndexError, KeyError, TypeError, ValueError) as e: m = f"bentuk butir salah ({type(e).__name__}: {e})"
        if m: errs.append(f"Soal {q['id']}{'' if q['id'] in lama else ' (baru)'}: {m}")
        else: kembar.tambah(q, q["id"])
    return len(baru), len(ubah), errs

def selisih_bahan(d, dasar):
    """(bahan.json buatan, paket pembanding): perbedaan selain bank, ditulis ulang dalam bentuk masukan bahan.py."""
    new, k = {}, {**dasar}
    kunci = {"readings": lambda x: x["id"], "scenes": lambda x: x["id"], "listens": lambda x: x["id"], "credits": lambda x: x["name"], "dict": lambda x: (x["w"], x.get("group"))}
    for n, f in kunci.items():
        lama = {f(x): x for x in dasar[n]}
        beda = [x for x in d[n] if lama.get(f(x)) != x]
        if beda: new[n] = beda
        k[n] = [x for x in dasar[n] if f(x) not in {f(b) for b in beda}]   # entri yang berubah dinilai sebagai entri baru
    lama = {c["id"]: c for c in dasar["concepts"]}
    gram, gram_lama = ({g["concept"]: g for g in p["gram"]} for p in (d, dasar))
    for c in d["concepts"]:
        i, g, ist = c["id"], gram.get(c["id"]) or {}, d["istilah"].get(c["id"])
        if i not in lama: new.setdefault("concepts", []).append({**c, "istilah": ist, "gram": {b: g.get(b) for b in ("title", "alias", "ex")}}); continue
        o, og = lama[i], gram_lama.get(i) or {}
        u = {b: c.get(b) for b in set(c) | set(o) if b != "cek" and c.get(b) != o.get(b)}
        cek, ocek = c.get("cek") or {}, o.get("cek") or {}
        if cek.get("hint") != ocek.get("hint"): u["hint"] = cek.get("hint")
        if {**cek, "hint": 0} != {**ocek, "hint": 0}: u["cek"] = cek
        if ist != dasar["istilah"].get(i): u["istilah"] = ist
        if g.get("ex") != og.get("ex"): u["gram_ex"] = g.get("ex")
        if {**g, "ex": 0} != {**og, "ex": 0}: u["gram"] = g
        if u: new.setdefault("ubah_konsep", []).append({"id": i, **u})
    return new, k

def main():
    if len(sys.argv) > 1: print(__doc__); return 2
    d = muat_json(PACK)
    nama, dasar = cabang.paket_dasar()
    if not dasar: print("MASALAH pembanding (origin/main, atau KONTEN_PEMBANDING) tidak terbaca; jalankan: git fetch origin"); return 1
    nb, nu, errs = periksa_soal(d, dasar)
    new, k = selisih_bahan(d, dasar)
    if new: errs += bahan.periksa(new, k)
    tanpa_bukti = bukti.periksa(d, dasar, new); errs += tanpa_bukti
    for n in ("concepts", "readings", "scenes", "listens"):
        errs += [f"{n} {i}: hilang dari paket; ID permanen" for i in sorted({x["id"] for x in dasar[n]} - {x["id"] for x in d[n]})]
    for n in ("templates", "groups", "pairs"):
        if d.get(n) != dasar.get(n): print(f"peringatan: {n} berubah; di luar skill, hanya manusia yang mengubahnya (sebut di PR)")
    for e in errs: print("MASALAH", e)
    print(f"Konten baru atau berubah sejak {nama}: Soal {nb} baru, {nu} berubah;", ", ".join(f"{a} {len(b)}" for a, b in new.items()) or "bahan tidak berubah", "->", f"{len(errs)} pelanggaran ({len(tanpa_bukti)} tanpa bukti tinjauan)" if errs else "OK")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
