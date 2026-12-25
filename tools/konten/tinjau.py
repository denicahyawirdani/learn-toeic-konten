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
         Untuk tinjauan ulang, hasil.json cukup berisi butir yang berubah; butir lain memakai stempel lama. Beri nama baru
         (hasil-2.json, alasan-2.json, ...) dan simpan semua putaran: periksa_baru.py dan CI mencari `h` di hasil*.json dan alasan*.json.
         Bila sesudahnya hanya answer, why, atau whyWrong yang berubah, stempelnya batal tetapi `h` tetap: jalankan bandingkan lagi
         dengan tiap putaran, berurutan dari yang paling lama. Hasil dicocokkan lewat `h`, jadi nomor `n` boleh bergeser karena ada butir yang dibuang.
         Dengan --bahan: Bacaan, Set Dengar, dan Adegan yang semua Soalnya sejalan dicatat di bahan.json.tinjau.json,
         yang diminta bahan.py --tulis.
  python3 tools/konten/tinjau.py siapkan-alasan draf.json masuk-alasan.json [--bahan bahan.json]
      -> menulis butir LENGKAP dengan answer, why, dan whyWrong untuk peninjau kedua yang khusus menilai alasan
         (sub-agent baru, bukan peninjau buta). `h` di sini mencakup kunci dan alasan.
  python3 tools/konten/tinjau.py alasan draf.json alasan.json [--bahan bahan.json]
      -> alasan.json dari peninjau alasan: [{"n": 1, "h": "<disalin>", "akurat": true, "catatan": ""}]
         Butir yang akurat dan `h`-nya cocok distempel di draf.json.alasan.json. Mengubah answer, why, atau whyWrong
         membatalkannya. tambah.py --tulis meminta stempel ini di samping stempel tinjauan buta.
         alasan.json tinjauan ulang cukup berisi butir yang berubah.
         siapkan-alasan dan alasan juga menerima bahan.json yang berisi ubah_soal sebagai ganti draf.json: butirnya adalah
         Soal lengkap dari paket SESUDAH perubahan (n = urutan di ubah_soal), stempelnya bahan.json.alasan.json, yang
         diminta bahan.py --tulis.
         Bila bahan.json juga memuat ubah_tag untuk Soal itu, butirnya sudah memakai Konsep tujuan.
  python3 tools/konten/tinjau.py siapkan-tag bahan.json masuk-tag.json
      -> untuk ubah_tag: {"konsep": [{"id", "nama", "bab", "inti"}], "butir": [{"n", "h", "format", "prompt", ...}]}, tanpa kunci, tanpa id Soal
         (memuat nama Konsep asal), dan tanpa Konsep asal atau tujuan. Berikan HANYA berkas ini ke sub-agent peninjau tag.
  python3 tools/konten/tinjau.py tag bahan.json hasil-tag.json
      -> hasil-tag.json dari peninjau tag: [{"n": 1, "h": "<disalin>", "konsep": "<id Konsep>", "yakin": true, "alasan": "..."}]
         Butir distempel di bahan.json.tag.json hanya bila Konsep pilihan peninjau sama dengan Konsep tujuan dan ia yakin; bahan.py --tulis
         memintanya. Pasangan Soal dan Konsep tujuan yang pernah ditolak diingat di stempel dan tidak lolos lagi lewat peninjau lain:
         hapus entrinya, atau ganti Konsep tujuannya (h baru) lalu tinjau ulang. Putaran berikutnya disimpan sebagai hasil-tag-2.json, dan seterusnya.
  python3 tools/konten/tinjau.py siapkan-penjelasan bahan.json masuk-penjelasan.json
      -> menulis tiap Konsep baru, ubah_konsep, dan Entri Kata beserta `h`-nya untuk peninjau penjelasan.
  python3 tools/konten/tinjau.py penjelasan bahan.json temuan.json
      -> temuan.json dari peninjau penjelasan, minimal satu objek per entri:
         [{"h": "<disalin>", "tingkat": "berat|ringan", "jenis": "akurasi|istilah|bingung|contoh", "kutipan": "...", "masalah": "..."}]
         atau {"h": "<disalin>", "bersih": true} bila entri itu tanpa temuan. Tiap temuan harus ditandai "ditangani": true
         dengan "tindakan" yang terisi. Temuan berat hanya tertutup bila teks entrinya berubah (h baru) dan ditinjau ulang.
         Hanya entri yang `h`-nya ditinjau dan bebas temuan berat yang distempel di bahan.json.tinjau.json, yang diminta
         bahan.py --tulis. temuan.json putaran lama boleh digabung di berkas yang sama; entri yang tidak berubah memakai stempel lama.
