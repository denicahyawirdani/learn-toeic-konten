"""Bukti tinjauan untuk Konten yang baru atau berubah: stempel DAN hasil peninjau di `review/konten/**`. Dipakai periksa_baru.py.

Yang diminta per jenis (semua berkas berpasangan harus di folder yang sama):
- Soal baru: hash di `*.tinjau.json` (sejalan) dan `*.alasan.json` (akurat), dengan `h` yang lolos di `hasil*.json` dan `alasan*.json`.
  Sama untuk Soal lama yang bidang intinya berubah, yang Bacaan/Set Dengar/Adegannya berubah, atau yang pensiunnya dibatalkan.
- Soal lama yang hanya berubah di why, whyWrong, context (ubah_soal): hash di `*.alasan.json` dengan `h` yang lolos di `alasan*.json`.
- Soal lama yang `concept`-nya berubah (ubah_tag): hash (id, Konsep sekarang, isi tanpa kunci) di `*.tag.json` dengan `h` yang disetujui di
  semua `hasil-tag*.json` folder itu; juga berlaku bila Soalnya pensiun. Perubahan why, whyWrong, atau context bersamanya tetap butuh bukti alasan.
- Konsep dan Entri Kata: teks di paket sama dengan entri `bahan.json` yang distempel, dengan `h` yang beres di `temuan.json`.
- Bacaan, Set Dengar, Adegan: hash di `*.tinjau.json` (bahan), dengan Soal yang merujuknya lolos tinjauan buta di folder itu.
Pensiun dan credits tidak butuh bukti.
BATAS: yang dibuktikan adalah adanya jejak yang cocok dengan isi paket, bukan bahwa jejak itu ditulis peninjau sungguhan.
"""
import glob, itertools, os, random
from aturan import JENIS_BAHAN, UBAH_SOAL, bahan_terkait, indeks_bahan, muat_json, pensiun_kah, sidik, sidik_bahan, sidik_buta, sidik_tag
from tambah import BIDANG
from tinjau import nilai, nilai_tag, salah_temuan

AKAR = "review/konten"
RUJUK = "lihat konten-inti/referensi/peninjau-ai.md"
OLEH_ALAT = {"id", "answers", "retired", "status"}   # ditulis alat, bukan bidang draf
MAKS_ACAK = 7   # di atas ini hanya urutan asli (dari ID) yang dicoba

def jadi_draf(q, lama):
    """Soal bank dikembalikan ke bentuk draf. Bidang warisan (clue, suspect, ...) yang tidak berubah dilewati."""
    it = {k: v for k, v in q.items() if k not in OLEH_ALAT and v is not None and (k in BIDANG or lama.get(k) != v)}
    if q.get("reading") or q.get("listen"): it.pop("part", None)
    it["answer"] = (q.get("answers") or [None])[0]
    return it

def _urutan(q):
    """Urutan options yang mungkin di draf: tambah.py mengacaknya dengan ID sebagai benih, jadi pembalikannya dicoba dulu;
    sisanya dicoba karena nomor_ulang.py bisa mengganti ID sesudah pengacakan."""
    o = q.get("options") or []
    acak = list(range(len(o))); random.Random(q["id"]).shuffle(acak)
    asli = [None] * len(o)
    for i, j in enumerate(acak): asli[j] = o[i]
    yield asli
    if len(o) <= MAKS_ACAK: yield from map(list, itertools.permutations(o))

def kandidat(q, lama={}):
    """Semua bentuk draf yang bisa menghasilkan Soal bank ini (urutan options; `part` boleh ditulis atau tidak)."""
    it = jadi_draf(q, lama)
    tanpa = {k: v for k, v in it.items() if k != "part"}
    bentuk = [tanpa] + ([{**tanpa, "part": q["part"]}] if q.get("part") is not None else [])
    for o in _urutan(q):
        for b in bentuk: yield {**b, "options": o} if o else b

def salah_bentuk(it, q):
    """Pesan bila butir draf ini tidak bisa dikenali lagi dari Soal bank q (stempelnya kelak tidak akan cocok), atau None."""
    if any(it == k for k in kandidat(q)): return None
    k = jadi_draf(q, {})
    beda = sorted(b for b in set(it) | set(k) if b not in ("options", "part") and (b not in it or b not in k or it[b] != k[b]))
    return f"bidang {beda or ['options', 'part']} kosong atau tidak ikut ditulis ke paket, jadi buktinya tidak bisa dicocokkan; hapus bidang itu dari draf"

