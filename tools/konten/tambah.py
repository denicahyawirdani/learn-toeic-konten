#!/usr/bin/env python3
"""Menambah Soal dari berkas draf ke packs/core.json dengan semua pemeriksaan wajib.

Pemakaian (dari akar Repo Konten):
  python3 tools/konten/tambah.py draf.json            # periksa saja, tidak menulis
  python3 tools/konten/tambah.py draf.json --tulis    # periksa lalu tulis; butuh stempel tinjauan buta (tinjau.py bandingkan) DAN stempel tinjauan alasan (tinjau.py alasan)
  python3 tools/konten/tambah.py draf.json --bahan bahan.json   # Soal untuk Bacaan/Set Dengar yang belum ditulis ke paket (hanya periksa; tidak bersama --tulis)

draf.json adalah daftar butir, tiap butir:
  {"concept": "comparison", "format": "MCQ", "diff": 1000,
   "prompt": "...", "options": ["...", "..."], "answer": "...",
   "why": "...", "whyWrong": {"<pilihan salah>": "<alasan>"},
   "context": "...",                       # wajib untuk Soal mode belajar
   "say": "...", "part": 2}                # hanya untuk LISTEN Part 2 (tanya-jawab)
Soal yang merujuk Bacaan atau Set Dengar: tambahkan "reading": "<id Bacaan>" atau "listen": "<id Set Dengar>"
(Bacaan dan Set Dengar harus sudah ada di paket; tulis dulu dengan tools/konten/bahan.py --tulis).
ID-nya <id Bacaan>:<n> atau <id Set Dengar>:<n>.
Format ERROR: options = bagian kalimat (kata utuh), answer = bagian yang salah. Kesalahan kata bantu do/does/did + kata kerja ditolak (dua perbaikan sama sahnya).
Format TYPE: answer = jawaban yang diketik; tanpa options dan whyWrong.
diff: bilangan bulat 850-1550.
Kunci lain ditolak. Soal yang merujuk Set Dengar selalu LISTEN. Satu kosong Part 6 hanya boleh punya satu Soal aktif.
ID tidak ditulis penulis; alat ini memberi <concept>:u<N> sesudah nomor tertinggi di paket ini, main, dan semua branch claude/* (origin dan lokal).
Urutan options diacak deterministik supaya posisi kunci bervariasi.
Keluar dengan kode 1 bila ada masalah; tidak ada yang ditulis bila ada masalah.
"""
import json, os, random, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
import cabang
from aturan import PESAN_LISAN, RX_LISAN, alasan_hampa, cek_klaim, cek_v, indeks_bahan, isi, muat_json, muat_stempel, norm, pensiun_kah, sidik
from kalimat import interaksi_bantu, kalimat_soal, mirip
from peta import isi_templat

PACK = "packs/core.json"
FORMATS = {"MCQ", "ERROR", "WHY", "REWRITE", "TYPE", "LISTEN"}
DIFF_MIN, DIFF_MAX = 850, 1550
BIDANG = {"concept", "format", "diff", "prompt", "options", "answer", "why", "whyWrong", "context", "say", "part", "reading", "listen"}

def kunci_kembar(q):
    """Himpunan kunci pendeteksi kembar (satu saja sama = kembar); dipakai untuk bank, Templat, DAN draf supaya bentuknya pasti sama."""
    ref = q.get("reading") or q.get("listen")
    opts = "|".join(sorted(norm(o) for o in (q.get("options") or [])))
    if ref: return {norm(q["prompt"]) + "|" + ref + "|" + opts}
    if q["format"] == "LISTEN" and q.get("say"): return {norm(q["say"])}
    if q["format"] == "REWRITE":
        # Prompt REWRITE sering seragam, jadi prompt saja bukan kembar; pilihan yang sama dengan posisi (konteks) berbeda tetap kembar.
        ans = q["answer"] if "answer" in q else q["answers"][0]
        return {"REWRITE|" + opts, "REWRITE|" + norm(q["prompt"]) + "|" + norm(ans)}
    return {norm(q["prompt"])}

def soal_templat(t):
    """Soal yang dibangkitkan tiap baris Templat, sebatas bidang yang dibutuhkan kunci_kembar."""
    for r in t.get("rows", []):
        s = lambda x: isi_templat(x, r)
        yield {"format": t["format"], "prompt": s(t["prompt"]), "say": s(t.get("say")), "options": [s(o) for o in t.get("options") or []], "answer": s(t.get("answer"))}

