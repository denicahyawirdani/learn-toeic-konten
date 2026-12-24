#!/usr/bin/env python3
"""Pembantu peninjau AI: butir untuk peninjau buta (tanpa kunci), pembanding hasilnya, dan stempel tinjauan.

  python3 tools/konten/tinjau.py siapkan draf.json masuk.json [--bahan bahan.json] [--gambar folder-png]
      -> menulis masuk.json berisi butir tanpa answer, why, dan whyWrong. Butir yang merujuk Bacaan atau
         Set Dengar menyertakan teks atau transkripnya (dari paket atau --bahan); Part 1 menyertakan
         jalur PNG Adegan tanpa teks alt (render dulu dengan adegan.py; PNG yang tidak sama dengan kisi Adegannya ditolak).
         `h` adalah tanda isi butir dan bahannya; peninjau menyalinnya ke hasil.
         Berikan HANYA berkas ini ke sub-agent peninjau.
  python3 tools/konten/tinjau.py bandingkan draf.json hasil.json [--bahan bahan.json]
      -> hasil.json dari peninjau: [{"n": 1, "h": "<disalin>", "jawaban": ["..."], "ada_jawaban_lain": false, "catatan": "..."}]
         Mencetak butir yang jawabannya beda dari kunci, yang punya jawaban lain yang masuk akal, atau yang `h`-nya
         tidak cocok (butir atau bahannya berubah sesudah ditinjau), lalu menulis stempel draf.json.tinjau.json berisi
         hash butir yang sejalan BESERTA bahan yang dirujuknya. tambah.py --tulis menolak butir tanpa stempel.
         Untuk tinjauan ulang, hasil.json cukup berisi butir yang berubah; butir lain memakai stempel lama.
         Dengan --bahan: Bacaan, Set Dengar, dan Adegan yang semua Soalnya sejalan dicatat di bahan.json.tinjau.json,
         yang diminta bahan.py --tulis.
  python3 tools/konten/tinjau.py penjelasan bahan.json temuan.json
      -> temuan.json dari peninjau penjelasan: [{"jenis": "...", "kutipan": "...", "masalah": "..."}] atau [].
         Tiap temuan harus sudah ditandai "ditangani": true dengan "tindakan" yang terisi. Bila lolos, menulis hash tiap
         Konsep baru, ubah_konsep, dan Entri Kata ke bahan.json.tinjau.json, yang diminta bahan.py --tulis.
Keluar dengan kode 1 bila ada yang harus dibuang, diperbaiki, atau ditinjau ulang.
"""
import json, os, random, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import JENIS_BAHAN, JENIS_PENJELASAN, bahan_terkait, berkas_stempel, indeks_bahan, isi, muat_json, muat_stempel, sidik, sidik_bahan, sidik_buta

PACK = "packs/core.json"
JENIS_TEMUAN = {"akurasi", "istilah", "bingung", "contoh"}
LIHAT_MIN = 20   # panjang minimal deskripsi gambar sesudah "LIHAT:"