def _daftar(folder, pola, kecuali=" "):
    """Semua objek dari berkas daftar yang cocok pola di satu folder, selain yang namanya diawali `kecuali`."""
    return [o for p in sorted(glob.glob(os.path.join(glob.escape(folder), pola))) if ".json." not in os.path.basename(p) and not os.path.basename(p).startswith(kecuali)
            for x in [muat_json(p)] if isinstance(x, list) for o in x if isinstance(o, dict)]

def _per_h(objek):
    out = {}
    for o in objek: out.setdefault(str(o.get("h")), []).append(o)
    return out

class Folder:
    """Stempel dan hasil peninjau di satu folder review."""
    def __init__(self, path):
        self.path = path
        self.stempel = {k: set() for k in ("sejalan", "akurat", "bahan", "penjelasan", "berat", "tag", "ditolak")}
        self.entri = []   # (jenis, entri bahan.json yang distempel lewat tinjauan penjelasan)
        for akhiran, kunci in ((".tinjau.json", ("sejalan", "bahan", "penjelasan", "berat")), (".alasan.json", ("akurat",)), (".tag.json", ("tag", "ditolak"))):
            for p in sorted(glob.glob(os.path.join(glob.escape(path), "*" + akhiran))):
                s = muat_json(p)
                if not isinstance(s, dict): continue
                for k in kunci:
                    if isinstance(s.get(k), list): self.stempel[k] |= set(map(str, s[k]))
                sumber = p[:-len(akhiran)]
                b = muat_json(sumber) if s.get("penjelasan") and os.path.exists(sumber) else None
                if isinstance(b, dict): self.entri += [(j, x) for j in ("concepts", "ubah_konsep") for x in b.get(j) or [] if sidik_bahan(j, x) in self.stempel["penjelasan"]]
        self.hasil, self.alasan, self.temuan = _per_h(_daftar(path, "hasil*.json", "hasil-tag")), _per_h(_daftar(path, "alasan*.json")), _per_h(_daftar(path, "temuan.json"))
        self.hasil_tag = _per_h(_daftar(path, "hasil-tag*.json"))
        self.berat = {str(t.get("h")) for t in _daftar(path, "temuan*.json") if t.get("tingkat") == "berat"} | self.stempel["berat"]

    def salah_buta(self, it, idx):
        h = sidik_buta(it, idx)
        part1 = any(j == "listens" and x.get("part") == 1 for j, x in bahan_terkait(it, idx))
        if h not in self.hasil: return f"tidak ada hasil peninjau dengan h {h} di hasil*.json"
        return next((m for o in self.hasil[h] for m in [nilai(it, o, h, part1)] if m), None)

    def salah_alasan(self, it, idx):
        h = sidik(it, idx)[:16]
        if h not in self.alasan: return f"tidak ada hasil peninjau dengan h {h} di alasan*.json"
        return next((f"akurat bukan true untuk h {h}. {o.get('catatan') or ''}" for o in self.alasan[h] if o.get("akurat") is not True), None)

    def salah_tag(self, konsep, s):
        h = s[:16]
        if s in self.stempel["ditolak"]: return f"h {h} pernah ditolak peninjau tag"
        if h not in self.hasil_tag: return f"tidak ada hasil peninjau dengan h {h} di hasil-tag*.json"
        return next((m for o in self.hasil_tag[h] for m in [nilai_tag(o, konsep)] if m), None)

    def salah_penjelasan(self, jenis, x):
        h = sidik_bahan(jenis, x)[:16]
        if h in self.berat: return f"h {h} punya temuan berat"
        if h not in self.temuan: return f"tidak ada hasil peninjau dengan h {h} di temuan.json"
        return next((f"h {h}: {m}" for t in self.temuan[h] for m in [salah_temuan(t)] if m), None)

def muat_folder(akar=AKAR):
    berkas = [p for a in ("tinjau", "alasan", "tag") for p in glob.glob(f"{akar}/**/*.{a}.json", recursive=True)]
    return [Folder(p) for p in sorted({os.path.dirname(p) for p in berkas})]

