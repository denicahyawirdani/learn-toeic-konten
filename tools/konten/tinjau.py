#!/usr/bin/env python3
"""Pembantu peninjau AI buta: peninjau tidak boleh melihat kunci jawaban.

  python3 tools/konten/tinjau.py siapkan draf.json masuk.json [--bahan bahan.json] [--gambar folder-png]
      -> menulis masuk.json berisi butir tanpa answer, why, dan whyWrong. Butir yang merujuk Bacaan atau
         Set Dengar menyertakan teks atau transkripnya (dari paket atau --bahan); Part 1 menyertakan
         jalur PNG Adegan (render dulu dengan adegan.py) tanpa teks alt.
         Berikan HANYA berkas ini ke sub-agent peninjau.
  python3 tools/konten/tinjau.py bandingkan draf.json hasil.json
      -> hasil.json dari peninjau: [{"n": 1, "jawaban": ["..."], "ada_jawaban_lain": false, "catatan": "..."}]
         Mencetak butir yang jawabannya beda dari kunci atau yang punya jawaban lain yang masuk akal.
Keluar dengan kode 1 bila ada butir yang harus dibuang atau diperbaiki.
"""
import json, os, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()

def main():
    argv = list(sys.argv)
    def opt(n):
        if n in argv:
            v = argv[argv.index(n) + 1]; del argv[argv.index(n):argv.index(n) + 2]; return v
    bahan, gambar = opt("--bahan"), opt("--gambar")
    sys.argv = argv
    if len(sys.argv) != 4 or sys.argv[1] not in ("siapkan", "bandingkan"):
        print(__doc__); return 2
    draf = json.load(open(sys.argv[2]))
    if not isinstance(draf, list):
        print("Berkas ini bukan daftar Soal (mungkin bahan.json penjelasan Konsep). tinjau.py hanya untuk draf Soal; "
              "untuk penjelasan, berikan teks tujuan/contoh/ringkas langsung ke peninjau memakai prompt 'Penjelasan' di peninjau-ai.md.")
        return 2
    if sys.argv[1] == "siapkan":
        pack = json.load(open("packs/core.json"))
        R = {r["id"]: r for r in pack["readings"]}; Ls = {l["id"]: l for l in pack["listens"]}
        if bahan:
            nb = json.load(open(bahan)); R.update({r["id"]: r for r in nb.get("readings", [])}); Ls.update({l["id"]: l for l in nb.get("listens", [])})
        masuk = []
        for n, it in enumerate(draf, 1):
            m = {"n": n, "format": it["format"], "prompt": it["prompt"]}
            if it.get("options"):
                o = list(it["options"])
                if it["format"] != "ERROR": __import__("random").Random(n * 7919).shuffle(o)  # kunci tidak boleh selalu di urutan pertama
                m["options"] = o
            if it.get("say"): m["say"] = it["say"]
            if it.get("reading"): m["bacaan"] = R[it["reading"]]["text"]
            if it.get("listen"):
                l = Ls[it["listen"]]
                if l["part"] == 1:
                    m["gambar"] = os.path.join(gambar or "", l["scene"].replace("scene:", "") + ".png")
                else:
                    m["transkrip"] = [f"{x['who']}: {x['text']}" for x in l["lines"]]
            masuk.append(m)
        json.dump(masuk, open(sys.argv[3], "w"), ensure_ascii=False, indent=2)
        print(len(masuk), "butir ditulis ke", sys.argv[3]); return 0
    hasil = {h["n"]: h for h in json.load(open(sys.argv[3]))}
    bad = 0
    for n, it in enumerate(draf, 1):
        h = hasil.get(n)
        if h is None: print(f"butir {n}: tidak ditinjau"); bad += 1; continue
        if h.get("ada_jawaban_lain"): print(f"butir {n}: ADA JAWABAN LAIN. {h.get('catatan','')}"); bad += 1
        elif [x.strip() for x in h.get("jawaban", [])] != [it["answer"].strip()]:
            print(f"butir {n}: jawaban peninjau {h.get('jawaban')} beda dari kunci {it['answer']!r}. {h.get('catatan','')}"); bad += 1
    print(f"{len(draf)-bad} butir sejalan, {bad} perlu dibuang atau diperbaiki")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