def kosong_part6(q, readings):
    """(id Bacaan, nomor kosong) yang dijawab Soal Part 6, atau None."""
    r = readings.get(q.get("reading"))
    m = re.search(r"\[(\d+)\]", q["prompt"]) if r and r["part"] == 6 else None
    return (r["id"], int(m.group(1))) if m else None

def potongan_ada(p, kal):
    """Potongan ERROR harus utuh di batas kata: 'do' bukan bagian dari 'does' atau 'don't'."""
    p = re.sub(r"\s+", " ", p).strip()
    return re.search(r"(?<!\w)(?<!\w['’])" + re.escape(p) + r"(?!\w)(?!['’]\w)", kal) is not None

class Kembar:
    """Kalimat yang sudah terpakai: Soal aktif di bank, Soal dari Templat, lalu butir yang diterima."""
    def __init__(self, soal, templates):
        self.kunci, self.kalimat = set(), []
        for q in soal: self.tambah(q, q["id"])
        for t in templates:
            for q in soal_templat(t): self.tambah(q, f"Templat {t['id']}")
            for r in t.get("rows", []):   # kalimat di baris ikut diperiksa agar tidak kembar
                self.kunci |= {norm(v) for v in r.values() if isinstance(v, str) and len(v) > 20}
    def tambah(self, q, nama):
        self.kunci |= kunci_kembar(q)
        k = kalimat_soal(q)
        if k: self.kalimat.append((k, nama))
    def cek(self, q):
        """Pesan bila q kembar, atau None."""
        if kunci_kembar(q) & self.kunci: return "kalimat kembar dengan Soal yang sudah ada, Soal dari Templat, atau butir lain"
        k = kalimat_soal(q)
        for lain, nama in self.kalimat if k else ():
            if mirip(k, lain): return f"kalimat kembar lintas format dengan {nama} ({lain.format}): \"{lain.teks}\"; ganti kalimatnya, bukan hanya formatnya"

def salah_ww(ww, opts, ans):
    """Pesan bila whyWrong bukan tepat satu alasan bermakna per pilihan salah, atau None."""
    if not isinstance(ww, dict) or set(ww) != set(opts) - {ans}: return "whyWrong harus tepat satu per pilihan salah"
    if any(not isi(v) or len(v.strip()) < 15 for v in ww.values()): return "alasan whyWrong terlalu pendek"
    return "; ".join(f"whyWrong[{k[:25]}] {m}" for k, v in ww.items() for m in [alasan_hampa(v)] if m) or None

def salah_why(why):
    if not isi(why) or len(why.strip()) < 15: return "why kosong atau terlalu pendek"
    m = alasan_hampa(why)
    return f"why: {m}" if m else None

def teks_alasan(it):
    """[(label, teks)] yang boleh diganti ubah_soal."""
    return [("context", it.get("context") or ""), ("why", it["why"])] + [(f"whyWrong[{k[:25]}]", v) for k, v in (it.get("whyWrong") or {}).items()]

def salah_klaim(it):
    return "; ".join(f"{label} {m}" for label, t in teks_alasan(it) for m in cek_klaim(t)) or None

def salah_v(teks):
    bad = [f"{label} {m}" for label, t in teks for m in cek_v(t)]
    return "; ".join(bad) + " (tiap teks harus berdiri sendiri; lihat konten-inti/referensi/bentuk-kata-kerja.md)" if bad else None

def periksa_alasan(q):
    """Pesan masalah pertama di why, whyWrong, dan context sebuah Soal BANK, atau None. Aturannya sama dengan periksa_butir;
    bidang yang tidak bisa diubah lewat ubah_soal (prompt, options, diff, ...) tidak dinilai."""
    ww, ctx = q.get("whyWrong") or {}, q.get("context")
    if q["format"] == "TYPE": m = "TYPE tidak memakai whyWrong" if ww else None
    else: m = salah_ww(ww, q["options"], q["answers"][0])
    m = m or salah_why(q.get("why"))
    if m: return m
    if ctx is not None and not isinstance(ctx, str): return "context harus teks"
    if not (q.get("reading") or q.get("listen")) and not isi(ctx): return "context wajib untuk Soal mandiri; sertakan `context`"
    return salah_klaim(q) or salah_v(teks_alasan(q))

