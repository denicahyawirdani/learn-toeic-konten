#!/usr/bin/env python3
"""Menambah Bacaan, Set Dengar, Adegan, Konsep (dengan istilah dan Entri Grammar), dan Entri Kata ke packs/core.json.

  python3 tools/konten/bahan.py bahan.json            # periksa saja
  python3 tools/konten/bahan.py bahan.json --tulis    # periksa lalu tulis

bahan.json boleh berisi salah satu atau beberapa kunci:
  "readings": [{"id","part","kind","title","text"}]
  "listens":  [{"id","part","scene","lines":[{"who","text"}]}]
  "scenes":   [{"id","alt","w","h","palette":{"a":"#rrggbb"},"rows":["...."]}]
  "concepts": [{"id","name","bab","prereq":[],"tujuan","contoh":[{"text","ipa","note"}],
                "cek":{"q","opts":[],"a":0,"hint"},"ringkas","kunci":[],
                "istilah":[{"id","en","arti"}],
                "gram":{"title","alias","ex":[["kalimat","catatan"]]}}]
  "ubah_konsep": [{"id","tujuan","contoh","ringkas","hint","gram_ex","istilah"}]   # hanya bidang itu; yang lain ditolak
  "dict":     [{"w","ipa","id","group","use","ex":[["en","id"]],"diff","concept"}]
Soal untuk Bacaan, Set Dengar, dan Konsep baru ditulis SESUDAH ini lewat tools/konten/tambah.py.
Tidak ada yang ditulis bila ada masalah.
"""
import json, re, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()

PACK = "packs/core.json"
WHO = {"Man", "Woman", "Speaker", "Narrator"}


