"""Aturan bersama untuk tambah.py, bahan.py, dan tinjau.py (satu tempat, supaya semua alat menilai sama)."""
import hashlib, json, re, sys

VKATA = {1: "pertama", 2: "kedua", 3: "ketiga"}
RX_URUT = re.compile(r"\b(pertama|kedua|ketiga)\b", re.I)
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

def sidik(butir):
    """Hash isi satu butir draf; dipakai stempel tinjauan buta."""
    return hashlib.sha256(json.dumps(butir, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

def berkas_stempel(draf_path):
    return draf_path + ".tinjau.json"

def v_dipakai(teks):
    """Nomor V yang muncul di teks (V atau v)."""
    return {int(x) for x in re.findall(r"\bv([1-9])\b", teks, re.I)}

def v_dijelaskan(n, teks):
    """'V<n> (', 'V<n>,' atau 'V<n>:' yang kata urutan PERTAMA sesudahnya (dalam 60 karakter) cocok dengan n."""
    benar = False
    for m in re.finditer(rf"\bv{n}\b\s*([(:,])\s*(bentuk\s+)?", teks, re.I):
        u = RX_URUT.search(teks, m.end())
        if not u or u.start() - m.end() > 60: continue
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
