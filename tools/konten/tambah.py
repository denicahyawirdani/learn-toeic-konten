#!/usr/bin/env python3
"""Menambah Soal dari berkas draf ke packs/core.json dengan semua pemeriksaan wajib.

Pemakaian (dari akar Repo Konten):
  python3 tools/konten/tambah.py draf.json            # periksa saja, tidak menulis
  python3 tools/konten/tambah.py draf.json --tulis    # periksa lalu tulis ke packs/core.json
  python3 tools/konten/tambah.py draf.json --bahan bahan.json   # Soal untuk Bacaan/Set Dengar yang belum ditulis ke paket

draf.json adalah daftar butir, tiap butir:
  {"concept": "comparison", "format": "MCQ", "diff": 1000,
   "prompt": "...", "options": ["...", "..."], "answer": "...",
   "why": "...", "whyWrong": {"<pilihan salah>": "<alasan>"},
   "context": "...",                       # wajib untuk Soal mode belajar
   "say": "...", "part": 2}                # hanya untuk LISTEN Part 2 (tanya-jawab)
Soal yang merujuk Bacaan atau Set Dengar: tambahkan "reading": "<id Bacaan>" atau "listen": "<id Set Dengar>"
(Bacaan dan Set Dengar harus sudah ada di paket; tulis dulu dengan tools/konten/bahan.py).
ID-nya <id Bacaan>:<n> atau <id Set Dengar>:<n>.
Format ERROR: options = bagian kalimat, answer = bagian yang salah.
ID tidak ditulis penulis; alat ini memberi <concept>:u<N> yang tidak bentrok.
Urutan options diacak deterministik supaya posisi kunci bervariasi.
Keluar dengan kode 1 bila ada masalah; tidak ada yang ditulis bila ada masalah.
"""
import json, random, re, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()

PACK = "packs/core.json"
FORMATS = {"MCQ", "ERROR", "WHY", "REWRITE", "TYPE", "LISTEN"}

def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", s.lower())).strip()


VKATA = {1: "pertama", 2: "kedua", 3: "ketiga"}
def cek_v(teks):
    """Teks penjelasan yang menyebut V1..V3 harus memuat sendiri 'V<n> (nama bentuknya ...)'."""
    out = []
    if re.search(r"\bV[45]\b", teks): out.append(4)  # V4 dan V5 dilarang
    for n in sorted({int(x) for x in re.findall(r"\bV([1-3])\b", teks)}):
        if not re.search(rf"V{n}\s*[(:,]\s*[^.;]{{0,60}}?({VKATA[n]})", teks, re.I):
            out.append(n)
    return out

