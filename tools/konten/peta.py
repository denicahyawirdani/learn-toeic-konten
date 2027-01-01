#!/usr/bin/env python3
"""Peta Konten: apa yang sudah ada, apa yang kurang, dan di mana tiap Soal harus diletakkan.
Hanya membaca; tidak mengubah apa pun.

  peta.py                      ringkasan semua Konsep + 10 rekomendasi teratas
  peta.py --rekomendasi N      N rekomendasi teratas (tambah Soal apa, format, kesulitan, ukuran tiket)
  peta.py --konsep ID          rincian satu Konsep: format, kesulitan, subtopik, kontras
  peta.py --kontras            matriks pasangan kata (do/does/did, am/is/are, ...)
  peta.py --kamus [--kelas noun|verb|adjective|adverb|... atau n|v|adj|adv|aux|det] [--n 40]   kata Kamus yang belum terjangkau
Opsi: --pack packs/core.json  --kamus-file packs/kamus.json  --taksonomi tools/konten/taksonomi.json

Posisi (level): kedalaman = rantai prasyarat terpanjang. Pita kesulitan Konsep = 850 + 25*kedalaman
sampai +300 (maks 1550); sebaran sasaran 30% mudah, 45% sedang, 25% sulit di dalam pita itu.
Konsep tidak boleh lebih mudah (median) daripada prasyaratnya.

Urutan rekomendasi = kelas (Konsep <100 Soal, subtopik, kontras, format, kesulitan), lalu Konsep yang lebih dasar,
lalu kekurangan terbanyak. Teks yang dihitung sudah terisi: ____ diganti kunci, {placeholder} Templat diganti nilai baris.
"""
import argparse, itertools, json, os, re, signal, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akar
if __name__ == "__main__": akar.masuk_akar()
signal.signal(signal.SIGPIPE, signal.SIG_DFL)
from collections import Counter, defaultdict
from aturan import pensiun_kah

HERE = os.path.dirname(os.path.abspath(__file__))
UKURAN_TIKET = {"teks": 60, "LISTEN": 25}
TARGET_MIN = 100
KELAS_REKOM = {"konsep": 5, "subtopik": 4, "kontras": 3, "format": 2, "kesulitan": 1}
ALIAS_KELAS = {"adj": "adjective", "adv": "adverb", "n": "noun", "v": "verb", "prep": "preposition", "conj": "conjunction", "pron": "pronoun", "num": "number", "aux": "auxiliary verb", "det": "determiner"}
PEMISAH = " | "  # antarbagian teks (prompt, say, pilihan, kunci), supaya pola tidak cocok melintasi dua bagian

def skor(kelas, dalam, kurang):
    """Kelas selalu menang, lalu kedalaman kecil (dasar) dulu, lalu kekurangan terbanyak."""
    return KELAS_REKOM[kelas] * 10000 - dalam * 100 + min(kurang, 99)

def muat(a):
    d = json.load(open(a.pack))
    tak = json.load(open(a.taksonomi))
    return d, tak

def kedalaman(concepts):
    by = {c["id"]: c for c in concepts}; memo = {}
    def dep(i, stack=()):
        if i in memo: return memo[i]
        if i in stack: return 0
        ps = [p for p in by[i].get("prereq", []) if p in by]
        memo[i] = 0 if not ps else 1 + max(dep(p, stack + (i,)) for p in ps)
        return memo[i]
    return {i: dep(i) for i in by}

def pita(depth):
    lo = 850 + 25 * depth
    return lo, min(lo + 300, 1550)

def pesan_posisi(konsep, diff, dp):
    """Pesan bila diff jauh di luar pita Konsep, atau None; dp dari kedalaman()."""
    if konsep not in dp: return None
    lo, hi = pita(dp[konsep])
    if diff < lo - 100 or diff > hi + 250: return f"{konsep} diff {diff} jauh di luar pita Konsep {lo}-{hi} (kedalaman {dp[konsep]})"

def tier(diff, lo, hi):
    t = (hi - lo) / 3
    return "mudah" if diff < lo + t else ("sedang" if diff < lo + 2 * t else "sulit")

# Fungsi placeholder Templat, sama dengan Inflect di engine app
_U_LUNAK = {"university", "unit", "uniform", "union", "unique", "user", "useful", "usual", "european", "one", "united", "utility"}
_H_BISU = {"hour", "honest", "honor", "honour", "heir"}
def _third(b): return b + "es" if re.search(r"(s|sh|ch|x|z|o)$", b) else (b[:-1] + "ies" if re.search(r"[^aeiou]y$", b) else b + "s")
def _art(w):
    k = w.lower()
    return "an" if k in _H_BISU or (k[:1] in set("aeiou") and k not in _U_LUNAK) else "a"
