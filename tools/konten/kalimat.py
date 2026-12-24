"""Kalimat Inggris di balik sebuah Soal: pembanding kembar lintas format, dan deteksi kesalahan kata bantu + kata kerja."""
import functools, json, re
from collections import namedtuple
from difflib import SequenceMatcher
from aturan import norm
from peta import RX_KOSONG, isi_kosong

AMBANG = 0.9        # kesamaan urutan kata; satu kata beda di kalimat 10 kata = 0.9
KATA_MIN = 4        # kalimat lebih pendek dari ini terlalu umum untuk dibandingkan
FORMAT = {"MCQ", "TYPE", "REWRITE", "ERROR"}

# kata = kalimat lengkap (kosong diisi kunci); lubang = (awal, akhir) bagian yang salah pada ERROR, yang tidak ikut dibandingkan
Kalimat = namedtuple("Kalimat", "format teks kata lubang")

def _kutipan(t):
    m = re.search(r'["“](.+)["”]', t, re.S)
    return m.group(1) if m else None

def _potong_petunjuk(t):
    """Membuang petunjuk di depan ('Tulis bentuk yang tepat: ') dan keterangan dalam kurung ('(work)')."""
    if ": " in t: t = max(t.split(": "), key=lambda b: (bool(RX_KOSONG.search(b)), len(b)))
    return re.sub(r"\s*\([^()]*\)", "", t)

@functools.lru_cache(maxsize=None)
def _kalimat(f, prompt, jawab):
    lubang = None
    if f == "REWRITE": t = jawab
    elif f == "ERROR":
        t = _kutipan(prompt)
        if t is None:   # Templat: "Choose the part that contains an error: The clerk / finished to print / the invoices."
            t = re.sub(r"\s+[/|]\s+", " ", prompt.split(": ", 1)[-1])
        kata, salah = norm(t).split(), norm(jawab).split()
        i = next((i for i in range(len(kata)) if salah and kata[i:i + len(salah)] == salah), None)
        if i is None: return None
        lubang = (i, i + len(salah))
    else:
        if not RX_KOSONG.search(prompt): return None
        kutip = [k for k in re.findall(r'["“]([^"“”]+)["”]', prompt) if RX_KOSONG.search(k)]
        t = isi_kosong(kutip[0] if kutip else _potong_petunjuk(prompt), jawab)
    kata = norm(t).split()
    return Kalimat(f, t.strip(), kata, lubang) if len(kata) >= KATA_MIN else None

def kalimat_soal(q):
    """Kalimat satu Soal (bentuk draf atau bank), atau None bila formatnya tidak berisi satu kalimat lengkap."""
    if q["format"] not in FORMAT or q.get("reading") or q.get("listen"): return None
    return _kalimat(q["format"], q["prompt"], q["answer"] if "answer" in q else q["answers"][0])

def _cocok_lubang(e, x):
    """ERROR e sama dengan kalimat x di luar bagian yang salah (yang diperbaiki boleh sampai 2 kata lebih panjang atau pendek)."""
    a, b = e.lubang
    depan, belakang = e.kata[:a], e.kata[b:]
    isi_ = len(x.kata) - len(depan) - len(belakang)
    return len(depan) + len(belakang) >= max(3, 2 * (b - a)) and abs(isi_ - (b - a)) <= 2 and isi_ >= 0 \
        and x.kata[:len(depan)] == depan and (not belakang or x.kata[-len(belakang):] == belakang)

def mirip(a, b):
    """True bila dua kalimat dari FORMAT BERBEDA sebenarnya kalimat yang sama. Format sama diperiksa kunci_kembar di tambah.py."""
    if a.format == b.format: return False
    if a.kata == b.kata: return True
    if (a.lubang and _cocok_lubang(a, b)) or (b.lubang and _cocok_lubang(b, a)): return True
    n, m = len(a.kata), len(b.kata)
    if 2 * min(n, m) < AMBANG * (n + m): return False
    s = SequenceMatcher(None, a.kata, b.kata, autojunk=False)
    return s.quick_ratio() >= AMBANG and s.ratio() >= AMBANG

# ---- ERROR: kata bantu do/does/did + kata kerja yang sudah berubah bentuk
_NEGATIF = {"don't", "doesn't", "didn't"}
_POSITIF = {"do", "does", "did"}
_SELIPAN = {"not", "only", "always", "usually", "often", "ever", "even", "really", "still", "also", "just", "never"}
_BATAS = {"that", "who", "which", "whom", "whose", "if", "when", "because", "and", "but", "or", "while", "where", "what", "how", "why", "whether", "before", "after", "to"}
_PENENTU = {"a", "an", "the", "my", "your", "his", "her", "its", "our", "their", "this", "that", "these", "those", "some", "any", "no", "every", "each", "all", "many", "more", "of", "in", "on", "at", "for", "with", "by", "from", "about"}

@functools.lru_cache(maxsize=None)
def _kata_kerja():
    """(bentuk dasar, bentuk berubah) dari packs/bentuk.json dan kata kerja di packs/kamus.json."""
    dasar, ubah = set(), set()
    for e in json.load(open("packs/bentuk.json"))["forms"]:
        if e["cls"] != "verb": continue
        b = e["w"].lower(); dasar.add(b)
        ubah |= {w for f in e["forms"] if f["key"] in ("third", "past", "pastpart") for w in f["form"].lower().replace("/", " ").split() if w != b}
    dasar |= {e["w"].lower() for e in json.load(open("packs/kamus.json"))["dict"] if e.get("cls") == "verb"}
    return dasar, ubah - dasar

def _berubah(k, yakin):
    """Kata k adalah kata kerja berbentuk -s, -ed, atau lampau. yakin = posisinya pasti kata kerja, jadi kata tak dikenal pun dinilai dari akhirannya."""
    dasar, ubah = _kata_kerja()
    if k in ubah: return True
    if k in dasar or k.endswith(("ss", "us", "eed", "'s")) or not k.endswith(("s", "ed")): return False
    akar = {k[:-1], k[:-2], k[:-3] + "y", k[:-3]}
    return yakin or bool(akar & dasar)

def interaksi_bantu(kalimat, salah):
    """(kata bantu, kata kerja) bila kalimat memuat do/does/did + kata kerja bentuk -s/-ed/lampau, atau None.
    Sesudah bantu negatif kata kerjanya pasti di situ. Sesudah bantu positif (Does she greets) ada subjek di antaranya,
    jadi hanya dinilai bila bagian yang ditunjuk salah memuat salah satunya."""
    s = set(norm(salah).split())
    for klausa in re.split(r"[.,;:?!]", kalimat):
        k = norm(klausa).split()
        for i, b in enumerate(k):
            negatif = b in _NEGATIF or (b in _POSITIF and k[i + 1:i + 2] == ["not"])
            if not negatif and b not in _POSITIF: continue
            j = i + 1
            if negatif:
                while j < len(k) and (k[j] in _SELIPAN or k[j].endswith("ly")): j += 1
                if j < len(k) and _berubah(k[j], True): return b, k[j]
                continue
            for j in range(i + 1, len(k)):
                if k[j] in _BATAS: break
                if k[j - 1] in _PENENTU or j == i + 1: continue   # kata benda atau kata sifat, bukan kata kerja
                if _berubah(k[j], False) and s & {b, k[j]}: return b, k[j]
    return None
