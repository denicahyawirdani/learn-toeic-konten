#!/usr/bin/env python3
"""Menambah Soal dari berkas draf ke packs/core.json dengan semua pemeriksaan wajib.

Pemakaian (dari akar Repo Konten):
  python3 tools/konten/tambah.py draf.json            # periksa saja, tidak menulis
  python3 tools/konten/tambah.py draf.json --tulis    # periksa lalu tulis; butuh stempel tinjauan buta (tinjau.py bandingkan)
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
Format ERROR: options = bagian kalimat (kata utuh), answer = bagian yang salah.
Format TYPE: answer = jawaban yang diketik; tanpa options dan whyWrong.
diff: bilangan bulat 850-1550.
ID tidak ditulis penulis; alat ini memberi <concept>:u<N> yang tidak bentrok.
Urutan options diacak deterministik supaya posisi kunci bervariasi.
Keluar dengan kode 1 bila ada masalah; tidak ada yang ditulis bila ada masalah.
"""
import json, os, random, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import PESAN_LISAN, RX_LISAN, berkas_stempel, cek_v, isi, muat_json, norm, sidik

PACK = "packs/core.json"
FORMATS = {"MCQ", "ERROR", "WHY", "REWRITE", "TYPE", "LISTEN"}
DIFF_MIN, DIFF_MAX = 850, 1550

def kunci_kembar(q):
    """Kunci pendeteksi kembar; dipakai untuk bank DAN draf supaya bentuknya pasti sama."""
    ref = q.get("reading") or q.get("listen")
    if ref: return norm(q["prompt"]) + "|" + ref + "|" + "|".join(sorted(norm(o) for o in (q.get("options") or [])))
    if q["format"] == "LISTEN" and q.get("say"): return norm(q["say"])
    return norm(q["prompt"])

def potongan_ada(p, kal):
    """Potongan ERROR harus utuh di batas kata: 'do' bukan bagian dari 'does' atau 'don't'."""
    p = re.sub(r"\s+", " ", p).strip()
    return re.search(r"(?<!\w)(?<!\w['’])" + re.escape(p) + r"(?!\w)(?!['’]\w)", kal) is not None

def periksa_butir(it, concepts, readings, listens):
    """Pesan masalah pertama dari satu butir, atau None bila lolos (di luar pemeriksaan kembar)."""
    if not isinstance(it, dict): return "butir harus objek JSON"
    c, f = it.get("concept"), it.get("format")
    if not isi(c) or c not in concepts: return f"Konsep '{c}' tidak ada"
    if not isi(f) or f not in FORMATS: return f"format '{f}' tidak dikenal"
    if not isi(it.get("prompt")): return "prompt kosong atau tidak ada"
    for k in ("say", "context", "reading", "listen"):
        if it.get(k) is not None and not isinstance(it[k], str): return f"{k} harus teks"
    opts, ans, ww = it.get("options"), it.get("answer"), it.get("whyWrong") or {}
    if not isi(ans): return "answer kosong, tidak ada, atau bukan teks"
    if f == "TYPE":
        if opts: return "TYPE tidak memakai options (Pelajar mengetik jawabannya)"
        if ww: return "TYPE tidak memakai whyWrong"
    else:
        if not isinstance(opts, list) or len(opts) < 2: return "options kurang dari 2"
        if not all(isi(o) for o in opts): return "tiap pilihan harus teks yang tidak kosong"
        if len(set(opts)) != len(opts): return "ada pilihan kembar"
        if ans not in opts: return "answer tidak ada di options"
        if not isinstance(ww, dict) or set(ww) != set(opts) - {ans}: return "whyWrong harus tepat satu per pilihan salah"
        if any(not isi(v) or len(v.strip()) < 15 for v in ww.values()): return "alasan whyWrong terlalu pendek"
    if f == "ERROR":
        m = re.search(r'["“](.+)["”]', it["prompt"], re.S)
        if not m: return "prompt ERROR harus memuat kalimat dalam tanda kutip"
        kal = re.sub(r"\s+", " ", m.group(1))
        pot = [o for o in opts if not potongan_ada(o, kal)]
        if pot: return f"potongan ERROR bukan bagian nyata (kata utuh) dari kalimat: {pot}"
    if not isi(it.get("why")) or len(it["why"].strip()) < 15: return "why kosong atau terlalu pendek"
    rd, ls = it.get("reading"), it.get("listen")
    if not (rd or ls) and not isi(it.get("context")): return "context wajib untuk Soal mandiri (Soal yang merujuk Bacaan atau Set Dengar tidak memakainya)"
    if type(it.get("diff")) is not int: return "diff harus bilangan bulat"
    if not DIFF_MIN <= it["diff"] <= DIFF_MAX: return f"diff {it['diff']} di luar {DIFF_MIN}-{DIFF_MAX}"
    teks = [("prompt", it["prompt"]), ("context", it.get("context") or ""), ("say", it.get("say") or ""), ("answer", ans if f == "TYPE" else ""), ("why", it["why"])]
    teks += [(f"options[{o[:25]}]", o) for o in (opts or [])] + [(f"whyWrong[{k[:25]}]", v) for k, v in ww.items()]
    bad_v = [f"{label} {m}" for label, t in teks for m in cek_v(t)]
    if bad_v: return "; ".join(bad_v) + " (tiap teks harus berdiri sendiri; lihat konten-inti/referensi/bentuk-kata-kerja.md)"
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