FUNGSI = {"third": _third, "ing": lambda b: (b[:-1] if b.endswith("e") and not b.endswith("ee") else b) + "ing",
          "yies": lambda b: re.sub(r"y$", "ies", b), "art": _art, "artOther": lambda w: "a" if _art(w) == "an" else "an",
          "lc1": lambda b: b if b == "I" else b[:1].lower() + b[1:]}

def isi_templat(teks, baris):
    """Mengganti {kunci} dan {fungsi(kunci)} dengan nilai baris; placeholder tak dikenal dikosongkan."""
    def ganti(m):
        f, k = m.group(1), m.group(2)
        v = "" if baris.get(k) is None else str(baris[k])
        return FUNGSI.get(f, str)(v) if f else v
    return re.sub(r"\{(?:(\w+)\()?(\w+)\)?\}", ganti, str(teks or ""))

RX_KOSONG = re.compile(r"_{2,}|-{4,}")
def isi_kosong(prompt, jawaban):
    """Mengisi titik kosong (____ atau -------) dengan kunci. Dua kosong: kunci 'an / a'. '(tidak ada artikel)' = kosong."""
    n = len(RX_KOSONG.findall(prompt))
    if not n or not jawaban: return prompt
    bagian = [b.strip() for b in jawaban.split(" / ")] if n > 1 else [jawaban]
    if len(bagian) != n: bagian = [jawaban] * n
    it = iter("" if b.startswith("(") else b for b in bagian)
    return re.sub(r"\s{2,}", " ", RX_KOSONG.sub(lambda m: next(it), prompt)).strip()

def item(c, f, diff, prompt, say, opts, ans, why, bank):
    """t = teks subtopik dan kontras (prompt terisi, say, pilihan, kunci); cov = teks jangkauan Kamus (tanpa pengecoh)."""
    pr = isi_kosong(prompt, ans[0] if ans else "")
    return {"c": c, "f": f, "diff": diff, "t": PEMISAH.join(x for x in [pr, say, *opts, *ans] if x),
            "cov": PEMISAH.join(x for x in [pr, say, *ans, why] if x), "bank": bank}

def ambil_item(d):
    items = []
    for q in d["bank"]:
        if pensiun_kah(q): continue
        items.append(item(q["concept"], q["format"], q["diff"], q.get("prompt") or "", q.get("say") or "", [str(o) for o in q.get("options") or []],
                          [str(a) for a in q.get("answers") or []], str(q.get("why") or ""), True))
    for t in d["templates"]:
        for r in t.get("rows", []):
            if t.get("diff") == "d": df = r.get("d", 1000) + t.get("diffAdd", 0)
            else: df = t["diff"] if isinstance(t.get("diff"), int) else 1000
            isi = lambda x: isi_templat(x, r)
            items.append(item(t["concept"], t["format"], df, isi(t.get("prompt")), isi(t.get("say")), [isi(o) for o in t.get("options") or []],
                              [isi(t.get("answer"))], "", False))
    return items

def toks(s):
    return set(re.findall(r"[a-z]+(?:'[a-z]+)?", s.lower().replace("’", "'")))

def analisis(d, tak):
    cs = d["concepts"]; dp = kedalaman(cs); items = ambil_item(d)
    per = defaultdict(list)
    for it in items: per[it["c"]].append(it)
    return cs, dp, per

def profil_untuk(cid, tak):
    return tak["profil"][tak.get("profil_konsep", {}).get(cid, "grammar")]

