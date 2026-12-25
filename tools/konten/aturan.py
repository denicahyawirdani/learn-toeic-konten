"""Aturan bersama untuk tambah.py, bahan.py, tinjau.py, dan periksa_baru.py (satu tempat, supaya semua alat menilai sama)."""
import hashlib, json, os, re, sys, unicodedata

VKATA = {1: "pertama", 2: "kedua", 3: "ketiga"}
RX_URUT = re.compile(r"\bbentuk\s+(?:kata\s+kerja\s+|verb\s+)?(pertama|kedua|ketiga)\b", re.I)
RX_LISAN = re.compile(r"[0-9$%&/@#]")   # tidak boleh ada di teks yang dibacakan TTS
PESAN_LISAN = "tulis angka dan simbol dengan kata (mis. eleven forty-five, ten dollars)"

def muat_json(path):
    """Membaca JSON; berkas yang tidak ada atau rusak menjadi pesan MASALAH, bukan traceback."""
    try:
        with open(path) as f: return json.load(f)
    except (OSError, ValueError) as e:
        print(f"MASALAH {path}: tidak bisa dibaca sebagai JSON ({e})"); sys.exit(1)

def isi(x):
    """True bila x string yang tidak kosong."""
    return isinstance(x, str) and bool(x.strip())

def norm(s):
    """Bentuk pembanding kalimat. Apostrof di dalam kata dipertahankan (its beda dari it's); tanda kutip tunggal dibuang."""
    s = re.sub(r"[’‘]", "'", s.lower())
    s = re.sub(r"(?<![a-z0-9])'|'(?![a-z0-9])", " ", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' ]", "", re.sub(r"\s+", " ", s))).strip()

def pensiun_kah(q):
    """Soal bank yang sudah pensiun (app membaca status; retired ikut dihormati)."""
    return bool(q.get("retired")) or q.get("status") == "retired"

RX_KLAIM = re.compile(r"ditinjau\s+(?:oleh\s+)?manusia", re.I)
def cek_klaim(teks):
    """Penanda tinjauan tidak pernah ditulis di teks yang dibaca Pelajar, dan 'ditinjau manusia' hanya dari pengguna."""
    return ["memuat 'ditinjau manusia' (penanda tinjauan hanya di PR, bukan di Konten)"] if RX_KLAIM.search(teks or "") else []

# Kata yang tidak menerangkan apa pun sendirian; alasan yang isinya hanya ini bukan alasan.
_KATA_HAMPA = set("""salah benar betul keliru tepat cocok sesuai bukan tidak tak bisa dapat boleh jawaban jawabannya pilihan pilihannya opsi kunci alasan alasannya
ini itu tersebut karena sebab jadi maka sehingga yang di ke dari pada dalam untuk dengan adalah ialah sini situ sana saja sekali sangat memang jelas pasti kurang lebih
juga dan atau tapi tetapi kalimat kalimatnya konteks konteksnya teks teksnya soal soalnya dipakai digunakan digunakannya dipilih bagian bentuk kata sama hal nya wrong incorrect correct right answer option not the is this""".split())

def alasan_hampa(teks):
    """Pesan bila why/whyWrong berupa pengulangan kata atau tidak menyebut satu pun hal konkret, atau None. Kebenaran alasannya dinilai peninjau alasan."""
    kata = re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", teks.lower())
    if len(set(kata)) < 3: return "alasan terlalu pendek atau hanya mengulang kata (minimal 3 kata berbeda)"
    if re.search(r"\b(\w+)(?:\W+\1\b){2,}", teks.lower()) or len(set(kata)) < len(kata) * 0.4: return "alasan mengulang kata yang sama"
    if not set(kata) - _KATA_HAMPA: return "alasan tidak menyebut hal konkret (hanya 'salah', 'tidak cocok', dan sejenisnya); sebut aturan, arti, atau bagian kalimatnya"

# ---- ubah_soal: mengganti penjelasan Soal lama tanpa menyentuh soalnya
UBAH_SOAL = ("why", "whyWrong", "context")

def terapkan_ubah(u, q):
    """Soal bank q sesudah satu entri ubah_soal diterapkan (salinan)."""
    return {**q, **{b: u[b] for b in UBAH_SOAL if b in u}}

def butir_ubah(u, bank):
    """Butir lengkap HASIL perubahan untuk peninjau alasan dan stempelnya: Soal bank dengan `answer` seperti di draf."""
    q = terapkan_ubah(u, bank[u["id"]])
    if len(q["answers"]) == 1: q["answer"] = q.pop("answers")[0]
    return q

# ---- ubah_tag: memindahkan Soal lama ke Konsep lain tanpa menyentuh isinya
def terapkan_tag(new, bank):
    """Salinan indeks bank {id: Soal} sesudah ubah_tag di bahan.json diterapkan; id yang tidak ada dilewati."""
    return {**bank, **{u["id"]: {**bank[u["id"]], "concept": u["konsep"]} for u in new.get("ubah_tag") or [] if u["id"] in bank}}

# ---- Stempel tinjauan
KUNCI_JAWABAN = ("answer", "why", "whyWrong")   # tidak pernah diperlihatkan ke peninjau buta
JENIS_BAHAN = {"readings": "Bacaan", "listens": "Set Dengar", "scenes": "Adegan"}              # distempel lewat tinjauan Soalnya
JENIS_PENJELASAN = {"concepts": "Konsep baru", "ubah_konsep": "ubah_konsep", "dict": "Entri Kata"}   # distempel lewat tinjauan penjelasan

def _hash(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

def sidik_bahan(jenis, x):
    """Hash satu entri bahan.json; jenis = nama kuncinya (readings, listens, scenes, concepts, ubah_konsep, dict)."""
    if jenis == "listens": x = {**x, "scene": x.get("scene"), "lines": x.get("lines") or []}   # bentuk yang ditulis bahan.py ke paket
    return _hash([jenis, x])

def indeks_bahan(*sumber):
    """{"readings": {id: ...}, "listens": ..., "scenes": ...} dari paket lalu bahan.json; sumber yang belakangan menang."""
    out = {k: {} for k in JENIS_BAHAN}
    for d in sumber:
        for k in out: out[k].update({x["id"]: x for x in d.get(k) or []})
    return out

def bahan_terkait(it, idx):
    """[(jenis, entri)] bahan yang dirujuk satu Soal, termasuk Adegan milik Set Dengar. ValueError bila bahannya tidak ada."""
    out = []
    def ambil(jenis, i):
        if i not in idx[jenis]: raise ValueError(f"{JENIS_BAHAN[jenis]} '{i}' tidak ada di paket atau di --bahan")
        out.append((jenis, idx[jenis][i])); return idx[jenis][i]
    if it.get("reading"): ambil("readings", it["reading"])
    if it.get("listen"):
        l = ambil("listens", it["listen"])
        if l.get("scene"): ambil("scenes", l["scene"])
    return out

def sidik(it, idx):
    """Hash isi satu butir draf BESERTA isi bahan yang dirujuknya; dipakai stempel tinjauan buta."""
    return _hash([it, [sidik_bahan(j, x) for j, x in bahan_terkait(it, idx)]])

def sidik_buta(it, idx):
    """Seperti sidik, tanpa kunci dan dipendekkan: tanda `h` yang disalin peninjau ke hasilnya."""
    return sidik({k: v for k, v in it.items() if k not in KUNCI_JAWABAN}, idx)[:16]

def sidik_alasan(it, idx):
    """Tanda `h` untuk tinjauan alasan: isi LENGKAP (dengan answer, why, whyWrong) beserta bahannya, dipendekkan."""
    return sidik(it, idx)[:16]

def isi_tag(q, idx):
    """Yang dilihat peninjau tag: isi Soal bank tanpa kunci, tanpa tag, dan tanpa id (id memuat nama Konsep asal).
    Teks alt Adegan tidak ikut karena menunjuk kuncinya."""
    out = {k: q[k] for k in ("format", "prompt", "options", "say") if q.get(k)}
    for jenis, x in bahan_terkait(q, idx):
        if jenis == "readings": out["judul"], out["bacaan"] = x.get("title"), x.get("text")
        elif jenis == "listens" and x.get("lines"): out["transkrip"] = [f"{b.get('who')}: {b.get('text')}" for b in x["lines"]]
    return out

def sidik_tag(q, konsep, idx):
    """Hash (id Soal, Konsep tujuan, isi yang dilihat peninjau tag); 16 karakter pertamanya adalah tanda `h`."""
    return _hash(["ubah_tag", q["id"], konsep, isi_tag(q, idx)])

def sidik_entri(jenis, x):
    """Tanda `h` satu entri penjelasan (Konsep baru, ubah_konsep, Entri Kata) untuk peninjau penjelasan."""
    return sidik_bahan(jenis, x)[:16]

def berkas_stempel(path, akhiran="tinjau"):
    """<berkas>.tinjau.json (tinjauan buta, bahan, penjelasan), <berkas>.alasan.json (tinjauan alasan), atau <berkas>.tag.json (tinjauan tag)."""
    return f"{path}.{akhiran}.json"

def muat_stempel(path, kunci, akhiran="tinjau"):
    """Himpunan hash di bawah `kunci` pada stempel milik berkas `path`; kosong bila stempel belum ada."""
    p = berkas_stempel(path, akhiran)
    s = muat_json(p) if os.path.exists(p) else {}
    v = s.get(kunci) if isinstance(s, dict) else None
    return set(map(str, v)) if isinstance(v, list) else set()

# ---- Nomor V
_ROMAWI = {"i": 1, "ii": 2, "iii": 3, "iv": 4}
_ANGKA = r"[1-9]\d*"
# "phrasal verb 2 kata" adalah jumlah, bukan nomor bentuk
_BUKAN_JUMLAH = r"(?![ \t]+\d+[ \t]+(?:kata|huruf|kali|buah|pilihan|contoh)\b)"
# V3, V 3, V-3, V_3, V.3, V(3), Verb 3, Verb form 3, V-III, verb IV. Angka I sendirian hanya sesudah '-' atau di dalam kurung ("the verb I use" dan "v.i." bukan nomor).
_RX_V = re.compile(rf"\b(?:v|verb(?:[ \t]+forms?)?{_BUKAN_JUMLAH})(?:"
                   rf"[ \t_-]*({_ANGKA})|\.({_ANGKA})|(?<=\bv)\.[ \t]+({_ANGKA})"
                   rf"|[ \t]*\([ \t]*({_ANGKA}|(?:iii|ii|iv)\b|(?-i:I)\b)[ \t]*\)"
                   rf"|(?:[ \t_-]+|\.)(iii|ii|iv)\b"
                   rf"|-((?-i:I))\b)", re.I)

def _nomor(m):
    x = next(g for g in m.groups() if g).lower()
    return _ROMAWI.get(x) or int(x)

def v_baku(teks):
    """Menyeragamkan semua penulisan nomor V (V 3, V.3, V(3), V-III, V₃, V３, Verb 3, Verb form 3) menjadi V3."""
    return _RX_V.sub(lambda m: f"V{_nomor(m)}", unicodedata.normalize("NFKC", teks))

def v_dipakai(teks):
    """Nomor V yang muncul di teks, dalam penulisan apa pun."""
    return {_nomor(m) for m in _RX_V.finditer(v_baku(teks))}

def v_dijelaskan(n, teks):
    """'V<n> (', 'V<n>,' atau 'V<n>:' yang 'bentuk <urutan>' PERTAMA sesudahnya (dalam 60 karakter) cocok dengan n.
    Kata urutan tanpa 'bentuk' ('V3, kata ketiga di kalimat ini') bukan penjelasan."""
    benar, teks = False, v_baku(teks)
    for m in re.finditer(rf"\bv{n}\b\s*([(:,])\s*", teks, re.I):
        u = RX_URUT.search(teks, m.end())
        if not u or u.start(1) - m.end() > 60: continue
        if u.group(1).lower() == VKATA[n]: benar = True
        elif m.group(1) == "(" and u.start() == m.end(): return False   # terang-terangan salah: V2 (bentuk ketiga)
    return benar

def cek_v(teks, penjelas=None):
    """Pelanggaran aturan V di teks. Tanpa penjelas, teks harus menjelaskan nomornya sendiri."""
    out, pakai = [], v_dipakai(teks)
    if any(n > 3 for n in pakai): out.append("memakai V4/V5 (dilarang, nomornya tidak seragam; sebut 'bentuk -ing' atau 'bentuk -s/-es')")
    for n in sorted(x for x in pakai if x <= 3):
        if not v_dijelaskan(n, teks if penjelas is None else penjelas):
            out.append(f"menyebut V{n} tanpa penjelasan 'V{n} (bentuk {VKATA[n]} ...)'")
    return out
