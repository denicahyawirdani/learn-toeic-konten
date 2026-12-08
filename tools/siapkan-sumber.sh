#!/usr/bin/env bash
# Catatan langkah yang dijalankan untuk membuat packs/kamus.json (hasilnya sudah ada di repo; jalankan ulang hanya bila sumber diperbarui).
# Butuh: curl, python3 (+ paket pip "ngsl" untuk daftar kata), JDK 17. Semua berkas sumber masuk ke ./sumber-mentah (tidak di-commit).
set -euo pipefail
D=sumber-mentah; mkdir -p $D; cd $D
curl -sLO https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2
curl -sLO https://downloads.tatoeba.org/exports/per_language/ind/ind_sentences.tsv.bz2
curl -sLO https://downloads.tatoeba.org/exports/per_language/ind/ind-eng_links.tsv.bz2
curl -sLO https://github.com/globalwordnet/english-wordnet/releases/download/2024-edition/english-wordnet-2024.xml.gz && gunzip -kf english-wordnet-2024.xml.gz
curl -sL https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict -o cmudict.dict
curl -sL https://raw.githubusercontent.com/globalwordnet/cili/master/ili-map-pwn30.tab -o ili-map-pwn30.tab
curl -sL https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/omw-1.4.zip -o omw.zip && unzip -o -q omw.zip 'omw-1.4/msa/*' && cp omw-1.4/msa/wn-data-ind.tab bahasa.tab   # Wordnet Bahasa (MIT)
# Tatoeba: hanya kalimat Inggris yang punya terjemahan Indonesia
python3 - <<'PY'
import bz2
links=[l.rstrip("\n").split("\t") for l in bz2.open("ind-eng_links.tsv.bz2","rt",encoding="utf-8")]
eng={b for a,b in links}
with open("sentences.tsv","w",encoding="utf-8") as o:
    for l in bz2.open("ind_sentences.tsv.bz2","rt",encoding="utf-8"): o.write(l)
    for l in bz2.open("eng_sentences.tsv.bz2","rt",encoding="utf-8"):
        if l.split("\t",1)[0] in eng: o.write(l)
open("links.tsv","w").write("".join(f"{a}\t{b}\n" for a,b in links))
PY
cd ..
# Daftar kata: ../sources/daftar-kata.tsv (NGSL, dari rangking paket pip "ngsl" 1.41, tanpa kata fungsi umum). Kata yang sering tertukar: sources/tertukar.tsv
JAVA_OPTS="-Xmx6g" tools/content-tool/bin/content-tool dict-build --out review/kandidat.json --wordlist sources/daftar-kata.tsv \
  --oewn $D/english-wordnet-2024.xml --bahasa $D/bahasa.tab --tatoeba-sentences $D/sentences.tsv --tatoeba-links $D/links.tsv \
  --cmudict $D/cmudict.dict --confusables sources/tertukar.tsv --ili $D/ili-map-pwn30.tab
# Tinjauan: review/keputusan.json, lalu:
tools/content-tool/bin/content-tool review-apply review/kandidat.json review/keputusan.json --out packs/kamus.json