def rekom_konsep(c, dp, per, tak, bykons):
    """Daftar (skor, teks) untuk satu Konsep."""
    cid = c["id"]; its = per.get(cid, []); n = len(its); out = []
    lo, hi = pita(dp[cid])
    cat = []
    prereq_kurang = [p for p in c.get("prereq", []) if len(per.get(p, [])) < 60 and p in bykons]
    if prereq_kurang: cat.append("prasyarat belum cukup: " + ", ".join(f"{p} ({len(per.get(p, []))})" for p in prereq_kurang))
    ket = (" [" + "; ".join(cat) + "]") if cat else ""
    if n < TARGET_MIN:
        out.append((skor("konsep", dp[cid], TARGET_MIN - n), f"{cid}: baru {n} Soal, butuh {TARGET_MIN - n} lagi sebelum bisa dirilis" + ket,
                    TARGET_MIN - n, cid, "campuran sesuai profil format"))
    total = max(n, TARGET_MIN); fm = Counter(i["f"] for i in its)
    for f, (smin, smax) in profil_untuk(cid, tak).items():
        butuh = int(smin * total + 0.999) - fm.get(f, 0)
        if butuh > 0: out.append((skor("format", dp[cid], butuh), f"{cid}: format {f} kurang {butuh} (ada {fm.get(f, 0)}, minimal {int(smin * 100)}%)" + ket, butuh, cid, f))
    if n >= 10:
        tr = Counter(tier(i["diff"], lo, hi) for i in its)
        for nm, sh in (("mudah", .30), ("sedang", .45), ("sulit", .25)):
            butuh = int(sh * total * 0.6) - tr.get(nm, 0)
            if butuh > 0: out.append((skor("kesulitan", dp[cid], butuh), f"{cid}: kesulitan {nm} kurang {butuh} (pita {lo}-{hi}, ada {tr.get(nm, 0)})" + ket, butuh, cid, f"diff {nm}"))
    for st in tak["subtopik"].get(cid, []):
        rx = re.compile(st["cocok"], re.I)
        ada = sum(1 for i in its if rx.search(i["t"]))
        if ada < st["target"]:
            out.append((skor("subtopik", dp[cid], st["target"] - ada), f"{cid}: subtopik '{st['nama']}' kurang {st['target'] - ada} (ada {ada}, target {st['target']})" + ket, st["target"] - ada, cid, st["id"]))
    return out

def format_lebih(cid, its, tak):
    """Format yang persentasenya melebihi maksimum profil (hanya dinilai bila Soalnya sudah >= 10)."""
    n = len(its); fm = Counter(i["f"] for i in its)
    if n < 10: return []
    return [f"format {f} {fm[f]}/{n} = {100 * fm[f] / n:.0f}%, melebihi maksimum {round(smax * 100)}%"
            for f, (_, smax) in profil_untuk(cid, tak).items() if fm.get(f, 0) > smax * n]

def prasyarat_transitif(cid, concepts, dp):
    """Semua prasyarat langsung dan tak langsung, dari yang paling dasar."""
    by = {c["id"]: c for c in concepts}; hasil, antre = set(), list(by[cid].get("prereq", []))
    while antre:
        p = antre.pop()
        if p in by and p not in hasil and p != cid: hasil.add(p); antre += by[p].get("prereq", [])
    return sorted(hasil, key=lambda p: (dp[p], p))

def pasangan_kontras(items, grup):
    tok = [(i, toks(i["t"])) for i in items]
    hasil = {}
    for a, b in itertools.combinations(grup["kata"], 2):
        cnt = [i for i, t in tok if a in t and b in t]
        hasil[(a, b)] = (len(cnt), sum(1 for i in cnt if i["f"] == "WHY"), Counter(i["c"] for i in cnt))
    return hasil