def main():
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
    d = muat_json(PACK)
    concepts = {c["id"] for c in d["concepts"]}
    readings = {r["id"]: r for r in d["readings"]}
    listens = {l["id"]: l for l in d["listens"]}
    if bahan:  # Bacaan dan Set Dengar yang belum ditulis ke paket
        nb = muat_json(bahan)
        try:
            readings.update({r["id"]: r for r in nb.get("readings", [])})
            listens.update({l["id"]: l for l in nb.get("listens", [])})
            concepts |= {c["id"] for c in nb.get("concepts", [])}
        except (AttributeError, KeyError, TypeError):
            print("MASALAH bahan tidak terbaca; periksa dulu dengan bahan.py"); return 1
    bank = d["bank"]
    ids = {q["id"] for q in bank}
    seen = {kunci_kembar(q) for q in bank}
    # Templat membangkitkan Soal dari baris; ikut diperiksa agar kalimatnya tidak kembar
    for t in d["templates"]:
        for r in t.get("rows", []):
            for v in r.values():
                if isinstance(v, str) and len(v) > 20: seen.add(norm(v))
    nxt = {}
    errs, out = [], []
    for n, it in enumerate(draf, 1):
        tag = f"butir {n}"
        try: m = periksa_butir(it, concepts, readings, listens)
        except (AttributeError, KeyError, TypeError, ValueError) as e: m = f"bentuk butir salah ({type(e).__name__}: {e})"
        if m: errs.append(f"{tag}: {m}"); continue
        key = kunci_kembar(it)
        if key in seen: errs.append(f"{tag}: kalimat kembar dengan Soal yang sudah ada atau dengan butir lain"); continue
        seen.add(key)
        c, f, opts, ans = it["concept"], it["format"], it.get("options"), it["answer"]
        rd, ls = it.get("reading"), it.get("listen")
        pref = rd or ls
        base, sfx = (pref, "") if pref else (c, "u")
        if base not in nxt:
            nxt[base] = 1 + max([int(m.group(1)) for i in ids for m in [re.fullmatch(re.escape(base) + r":" + sfx + r"(\d+)", i)] if m] or [0])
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
        out.append(q)
    if tulis and not errs:  # Tinjauan buta: isi tiap butir harus persis sama dengan yang disetujui peninjau
        stempel, p = set(), berkas_stempel(args[0])
        if os.path.exists(p):
            s = muat_json(p)
            if isinstance(s, dict) and isinstance(s.get("sejalan"), list): stempel = set(map(str, s["sejalan"]))
        belum = [n for n, it in enumerate(draf, 1) if sidik(it) not in stempel]
        if belum: errs.append(f"butir {', '.join(map(str, belum))}: belum lolos tinjauan buta atau berubah sesudah ditinjau; jalankan tinjauan buta "
                              f"(tinjau.py siapkan, peninjau, tinjau.py bandingkan), lihat konten-inti/referensi/peninjau-ai.md")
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
        d["bank"] = bank + out
        with open(PACK, "w") as fh: fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
