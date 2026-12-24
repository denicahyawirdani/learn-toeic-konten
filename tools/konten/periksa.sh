#!/usr/bin/env bash
# Pemeriksaan wajib sebelum commit. Pemakaian: tools/konten/periksa.sh [--audio]
# Validator dijalankan ke semua paket JSON, sama dengan CI. Sisanya (kelengkapan, aturan untuk Konten baru, format) tidak ada di CI.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
tools/content-tool/bin/content-tool validate packs/*.json 2>&1 | grep -v -e JAVA_TOOL -e _JAVA
if [ "${1:-}" = "--audio" ]; then
  tools/content-tool/bin/content-tool audio-check packs/audio.bin packs/core.json 2>&1 | grep -v -e JAVA_TOOL -e _JAVA
fi
gagal=0
python3 tools/konten/lengkap.py || gagal=1
python3 tools/konten/periksa_baru.py || gagal=1
python3 -c "
import json,sys
s=open('packs/core.json').read()
d=json.loads(s)
if s!=json.dumps(d,ensure_ascii=False,indent=2)+'\n': sys.exit('MASALAH core.json harus ditulis dengan json.dumps(ensure_ascii=False, indent=2) + newline')
print('format JSON sesuai aturan')" || gagal=1
exit $gagal
