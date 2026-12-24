#!/usr/bin/env python3
"""Menambah Soal dari berkas draf ke packs/core.json dengan semua pemeriksaan wajib.

Pemakaian (dari akar Repo Konten):
  python3 tools/konten/tambah.py draf.json            # periksa saja, tidak menulis
  python3 tools/konten/tambah.py draf.json --tulis    # periksa lalu tulis ke packs/core.json

draf.json adalah daftar butir, tiap butir:
  {"concept": "comparison", "format": "MCQ", "diff": 1000,
   "prompt": "...", "options": ["...", "..."], "answer": "...",
   "why": "...", "whyWrong": {"<pilihan salah>": "<alasan>"},
   "context": "...",                       # wajib untuk Soal mode belajar
   "say": "...", "part": 2}                # hanya untuk LISTEN
Format ERROR: options = bagian kalimat, answer = bagian yang salah.
ID tidak ditulis penulis; alat ini memberi <concept>:u<N> yang tidak bentrok.
Urutan options diacak deterministik supaya posisi kunci bervariasi.
Keluar dengan kode 1 bila ada masalah; tidak ada yang ditulis bila ada masalah.
"""
import json, random, re, sys

PACK = "packs/core.json"
FORMATS = {"MCQ", "ERROR", "WHY", "REWRITE", "TYPE", "LISTEN"}

def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", s.lower())).strip()

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__); return 2
    draf = json.load(open(args[0]))
    d = json.load(open(PACK))
    concepts = {c["id"] for c in d["concepts"]}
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
        if not it.get("context"): errs.append(f"{tag}: context wajib"); continue
        if not isinstance(it.get("diff"), int): errs.append(f"{tag}: diff harus bilangan bulat"); continue
        key = norm(it["say"]) if f == "LISTEN" else norm(it["prompt"])
        if f == "LISTEN" and not it.get("say"): errs.append(f"{tag}: LISTEN butuh say"); continue
        if key in seen: errs.append(f"{tag}: kalimat kembar dengan Soal yang sudah ada atau dengan butir lain"); continue
        seen.add(key)
        if c not in nxt:
            nxt[c] = 1 + max([int(m.group(1)) for i in ids for m in [re.fullmatch(re.escape(c) + r":u(\d+)", i)] if m] or [0])
        qid = f"{c}:u{nxt[c]}"; nxt[c] += 1
        sh = list(opts) if opts else None
        if sh: random.Random(qid).shuffle(sh)
        q = {"id": qid, "concept": c, "format": f, "diff": it["diff"], "prompt": it["prompt"]}
        if sh: q["options"] = sh; q["answers"] = [ans]
        else: q["answers"] = [ans]
        q["why"] = it["why"]
        if it.get("whyWrong"): q["whyWrong"] = it["whyWrong"]
        if f == "LISTEN": q["say"] = it["say"]; q["part"] = it.get("part", 2)
        q["context"] = it["context"]
        out.append(q)
    for e in errs: print("MASALAH", e)
    from collections import Counter
    print(f"{len(out)} butir lolos, {len(errs)} masalah:", dict(Counter(q["concept"] for q in out)))
    if errs: return 1
    if "--tulis" in sys.argv:
        d["bank"] = bank + out
        open(PACK, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