class Bukti:
    def __init__(self, folder, idx): self.folder, self.idx = folder, idx

    def cari(self, bentuk, kunci, cek):
        """(folder yang membuktikan, masalah pasangan yang ditemui) untuk bentuk yang hash-nya ada di stempel `kunci`."""
        ok, masalah = [], []
        for it in bentuk:
            s = sidik(it, self.idx)
            for f in self.folder:
                if s in f.stempel[kunci]:
                    m = getattr(f, cek)(it, self.idx)
                    if m: masalah.append(f"berstempel di {f.path}, tetapi {m}")
                    else: ok.append(f)
            if ok: break
        return ok, masalah

    def tag(self, q):
        """(terbukti, masalah pasangan): Konsep Soal ini yang sekarang disetujui peninjau tag."""
        s = sidik_tag(q, q["concept"], self.idx)
        masalah = {f.path: f.salah_tag(q["concept"], s) for f in self.folder if s in f.stempel["tag"]}
        return None in masalah.values(), [f"berstempel di {p}, tetapi {m}" for p, m in masalah.items() if m]

    def soal(self, q, lama, penuh, konsep=()):
        """(masalah, folder tinjauan buta) satu Soal bank. penuh: butuh tinjauan buta dan alasan, bukan alasan saja.
        konsep: Konsep lain yang boleh tercatat di stempelnya, hanya untuk Soal yang pindah Konsep dengan bukti tag."""
        versi = [q] + [{**q, "concept": c} for c in konsep if c != q["concept"]]
        bank = [{k: v for k, v in x.items() if k not in ("retired", "status")} for x in versi]   # bentuk ubah_soal (aturan.butir_ubah)
        for b in bank:
            if len(b.get("answers") or []) == 1: b["answer"] = b.pop("answers")[0]
        ubah, m_ubah = self.cari(bank, "akurat", "salah_alasan")
        if not penuh: return ([] if ubah else [self.pesan("alasan", m_ubah)]), []
        draf = [it for x in versi for it in kandidat(x, lama)]
        buta, m_buta = self.cari(draf, "sejalan", "salah_buta")
        alasan, m_alasan = self.cari(draf, "akurat", "salah_alasan")
        if ubah and not buta:
            # Soal yang baru di branch ini lalu diperbaiki lewat ubah_soal: hash lengkapnya berubah, `h` buta (tanpa kunci dan alasan) tetap
            buta = [f for f in self.folder if f.stempel["sejalan"] and any(f.salah_buta(it, self.idx) is None for it in draf)]
        return [self.pesan(n, m) for n, ok, m in (("buta", buta, m_buta), ("alasan", alasan or ubah, m_alasan + m_ubah)) if not ok], buta

    @staticmethod
    def pesan(jenis, masalah):
        return f"tanpa bukti tinjauan {jenis}: " + ("; ".join(dict.fromkeys(masalah)) or f"tidak ada stempel di {AKAR}/** yang cocok dengan isinya sekarang (belum ditinjau, atau berubah sesudah ditinjau)") + f"; {RUJUK}"

    def entri_sah(self, jenis, i):
        """(entri berstempel yang jejaknya lengkap, masalah pasangan) untuk satu id Konsep."""
        ok, masalah = [], []
        for f in self.folder:
            for j, x in f.entri:
                if j != jenis or x.get("id") != i: continue
                m = f.salah_penjelasan(j, x)
                if m: masalah.append(f"berstempel di {f.path}, tetapi {m}")
                else: ok.append(x)
        return ok, masalah

def _datar(c, istilah, gram):
    """Satu Konsep sebagai bidang datar, dengan nama bidang ubah_konsep."""
    cek, gram = c.get("cek") or {}, gram or {}
    return {**{k: v for k, v in c.items() if k not in ("cek", "istilah", "gram")}, "istilah": istilah, "hint": cek.get("hint"), "cek": {k: v for k, v in cek.items() if k != "hint"},
            "gram_ex": gram.get("ex"), "gram": {k: gram.get(k) for k in ("title", "alias")}}

def _sama(b, nilai_paket, x, ipa):
    """Bidang b di paket sama dengan entri ubah_konsep x; ipa yang tidak ditulis di entri diisi bahan.py dari contoh lama."""
    if b not in x: return False
    if b != "contoh": return nilai_paket == x[b]
    return len(nilai_paket or []) == len(x[b]) and all(
        p.get("text") == e.get("text") and p.get("note") == e.get("note") and (p.get("ipa") == e["ipa"] if "ipa" in e else (p["text"], p.get("ipa")) in ipa or not p.get("ipa"))
        for p, e in zip(nilai_paket, x[b]))