def rekom_kontras(items, tak, dp):
    out = []
    for g in tak["kontras"]["grup"]:
        pil = {tuple(p) for p in g.get("pasangan", [])}
        for (a, b), (n, why, bc) in pasangan_kontras(items, g).items():
            if pil and (a, b) not in pil and (b, a) not in pil: continue
            lt = g.get("letak", {}); kons = lt.get("default", "?")
            for w_ in (a, b):
                if w_ in lt.get("jika_kata", {}): kons = lt["jika_kata"][w_]
            butuh_why = -(-g["target"] // 3) - why
            if n >= g["target"] and butuh_why > 0:
                out.append((skor("kontras", dp.get(kons, 0), butuh_why), f"kontras {g['nama']}: {a} vs {b} cukup ({n}) tapi WHY 'kenapa A bukan B' kurang {butuh_why} (ada {why}, minimal sepertiga target) -> letakkan di Konsep {kons}", butuh_why, "kontras", f"{a}|{b}"))
            if n < g["target"]:
                out.append((skor("kontras", dp.get(kons, 0), g["target"] - n), f"kontras {g['nama']}: {a} vs {b} kurang {g['target'] - n} (ada {n}, WHY {why}) -> letakkan di Konsep {kons}", g["target"] - n, "kontras", f"{a}|{b}"))
    return out

def cmd_ringkas(d, tak, n_rek):
    cs, dp, per = analisis(d, tak); by = {c["id"]: c for c in cs}
    print(f"{'Konsep':<17}{'Bab':<26}{'dalam':>5}{'Soal':>6}  {'pita':<10}{'median':>7}  {'MCQ':>4}{'WHY':>4}{'ERR':>4}{'RW':>4}{'TYP':>4}{'LIS':>4}")
    masalah = []
    for c in sorted(cs, key=lambda c: (dp[c["id"]], c["id"])):
        its = per.get(c["id"], []); lo, hi = pita(dp[c["id"]])
        fm = Counter(i["f"] for i in its)
        ds = sorted(i["diff"] for i in its); med = ds[len(ds) // 2] if ds else 0
        print(f"{c['id']:<17}{c['bab'][:25]:<26}{dp[c['id']]:>5}{len(its):>6}  {lo}-{hi:<5}{med:>7}  {fm.get('MCQ',0):>4}{fm.get('WHY',0):>4}{fm.get('ERROR',0):>4}{fm.get('REWRITE',0):>4}{fm.get('TYPE',0):>4}{fm.get('LISTEN',0):>4}")
        if ds and (ds[0] < lo - 100 or ds[-1] > hi + 300): masalah.append(f"{c['id']}: kesulitan {ds[0]}-{ds[-1]} jauh di luar pita {lo}-{hi}")
        for p in c.get("prereq", []):
            pd = sorted(i["diff"] for i in per.get(p, []))
            if ds and pd and ds[len(ds)//2] < pd[len(pd)//2] - 50:
                masalah.append(f"{c['id']}: median {ds[len(ds)//2]} lebih mudah daripada prasyarat {p} ({pd[len(pd)//2]}); cek posisinya")
    lebih = [f"{c['id']}: {m}" for c in cs for m in format_lebih(c["id"], per.get(c["id"], []), tak)]
    if lebih:
        print("\nPERINGATAN format di atas maksimum profil (jangan menambah format ini di Konsep itu; tambah format lain):")
        for m in lebih: print(" -", m)
    if masalah:
        print("\nPERINGATAN posisi (periksa, bukan salah otomatis):")
        for m in masalah: print(" -", m)
    cmd_rekom(d, tak, n_rek, None)

MIN_LATIHAN = 5   # Content.MIN_ITEMS di app: Konsep dengan Soal latihan di bawah ini tampil "Segera hadir"

def latihan_tulis(d):
    """Soal latihan tulisan tangan per Konsep (bank, bukan Templat, bukan LISTEN, bukan Soal Bacaan/Set Dengar).
    Apakah baris Templat ikut dihitung app belum terverifikasi (kode app tidak ada di repo ini); handoff dari sesi app melaporkan
    reported, wordfamily, dan vocab_travel 'kosong' padahal punya Templat, jadi ini batas aman."""
    c = Counter()
    for q in d["bank"]:
        if pensiun_kah(q) or q["format"] == "LISTEN" or q.get("reading") or q.get("listen"): continue
        c[q["concept"]] += 1
    return c

def semua_rekom(d, tak):
    cs, dp, per = analisis(d, tak); by = {c["id"]: c for c in cs}
    out = []
    for c in cs: out += rekom_konsep(c, dp, per, tak, by)
    lt = latihan_tulis(d)
    for c in cs:
        if lt[c["id"]] < MIN_LATIHAN:
            keb = MIN_LATIHAN - lt[c["id"]]
            out.append((skor("konsep", dp[c["id"]], keb), f"{c['id']}: hanya {lt[c['id']]} Soal latihan tulisan tangan; app butuh {MIN_LATIHAN} agar Konsep tampil di Belajar (baris Templat belum tentu dihitung app) -> tulis {keb}+ Soal MCQ/WHY/REWRITE tulisan tangan",
                        keb, c["id"], "tulisan tangan"))
    out += rekom_kontras(ambil_item(d), tak, dp)
    out.sort(key=lambda x: -x[0])
    return out

def cmd_rekom(d, tak, n, cari=None):
    r = semua_rekom(d, tak)
    if cari:
        c_ = cari.lower()
        r = [x for x in r if (c_ in x[4].lower().split("|") if x[3] == "kontras" else (c_ in x[1].lower() or c_ in x[4].lower()))]
    print(f"\nREKOMENDASI ({min(n, len(r))} dari {len(r)} celah; urut: Konsep di bawah 100 dulu, lalu subtopik, kontras, format, kesulitan; Konsep dasar lebih dulu):")
    for k, (s, teks, jml, cid, st) in enumerate(r[:n], 1):
        tiket = "LISTEN" if st == "LISTEN" else "teks"
        print(f"{k:>2}. TAMBAH ~{jml}: {teks}  -> tiket maks {UKURAN_TIKET[tiket]} Soal")
    print("\nCatatan: satu Soal bisa menutup beberapa celah sekaligus; pilih yang paling atas, kerjakan, lalu jalankan peta.py lagi.")

def cmd_konsep(d, tak, cid):
    cs, dp, per = analisis(d, tak)
    c = next((c for c in cs if c["id"] == cid), None)
    if not c: sys.exit(f"Konsep {cid} tidak ada")
    its = per.get(cid, []); lo, hi = pita(dp[cid])
    print(f"{cid} ({c['name']}) bab '{c['bab']}', kedalaman {dp[cid]}, prasyarat {c.get('prereq')}, {len(its)} Soal; pita kesulitan {lo}-{hi}")
    pt = prasyarat_transitif(cid, cs, dp)
    print("Prasyarat transitif (dari yang paling dasar; Soal hanya boleh menuntut ini dan Konsepnya sendiri):", ", ".join(f"{p} ({dp[p]})" for p in pt) or "tidak ada")
    fm = Counter(i["f"] for i in its)
    print("Format:", ", ".join(f"{k} {v}" for k, v in sorted(fm.items())), "| profil minimum:", {k: f"{int(v[0]*100)}%" for k, v in profil_untuk(cid, tak).items() if v[0]})
    for m in format_lebih(cid, its, tak): print("PERINGATAN", m)
    tr = Counter(tier(i["diff"], lo, hi) for i in its); print("Kesulitan:", dict(tr), f"(sasaran 30/45/25 persen)")
    hist = Counter((i["diff"] // 50) * 50 for i in its)
    for k in sorted(hist): print(f"  {k:>5} {'#' * min(hist[k], 60)} {hist[k]}")
    for st in tak["subtopik"].get(cid, []):
        ada = sum(1 for i in its if re.search(st["cocok"], i["t"], re.I))
        print(f"  subtopik {st['id']:<16} {ada:>3}/{st['target']:<3} {'OK' if ada >= st['target'] else 'KURANG'}  {st['nama']}")
    its_all = ambil_item(d)
    for g in tak["kontras"]["grup"]:
        sub = [i for i in its_all if i["c"] == cid]
        kena = [(a, b, v[0]) for (a, b), v in pasangan_kontras(sub, g).items() if v[0]]
        if kena: print(f"  kontras {g['id']}: " + ", ".join(f"{a}/{b} {n}" for a, b, n in kena))

def cmd_kontras(d, tak):
    items = ambil_item(d)
    for g in tak["kontras"]["grup"]:
        print(f"\n{g['nama']} (target {g['target']} per pasangan; angka = Soal yang menaruh kedua kata di prompt terisi/pilihan/kunci, WHY dalam kurung)")
        h = pasangan_kontras(items, g); ks = g["kata"]
        print(" " * 10 + "".join(f"{k:>9}" for k in ks))
        for a in ks:
            row = []
            for b in ks:
                if a == b: row.append(f"{'-':>9}")
                else:
                    n, w, _ = h.get((a, b), h.get((b, a)))
                    row.append(f"{(str(n) + ('(' + str(w) + ')' if w else '')):>9}" + "")
            print(f"{a:>10}" + "".join(row))

def bentuk_kata(w):
    f = {w, w + "s", w + "es", w + "ed", w + "d", w + "ing", w + "er", w + "ly"}
    if w.endswith("y"): f |= {w[:-1] + "ies", w[:-1] + "ied", w[:-1] + "ily"}
    if w.endswith("e"): f |= {w[:-1] + "ing"}
    if len(w) > 2: f |= {w + w[-1] + "ed", w + w[-1] + "ing"}
    return f

def cmd_kamus(a, d, tak):
    k = json.load(open(a.kamus_file))["dict"]
    teks = []
    for it in ambil_item(d): teks.append(it["cov"])  # pengecoh (pilihan salah) tidak dihitung sebagai terjangkau
    for r in d["readings"]: teks.append(r.get("title", "") + " " + r.get("text", ""))
    for l in d["listens"]: teks.append(json.dumps(l.get("lines", []), ensure_ascii=False))
    for c in d["concepts"]: teks.append(json.dumps(c.get("contoh", []), ensure_ascii=False))
    for e in d.get("dict", []): teks.append(json.dumps(e.get("ex", []), ensure_ascii=False))
    T = toks(" ".join(teks))
    pem = set()
    for n, kunci in (("keluarga", None), ("kolokasi", None), ("pembeda", None), ("bentuk", None)):
        p = os.path.join(os.path.dirname(a.kamus_file), n + ".json")
        if os.path.exists(p): pem |= set(re.findall(r'"w": "([a-z\' -]+)"', open(p).read().lower()))
    pem |= {e["w"].lower() for e in d.get("dict", [])}
    tot, cov, belum = Counter(), Counter(), []
    for e in k:
        w = e["w"].lower(); c = e.get("cls") or "(tanpa Kelas Kata)"; tot[c] += 1
        if T & bentuk_kata(w): cov[c] += 1
        else: belum.append((e, c))
    print(f"Kamus: {len(k)} kata; terjangkau (muncul di Soal/Bacaan/Dengar/contoh): {sum(cov.values())} ({100*sum(cov.values())//len(k)}%)")
    for c, n in tot.most_common(8): print(f"  {c:<12}{cov[c]:>5}/{n:<5} ({100*cov[c]//n}%)")
    if a.kelas:
        a.kelas = ALIAS_KELAS.get(a.kelas.lower(), a.kelas.lower())
        if a.kelas not in tot: sys.exit(f"kelas '{a.kelas}' tidak ada di Kamus; pilihan: {', '.join(sorted(tot))} (alias: {', '.join(ALIAS_KELAS)})")
    pil = [x for x in belum if not a.kelas or x[1] == a.kelas]
    def urut(x):
        e, c = x; w = e["w"].lower()
        return (0 if w in pem else 1, 0 if e.get("group") else 1, len(w), w)
    pil.sort(key=urut)
    print(f"\nBELUM TERJANGKAU{' (kelas ' + a.kelas + ')' if a.kelas else ''}: {len(pil)} kata. Urutan saran = kata dalam paket kurasi (keluarga/kolokasi/pembeda/bentuk) dulu, lalu ber-Kelompok Pembeda, lalu yang lebih pendek.")
    print("PERHATIAN: Kamus tidak punya data frekuensi atau tingkat TOEIC, jadi urutan ini hanya heuristik; jangan menyebutnya 'paling sering'.")
    cs, dp, per = analisis(d, tak)
    voc = [(c["id"], len(per.get(c["id"], []))) for c in cs if tak.get("profil_konsep", {}).get(c["id"]) == "kosakata" or c["bab"].lower().startswith("kosakata")]
    print("Konsep kosakata sasaran (jumlah Soal): " + ", ".join(f"{i} ({n}{', <100' if n < TARGET_MIN else ''})" for i, n in sorted(voc, key=lambda x: x[1])))
    print("Satu tiket = satu tema dari daftar ini ke SATU Konsep kosakata; kata yang makna Kamusnya beda dari pemakaian TOEIC ditulis dengan konteks yang memaksa makna Kamus.")
    for e, c in pil[:a.n]:
        print(f"  {e['w']:<18}{c:<10}{'[kurasi] ' if e['w'].lower() in pem else ''}{'[group:' + e['group'] + '] ' if e.get('group') else ''}{e['id'][:50]}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", default="packs/core.json"); ap.add_argument("--kamus-file", default="packs/kamus.json")
    ap.add_argument("--taksonomi", default=os.path.join(HERE, "taksonomi.json"))
    ap.add_argument("--konsep"); ap.add_argument("--kontras", action="store_true"); ap.add_argument("--kamus", action="store_true")
    ap.add_argument("--rekomendasi", type=int); ap.add_argument("--cari", help="saring rekomendasi yang memuat kata ini (mis. does, did, doesn't)"); ap.add_argument("--kelas"); ap.add_argument("--n", type=int, default=40)
    a = ap.parse_args(); d, tak = muat(a)
    if a.konsep: cmd_konsep(d, tak, a.konsep)
    elif a.kontras: cmd_kontras(d, tak)
    elif a.kamus: cmd_kamus(a, d, tak)
    elif a.rekomendasi or a.cari: cmd_rekom(d, tak, a.rekomendasi or 15, a.cari)
    else: cmd_ringkas(d, tak, 10)

if __name__ == "__main__": main()