def main():
    argv = sys.argv[1:]
    bahan = None
    if "--bahan" in argv:
        bahan = argv[argv.index("--bahan") + 1]; argv = [a for a in argv if a != bahan]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__); return 2
    draf = json.load(open(args[0]))
    d = json.load(open(PACK))
    concepts = {c["id"] for c in d["concepts"]}
    readings = {r["id"]: r for r in d["readings"]}
    listens = {l["id"]: l for l in d["listens"]}
    if bahan:  # Bacaan dan Set Dengar yang belum ditulis ke paket
        nb = json.load(open(bahan))
        readings.update({r["id"]: r for r in nb.get("readings", [])})
        listens.update({l["id"]: l for l in nb.get("listens", [])})
        concepts |= {c["id"] for c in nb.get("concepts", [])}
    bank = d["bank"]
    ids = {q["id"] for q in bank}
    seen = set()
    for q in bank:
        seen.add(norm(q["prompt"]))
        if q.get("say"): seen.add(norm(q["say"]))
    # Templat membangkitkan Soal dari baris; ikut diperiksa agar kalimatnya tidak kembar
    for t in d["templates"]:
        for r in t.get("rows", []):
            for v in r.values():
                if isinstance(v, str) and len(v) > 20: seen.add(norm(v))
    nxt = {}
    errs, out = [], []
    for n, it in enumerate(draf, 1):
        tag = f"butir {n}"
        c, f = it.get("concept"), it.get("format")
        if c not in concepts: errs.append(f"{tag}: Konsep '{c}' tidak ada"); continue
        if f not in FORMATS: errs.append(f"{tag}: format '{f}' tidak dikenal"); continue
        opts, ans = it.get("options"), it.get("answer")
        if f != "TYPE":
            if not isinstance(opts, list) or len(opts) < 2: errs.append(f"{tag}: options kurang dari 2"); continue
            if len(set(opts)) != len(opts): errs.append(f"{tag}: ada pilihan kembar"); continue
            if ans not in opts: errs.append(f"{tag}: answer tidak ada di options"); continue
            ww = it.get("whyWrong") or {}
            if set(ww) != set(opts) - {ans}: errs.append(f"{tag}: whyWrong harus tepat satu per pilihan salah"); continue
            if any(len(v.strip()) < 15 for v in ww.values()): errs.append(f"{tag}: alasan whyWrong terlalu pendek"); continue
        if f == "ERROR":
            m = re.search(r'["“](.+)["”]', it["prompt"], re.S)
            if not m: errs.append(f"{tag}: prompt ERROR harus memuat kalimat dalam tanda kutip"); continue
            kal = re.sub(r"\s+", " ", m.group(1))
            pot = [o for o in opts if re.sub(r"\s+", " ", o) not in kal]
            if pot: errs.append(f"{tag}: potongan ERROR bukan bagian nyata dari kalimat: {pot}"); continue
        if not it.get("why") or len(it["why"].strip()) < 15: errs.append(f"{tag}: why kosong atau terlalu pendek"); continue
        if not (it.get("reading") or it.get("listen")) and not it.get("context"): errs.append(f"{tag}: context wajib untuk Soal mandiri (Soal yang merujuk Bacaan atau Set Dengar tidak memakainya)"); continue
        if not isinstance(it.get("diff"), int): errs.append(f"{tag}: diff harus bilangan bulat"); continue
        bad_v = []
        for label, txt in [("why", it.get("why", ""))] + [(f"whyWrong[{k[:25]}]", v) for k, v in (it.get("whyWrong") or {}).items()]:
            for n in cek_v(txt): bad_v.append(f"{label} memakai V4/V5 (dilarang; sebut 'bentuk -ing' atau 'bentuk -s/-es')" if n == 4 else f"{label} menyebut V{n} tanpa 'V{n} (nama bentuknya ...)'")
        if bad_v: errs.append(f"{tag}: " + "; ".join(bad_v) + " (tiap teks penjelasan harus berdiri sendiri; lihat konten-inti/referensi/bentuk-kata-kerja.md)"); continue
        rd, ls = it.get("reading"), it.get("listen")
        if rd and ls: errs.append(f"{tag}: pilih reading atau listen, bukan keduanya"); continue
        if rd and rd not in readings: errs.append(f"{tag}: Bacaan '{rd}' tidak ada di paket"); continue
        if ls and ls not in listens: errs.append(f"{tag}: Set Dengar '{ls}' tidak ada di paket"); continue
        if rd and readings[rd]["part"] == 6:
            m6 = re.search(r"\[(\d+)\]", it["prompt"])
            if not m6 or f"[{m6.group(1)}]" not in readings[rd]["text"]:
                errs.append(f"{tag}: prompt Part 6 harus menyebut nomor kosong yang ada di teks, mis. [1]"); continue
        if it.get("say") and re.search(r"[0-9$%&/@#]", it["say"]): errs.append(f"{tag}: say dibacakan TTS; tulis angka dan simbol dengan kata (mis. eleven forty-five, ten dollars)"); continue
        if f == "LISTEN" and not (it.get("say") or ls): errs.append(f"{tag}: LISTEN butuh say atau listen"); continue
        key = norm(it["say"]) if (f == "LISTEN" and not ls) else norm(it["prompt"]) + ("|" + (rd or ls) + "|" + "|".join(sorted(norm(o) for o in (opts or []))) if (rd or ls) else "")
        if key in seen: errs.append(f"{tag}: kalimat kembar dengan Soal yang sudah ada atau dengan butir lain"); continue
        seen.add(key)
        pref = (rd or ls) or None
        base = pref if pref else c
        sfx = "" if pref else "u"
        if base not in nxt:
            nxt[base] = 1 + max([int(m.group(1)) for i in ids for m in [re.fullmatch(re.escape(base) + r":" + sfx + r"(\d+)", i)] if m] or [0])
        qid = f"{base}:{sfx}{nxt[base]}"; nxt[base] += 1
        sh = list(opts) if opts else None
        if sh: random.Random(qid).shuffle(sh)
        q = {"id": qid, "concept": c, "format": f, "diff": it["diff"], "prompt": it["prompt"]}
        if sh: q["options"] = sh; q["answers"] = [ans]
        else: q["answers"] = [ans]
        q["why"] = it["why"]
        if it.get("whyWrong"): q["whyWrong"] = it["whyWrong"]
        if f == "LISTEN" and not ls: q["say"] = it["say"]; q["part"] = it.get("part", 2)
        if rd: q["reading"] = rd; q["part"] = readings[rd]["part"]
        if ls: q["listen"] = ls; q["part"] = listens[ls]["part"]
        if it.get("context") and not (rd or ls): q["context"] = it["context"]
        out.append(q)
    for e in errs: print("MASALAH", e)
    from collections import Counter
    # Posisi (level): kesulitan harus masuk pita Konsep (lihat konten-inti/referensi/peta-dan-posisi.md); hanya peringatan
    try:
        sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
        import peta
        dp = peta.kedalaman(d["concepts"])
        for q in out:
            if q["concept"] in dp:
                lo, hi = peta.pita(dp[q["concept"]])
                if q["diff"] < lo - 100 or q["diff"] > hi + 250:
                    print(f"peringatan: {q['concept']} diff {q['diff']} jauh di luar pita Konsep {lo}-{hi} (kedalaman {dp[q['concept']]}); pindahkan atau jelaskan di PR")
    except Exception as e:
        print("peringatan: pemeriksaan posisi dilewati:", e)
    print(f"{len(out)} butir lolos, {len(errs)} masalah:", dict(Counter(q["concept"] for q in out)))
    if errs: return 1
    if "--tulis" in sys.argv:
        d["bank"] = bank + out
        open(PACK, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