def periksa_konsep(d, dasar, bukti):
    from bahan import UBAH
    def semua(p):
        g = {x["concept"]: x for x in p["gram"]}
        return {c["id"]: _datar(c, p["istilah"].get(c["id"]), g.get(c["id"])) for c in p["concepts"]}
    errs, lama = [], semua(dasar)
    for i, c in semua(d).items():
        if c == lama.get(i): continue
        ubah, masalah = bukti.entri_sah("ubah_konsep", i)
        asal = [lama[i]] if i in lama else []
        if not asal:
            entri, m = bukti.entri_sah("concepts", i); masalah += m
            asal = [_datar(x, x.get("istilah"), x.get("gram")) for x in entri]
        ipa = {(e.get("text"), e.get("ipa")) for a in asal + ubah for e in a.get("contoh") or []}
        # bidang di luar UBAH pada Konsep lama sudah ditolak bahan.periksa
        belum = [sorted(b for b in set(c) | set(a) if c.get(b) != a.get(b) and (b in UBAH or i not in lama) and not (b in UBAH and any(_sama(b, c.get(b), x, ipa) for x in ubah))) for a in asal]
        if belum and not min(belum, key=len): continue
        errs.append(f"Konsep {i}{'' if i in lama else ' (baru)'}: " + (f"bidang {', '.join(min(belum, key=len))} " if belum else "") + bukti.pesan("penjelasan", masalah))
    return errs

def periksa(d, dasar, new):
    """Masalah bukti untuk semua yang baru atau berubah di paket d dibanding dasar; new = selisih bahan dari periksa_baru.selisih_bahan."""
    idx = indeks_bahan(d)
    bukti = Bukti(muat_folder(), idx)
    errs, lama = [], {q["id"]: q for q in dasar["bank"]}
    beda = {(j, x["id"]) for j in JENIS_BAHAN for x in new.get(j) or []}
    semua_konsep = [c["id"] for c in d["concepts"]]
    perujuk = {}   # (jenis, id) bahan yang berubah -> folder tempat Soal perujuknya lolos tinjauan buta
    for q in d["bank"]:
        o = lama.get(q["id"])
        pindah = bool(o) and q.get("concept") != o.get("concept")
        if pensiun_kah(q) and not pindah: continue
        try: kena = {(j, x["id"]) for j, x in bahan_terkait(q, idx)} & beda
        except ValueError as e: errs.append(f"Soal {q['id']}: {e}"); continue
        berubah = {k for k in set(q) | set(o or {}) if q.get(k) != (o or {}).get(k)} - {"retired", "status"}
        if o and not pensiun_kah(o) and not kena and not berubah: continue
        sah, m_tag = bukti.tag(q)
        if pindah and not sah: errs.append(f"Soal {q['id']}: concept berubah dari {o.get('concept')} ke {q.get('concept')} " + bukti.pesan("tag", m_tag) + "; pindahkan lewat ubah_tag")
        if pensiun_kah(q) or o and not pensiun_kah(o) and not kena and berubah == {"concept"}: continue
        penuh = not o or pensiun_kah(o) or bool(kena) or bool(berubah - {"concept", *UBAH_SOAL})
        m, buta = bukti.soal(q, o or {}, penuh, semua_konsep if sah else ())   # stempel lain bisa dibuat sebelum Soalnya pindah Konsep
        errs += [f"Soal {q['id']}{'' if o else ' (baru)'}: {x}" for x in m]
        for k in kena: perujuk.setdefault(k, set()).update(f.path for f in buta)
    for j, nama in JENIS_BAHAN.items():
        for x in new.get(j) or []:
            cap = [f.path for f in bukti.folder if sidik_bahan(j, x) in f.stempel["bahan"]]
            if not cap: errs.append(f"{nama} {x['id']}: " + bukti.pesan("bahan", []))
            elif not perujuk.get((j, x["id"]), set()) & set(cap): errs.append(f"{nama} {x['id']}: " + bukti.pesan("bahan", [f"berstempel di {cap[0]}, tetapi tidak ada Soal perujuknya yang terbukti lolos tinjauan buta di folder itu"]))
    errs += periksa_konsep(d, dasar, bukti)
    for x in new.get("dict") or []:
        cap = [f for f in bukti.folder if sidik_bahan("dict", x) in f.stempel["penjelasan"]]
        m = [f.salah_penjelasan("dict", x) for f in cap]
        if not cap or all(m): errs.append(f"Entri Kata {x.get('w')}: " + bukti.pesan("penjelasan", [f"berstempel di {f.path}, tetapi {s}" for f, s in zip(cap, m)]))
    return errs
