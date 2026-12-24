#!/usr/bin/env python3
"""Pembantu peninjau AI buta: peninjau tidak boleh melihat kunci jawaban.

  python3 tools/konten/tinjau.py siapkan draf.json masuk.json [--bahan bahan.json] [--gambar folder-png]
      -> menulis masuk.json berisi butir tanpa answer, why, dan whyWrong. Butir yang merujuk Bacaan atau
         Set Dengar menyertakan teks atau transkripnya (dari paket atau --bahan); Part 1 menyertakan
         jalur PNG Adegan (render dulu dengan adegan.py) tanpa teks alt.
         Berikan HANYA berkas ini ke sub-agent peninjau.
  python3 tools/konten/tinjau.py bandingkan draf.json hasil.json
      -> hasil.json dari peninjau: [{"n": 1, "jawaban": ["..."], "ada_jawaban_lain": false, "catatan": "..."}]
         Mencetak butir yang jawabannya beda dari kunci atau yang punya jawaban lain yang masuk akal, lalu menulis
         stempel draf.json.tinjau.json berisi hash isi butir yang sejalan. tambah.py --tulis menolak butir tanpa stempel,
         jadi butir yang diubah sesudah ditinjau harus ditinjau ulang. Untuk tinjauan ulang, hasil.json cukup berisi butir
         yang berubah; butir lain yang isinya tidak berubah tetap memakai stempel lama.
Keluar dengan kode 1 bila ada butir yang harus dibuang atau diperbaiki.
"""
import json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import berkas_stempel, muat_json, sidik

# Peninjau gambar yang mengaku tidak melihat gambarnya: jawabannya tebakan, jadi butirnya belum ditinjau.
_BUKA = r"(membuka|dibuka|terbuka|memuat|dimuat|termuat|melihat|terlihat|mengakses|diakses|membaca|dibaca|terbaca)"
RX_TAK_LIHAT = re.compile(
    rf"(tidak|tak|gagal|belum)\s+(\w+\s+){{0,2}}?{_BUKA}\s+(\w+\s+){{0,2}}?(gambar|png|berkas|file|adegan)"
    rf"|(gambar\w*|png|berkas\w*|file\w*)\s+(\w+\s+){{0,2}}?(tidak|tak|gagal|belum)\s+(\w+\s+){{0,1}}?{_BUKA}"
    r"|^\s*LIHAT\W*(saya\s+|aku\s+)?(tidak|tak)\s+(bisa|dapat|mampu|berhasil)\b"
    r"|(can't|cannot|can not|could not|couldn't|unable to|failed to)\s+(open|view|load|see|access)"
    r"|(?<!tidak )(?<!tak )(?<!tanpa )(?<!bukan )\b(menebak|menerka|tebakan|tebak|guess\w*)\b", re.I)

def ya(x):
    """Nilai boolean dari peninjau; string "false" berarti false, string yang tidak dikenal dianggap true (hati-hati)."""
    if isinstance(x, str): return x.strip().lower() not in ("", "false", "tidak", "no", "0", "null", "none")
    return bool(x)

def nilai(it, h):
    """Alasan sebuah butir belum sejalan, atau None bila sejalan."""
    cat = str(h.get("catatan") or "")
    gambar = cat.strip().upper().startswith("LIHAT") or str(it.get("listen") or "").startswith("l1:")
    if gambar and RX_TAK_LIHAT.search(cat): return f"BELUM DITINJAU, peninjau tidak melihat gambarnya. {cat}"
    if ya(h.get("ada_jawaban_lain")): return f"ADA JAWABAN LAIN. {cat}"
    j = h.get("jawaban")
    j = [j] if isinstance(j, str) else (j or [])
    if [str(x).strip() for x in j] != [str(it.get("answer")).strip()]: return f"jawaban peninjau {h.get('jawaban')} beda dari kunci {it.get('answer')!r}. {cat}"

def main():
    argv = list(sys.argv)
    def opt(n):
        if n in argv:
            v = argv[argv.index(n) + 1]; del argv[argv.index(n):argv.index(n) + 2]; return v
    bahan, gambar = opt("--bahan"), opt("--gambar")
    sys.argv = argv
    if len(sys.argv) != 4 or sys.argv[1] not in ("siapkan", "bandingkan"):
        print(__doc__); return 2
    draf = muat_json(sys.argv[2])
    if not isinstance(draf, list):
        print("Berkas ini bukan daftar Soal (mungkin bahan.json penjelasan Konsep). tinjau.py hanya untuk draf Soal; "
              "untuk penjelasan, berikan teks tujuan/contoh/ringkas langsung ke peninjau memakai prompt 'Penjelasan' di peninjau-ai.md.")
        return 2
    if sys.argv[1] == "siapkan":
        pack = json.load(open("packs/core.json"))
        R = {r["id"]: r for r in pack["readings"]}; Ls = {l["id"]: l for l in pack["listens"]}
        if bahan:
            nb = muat_json(bahan); R.update({r["id"]: r for r in nb.get("readings", [])}); Ls.update({l["id"]: l for l in nb.get("listens", [])})
        masuk = []
        for n, it in enumerate(draf, 1):
            m = {"n": n, "format": it["format"], "prompt": it["prompt"]}
            if it.get("options"):
                o = list(it["options"])
                if it["format"] != "ERROR": random.Random(n * 7919).shuffle(o)  # kunci tidak boleh selalu di urutan pertama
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
    mentah = muat_json(sys.argv[3])
    try: hasil = {int(h["n"]): h for h in mentah}
    except (KeyError, TypeError, ValueError): print("MASALAH hasil.json harus daftar objek yang punya n, jawaban, ada_jawaban_lain, catatan"); return 1
    p = berkas_stempel(sys.argv[2])
    lama = muat_json(p) if os.path.exists(p) else {}
    lama = set(lama.get("sejalan") or []) if isinstance(lama, dict) else set()
    bad, sejalan = 0, []
    for n, it in enumerate(draf, 1):
        h, s = hasil.get(n), sidik(it)
        if h is None:
            if s not in lama: print(f"butir {n}: tidak ditinjau"); bad += 1; continue
        else:
            m = nilai(it, h)
            if m: print(f"butir {n}: {m}"); bad += 1; continue
        sejalan.append(s)
    with open(p, "w") as fh: json.dump({"sejalan": sejalan}, fh, indent=2); fh.write("\n")
    print(f"{len(draf)-bad} butir sejalan, {bad} perlu dibuang atau diperbaiki; stempel: {p}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
