#!/usr/bin/env python3
"""Menambah Bacaan, Set Dengar, Adegan, Konsep (dengan istilah dan Entri Grammar), Entri Kata, dan sumber (credits)
ke packs/core.json, mengganti penjelasan Soal lama (ubah_soal), memindahkan Soal lama ke Konsep yang benar (ubah_tag), serta memensiunkan Soal lama.

  python3 tools/konten/bahan.py bahan.json            # periksa saja
  python3 tools/konten/bahan.py bahan.json --tulis    # periksa lalu tulis; butuh stempel bahan.json.tinjau.json

Stempel: Bacaan, Set Dengar, dan Adegan dari `tinjau.py bandingkan draf.json hasil.json --bahan bahan.json`;
Konsep baru, ubah_konsep, dan Entri Kata dari `tinjau.py penjelasan bahan.json temuan.json`;
ubah_soal dari `tinjau.py alasan bahan.json alasan.json` (stempel bahan.json.alasan.json);
ubah_tag dari `tinjau.py tag bahan.json hasil-tag.json` (stempel bahan.json.tag.json). credits dan pensiun tidak distempel.

bahan.json adalah objek yang berisi salah satu atau beberapa kunci (kunci lain ditolak):
  "readings": [{"id","part","kind","title","text"}]
  "listens":  [{"id","part","scene","lines":[{"who","text"}]}]
  "scenes":   [{"id","alt","w","h","palette":{"a":"#rrggbb"},"rows":["...."]}]
  "concepts": [{"id","name","bab","prereq":[],"tujuan","contoh":[{"text","ipa","note"}],
                "cek":{"q","opts":[],"a":0,"hint"},"ringkas","kunci":[],
                "istilah":[{"id","en","arti"}],
                "gram":{"title","alias","ex":[["kalimat","catatan"]]}}]
  "ubah_konsep": [{"id","tujuan","contoh","ringkas","hint","gram_ex","istilah"}]   # hanya bidang itu; yang lain ditolak
                gram_ex mengganti contoh Entri Grammar; mengubah `contoh` saja tidak menyentuh Entri Grammar
  "ubah_soal": [{"id","why","whyWrong":{"<pilihan salah>":"<alasan>"},"context"}]   # Soal yang sudah ada di bank; hanya bidang itu, minimal satu
                whyWrong diganti seluruhnya: tepat satu alasan per pilihan salah. Soal hasilnya (juga alasan lama yang tidak
                kamu ubah) harus memenuhi aturan tambah.py. Bukan untuk Soal pensiun atau Soal dari Templat
  "ubah_tag": [{"id","konsep","alasan"}]             # Soal bank yang salah Konsep; konsep = id Konsep tujuan (di paket atau di "concepts" berkas ini),
                alasan >= 15 karakter. Hanya `concept` yang berubah; ID, soal, kunci, diff, dan penjelasannya tetap. Bukan untuk Soal pensiun
                atau Soal dari Templat. Boleh bersama ubah_soal untuk Soal yang sama (dua-duanya butuh stempelnya sendiri)
  "dict":     [{"w","ipa","id","group","use","ex":[["en","id"]],"diff","concept","cls"}]
                concept: id Konsep atau null; cls: Kelas Kata (Inggris, mis. "noun"), wajib, satu dari KELAS_KATA di bawah
  "credits":  [{"name","license","url"}]              # sumber luar yang dipakai; name tidak boleh kembar; lisensi hanya CC0, domain publik, CC BY, CC BY-SA (tulis versinya)
  "pensiun":  [{"id","alasan"}]                       # Soal bank yang dipensiunkan, tidak dihapus; alasan disalin ke PR
Soal untuk Bacaan, Set Dengar, dan Konsep baru ditulis SESUDAH ini lewat tools/konten/tambah.py.
Tidak ada yang ditulis bila ada masalah.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import (JENIS_BAHAN, JENIS_PENJELASAN, PESAN_LISAN, RX_LISAN, berkas_stempel, cek_klaim, cek_v, UBAH_SOAL, butir_ubah, indeks_bahan, isi, muat_json,
                    muat_stempel, pensiun_kah, sidik, sidik_bahan, sidik_tag, terapkan_tag, terapkan_ubah, v_dipakai)
from peta import isi_templat, kedalaman, pesan_posisi
from tambah import periksa_alasan

PACK = "packs/core.json"
WHO = {"Man", "Woman", "Speaker", "Narrator"}
KUNCI = ("readings", "listens", "scenes", "concepts", "ubah_konsep", "ubah_soal", "ubah_tag", "dict", "credits", "pensiun")
UBAH = ("tujuan", "contoh", "ringkas", "hint", "gram_ex", "istilah", "kunci")
UBAH_TAG = ("id", "konsep", "alasan")
KOSONG_PART6 = 4   # konten-bacaan/SKILL.md: tepat [1]..[4]

KATA = {"w", "ipa", "id", "group", "use", "ex", "diff", "concept", "cls"}
# Kelas Kata yang diterima validator content-tool (sama dengan nilai cls di packs/kamus.json)
KELAS_KATA = ("noun", "verb", "adjective", "adverb", "pronoun", "preposition", "conjunction", "interjection", "number", "article", "determiner", "auxiliary verb")

# Daftar izin lisensi yang cocok dengan CC BY-SA 4.0 (konten-inti/referensi/lisensi.md); BY-SA 1.0 tidak bisa dinaikkan ke versi baru
RX_IZIN = re.compile(r"cc[\s-]*0([\s-]*1\.0)?( universal)?|(cc[\s-]*)?public[\s-]+domain([\s-]+mark)?([\s-]*1\.0)?|domain publik"
                     r"|(cc[\s-]*by|(creative commons )?attribution)[\s-]*(1\.0|2\.0|2\.5|3\.0|4\.0)( international| unported| generic)?"
                     r"|(cc[\s-]*by[\s-]*sa|(creative commons )?attribution[\s-]*share[\s-]*alike)[\s-]*(2\.0|2\.5|3\.0|4\.0)( international| unported| generic)?", re.I)
RX_URL_CC = re.compile(r"creativecommons\.org/licenses/([a-z-]+)", re.I)

def cek_v_konsep(tujuan, teks):
    """Nomor V di tujuan, contoh, ringkas, Entri Grammar, dan istilah harus dijelaskan di tujuan Konsep itu."""
    pesan = [f"{m} di tujuan (lihat referensi/bentuk-kata-kerja.md)" if "tanpa penjelasan" in m else m for m in cek_v(teks, tujuan)]
    if v_dipakai(teks) & {1, 2, 3} and not re.search(r"singkatan[^.]{0,60}verb|verb[^.]{0,60}singkatan", tujuan, re.I):
        pesan.insert(0, "memakai V1-V3, tetapi tujuan tidak memuat kalimat 'V adalah singkatan verb (kata kerja); angkanya urutan bentuk: V1 bentuk pertama, V2 kedua, V3 ketiga'")
    return pesan

def gabung(x):
    """Semua teks di dalam nilai bersarang, dipisah baris."""
    if isinstance(x, str): return x
    if isinstance(x, dict): return "\n".join(gabung(v) for v in x.values())
    if isinstance(x, (list, tuple)): return "\n".join(gabung(v) for v in x)
    return ""

def salah_contoh(v):
    if not isinstance(v, list) or not v or any(not isi(e.get("text")) or not isi(e.get("note")) for e in v): return "contoh kosong atau ada yang tanpa text/note"

def salah_istilah(v):
    if not isinstance(v, list) or not v or any(not all(isi(x.get(k)) for k in ("id", "en", "arti")) for x in v): return "istilah butuh id, en, arti (dua bahasa)"

def salah_ex(v, nama):
    if not isinstance(v, list) or not v or any(not isinstance(e, list) or len(e) != 2 or not all(isi(t) for t in e) for e in v): return f"{nama} kosong atau bukan daftar pasangan [\"kalimat\", \"catatan\"]"

def cek_reading(r, k, err):
    i = r.get("id", "?")
    if i in k["readings"]: err(f"Bacaan {i}: id sudah ada (di paket atau kembar di berkas ini)")
    k["readings"].add(i)
    if r.get("part") not in (6, 7): err(f"Bacaan {i}: part harus 6 atau 7")
    elif not re.fullmatch(rf"r{r['part']}:[a-z0-9][a-z0-9-]*", i): err(f"Bacaan {i}: id harus r{r['part']}:<slug>")
    for b in ("kind", "title", "text"):
        if not isi(r.get(b)): err(f"Bacaan {i}: {b} kosong")
    t = r.get("text") or ""
    if r.get("part") == 6:
        nums = [int(x) for x in re.findall(r"\[(\d+)\]", t)]
        if nums != list(range(1, KOSONG_PART6 + 1)): err(f"Bacaan {i}: Part 6 harus punya tepat {KOSONG_PART6} kosong [1]..[{KOSONG_PART6}] berurutan, ketemu {nums}")
    if len(t) < 200: err(f"Bacaan {i}: teks terlalu pendek (<200 karakter)")

def cek_scene(s, k, err):
    i = s.get("id", "?")
    if i in k["scenes"]: err(f"Adegan {i}: id sudah ada (di paket atau kembar di berkas ini)")
    k["scenes"].add(i)
    if not re.fullmatch(r"scene:[a-z0-9][a-z0-9-]*", i): err(f"Adegan {i}: id harus scene:<slug>")
    if len(s.get("alt") or "") < 30: err(f"Adegan {i}: alt terlalu pendek; jelaskan isi gambar")
    rows, w, h, pal = s.get("rows", []), s.get("w"), s.get("h"), s.get("palette", {})
    if (w, h) != (32, 20): err(f"Adegan {i}: ukuran harus 32x20 seperti Adegan lain")
    if len(rows) != h or any(len(r) != w for r in rows): err(f"Adegan {i}: rows harus {h} baris x {w} karakter")
    bad = {c for r in rows for c in r} - set(pal) - {"."}
    if bad: err(f"Adegan {i}: karakter tanpa warna di palette: {sorted(bad)}")
    if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", v) for v in pal.values()): err(f"Adegan {i}: warna palette harus #rrggbb")

def cek_listen(l, k, err):
    i = l.get("id", "?")
    if i in k["listens"]: err(f"Set Dengar {i}: id sudah ada (di paket atau kembar di berkas ini)")
    k["listens"].add(i)
    p = l.get("part")
    if p not in (1, 3, 4): err(f"Set Dengar {i}: part harus 1, 3, atau 4 (Part 2 ada di Soal LISTEN dengan say)"); return
    if not re.fullmatch(rf"l{p}:[a-z0-9][a-z0-9-]*", i): err(f"Set Dengar {i}: id harus l{p}:<slug>")
    ln = l.get("lines") or []
    if p == 1:
        if l.get("scene") not in k["scenes"]: err(f"Set Dengar {i}: Part 1 butuh scene yang ada")
        if ln: err(f"Set Dengar {i}: Part 1 tidak punya lines")
        return
    if l.get("scene"): err(f"Set Dengar {i}: Part {p} tidak memakai scene")
    if any(x.get("who") not in WHO or len(x.get("text") or "") < 3 for x in ln): err(f"Set Dengar {i}: tiap baris butuh who (Man/Woman/Speaker/Narrator) dan text")
    if any(RX_LISAN.search(x.get("text") or "") for x in ln): err(f"Set Dengar {i}: teks dibacakan TTS; {PESAN_LISAN}")
    who = [x.get("who") for x in ln]
    if p == 3:
        if not 4 <= len(ln) <= 8: err(f"Set Dengar {i}: Part 3 butuh 4 sampai 8 baris (ada {len(ln)})")
        if set(who) != {"Man", "Woman"} or any(a == b for a, b in zip(who, who[1:])): err(f"Set Dengar {i}: Part 3 giliran bicara harus bergantian Man/Woman, ketemu {who}")
    if p == 4 and who != ["Speaker"]: err(f"Set Dengar {i}: Part 4 satu baris Speaker (monolog)")

def cek_konsep(c, k, err):
    i = c.get("id", "?")
    if i in k["concepts"]: err(f"Konsep {i}: id sudah ada (untuk mengubah Konsep lama pakai ubah_konsep)"); return
    k["concepts"][i] = c
    if not re.fullmatch(r"[a-z][a-z0-9_]*", i): err(f"Konsep {i}: id harus huruf kecil, angka, garis bawah")
    for b in ("name", "bab", "tujuan", "ringkas"):
        if not isi(c.get(b)): err(f"Konsep {i}: {b} kosong")
    tj = c.get("tujuan") or ""
    for m in cek_klaim(tj): err(f"Konsep {i}: tujuan {m}")
    if len(tj) < 400: err(f"Konsep {i}: tujuan terlalu pendek (<400); mulai dari contoh yang dibandingkan lalu jelaskan kenapa")
    pre = c.get("prereq") or []
    if not pre: err(f"Konsep {i}: prereq kosong; Konsep baru harus punya Prasyarat")
    for p in pre:
        if p == i or p not in k["concepts"]: err(f"Konsep {i}: prereq '{p}' tidak ada")
    kc = c.get("kunci")
    if not isinstance(kc, list) or not 3 <= len(kc) <= 5 or not all(isi(x) for x in kc): err(f"Konsep {i}: kunci harus 3 sampai 5 kata yang muncul di name atau ringkas")
    else:
        src = f"{c.get('name')} {c.get('ringkas')}".lower()   # kelompok padanan "a / b": tiap padanan harus ada di teks; validator memeriksa ketatnya
        dasar = lambda s: " ".join(re.sub(r"(ies|es|s|ing|ed)$", "", w) for w in re.sub(r"[^a-z0-9]+", " ", s).split())
        miss = [a for x in kc for a in x.split(" / ") if a.lower() not in src and f" {dasar(a.lower())} " not in f" {dasar(src)} "]
        if miss: err(f"Konsep {i}: kunci {miss} tidak muncul di name atau ringkas (aturan validator)")
    ck = c.get("cek") or {}
    op = ck.get("opts")
    if not isi(ck.get("q")): err(f"Konsep {i}: cek.q kosong")
    if not isi(ck.get("hint")): err(f"Konsep {i}: cek.hint kosong")
    if not (isinstance(op, list) and len(op) >= 3 and all(isi(o) for o in op) and type(ck.get("a")) is int and 0 <= ck["a"] < len(op)): err(f"Konsep {i}: cek butuh ≥3 opts dan a indeks valid")
    g = c.get("gram") or {}
    if not (isi(g.get("title")) and isi(g.get("alias"))): err(f"Konsep {i}: gram butuh title dan alias")
    for m in (salah_contoh(c.get("contoh")), salah_istilah(c.get("istilah")), salah_ex(g.get("ex"), "gram.ex")):
        if m: err(f"Konsep {i}: {m}")
    for m in cek_v_konsep(tj, gabung([c.get(b) for b in ("name", "tujuan", "contoh", "ringkas", "istilah")] + [g])): err(f"Konsep {i}: {m}")
    for m in cek_v(gabung([ck.get("q"), op, ck.get("hint")])): err(f"Konsep {i}: cek {m} (layar latihan; harus berdiri sendiri)")

def cek_ubah(u, k, err):
    i = u.get("id", "?")
    if i not in k["concepts"]: err(f"ubah_konsep {i}: Konsep tidak ada"); return
    if i in k["ubah"]: err(f"ubah_konsep {i}: kembar di berkas ini; gabungkan jadi satu entri")
    k["ubah"].add(i)
    lama = k["concepts"][i]
    extra = set(u) - {"id", *UBAH}
    if extra: err(f"ubah_konsep {i}: bidang tidak boleh diubah: {sorted(extra)} (id, prereq, nama, bab, dan soal tidak disentuh)")
    if not set(u) & set(UBAH): err(f"ubah_konsep {i}: tidak ada bidang yang diubah")
    for b in ("tujuan", "ringkas", "hint"):
        if b in u and not isi(u[b]): err(f"ubah_konsep {i}: {b} kosong")
    if "kunci" in u:
        kc = u["kunci"]
        if not isinstance(kc, list) or not 3 <= len(kc) <= 5 or not all(isi(x) for x in kc): err(f"ubah_konsep {i}: kunci harus 3 sampai 5 kata yang muncul di name atau ringkas")
    for m in cek_klaim(u.get("tujuan")): err(f"ubah_konsep {i}: tujuan {m}")
    if "tujuan" in u and len(u["tujuan"]) < 400: err(f"ubah_konsep {i}: tujuan terlalu pendek (<400)")
    if "gram_ex" in u and i not in k["gram"]: err(f"ubah_konsep {i}: Konsep ini tidak punya Entri Grammar, gram_ex tidak bisa dipakai")
    for m in (salah_contoh(u["contoh"]) if "contoh" in u else None, salah_istilah(u["istilah"]) if "istilah" in u else None, salah_ex(u["gram_ex"], "gram_ex") if "gram_ex" in u else None):
        if m: err(f"ubah_konsep {i}: {m}")
    for m in cek_v(u.get("hint") or ""): err(f"ubah_konsep {i}: hint {m} (hint tampil di layar latihan; harus berdiri sendiri)")
    tj = u.get("tujuan", lama["tujuan"])
    teks = gabung([u.get(b) for b in ("contoh", "ringkas", "gram_ex", "istilah")])
    if set(u) & {"tujuan", "ringkas", "contoh"}: teks += "\n" + tj
    langgar = cek_v_konsep(tj, teks)
    for m in langgar: err(f"ubah_konsep {i}: {m}")
    if langgar and "tujuan" not in u:
        sebab = "tujuan lama Konsep ini melanggar aturan V" if cek_v_konsep(tj, tj) else "tujuan lama Konsep ini tidak menjelaskan nomor V yang kamu pakai"
        err(f"ubah_konsep {i}: {sebab}, jadi `tujuan` harus ikut ditulis ulang di entri ini walaupun kamu hanya mengubah {', '.join(sorted(set(u) & set(UBAH)))}; pelanggaran di atas bisa berasal dari tujuan lama")
    if "ringkas" in u:
        src = (lama["name"] + " " + u["ringkas"]).lower()
        dasar = lambda t: " ".join(re.sub(r"(ies|es|s|ing|ed)$", "", w) for w in re.sub(r"[^a-z0-9]+", " ", t).split())
        # sama seperti validator: tiap padanan "a / b" harus ada di name atau ringkas; tanda baca dan akhiran diabaikan
        miss = [x.strip() for k in u.get("kunci", lama.get("kunci", [])) for x in k.split(" / ") if x.strip().lower() not in src and f" {dasar(x.strip().lower())} " not in f" {dasar(src)} "]
        if miss: err(f"ubah_konsep {i}: ringkas harus memuat kata kunci {miss} (aturan validator)")

def cek_dict(e, k, err):
    w = e.get("w", "?")
    asing = sorted(set(e) - KATA)
    if asing: err(f"Entri Kata {w}: kunci tidak dikenal: {asing}; yang dikenal: {', '.join(sorted(KATA))}")
    for b in ("w", "ipa", "id", "group", "use", "diff"):
        if not isi(e.get(b)): err(f"Entri Kata {w}: {b} kosong")
    if e.get("cls") not in KELAS_KATA: err(f"Entri Kata {w}: cls {e.get('cls')!r} bukan Kelas Kata; isi salah satu: {', '.join(KELAS_KATA)}")
    m = salah_ex(e.get("ex"), "ex")
    if m: err(f"Entri Kata {w}: {m}")
    kc = (str(w).lower(), e.get("group"))
    if kc in k["dict"]: err(f"Entri Kata {w}: sudah ada (di paket atau kembar di berkas ini)")
    k["dict"].add(kc)
    if e.get("group") and e["group"] not in k["groups"]: err(f"Entri Kata {w}: group '{e['group']}' belum ada di Kelompok Pembeda")
    if e.get("concept") is not None and e["concept"] not in k["concepts"]: err(f"Entri Kata {w}: concept '{e['concept']}' bukan Konsep yang ada (isi id Konsep atau null)")
    for m in cek_v(gabung([e.get(b) for b in ("id", "use", "diff", "ex")])): err(f"Entri Kata {w}: {m}")

def cek_credit(c, k, err):
    n = c.get("name", "?")
    if set(c) != {"name", "license", "url"} or not all(isi(v) for v in c.values()): err(f"credits {n}: butuh tepat name, license, url (semua terisi)"); return
    if not re.match(r"https?://\S+$", c["url"]): err(f"credits {n}: url harus http(s)://...")
    if not RX_IZIN.fullmatch(" ".join(c["license"].split())): err(f"credits {n}: lisensi '{c['license']}' di luar daftar izin (CC0, domain publik, CC BY, CC BY-SA, dua terakhir dengan versinya, mis. 'CC BY 4.0'); perlakukan sebagai tidak berlisensi dan jangan dipakai (lisensi.md)")
    u = RX_URL_CC.search(c["url"])
    if u and u.group(1).lower() not in ("by", "by-sa"): err(f"credits {n}: url menunjuk lisensi {u.group(1)}, di luar daftar izin (lisensi.md)")
    if n.strip().lower() in k["credits"]: err(f"credits {n}: sudah tercatat (di paket atau kembar di berkas ini)")
    k["credits"].add(n.strip().lower())

def soal_aktif(jenis, i, k, err):
    """Soal bank yang boleh diubah lewat entri `jenis` (ubah_soal, ubah_tag), atau None sesudah melapor."""
    if i in k[jenis]: err(f"{jenis} {i}: kembar di berkas ini; gabungkan jadi satu entri")
    k[jenis].add(i)
    q = k["bank"].get(i)
    if q is None:
        t = next((t["id"] for t in k["templates"] for r in t.get("rows", []) if isi_templat(t.get("idPattern"), r) == i), None)
        err(f"{jenis} {i}: Soal ini dari Templat {t}, bukan dari bank; Templat di luar skill, berhenti dan laporkan" if t else f"{jenis} {i}: Soal tidak ada di bank"); return None
    if pensiun_kah(q): err(f"{jenis} {i}: Soal sudah pensiun"); return None
    return q

def cek_ubah_soal(u, k, err):
    i = u["id"]
    q = soal_aktif("ubah_soal", i, k, err)
    if q is None: return
    asing = sorted(set(u) - {"id", *UBAH_SOAL})
    if asing: err(f"ubah_soal {i}: bidang tidak boleh diubah: {asing}; hanya {', '.join(UBAH_SOAL)} (bila soalnya sendiri salah, pensiunkan dan buat Soal baru; bila Konsepnya salah, pakai ubah_tag)"); return
    if not set(u) & set(UBAH_SOAL): err(f"ubah_soal {i}: tidak ada bidang yang diubah"); return
    kosong = [b for b in UBAH_SOAL if b in u and not (isinstance(u[b], dict) if b == "whyWrong" else isi(u[b]))]
    if kosong: err(f"ubah_soal {i}: {kosong} kosong atau salah bentuk (why dan context teks, whyWrong objek)"); return
    if "context" in u and (q.get("reading") or q.get("listen")): err(f"ubah_soal {i}: Soal yang merujuk Bacaan atau Set Dengar tidak memakai context"); return
    baru = terapkan_ubah(u, q)
    if baru == q: err(f"ubah_soal {i}: isinya sudah sama dengan paket"); return
    m = periksa_alasan(baru)
    if m: err(f"ubah_soal {i}: {m}" + ("; Soal lama ini sudah melanggar aturan sebelum diubah, jadi bidang yang melanggar harus ikut ditulis ulang di entri ini" if periksa_alasan(q) else ""))

def cek_ubah_tag(u, k, err):
    i = u["id"]
    q = soal_aktif("ubah_tag", i, k, err)
    if q is None: return
    asing = sorted(set(u) - set(UBAH_TAG))
    if asing: err(f"ubah_tag {i}: bidang tidak boleh diubah: {asing}; isinya tepat {', '.join(UBAH_TAG)} (penjelasan diubah lewat ubah_soal)")
    t = u.get("konsep")
    if not isi(t) or t not in k["concepts"]: err(f"ubah_tag {i}: Konsep tujuan {t!r} tidak ada (isi `konsep` dengan id Konsep)")
    elif t == q["concept"]: err(f"ubah_tag {i}: Konsep tujuan sama dengan yang sekarang ({t})")
    if not isi(u.get("alasan")) or len(u["alasan"].strip()) < 15: err(f"ubah_tag {i}: alasan kosong atau terlalu pendek (minimal 15 karakter)")

def cek_pensiun(p, k, err):
    i = p.get("id", "?")
    q = k["bank"].get(i)
    if q is None: err(f"pensiun {i}: Soal tidak ada di bank")
    elif pensiun_kah(q): err(f"pensiun {i}: sudah pensiun")
    for j in ("ubah_soal", "ubah_tag"):
        if i in k[j]: err(f"pensiun {i}: juga ada di {j}; pilih salah satu")
    if i in k["pensiun"]: err(f"pensiun {i}: kembar di berkas ini")
    k["pensiun"].add(i)
    if not isi(p.get("alasan")) or len(p["alasan"].strip()) < 15: err(f"pensiun {i}: alasan kosong atau terlalu pendek")

# Urutan penting: Adegan sebelum Set Dengar, Konsep sebelum ubah_konsep, ubah_tag, dan Entri Kata; pensiun terakhir
PEMERIKSA = (("readings", cek_reading), ("scenes", cek_scene), ("listens", cek_listen), ("concepts", cek_konsep),
             ("ubah_konsep", cek_ubah), ("ubah_soal", cek_ubah_soal), ("ubah_tag", cek_ubah_tag), ("dict", cek_dict), ("credits", cek_credit), ("pensiun", cek_pensiun))

def periksa(new, d):
    errs = []; err = errs.append
    if not isinstance(new, dict): return ["bahan.json harus objek {\"readings\": [...], ...}, bukan daftar; draf Soal diperiksa dengan tambah.py"]
    asing = sorted(set(new) - set(KUNCI))
    if asing: err(f"kunci tidak dikenal: {asing}; yang dikenal: {', '.join(KUNCI)}" + ("; paket vocab (penjelasan istilah, Peran Kata) di luar skill: berhenti dan laporkan" if set(asing) & {"vocab", "explain", "roles"} else ""))
    if not any(new.get(x) for x in KUNCI): err("tidak ada isi yang bisa ditambah")
    k = {"readings": {x["id"] for x in d["readings"]}, "scenes": {x["id"] for x in d["scenes"]}, "listens": {x["id"] for x in d["listens"]},
         "concepts": {x["id"]: x for x in d["concepts"]}, "dict": {(x["w"].lower(), x.get("group")) for x in d["dict"]}, "groups": d["groups"],
         "credits": {x["name"].strip().lower() for x in d["credits"]}, "bank": {x["id"]: x for x in d["bank"]}, "ubah": set(), "ubah_soal": set(), "ubah_tag": set(), "pensiun": set(), "templates": d["templates"],
         "gram": {x["concept"] for x in d["gram"]} | {x.get("id") for x in new.get("concepts") or [] if isinstance(x, dict)}}
    for nama, fn in PEMERIKSA:
        v = new.get(nama, [])
        if not isinstance(v, list): err(f"{nama} harus daftar"); continue
        for n, x in enumerate(v, 1):
            if not isinstance(x, dict): err(f"{nama} butir {n}: harus objek JSON"); continue
            if nama != "dict" and nama != "credits" and not isi(x.get("id")): err(f"{nama} butir {n}: id kosong atau tidak ada"); continue
            try: fn(x, k, err)
            except (AttributeError, KeyError, TypeError, ValueError) as e: err(f"{nama} butir {n}: bentuk butir salah ({type(e).__name__}: {e})")
    return errs

def peringatan_tag(new, d):
    """diff Soal tetap, jadi bisa jatuh di luar pita Konsep tujuannya; peringatan saja. new sudah lolos periksa()."""
    bank, dp = {q["id"]: q for q in d["bank"]}, kedalaman(d["concepts"] + (new.get("concepts") or []))
    return [f"ubah_tag {u['id']}: {m}; diff tidak ikut diubah, jelaskan di PR" for u in new.get("ubah_tag") or [] for m in [pesan_posisi(u["konsep"], bank[u["id"]]["diff"], dp)] if m]

def periksa_stempel(new, path, d):
    """(masalah, jumlah entri berstempel per jenis): tiap entri harus persis sama dengan yang ditinjau."""
    errs, hitung = [], {}
    for kunci, jenis, cara in (("bahan", JENIS_BAHAN, "tinjau.py bandingkan draf.json hasil.json --bahan bahan.json (semua Soal yang merujuknya harus sejalan)"),
                               ("penjelasan", JENIS_PENJELASAN, "tinjau.py penjelasan bahan.json temuan.json")):
        ada = muat_stempel(path, kunci)
        for j, nama in jenis.items():
            for x in new.get(j) or []:
                if sidik_bahan(j, x) in ada: hitung[nama] = hitung.get(nama, 0) + 1
                else: errs.append(f"{nama} {x.get('w') or x.get('id')}: belum tercakup stempel {os.path.basename(berkas_stempel(path))} atau berubah sesudah ditinjau; jalankan {cara}")
    bank, idx = {q["id"]: q for q in d["bank"]}, indeks_bahan(d)
    ada, tolak = muat_stempel(path, "tag", "tag"), muat_stempel(path, "ditolak", "tag")
    for u in new.get("ubah_tag") or []:
        s = sidik_tag(bank[u["id"]], u["konsep"], idx)
        if s in ada and s not in tolak: hitung["ubah_tag"] = hitung.get("ubah_tag", 0) + 1
        else: errs.append(f"ubah_tag {u['id']} -> {u['konsep']}: " + ("pernah ditolak peninjau tag; hapus entri ini atau ganti Konsep tujuannya" if s in tolak else
                          f"belum lolos tinjauan tag ({os.path.basename(berkas_stempel(path, 'tag'))}), atau Konsep tujuan atau isi Soalnya berubah sesudah ditinjau; "
                          "jalankan tinjau.py siapkan-tag bahan.json masuk-tag.json, peninjau baru, lalu tinjau.py tag bahan.json hasil-tag.json"))
    ada, bank = muat_stempel(path, "akurat", "alasan"), terapkan_tag(new, bank)   # peninjau alasan melihat Soal dengan Konsep barunya
    for u in new.get("ubah_soal") or []:
        if sidik(butir_ubah(u, bank), idx) in ada: hitung["ubah_soal (alasan)"] = hitung.get("ubah_soal (alasan)", 0) + 1
        else: errs.append(f"ubah_soal {u['id']}: belum lolos tinjauan alasan ({os.path.basename(berkas_stempel(path, 'alasan'))}), atau Soal atau perubahannya berubah sesudah ditinjau; "
                          "jalankan tinjau.py siapkan-alasan bahan.json masuk-alasan.json, peninjau baru, lalu tinjau.py alasan bahan.json alasan.json")
    return errs, hitung

def terapkan(new, d):
    d["readings"] += new.get("readings", [])
    d["listens"] += [{**l, "scene": l.get("scene"), "lines": l.get("lines") or []} for l in new.get("listens", [])]
    d["scenes"] += new.get("scenes", []); d["dict"] += new.get("dict", []); d["credits"] += new.get("credits", [])
    for c in new.get("concepts", []):
        c = dict(c); ist = c.pop("istilah"); g = c.pop("gram")
        d["concepts"].append(c); d["istilah"][c["id"]] = ist
        d["gram"].append({"concept": c["id"], "title": g["title"], "alias": g["alias"], "ex": g["ex"]})
    for u in new.get("ubah_konsep", []):
        c = next(x for x in d["concepts"] if x["id"] == u["id"])
        if "tujuan" in u: c["tujuan"] = u["tujuan"]
        if "ringkas" in u: c["ringkas"] = u["ringkas"]
        if "kunci" in u: c["kunci"] = u["kunci"]
        if "contoh" in u:
            old = {e["text"]: e.get("ipa", "") for e in c["contoh"]}
            c["contoh"] = [{"text": e["text"], "ipa": e.get("ipa", old.get(e["text"], "")), "note": e["note"]} for e in u["contoh"]]
        if "hint" in u: c["cek"]["hint"] = u["hint"]
        if "istilah" in u: d["istilah"][u["id"]] = u["istilah"]
        if "gram_ex" in u:   # `contoh` tidak menyentuh Entri Grammar: catatannya ditulis untuk layar yang berbeda
            next(x for x in d["gram"] if x["concept"] == u["id"])["ex"] = u["gram_ex"]
    bank = {q["id"]: q for q in d["bank"]}
    for u in new.get("ubah_soal", []):
        bank[u["id"]].update(terapkan_ubah(u, bank[u["id"]]))
        print(f"ubah_soal {u['id']}: {', '.join(b for b in UBAH_SOAL if b in u)} diganti")
    for u in new.get("ubah_tag", []):
        print(f"ubah_tag {u['id']}: {bank[u['id']]['concept']} -> {u['konsep']} ({u['alasan']})")
        bank[u["id"]]["concept"] = u["konsep"]
    for p in new.get("pensiun", []):
        # Engine app hanya membaca status "retired" (PackLoader); retired true saja tidak menyembunyikan Soal.
        bank[p["id"]]["retired"] = True; bank[p["id"]]["status"] = "retired"
        print(f"pensiun {p['id']}: {p['alasan']}")

def main():
    argv = sys.argv[1:]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or any(a.startswith("--") and a != "--tulis" for a in argv): print(__doc__); return 2
    new, d = muat_json(args[0]), muat_json(PACK)
    errs, stempel = periksa(new, d), {}
    for m in peringatan_tag(new, d) if not errs else []: print("peringatan:", m)
    if "--tulis" in argv and not errs: errs, stempel = periksa_stempel(new, args[0], d)
    for e in errs: print("MASALAH", e)
    ringkas = {x: len(new[x]) for x in KUNCI if isinstance(new.get(x), list) and new[x]} if isinstance(new, dict) else {}
    print("lolos" if not errs else "GAGAL", ringkas, f"{len(errs)} masalah")
    if errs: return 1
    if "--tulis" in argv:
        print("stempel tinjauan cocok (salin ke PR):", ", ".join(f"{k} {v}" for k, v in stempel.items()) or "tidak ada entri yang perlu distempel")
        terapkan(new, d)
        with open(PACK, "w") as fh: fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("ditulis ke", PACK)
    return 0

if __name__ == "__main__":
    sys.exit(main())