# Peninjau gambar yang mengaku alatnya gagal: jawabannya tebakan, jadi butirnya belum ditinjau.
# Yang dicocokkan hanya kegagalan membuka GAMBAR; "tidak bisa melihat kursi" atau "cannot see a chair" adalah deskripsi yang sah.
_BERKAS = r"(?:gambar|png|berkas|file|adegan)(?:nya)?\b"
_FILE = r"(?:(?:the|this|that|any|provided|attached)\s+)*(?:image|picture|photo|png|file)s?\b"
_BUKA = r"(?:membuka|memuat|mengakses|membaca|melihat|menampilkan)"
_DIBUKA = r"(?:dibuka|terbuka|dimuat|termuat|diakses|dibaca|terbaca|dilihat|terlihat|ditemukan|ada|tersedia)"
_TAK = r"(?:tidak|tak|gagal|belum)\s+(?:(?:bisa|dapat|mampu|berhasil|pernah)\s+)?"
_CANT = r"(?:can't|cannot|can not|could not|couldn't|unable to|failed to|not able to)"
RX_GAGAL = re.compile("|".join((
    rf"\b{_TAK}{_BUKA}\s+(?:(?:isi|berkas|file)\s+)?{_BERKAS}",
    rf"\b{_BERKAS}\s+(?:(?:itu|ini|tersebut|png|\S+\.png)\s+)*{_TAK}{_DIBUKA}\b",
    r"^(?:maaf\W+)?(?:(?:saya|aku)\s+)?(?:tidak|tak|gagal|belum)\s+(?:bisa|dapat|mampu|berhasil|membuka|memuat|mengakses|ditemukan)\b(?!\s+(?:melihat|menemukan)\b)",
    r"\b(?:tidak|tak)\s+(?:punya|memiliki|mendapat|diberi)\s+akses\b|\b(?:tidak|tak)\s+ada\s+akses\s+ke\b",
    r"(?<!tidak ada )(?<!tanpa )(?<!no )\b(?:error|galat)\b",
    rf"\b{_CANT}\s+(?:open|load|access|read|view|see|display|find)\s+(?:it\b|{_FILE})",
    r"^(?:sorry\W+)?(?:i\s+(?:am\s+|was\s+)?)?(?:can't|cannot|can not|could not|couldn't|unable to|failed to)\b(?!\s+(?:see|find)\b)",
    rf"\b{_FILE}\s+(?:(?:could|can|does|did|was|is)\s*(?:not|n't)|cannot|failed|not)\s+(?:be\s+|to\s+)?(?:opened|open|loaded|load|found|displayed|accessed|read|viewed|exist|available)\b",
    r"\bno such file\b|\b(?:permission|access) denied\b|\b(?:no|don't have|do not have) access\b",
    r"(?<!tidak )(?<!tak )(?<!tanpa )(?<!bukan )\b(?:menebak|menerka|tebakan|tebak|guess\w*)\b")), re.I)

def nilai_gambar(cat):
    """Alasan catatan Part 1 bukan bukti bahwa peninjau melihat gambarnya, atau None."""
    m = re.match(r"\s*LIHAT\s*:\s*(.*)", cat, re.S | re.I)
    if not m: return "catatan Part 1 harus diawali 'LIHAT:' lalu deskripsi gambar"
    d = m.group(1).strip()
    if RX_GAGAL.search(d): return "peninjau tidak melihat gambarnya"
    if len(d) < LIHAT_MIN or len(set(re.findall(r"[^\W\d_]+", d.lower()))) < 4: return f"deskripsi sesudah 'LIHAT:' terlalu pendek (minimal {LIHAT_MIN} karakter, 4 kata berbeda)"

def nilai(it, h, tanda, part1):
    """Alasan sebuah butir belum sejalan, atau None bila sejalan."""
    if h.get("h") != tanda: return f"tinjau ulang butir ini: h di hasil {h.get('h')!r} tidak cocok dengan butir saat ini ({tanda}); butir atau bahannya berubah sesudah ditinjau, atau peninjau tidak menyalin h"
    cat = str(h.get("catatan") or "")
    if part1:
        m = nilai_gambar(cat)
        if m: return f"BELUM DITINJAU, {m}. {cat}"
    if type(h.get("ada_jawaban_lain")) is not bool: return f"BELUM DITINJAU, ada_jawaban_lain wajib true atau false (bukan {h.get('ada_jawaban_lain')!r})"
    if h["ada_jawaban_lain"]: return f"ADA JAWABAN LAIN. {cat}"
    j = h.get("jawaban")
    j = [j] if isinstance(j, str) else (j if isinstance(j, list) else [])
    if [str(x).strip() for x in j] != [str(it.get("answer")).strip()]: return f"jawaban peninjau {h.get('jawaban')} beda dari kunci {it.get('answer')!r}. {cat}"

def muat_draf(path):
    draf = muat_json(path)
    if not isinstance(draf, list):
        print("MASALAH berkas ini bukan daftar Soal (mungkin bahan.json); untuk Konsep, ubah_konsep, dan Entri Kata pakai: tinjau.py penjelasan bahan.json temuan.json"); sys.exit(2)
    return draf

def muat_bahan(path):
    b = muat_json(path)
    if not isinstance(b, dict): print("MASALAH bahan.json harus objek {\"readings\": [...], ...}"); sys.exit(1)
    return b