VKATA = {1: "pertama", 2: "kedua", 3: "ketiga"}
def cek_v(teks_tujuan, semua_teks):
    """Nomor V1..V3 yang dipakai harus dijelaskan di tujuan: V<n> (... kata penjelas ...)."""
    pesan = []
    if re.search(r"\bV[1-3]\b", semua_teks) and not re.search(r"singkatan[^.]{0,60}verb|verb[^.]{0,60}singkatan", teks_tujuan, re.I):
        pesan.append("tujuan memakai V1-V3 tanpa kalimat 'V adalah singkatan verb (kata kerja); angkanya urutan bentuk: V1 bentuk pertama, V2 kedua, V3 ketiga'")
    if re.search(r"\bV[45]\b", semua_teks): pesan.append("V4 dan V5 dilarang (nomornya tidak seragam antar sumber); sebut 'bentuk -ing' atau 'bentuk -s/-es'")
    for n in sorted({int(x) for x in re.findall(r"\bV([1-3])\b", semua_teks)}):
        if not re.search(rf"V{n}\s*[(:,]\s*[^.;]{{0,60}}?({VKATA[n]})", teks_tujuan, re.I):
            pesan.append(f"V{n} dipakai tanpa penjelasan berbentuk 'V{n} (nama bentuknya ...)' di tujuan (lihat referensi/bentuk-kata-kerja.md)")
    return pesan

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1: print(__doc__); return 2
    new = json.load(open(args[0])); d = json.load(open(PACK))
    errs = []
    def err(m): errs.append(m)

    for r in new.get("readings", []):
        i = r.get("id", "?")
        if any(x["id"] == i for x in d["readings"]): err(f"Bacaan {i}: id sudah ada")
        if r.get("part") not in (6, 7): err(f"Bacaan {i}: part harus 6 atau 7")
        elif not re.fullmatch(rf"r{r['part']}:[a-z0-9][a-z0-9-]*", i): err(f"Bacaan {i}: id harus r{r['part']}:<slug>")
        for k in ("kind", "title", "text"):
            if not r.get(k): err(f"Bacaan {i}: {k} kosong")
        if r.get("part") == 6:
            nums = [int(x) for x in re.findall(r"\[(\d+)\]", r.get("text", ""))]
            if not nums or nums != list(range(1, len(nums) + 1)): err(f"Bacaan {i}: kosong Part 6 harus [1]..[n] berurutan, ketemu {nums}")
        if len(r.get("text", "")) < 200: err(f"Bacaan {i}: teks terlalu pendek (<200 karakter)")

    scenes = {s["id"] for s in d["scenes"]}
    for s in new.get("scenes", []):
        i = s.get("id", "?")
        if i in scenes: err(f"Adegan {i}: id sudah ada")
        scenes.add(i)
        if not re.fullmatch(r"scene:[a-z0-9][a-z0-9-]*", i): err(f"Adegan {i}: id harus scene:<slug>")
        if len(s.get("alt", "")) < 30: err(f"Adegan {i}: alt terlalu pendek; jelaskan isi gambar")
        rows, w, h, pal = s.get("rows", []), s.get("w"), s.get("h"), s.get("palette", {})
        if (w, h) != (32, 20): err(f"Adegan {i}: ukuran harus 32x20 seperti Adegan lain")
        if len(rows) != h or any(len(r) != w for r in rows): err(f"Adegan {i}: rows harus {h} baris x {w} karakter")
        bad = {c for r in rows for c in r} - set(pal) - {"."}
        if bad: err(f"Adegan {i}: karakter tanpa warna di palette: {sorted(bad)}")
        if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", v) for v in pal.values()): err(f"Adegan {i}: warna palette harus #rrggbb")

    lids = {l["id"] for l in d["listens"]}
    for l in new.get("listens", []):
        i = l.get("id", "?")
        if i in lids: err(f"Set Dengar {i}: id sudah ada")
        p = l.get("part")
        if p not in (1, 3, 4): err(f"Set Dengar {i}: part harus 1, 3, atau 4 (Part 2 ada di Soal LISTEN dengan say)"); continue
        if not re.fullmatch(rf"l{p}:[a-z0-9][a-z0-9-]*", i): err(f"Set Dengar {i}: id harus l{p}:<slug>")
        ln = l.get("lines", [])
        if p == 1:
            if l.get("scene") not in scenes: err(f"Set Dengar {i}: Part 1 butuh scene yang ada"); 
            if ln: err(f"Set Dengar {i}: Part 1 tidak punya lines")
            continue
        if l.get("scene"): err(f"Set Dengar {i}: Part {p} tidak memakai scene")
        if any(x.get("who") not in WHO or len(x.get("text", "")) < 3 for x in ln): err(f"Set Dengar {i}: tiap baris butuh who (Man/Woman/Speaker/Narrator) dan text")
        if any(re.search(r"[0-9$%&/@#]", x.get("text", "")) for x in ln): err(f"Set Dengar {i}: teks dibacakan TTS; tulis angka dan simbol dengan kata (mis. eleven forty-five, ten dollars)")
        if p == 3 and (len(ln) < 4 or {x.get("who") for x in ln} != {"Man", "Woman"}): err(f"Set Dengar {i}: Part 3 butuh ≥4 baris bergantian Man dan Woman")
        if p == 4 and (len(ln) != 1 or ln[0].get("who") != "Speaker"): err(f"Set Dengar {i}: Part 4 satu baris Speaker (monolog)")

    cons = {c["id"]: c for c in d["concepts"]}
    for c in new.get("concepts", []):
        i = c.get("id", "?")
        if i in cons: err(f"Konsep {i}: id sudah ada (untuk mengubah Konsep lama, ubah bidangnya lewat skill konten-penjelasan, bukan bahan.py)"); continue
        if not re.fullmatch(r"[a-z][a-z0-9_]*", i): err(f"Konsep {i}: id harus huruf kecil, angka, garis bawah")
        for k in ("name", "bab", "tujuan", "ringkas"):
            if not c.get(k): err(f"Konsep {i}: {k} kosong")
        if len(c.get("tujuan", "")) < 400: err(f"Konsep {i}: tujuan terlalu pendek (<400); mulai dari contoh yang dibandingkan lalu jelaskan kenapa")
        for m in cek_v(c.get("cek", {}).get("hint", ""), c.get("cek", {}).get("hint", "")): err(f"Konsep {i}: cek.hint {m} (hint harus berdiri sendiri)")
        for m in cek_v(c.get("tujuan", ""), " ".join([c.get("tujuan", ""), c.get("ringkas", "")] + [e.get("note", "") for e in c.get("contoh", [])])): err(f"Konsep {i}: {m}")
        pre = c.get("prereq", [])
        if not pre and i != "plural": err(f"Konsep {i}: prereq kosong; Konsep baru harus punya Prasyarat")
        for p in pre:
            if p not in cons: err(f"Konsep {i}: prereq '{p}' tidak ada")
        ck = c.get("cek", {})
        if not (isinstance(ck.get("opts"), list) and len(ck["opts"]) >= 3 and isinstance(ck.get("a"), int) and 0 <= ck["a"] < len(ck["opts"])): err(f"Konsep {i}: cek butuh q, ≥3 opts, a indeks valid, hint")
        if not c.get("contoh") or any(not e.get("text") or not e.get("note") for e in c["contoh"]): err(f"Konsep {i}: contoh butuh text dan note")
        if len(c.get("istilah", [])) < 1 or any(not (x.get("id") and x.get("en") and x.get("arti")) for x in c.get("istilah", [])): err(f"Konsep {i}: istilah butuh id, en, arti (dua bahasa)")
        g = c.get("gram", {})
        if not (g.get("title") and g.get("alias") and g.get("ex")): err(f"Konsep {i}: gram butuh title, alias, ex")
        cons[i] = c

    for u in new.get("ubah_konsep", []):
        i = u.get("id", "?")
        if i not in cons: err(f"ubah_konsep {i}: Konsep tidak ada"); continue
        extra = set(u) - {"id", "tujuan", "contoh", "ringkas", "hint", "gram_ex", "istilah"}
        if extra: err(f"ubah_konsep {i}: bidang tidak boleh diubah: {sorted(extra)} (id, prereq, kunci, nama, bab, dan soal tidak disentuh)")
        if "istilah" in u and (not u["istilah"] or any(not (x.get("id") and x.get("en") and x.get("arti")) for x in u["istilah"])): err(f"ubah_konsep {i}: istilah butuh id, en, arti (dua bahasa)")
        if "tujuan" in u and len(u["tujuan"]) < 400: err(f"ubah_konsep {i}: tujuan terlalu pendek (<400)")
        if "hint" in u:
            for m in cek_v(u["hint"], u["hint"]): err(f"ubah_konsep {i}: hint {m} (hint tampil di layar latihan; harus berdiri sendiri)")
        if "tujuan" in u or "ringkas" in u or "contoh" in u:
            tj = u.get("tujuan", cons[i]["tujuan"])
            for m in cek_v(tj, " ".join([tj, u.get("ringkas", ""), " ".join(e.get("note", "") for e in u.get("contoh", []))])): err(f"ubah_konsep {i}: {m}")
        if "contoh" in u and any(not e.get("text") or not e.get("note") for e in u["contoh"]): err(f"ubah_konsep {i}: contoh butuh text dan note")
        if "ringkas" in u:
            miss = [k for k in cons[i].get("kunci", []) if k.lower() not in (cons[i]["name"] + " " + u["ringkas"]).lower()]
            if miss: err(f"ubah_konsep {i}: ringkas harus memuat kata kunci {miss} (aturan validator)")

    for e in new.get("dict", []):
        for k in ("w", "ipa", "id", "group", "use", "ex", "diff"):
            if not e.get(k): err(f"Entri Kata {e.get('w','?')}: {k} kosong")
        if any(x["w"] == e.get("w") and x.get("group") == e.get("group") for x in d["dict"]): err(f"Entri Kata {e.get('w')}: sudah ada")
        if e.get("group") and e["group"] not in d["groups"]: err(f"Entri Kata {e.get('w')}: group '{e['group']}' belum ada di Kelompok Pembeda")

    for e in errs: print("MASALAH", e)
    ringkas = {k: len(new.get(k, [])) for k in ("readings", "listens", "scenes", "concepts", "dict", "ubah_konsep") if new.get(k)}
    print("lolos" if not errs else "GAGAL", ringkas, f"{len(errs)} masalah")
    if errs: return 1
    if "--tulis" in sys.argv:
        d["readings"] += new.get("readings", []); d["listens"] += new.get("listens", []); d["scenes"] += new.get("scenes", [])
        d["dict"] += new.get("dict", [])
        for u in new.get("ubah_konsep", []):
            c = next(x for x in d["concepts"] if x["id"] == u["id"])
            if "tujuan" in u: c["tujuan"] = u["tujuan"]
            if "ringkas" in u: c["ringkas"] = u["ringkas"]
            if "contoh" in u:
                old = {e["text"]: e.get("ipa", "") for e in c["contoh"]}
                c["contoh"] = [{"text": e["text"], "ipa": e.get("ipa", old.get(e["text"], "")), "note": e["note"]} for e in u["contoh"]]
            if "hint" in u: c["cek"]["hint"] = u["hint"]
            if "istilah" in u: d["istilah"][u["id"]] = u["istilah"]
            if "gram_ex" in u or "contoh" in u:
                g = next((x for x in d["gram"] if x["concept"] == u["id"]), None)
                if g: g["ex"] = u.get("gram_ex") or [[e["text"], e["note"]] for e in u["contoh"]]
        for c in new.get("concepts", []):
            c = dict(c); ist = c.pop("istilah"); g = c.pop("gram")
            d["concepts"].append(c); d["istilah"][c["id"]] = ist
            d["gram"].append({"concept": c["id"], "title": g["title"], "alias": g["alias"], "ex": g["ex"]})
        open(PACK, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
