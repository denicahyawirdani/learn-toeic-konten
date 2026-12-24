"""Aturan bersama untuk tambah.py, bahan.py, dan tinjau.py (satu tempat, supaya semua alat menilai sama)."""
import hashlib, json, os, re, sys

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

def berkas_stempel(path):
    return path + ".tinjau.json"

def muat_stempel(path, kunci):
    """Himpunan hash di bawah `kunci` pada stempel milik berkas `path`; kosong bila stempel belum ada."""
    p = berkas_stempel(path)
    s = muat_json(p) if os.path.exists(p) else {}
    v = s.get(kunci) if isinstance(s, dict) else None
    return set(map(str, v)) if isinstance(v, list) else set()

# ---- Nomor V
_ANGKA_KECIL = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")
# "phrasal verb 2 kata" adalah jumlah, bukan nomor bentuk
_RX_V = re.compile(r"\b(?:v|verb(?![ \t]+\d+[ \t]+(?:kata|huruf|kali|buah|pilihan|contoh)\b))[ \t_-]*([1-9]\d*)", re.I)

def v_baku(teks):
    """Menyeragamkan V 3, V-3, V_3, V₃, dan Verb 3 menjadi V3."""
    return _RX_V.sub(r"V\1", teks.translate(_ANGKA_KECIL))

def v_dipakai(teks):
    """Nomor V yang muncul di teks, dalam penulisan apa pun."""
    return {int(m.group(1)) for m in _RX_V.finditer(v_baku(teks))}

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