def periksa_butir(it, concepts, readings, listens):
    """Pesan masalah pertama dari satu butir, atau None bila lolos (di luar pemeriksaan kembar)."""
    if not isinstance(it, dict): return "butir harus objek JSON"
    asing = sorted(set(it) - BIDANG)
    if asing: return f"kunci tidak dikenal: {asing}; yang dikenal: {', '.join(sorted(BIDANG))}"
    c, f = it.get("concept"), it.get("format")
    if not isi(c) or c not in concepts: return f"Konsep '{c}' tidak ada"
    if not isi(f) or f not in FORMATS: return f"format '{f}' tidak dikenal"
    if not isi(it.get("prompt")): return "prompt kosong atau tidak ada"
    for k in ("say", "context", "reading", "listen"):
        if it.get(k) is not None and not isinstance(it[k], str): return f"{k} harus teks"
    if f != "LISTEN" and it.get("say"): return f"say hanya untuk LISTEN, bukan {f}"
    if f != "LISTEN" and it.get("listen"): return f"Soal yang merujuk Set Dengar harus berformat LISTEN, bukan {f}"
    if f == "LISTEN" and it.get("reading"): return "LISTEN tidak memakai reading"
    if f == "LISTEN" and it.get("say") and it.get("listen"): return "pilih say (Part 2) atau listen (Part 1, 3, 4), bukan keduanya"
    opts, ans, ww = it.get("options"), it.get("answer"), it.get("whyWrong") or {}
    if not isi(ans): return "answer kosong, tidak ada, atau bukan teks"
    if f == "TYPE":
        if opts: return "TYPE tidak memakai options (Pelajar mengetik jawabannya)"
        if ww: return "TYPE tidak memakai whyWrong"
    else:
        if not isinstance(opts, list) or len(opts) < 2: return "options kurang dari 2"
        if not all(isi(o) for o in opts): return "tiap pilihan harus teks yang tidak kosong"
        if len({" ".join(o.lower().split()) for o in opts}) != len(opts): return "ada pilihan kembar (huruf besar dan spasi diabaikan)"
        if ans not in opts: return "answer tidak ada di options"
        m = salah_ww(ww, opts, ans)
        if m: return m
    if f == "ERROR":
        m = re.search(r'["“](.+)["”]', it["prompt"], re.S)
        if not m: return "prompt ERROR harus memuat kalimat dalam tanda kutip"
        kal = re.sub(r"\s+", " ", m.group(1))
        pot = [o for o in opts if not potongan_ada(o, kal)]
        if pot: return f"potongan ERROR bukan bagian nyata (kata utuh) dari kalimat: {pot}"
        ganda = interaksi_bantu(kal, ans)
        if ganda: return (f"ERROR dengan kesalahan dua bagian yang saling bergantung ('{ganda[0]}' + '{ganda[1]}'): menghapus kata bantu dan mengubah kata kerja sama-sama memperbaikinya; "
                          "pakai REWRITE atau MCQ (konten-inti/referensi/jebakan-ambigu.md)")
    m = salah_why(it.get("why")) or salah_klaim(it)
    if m: return m
    rd, ls = it.get("reading"), it.get("listen")
    if not (rd or ls) and not isi(it.get("context")): return "context wajib untuk Soal mandiri (Soal yang merujuk Bacaan atau Set Dengar tidak memakainya)"
    if type(it.get("diff")) is not int: return "diff harus bilangan bulat"
    if not DIFF_MIN <= it["diff"] <= DIFF_MAX: return f"diff {it['diff']} di luar {DIFF_MIN}-{DIFF_MAX}"
    m = salah_v([("prompt", it["prompt"]), ("say", it.get("say") or ""), ("answer", ans if f == "TYPE" else "")] + [(f"options[{o[:25]}]", o) for o in (opts or [])] + teks_alasan(it))
    if m: return m
    if rd and ls: return "pilih reading atau listen, bukan keduanya"
    if rd and rd not in readings: return f"Bacaan '{rd}' tidak ada di paket"
    if ls and ls not in listens: return f"Set Dengar '{ls}' tidak ada di paket"
    if rd and readings[rd]["part"] == 6:
        m6 = re.search(r"\[(\d+)\]", it["prompt"])
        if not m6 or f"[{m6.group(1)}]" not in readings[rd]["text"]: return "prompt Part 6 harus menyebut nomor kosong yang ada di teks, mis. [1]"
    if f == "LISTEN" and not (isi(it.get("say")) or ls): return "LISTEN butuh say atau listen"
    if f == "LISTEN" and not ls and (type(it.get("part", 2)) is not int or it.get("part", 2) != 2): return "LISTEN dengan say hanya untuk part 2 (Part 1, 3, 4 memakai listen)"
    if it.get("say") and RX_LISAN.search(it["say"]): return f"say dibacakan TTS; {PESAN_LISAN}"
    # Pilihan dibacakan pada Part 1 dan pada tanya-jawab Part 2 (≥3 pilihan); pilihan Part 3/4 hanya tampil sebagai teks.
    if (ls and listens[ls]["part"] == 1) or (f == "LISTEN" and not ls and len(opts) >= 3):
        bad = [o for o in opts if RX_LISAN.search(o)]
        if bad: return f"pilihan dibacakan TTS: {bad}; {PESAN_LISAN}"
    return None