def tulis_stempel(path, isi_stempel):
    p = berkas_stempel(path)
    with open(p, "w") as fh: json.dump(isi_stempel, fh, indent=2); fh.write("\n")
    return p

def masalah_bahan(draf, idx):
    """Pesan untuk butir yang bentuknya rusak atau bahannya tidak ditemukan; dicek sebelum hash dihitung."""
    out = []
    for n, it in enumerate(draf, 1):
        if not isinstance(it, dict) or not isi(it.get("format")) or not isi(it.get("prompt")): out.append(f"butir {n}: butir harus objek dengan format dan prompt"); continue
        try: bahan_terkait(it, idx)
        except (TypeError, ValueError) as e: out.append(f"butir {n}: {e}; bila belum ditulis ke paket, tambahkan --bahan bahan.json")
    return out

def periksa_png(scene, path):
    """Pesan bila PNG belum ada atau bukan render kisi Adegan yang sekarang, atau None."""
    if not os.path.exists(path): return f"PNG {path} tidak ada; render dulu dengan adegan.py lalu beri --gambar <folder>"
    try:
        import adegan
        cocok = adegan.png_cocok(scene, path)
    except ImportError: return "butuh Pillow untuk memeriksa PNG Adegan (pip install Pillow)"
    except (OSError, KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as e: return f"PNG {path} atau kisi {scene.get('id')} tidak bisa dibaca ({e})"
    if not cocok: return f"PNG {path} bukan render kisi {scene['id']} yang sekarang; render ulang dengan adegan.py"

def siapkan(draf, keluar, idx, gambar):
    masuk, errs = [], []
    for n, it in enumerate(draf, 1):
        m = {"n": n, "h": sidik_buta(it, idx), "format": it["format"], "prompt": it["prompt"]}
        if it.get("context"): m["context"] = it["context"]
        if it.get("options"):
            o = list(it["options"])
            if it["format"] != "ERROR": random.Random(n * 7919).shuffle(o)  # kunci tidak boleh selalu di urutan pertama
            m["options"] = o
        if it.get("say"): m["say"] = it["say"]
        for jenis, x in bahan_terkait(it, idx):
            if jenis == "readings": m["judul"], m["bacaan"] = x.get("title"), x.get("text")
            elif jenis == "listens" and x.get("part") != 1: m["transkrip"] = [f"{b.get('who')}: {b.get('text')}" for b in x.get("lines") or []]
            elif jenis == "scenes":
                m["gambar"] = os.path.abspath(os.path.join(gambar or "", x["id"].replace("scene:", "") + ".png"))
                e = periksa_png(x, m["gambar"])
                if e: errs.append(f"butir {n}: {e}")
        masuk.append(m)
    for e in errs: print("MASALAH", e)
    if errs: return 1
    with open(keluar, "w") as fh: json.dump(masuk, fh, ensure_ascii=False, indent=2)
    print(len(masuk), "butir ditulis ke", keluar); return 0

def bandingkan(draf, draf_path, hasil_path, idx, bahan, bahan_path):
    mentah = muat_json(hasil_path)
    try: nomor = [int(h["n"]) for h in mentah]
    except (KeyError, TypeError, ValueError): print("MASALAH hasil.json harus daftar objek yang punya n, h, jawaban, ada_jawaban_lain, catatan"); return 1
    kembar = sorted(n for n, k in Counter(nomor).items() if k > 1)
    if kembar: print(f"MASALAH hasil.json memuat butir yang sama lebih dari sekali: {kembar}"); return 1
    hasil, lama = dict(zip(nomor, mentah)), muat_stempel(draf_path, "sejalan")
    bad, sejalan, lolos, gagal = 0, [], set(), set()
    for n, it in enumerate(draf, 1):
        h, s, terkait = hasil.get(n), sidik(it, idx), bahan_terkait(it, idx)
        part1 = any(j == "listens" and x.get("part") == 1 for j, x in terkait)
        if h is None: m = None if s in lama else "tidak ditinjau"
        else: m = nilai(it, h, sidik_buta(it, idx), part1)
        (gagal if m else lolos).update(sidik_bahan(j, x) for j, x in terkait)
        if m: print(f"butir {n}: {m}"); bad += 1
        else: sejalan.append(s)
    p = tulis_stempel(draf_path, {"sejalan": sejalan})
    print(f"{len(draf)-bad} butir sejalan, {bad} perlu dibuang, diperbaiki, atau ditinjau ulang; stempel: {p}")
    if bahan_path:
        milik = {sidik_bahan(j, x): f"{JENIS_BAHAN[j]} {x['id']}" for j in JENIS_BAHAN for x in bahan.get(j) or []}
        cap = (muat_stempel(bahan_path, "bahan") | lolos) - gagal
        cap &= set(milik)
        p = tulis_stempel(bahan_path, {"bahan": sorted(cap), "penjelasan": sorted(muat_stempel(bahan_path, "penjelasan"))})
        belum = [v for k, v in milik.items() if k not in cap]
        print(f"bahan berstempel {len(cap)} dari {len(milik)}: {p}" + (f"; belum tercakup: {', '.join(belum)}" if belum else ""))
    return 1 if bad else 0

def penjelasan(bahan_path, temuan_path):
    bahan, temuan = muat_bahan(bahan_path), muat_json(temuan_path)
    entri = [(j, x) for j in JENIS_PENJELASAN for x in bahan.get(j) or []]
    if not entri: print("MASALAH bahan.json tidak memuat concepts, ubah_konsep, atau dict; Bacaan, Set Dengar, dan Adegan distempel lewat bandingkan --bahan"); return 1
    if not isinstance(temuan, list): print("MASALAH temuan.json harus daftar [{\"jenis\", \"kutipan\", \"masalah\"}] atau []"); return 1
    errs = []
    for n, t in enumerate(temuan, 1):
        if not isinstance(t, dict) or t.get("jenis") not in JENIS_TEMUAN or not isi(t.get("kutipan")) or not isi(t.get("masalah")):
            errs.append(f"temuan {n}: butuh jenis ({'|'.join(sorted(JENIS_TEMUAN))}), kutipan, dan masalah")
        elif t.get("ditangani") is not True: errs.append(f"temuan {n}: belum ditangani ({t['jenis']}: {t['masalah']})")
        elif not isi(t.get("tindakan")): errs.append(f"temuan {n}: ditangani tanpa 'tindakan'; tulis apa yang diubah atau alasan dipertahankan")
    for e in errs: print("MASALAH", e)
    if errs: print(f"{len(errs)} dari {len(temuan)} temuan belum selesai; stempel tidak ditulis"); return 1
    p = tulis_stempel(bahan_path, {"bahan": sorted(muat_stempel(bahan_path, "bahan")), "penjelasan": sorted({sidik_bahan(j, x) for j, x in entri})})
    print(f"{len(temuan)} temuan ditangani; berstempel:", ", ".join(f"{JENIS_PENJELASAN[j]} {k}" for j, k in Counter(j for j, _ in entri).items()), "->", p)
    return 0

def main():
    argv, op = sys.argv[1:], {}
    for n in ("--bahan", "--gambar"):
        if n in argv:
            i = argv.index(n)
            if i + 1 >= len(argv): print(__doc__); return 2
            op[n] = argv[i + 1]; del argv[i:i + 2]
    boleh = {"siapkan": {"--bahan", "--gambar"}, "bandingkan": {"--bahan"}, "penjelasan": set()}
    if len(argv) != 3 or argv[0] not in boleh or set(op) - boleh[argv[0]]: print(__doc__); return 2
    if argv[0] == "penjelasan": return penjelasan(argv[1], argv[2])
    draf, bahan = muat_draf(argv[1]), muat_bahan(op["--bahan"]) if "--bahan" in op else {}
    try: idx = indeks_bahan(muat_json(PACK), bahan)
    except (AttributeError, KeyError, TypeError): print("MASALAH bahan tidak terbaca; periksa dulu dengan bahan.py"); return 1
    errs = masalah_bahan(draf, idx)
    for e in errs: print("MASALAH", e)
    if errs: return 1
    if argv[0] == "siapkan": return siapkan(draf, argv[2], idx, op.get("--gambar"))
    return bandingkan(draf, argv[1], argv[2], idx, bahan, op.get("--bahan"))

if __name__ == "__main__":
    sys.exit(main())