Keluar dengan kode 1 bila ada yang harus dibuang, diperbaiki, atau ditinjau ulang.
"""
import json, os, random, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
from aturan import (JENIS_BAHAN, JENIS_PENJELASAN, bahan_terkait, berkas_stempel, butir_ubah, indeks_bahan, isi, isi_tag, muat_json, muat_stempel,
                    sidik, sidik_alasan, sidik_bahan, sidik_buta, sidik_entri, sidik_tag, terapkan_tag)

PACK = "packs/core.json"
JENIS_TEMUAN = {"akurasi", "istilah", "bingung", "contoh"}
TINGKAT = {"berat", "ringan"}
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
        print("MASALAH berkas ini bukan daftar Soal (mungkin bahan.json); untuk Konsep, ubah_konsep, dan Entri Kata pakai: tinjau.py penjelasan bahan.json temuan.json; untuk ubah_soal: tinjau.py siapkan-alasan dan alasan; untuk ubah_tag: tinjau.py siapkan-tag dan tag"); sys.exit(2)
    if not draf: print("MASALAH draf kosong: tidak ada butir yang bisa ditinjau"); sys.exit(1)
    return draf

def periksa_ubah(b, d, *kunci):
    """Berhenti bila entri `kunci` di bahan.json melanggar aturan bahan.py. Konsep baru ikut karena bisa jadi Konsep tujuan ubah_tag."""
    import bahan
    errs = bahan.periksa({k: b[k] for k in (*kunci, "concepts") if b.get(k)}, d)
    for e in errs: print("MASALAH", e)
    if errs: sys.exit(1)

def muat_ubah_soal(path, d):
    """Butir hasil ubah_soal bila berkas ini bahan.json yang memuatnya, atau None. Perubahan yang melanggar aturan tidak dikirim ke peninjau."""
    b = muat_json(path)
    if not isinstance(b, dict) or not b.get("ubah_soal"): return None
    periksa_ubah(b, d, "ubah_soal", "ubah_tag")
    bank = terapkan_tag(b, {q["id"]: q for q in d["bank"]})
    return [butir_ubah(u, bank) for u in b["ubah_soal"]]

def muat_bahan(path):
    b = muat_json(path)
    if not isinstance(b, dict): print("MASALAH bahan.json harus objek {\"readings\": [...], ...}"); sys.exit(1)
    return b

def tulis_stempel(path, akhiran="tinjau", **kunci):
    """Mengganti kunci yang diberi; kunci lain di stempel itu dipertahankan."""
    p = berkas_stempel(path, akhiran)
    lama = muat_json(p) if os.path.exists(p) else {}
    baru = {**(lama if isinstance(lama, dict) else {}), **{k: sorted(v) for k, v in kunci.items()}}
    with open(p, "w") as fh: json.dump(baru, fh, indent=2); fh.write("\n")
    return p

def muat_hasil(path, bentuk):
    """{n: objek} dari keluaran peninjau, atau None (sesudah mencetak MASALAH) bila bentuknya salah atau ada n berulang."""
    mentah = muat_json(path)
    try: nomor = [int(h["n"]) for h in mentah]
    except (KeyError, TypeError, ValueError): print(f"MASALAH {os.path.basename(path)} harus daftar objek yang punya {bentuk}"); return None
    kembar = sorted(n for n, k in Counter(nomor).items() if k > 1)
    if kembar: print(f"MASALAH {os.path.basename(path)} memuat butir yang sama lebih dari sekali: {kembar}"); return None
    return dict(zip(nomor, mentah))

def baris_untuk(hasil, n, tanda, semua):
    """Baris hasil peninjau untuk butir n: semua yang `h`-nya cocok (nomor bergeser bila butir lain dibuang dari draf), selain itu baris bernomor n
    asal bukan milik butir lain. Pemanggil harus meloloskan semua baris, sama seperti bukti.py."""
    cocok = [o for o in hasil.values() if o.get("h") == tanda]
    return cocok or [o for o in [hasil.get(n)] if o is not None and o.get("h") not in semua]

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
    hasil, lama = muat_hasil(hasil_path, "n, h, jawaban, ada_jawaban_lain, catatan"), muat_stempel(draf_path, "sejalan")
    if hasil is None: return 1
    bad, sejalan, lolos, gagal, semua = 0, [], set(), set(), [sidik_buta(it, idx) for it in draf]
    for n, it in enumerate(draf, 1):
        tanda, s, terkait = semua[n - 1], sidik(it, idx), bahan_terkait(it, idx)
        baris = baris_untuk(hasil, n, tanda, semua)
        part1 = any(j == "listens" and x.get("part") == 1 for j, x in terkait)
        if not baris: m = None if s in lama else (f"tidak ada di {os.path.basename(hasil_path)} dan tidak berstempel. Bila hanya answer, why, atau whyWrong yang berubah sejak ditinjau, jalankan bandingkan "
                                                  "dengan tiap putaran berurutan (hasil.json, hasil-2.json, ...); selain itu butir ini belum ditinjau")
        else: m = next((x for h in baris for x in [nilai(it, h, tanda, part1)] if x), None)
        (gagal if m else lolos).update(sidik_bahan(j, x) for j, x in terkait)
        if m: print(f"butir {n}: {m}"); bad += 1
        else: sejalan.append(s)
    p = tulis_stempel(draf_path, sejalan=sejalan)
    print(f"{len(draf)-bad} butir sejalan, {bad} perlu dibuang, diperbaiki, atau ditinjau ulang; stempel: {p}")
    if bahan_path:
        milik = {sidik_bahan(j, x): f"{JENIS_BAHAN[j]} {x['id']}" for j in JENIS_BAHAN for x in bahan.get(j) or []}
        cap = (muat_stempel(bahan_path, "bahan") | lolos) - gagal
        cap &= set(milik)
        p = tulis_stempel(bahan_path, bahan=cap)
        belum = [v for k, v in milik.items() if k not in cap]
        print(f"bahan berstempel {len(cap)} dari {len(milik)}: {p}" + (f"; belum tercakup: {', '.join(belum)}" if belum else ""))
    return 1 if bad else 0

def siapkan_alasan(draf, keluar, idx):
    """Butir lengkap untuk peninjau alasan; `alt` Adegan ikut karena peninjau ini memang melihat kunci."""
    masuk = []
    for n, it in enumerate(draf, 1):
        m = {"n": n, "h": sidik_alasan(it, idx), **{k: v for k, v in it.items() if k not in ("diff", "reading", "listen")}}
        for jenis, x in bahan_terkait(it, idx):
            if jenis == "readings": m["judul"], m["bacaan"] = x.get("title"), x.get("text")
            elif jenis == "listens" and x.get("part") != 1: m["transkrip"] = [f"{b.get('who')}: {b.get('text')}" for b in x.get("lines") or []]
            elif jenis == "scenes": m["isi_gambar"] = x.get("alt")
        masuk.append(m)
    with open(keluar, "w") as fh: json.dump(masuk, fh, ensure_ascii=False, indent=2)
    print(len(masuk), "butir lengkap (dengan kunci) ditulis ke", keluar, "- hanya untuk peninjau ALASAN, jangan diberikan ke peninjau buta"); return 0

def nilai_alasan(h, tanda):
    """Alasan sebuah butir belum lolos tinjauan alasan, atau None."""
    if h.get("h") != tanda: return f"tinjau ulang alasan butir ini: h {h.get('h')!r} tidak cocok dengan butir saat ini ({tanda}); answer, why, whyWrong, atau bagian lain berubah sesudah ditinjau"
    if type(h.get("akurat")) is not bool: return f"BELUM DITINJAU, akurat wajib true atau false (bukan {h.get('akurat')!r})"
    if not h["akurat"]: return f"ALASAN BERMASALAH. {h.get('catatan') or '(tanpa catatan)'}"

def alasan(draf, draf_path, alasan_path, idx):
    hasil, lama = muat_hasil(alasan_path, "n, h, akurat, catatan"), muat_stempel(draf_path, "akurat", "alasan")
    if hasil is None: return 1
    bad, akurat, semua = 0, [], [sidik_alasan(it, idx) for it in draf]
    for n, it in enumerate(draf, 1):
        s, tanda = sidik(it, idx), semua[n - 1]
        baris = baris_untuk(hasil, n, tanda, semua)
        if not baris: m = None if s in lama else "alasannya belum ditinjau"
        else: m = next((x for h in baris for x in [nilai_alasan(h, tanda)] if x), None)
        if m: print(f"butir {n}{' (' + it['id'] + ')' if it.get('id') else ''}: {m}"); bad += 1
        else: akurat.append(s)
    p = tulis_stempel(draf_path, "alasan", akurat=akurat)
    print(f"{len(draf) - bad} butir beralasan akurat, {bad} perlu diperbaiki atau ditinjau ulang; stempel: {p}")
    return 1 if bad else 0

def muat_ubah_tag(path, d):
    """(bahan, [(Soal bank, Konsep tujuan, hash)]) dari ubah_tag di bahan.json."""
    b = muat_bahan(path)
    if not b.get("ubah_tag"): print("MASALAH bahan.json tidak memuat ubah_tag"); sys.exit(1)
    periksa_ubah(b, d, "ubah_tag")
    bank, idx = {q["id"]: q for q in d["bank"]}, indeks_bahan(d)
    return b, [(bank[u["id"]], u["konsep"], sidik_tag(bank[u["id"]], u["konsep"], idx)) for u in b["ubah_tag"]]

def siapkan_tag(path, keluar, d):
    b, entri = muat_ubah_tag(path, d)
    idx = indeks_bahan(d)
    konsep = [{"id": c["id"], "nama": c["name"], "bab": c["bab"], "inti": c["ringkas"]} for c in d["concepts"] + (b.get("concepts") or [])]
    with open(keluar, "w") as fh: json.dump({"konsep": konsep, "butir": [{"n": n, "h": s[:16], **isi_tag(q, idx)} for n, (q, _, s) in enumerate(entri, 1)]}, fh, ensure_ascii=False, indent=2)
    print(len(entri), "butir tanpa tag dan kunci, beserta", len(konsep), "Konsep, ditulis ke", keluar); return 0

def tolakan_tag(h, tujuan):
    """Pesan bila peninjau tag tidak setuju dengan Konsep tujuan, atau None."""
    if h.get("konsep") != tujuan: return f"DITOLAK, peninjau memilih Konsep {h.get('konsep')!r}, bukan {tujuan!r}. {h.get('alasan') or ''}"
    if h.get("yakin") is False: return f"DITOLAK, peninjau ragu Soal ini milik {tujuan!r}. {h.get('alasan') or ''}"

def nilai_tag(h, tujuan):
    """Alasan satu baris hasil peninjau tag tidak membuktikan Konsep tujuan, atau None. Yang belum lengkap bukan penolakan."""
    if type(h.get("yakin")) is not bool: return f"BELUM DITINJAU, yakin wajib true atau false (bukan {h.get('yakin')!r})"
    if not isi(h.get("alasan")): return "BELUM DITINJAU, alasan peninjau kosong"
    return tolakan_tag(h, tujuan)

def tag(path, hasil_path, d):
    b, entri = muat_ubah_tag(path, d)
    hasil, lama, ditolak = muat_hasil(hasil_path, "n, h, konsep, yakin, alasan"), muat_stempel(path, "tag", "tag"), muat_stempel(path, "ditolak", "tag")
    if hasil is None: return 1
    ada = {c["id"] for c in d["concepts"] + (b.get("concepts") or [])}
    bad, lolos, semua = 0, [], [s[:16] for _, _, s in entri]
    for n, (q, tujuan, s) in enumerate(entri, 1):
        m = None
        baris = baris_untuk(hasil, n, s[:16], semua)
        for h in baris:
            if h.get("h") != s[:16]: x = f"tinjau ulang butir ini: h {h.get('h')!r} tidak cocok dengan butir saat ini ({s[:16]}); Konsep tujuan atau isi Soalnya berubah sesudah ditinjau, atau peninjau tidak menyalin h"
            elif h.get("konsep") not in ada: x = f"BELUM DITINJAU, konsep {h.get('konsep')!r} bukan id Konsep di masuk-tag.json"
            else:
                x = nilai_tag(h, tujuan)
                if x and x == tolakan_tag(h, tujuan): ditolak.add(s)
            m = m or x
        if not baris and s not in lama: m = "tag-nya belum ditinjau"
        if not m and s in ditolak: m = "pernah ditolak peninjau tag untuk Konsep tujuan yang sama; hapus entri ini, atau ganti Konsep tujuannya lalu tinjau ulang"
        if m: print(f"butir {n} ({q['id']} -> {tujuan}): {m}"); bad += 1
        else: lolos.append(s)
    p = tulis_stempel(path, "tag", tag=lolos, ditolak=ditolak)
    print(f"{len(entri) - bad} tag disetujui, {bad} ditolak atau perlu ditinjau ulang; stempel: {p}")
    return 1 if bad else 0

def entri_penjelasan(bahan):
    """[(jenis, entri)] yang distempel lewat tinjauan penjelasan."""
    return [(j, x) for j in JENIS_PENJELASAN for x in bahan.get(j) or []]

TANPA_ENTRI = "MASALAH bahan.json tidak memuat concepts, ubah_konsep, atau dict; Bacaan, Set Dengar, dan Adegan distempel lewat bandingkan --bahan"

def siapkan_penjelasan(bahan_path, keluar):
    entri = entri_penjelasan(muat_bahan(bahan_path))
    if not entri: print(TANPA_ENTRI); return 1
    with open(keluar, "w") as fh: json.dump([{"h": sidik_entri(j, x), "jenis_entri": JENIS_PENJELASAN[j], "isi": x} for j, x in entri], fh, ensure_ascii=False, indent=2)
    print(len(entri), "entri ditulis ke", keluar); return 0

def salah_temuan(t):
    """Pesan bila satu objek temuan.json belum lengkap atau belum ditangani, atau None."""
    if not isinstance(t, dict) or not isi(t.get("h")): return "butuh `h` yang disalin dari masuk-penjelasan.json (tinjau.py siapkan-penjelasan)"
    if t.get("bersih") is True: return None if not set(t) & {"tingkat", "masalah"} else "'bersih' tidak bisa bersama temuan"
    if t.get("tingkat") not in TINGKAT: return f"tingkat wajib 'berat' atau 'ringan' (bukan {t.get('tingkat')!r})"
    if t.get("jenis") not in JENIS_TEMUAN or not isi(t.get("kutipan")) or not isi(t.get("masalah")): return f"butuh jenis ({'|'.join(sorted(JENIS_TEMUAN))}), kutipan, dan masalah"
    if t.get("ditangani") is not True: return f"belum ditangani ({t['jenis']}: {t['masalah']})"
    if not isi(t.get("tindakan")): return "ditangani tanpa 'tindakan'; tulis apa yang diubah atau alasan dipertahankan"

def penjelasan(bahan_path, temuan_path):
    entri, temuan = entri_penjelasan(muat_bahan(bahan_path)), muat_json(temuan_path)
    if not entri: print(TANPA_ENTRI); return 1
    if not isinstance(temuan, list): print("MASALAH temuan.json harus daftar [{\"h\", \"tingkat\", \"jenis\", \"kutipan\", \"masalah\"}] atau [{\"h\", \"bersih\": true}]"); return 1
    # Tanda berat diingat di stempel: menghapus temuannya dari temuan.json tidak meloloskan teks yang sama
    berat = muat_stempel(bahan_path, "berat") | {t["h"] for t in temuan if isinstance(t, dict) and isi(t.get("h")) and t.get("tingkat") == "berat"}
    errs = [f"temuan {n}: {m}" for n, t in enumerate(temuan, 1) for m in [salah_temuan(t)] if m]
    beres = not errs   # selama ada temuan yang belum selesai, tidak ada entri yang mendapat stempel baru
    ditinjau, lama, lolos = {t["h"] for t in temuan if isinstance(t, dict) and isi(t.get("h"))}, muat_stempel(bahan_path, "penjelasan"), []
    for j, x in entri:
        h, s, nama = sidik_entri(j, x), sidik_bahan(j, x), f"{JENIS_PENJELASAN[j]} {x.get('w') or x.get('id')}"
        if h in berat: errs.append(f"{nama}: punya temuan berat dan teksnya belum berubah; perbaiki teksnya, lalu tinjau ulang dengan peninjau baru")
        elif h not in ditinjau and s not in lama: errs.append(f"{nama}: belum ditinjau, atau berubah sesudah ditinjau (h saat ini {h}); tinjau ulang entri ini")
        elif beres or s in lama: lolos.append((j, s))
    p = tulis_stempel(bahan_path, penjelasan={s for _, s in lolos}, berat=berat)
    for e in errs: print("MASALAH", e)
    print(f"{sum(1 for t in temuan if not isinstance(t, dict) or t.get('bersih') is not True)} temuan; berstempel {len(lolos)} dari {len(entri)} entri:",
          ", ".join(f"{JENIS_PENJELASAN[j]} {k}" for j, k in Counter(j for j, _ in lolos).items()) or "tidak ada", "->", p)
    return 1 if errs else 0

def main():
    argv, op = sys.argv[1:], {}
    for n in ("--bahan", "--gambar"):
        if n in argv:
            i = argv.index(n)
            if i + 1 >= len(argv): print(__doc__); return 2
            op[n] = argv[i + 1]; del argv[i:i + 2]
    boleh = {"siapkan": {"--bahan", "--gambar"}, "bandingkan": {"--bahan"}, "siapkan-alasan": {"--bahan"}, "alasan": {"--bahan"}, "siapkan-tag": set(), "tag": set(), "siapkan-penjelasan": set(), "penjelasan": set()}
    if len(argv) != 3 or argv[0] not in boleh or set(op) - boleh[argv[0]]: print(__doc__); return 2
    if argv[0] == "siapkan-penjelasan": return siapkan_penjelasan(argv[1], argv[2])
    if argv[0] == "penjelasan": return penjelasan(argv[1], argv[2])
    d = muat_json(PACK)
    if argv[0] == "siapkan-tag": return siapkan_tag(argv[1], argv[2], d)
    if argv[0] == "tag": return tag(argv[1], argv[2], d)
    draf = (muat_ubah_soal(argv[1], d) if argv[0] in ("siapkan-alasan", "alasan") else None) or muat_draf(argv[1])
    bahan = muat_bahan(op["--bahan"]) if "--bahan" in op else {}
    try: idx = indeks_bahan(d, bahan)
    except (AttributeError, KeyError, TypeError): print("MASALAH bahan tidak terbaca; periksa dulu dengan bahan.py"); return 1
    errs = masalah_bahan(draf, idx)
    for e in errs: print("MASALAH", e)
    if errs: return 1
    if argv[0] == "siapkan": return siapkan(draf, argv[2], idx, op.get("--gambar"))
    if argv[0] == "siapkan-alasan": return siapkan_alasan(draf, argv[2], idx)
    if argv[0] == "alasan": return alasan(draf, argv[1], argv[2], idx)
    return bandingkan(draf, argv[1], argv[2], idx, bahan, op.get("--bahan"))

if __name__ == "__main__":
    sys.exit(main())