def nomor_tertinggi(base, sfx, ids):
    """N terbesar dari ID <base>:<sfx>N, atau 0."""
    return max([int(m.group(1)) for i in ids for m in [re.fullmatch(re.escape(base) + ":" + sfx + r"(\d+)", i)] if m] or [0])

def main():
    import bukti   # di sini, karena bukti.py mengimpor modul ini
    argv = sys.argv[1:]
    bahan = None
    if "--bahan" in argv:
        i = argv.index("--bahan")
        if i + 1 >= len(argv): print(__doc__); return 2
        bahan = argv[i + 1]; del argv[i:i + 2]
    tulis = "--tulis" in argv
    asing = [a for a in argv if a.startswith("--") and a != "--tulis"]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or asing: print(__doc__); return 2
    if bahan and tulis:
        print("MASALAH --bahan tidak bisa dipakai bersama --tulis: Soal akan merujuk bahan yang belum ada di paket. "
              "Tulis bahan dulu (bahan.py bahan.json --tulis), lalu jalankan tambah.py draf.json --tulis tanpa --bahan.")
        return 1
    draf = muat_json(args[0])
    if not isinstance(draf, list): print("MASALAH draf harus daftar butir Soal ([...]); bahan.json diperiksa dengan bahan.py"); return 1
    if not draf: print("MASALAH draf kosong: tidak ada butir yang bisa diperiksa atau ditulis"); return 1
    d = muat_json(PACK)
    concepts = {c["id"] for c in d["concepts"]}
    readings = {r["id"]: r for r in d["readings"]}
    listens = {l["id"]: l for l in d["listens"]}
    pensiun = set()   # yang akan dipensiunkan bahan.json ini
    if bahan:  # Bacaan dan Set Dengar yang belum ditulis ke paket
        nb = muat_json(bahan)
        try:
            readings.update({r["id"]: r for r in nb.get("readings", [])})
            listens.update({l["id"]: l for l in nb.get("listens", [])})
            concepts |= {c["id"] for c in nb.get("concepts", [])}
            pensiun = {p["id"] for p in nb.get("pensiun", [])}
        except (AttributeError, KeyError, TypeError):
            print("MASALAH bahan tidak terbaca; periksa dulu dengan bahan.py"); return 1
    bank = d["bank"]
    ids = {q["id"] for q in bank}
    aktif = [q for q in bank if not pensiun_kah(q) and q["id"] not in pensiun]   # Soal pensiun boleh diganti Soal serupa; ID-nya tetap terpakai
    kembar = Kembar(aktif, d["templates"])
    terisi = {k for q in aktif for k in [kosong_part6(q, readings)] if k}
    lain = cabang.soal_di_cabang()   # branch yang belum digabung juga memakai ID permanen
    id_lain = {i: r for r, soal in lain.items() for i in soal if i not in ids}
    if not any(r.startswith(("origin/claude/", "claude/")) for r in lain):
        print("peringatan: branch claude/* tidak terbaca, jadi ID hanya dihindarkan dari paket ini; jalankan git fetch origin dulu bila repo punya remote")
    nxt = {}
    errs, out = [], []
    for n, it in enumerate(draf, 1):
        tag = f"butir {n}"
        try: m = periksa_butir(it, concepts, readings, listens)
        except (AttributeError, KeyError, TypeError, ValueError) as e: m = f"bentuk butir salah ({type(e).__name__}: {e})"
        if m: errs.append(f"{tag}: {m}"); continue
        m = kembar.cek(it)
        if m: errs.append(f"{tag}: {m}"); continue
        kosong = kosong_part6(it, readings)
        if kosong in terisi: errs.append(f"{tag}: kosong [{kosong[1]}] di {kosong[0]} sudah punya Soal (di paket atau di draf ini)"); continue
        kembar.tambah(it, tag)
        if kosong: terisi.add(kosong)
        c, f, opts, ans = it["concept"], it["format"], it.get("options"), it["answer"]
        rd, ls = it.get("reading"), it.get("listen")
        pref = rd or ls
        base, sfx = (pref, "") if pref else (c, "u")
        if base not in nxt:
            sini, sana = nomor_tertinggi(base, sfx, ids), nomor_tertinggi(base, sfx, id_lain)
            nxt[base] = 1 + max(sini, sana)
            if sana > sini: print(f"peringatan: {base}:{sfx}{sini + 1} sampai {base}:{sfx}{sana} sudah dipakai branch lain ({id_lain[f'{base}:{sfx}{sana}']}); nomor mulai dari {base}:{sfx}{sana + 1}")
        qid = f"{base}:{sfx}{nxt[base]}"; nxt[base] += 1
        q = {"id": qid, "concept": c, "format": f, "diff": it["diff"], "prompt": it["prompt"]}
        if opts:
            sh = list(opts); random.Random(qid).shuffle(sh); q["options"] = sh
        q["answers"] = [ans]
        q["why"] = it["why"]
        if it.get("whyWrong"): q["whyWrong"] = it["whyWrong"]
        if f == "LISTEN" and not ls: q["say"] = it["say"]; q["part"] = 2
        if rd: q["reading"] = rd; q["part"] = readings[rd]["part"]
        if ls: q["listen"] = ls; q["part"] = listens[ls]["part"]
        if it.get("context") and not pref: q["context"] = it["context"]
        m = bukti.salah_bentuk(it, q)
        if m: errs.append(f"{tag}: {m}"); continue
        out.append(q)
    if tulis and not errs:  # Tinjauan buta: isi tiap butir dan bahan yang dirujuknya harus persis sama dengan yang disetujui peninjau
        stempel, alasan, idx = muat_stempel(args[0], "sejalan"), muat_stempel(args[0], "akurat", "alasan"), indeks_bahan(d)   # hash dihitung ulang dari bahan yang ada di paket
        tanda = [sidik(it, idx) for it in draf]
        belum = [n for n, h in enumerate(tanda, 1) if h not in stempel]
        if belum: errs.append(f"butir {', '.join(map(str, belum))}: belum lolos tinjauan buta, atau butir atau bahannya (Bacaan, Set Dengar, Adegan) berubah sesudah ditinjau; jalankan tinjauan buta "
                              f"(tinjau.py siapkan, peninjau, tinjau.py bandingkan), lihat konten-inti/referensi/peninjau-ai.md")
        belum = [n for n, h in enumerate(tanda, 1) if h not in alasan]
        if belum: errs.append(f"butir {', '.join(map(str, belum))}: belum lolos tinjauan alasan (why, whyWrong), atau berubah sesudah ditinjau; jalankan langkah 5b "
                              f"(tinjau.py siapkan-alasan, peninjau baru, tinjau.py alasan), lihat konten-inti/referensi/peninjau-ai.md")
    for e in errs: print("MASALAH", e)
    # Posisi (level): kesulitan harus masuk pita Konsep (lihat konten-inti/referensi/peta-dan-posisi.md); hanya peringatan
    try:
        import peta
        dp = peta.kedalaman(d["concepts"])
        for q in out:
            if q["concept"] in dp:
                lo, hi = peta.pita(dp[q["concept"]])
                if q["diff"] < lo - 100 or q["diff"] > hi + 250:
                    print(f"peringatan: {q['concept']} diff {q['diff']} jauh di luar pita Konsep {lo}-{hi} (kedalaman {dp[q['concept']]}); pindahkan atau jelaskan di PR")
    except Exception as e:
        print("peringatan: pemeriksaan posisi dilewati:", e)
    print(f"{len(out)} butir lolos pemeriksaan isi, {len(errs)} masalah:", dict(Counter(q["concept"] for q in out)))
    if errs: return 1
    if tulis:
        print("stempel tinjauan cocok, buta dan alasan (salin ke PR): Soal", len(out), dict(Counter(q["format"] for q in out)))
        d["bank"] = bank + out
        with open(PACK, "w") as fh: fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
