#!/usr/bin/env python3
"""Menerapkan aturan tambah.py dan bahan.py ke Konten yang baru atau berubah di branch ini, supaya suntingan
yang tidak lewat alat tetap ketahuan PELANGGARAN ATURANNYA (diff, V-number, ID, lisensi, kembar, ERROR dua bagian).
BATAS: alat ini tidak memeriksa stempel tinjauan; Soal yang ditulis langsung tanpa stempel tetapi memenuhi aturan
lolos. Penjaganya manusia (cek `review/konten/**` di PR) dan CI/branch protection. Dijalankan oleh periksa.sh; hanya membaca.

  python3 tools/konten/periksa_baru.py

Pembandingnya packs/core.json di titik branch ini berpisah dari origin/main (atau main). Konten lama yang tidak
disentuh tidak dinilai. Yang diperiksa: isi butir Soal (diff 850-1550, nomor V, whyWrong, ERROR, "ditinjau manusia"),
kembar, bentuk dan keberadaan ID, bidang Konsep yang tidak boleh diubah, dan semua aturan bahan.py.
Soal lama yang hanya berubah di why, whyWrong, atau context (ubah_soal) dinilai pada bidang itu saja. Bila bidang lain
berubah, dicetak peringatan: soalnya sendiri tidak boleh diedit, hanya dipensiunkan (status dan retired dikecualikan).
Tidak diperiksa: stempel tinjauan (dicek saat --tulis), kebenaran bahasa.
Keluar dengan kode 1 bila ada pelanggaran atau pembandingnya tidak terbaca.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
import bahan, cabang
from aturan import UBAH_SOAL, muat_json, pensiun_kah
from tambah import BIDANG, PACK, Kembar, periksa_alasan, periksa_butir

OLEH_ALAT = {"id", "answers", "retired", "status"}   # ditulis alat, bukan bidang draf

def jadi_draf(q, lama):
    """Soal bank dikembalikan ke bentuk draf, supaya dinilai periksa_butir yang sama. Bidang warisan (clue, suspect, ...) yang tidak berubah dilewati."""
    it = {k: v for k, v in q.items() if k not in OLEH_ALAT and v is not None and (k in BIDANG or lama.get(k) != v)}
    if q.get("reading") or q.get("listen"): it.pop("part", None)
    it["answer"] = (q.get("answers") or [None])[0]
    return it

def id_benar(q):
    dasar = q.get("reading") or q.get("listen")
    pola = re.escape(dasar) + r":\d+" if dasar else re.escape(str(q.get("concept"))) + r":u\d+"
    return re.fullmatch(pola, str(q.get("id"))) is not None

def tanpa_pensiun(q): return {k: v for k, v in q.items() if k not in ("retired", "status")}

def bidang_beda(q, lama):
    a, b = tanpa_pensiun(q), tanpa_pensiun(lama)
    return {k for k in set(a) | set(b) if a.get(k) != b.get(k)}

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
        inti = sorted(beda - set(UBAH_SOAL))
        if inti: print(f"peringatan: Soal lama {q['id']}: {', '.join(inti)} berubah dibanding main; hanya {', '.join(UBAH_SOAL)} yang boleh diubah (ubah_soal). Kembalikan, atau pensiunkan dan buat Soal baru")
        if pensiun_kah(q): continue
        if q["id"] not in lama and not id_benar(q): errs.append(f"Soal {q['id']}: bentuk ID bukan <Konsep>:u<N> atau <Bacaan/Set Dengar>:<N>; ID diberi oleh tambah.py")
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
    if not dasar: print("MASALAH pembanding origin/main tidak terbaca; jalankan: git fetch origin main"); return 1
    nb, nu, errs = periksa_soal(d, dasar)
    new, k = selisih_bahan(d, dasar)
    if new: errs += bahan.periksa(new, k)
    for n in ("concepts", "readings", "scenes", "listens"):
        errs += [f"{n} {i}: hilang dari paket; ID permanen" for i in sorted({x["id"] for x in dasar[n]} - {x["id"] for x in d[n]})]
    for n in ("templates", "groups", "pairs"):
        if d.get(n) != dasar.get(n): print(f"peringatan: {n} berubah; di luar skill, hanya manusia yang mengubahnya (sebut di PR)")
    for e in errs: print("MASALAH", e)
    print(f"Konten baru atau berubah sejak {nama}: Soal {nb} baru, {nu} berubah;", ", ".join(f"{a} {len(b)}" for a, b in new.items()) or "bahan tidak berubah", "->", f"{len(errs)} pelanggaran" if errs else "OK")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
