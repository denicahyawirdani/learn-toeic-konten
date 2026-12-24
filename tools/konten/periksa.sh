#!/usr/bin/env bash
# Pemeriksaan wajib sebelum commit. Pemakaian: tools/konten/periksa.sh [--audio]
set -euo pipefail
cd "$(dirname "$0")/../.."
tools/content-tool/bin/content-tool validate --kamus packs/kamus.json packs/core.json 2>&1 | grep -v -e JAVA_TOOL -e _JAVA
if [ "${1:-}" = "--audio" ]; then
  tools/content-tool/bin/content-tool audio-check packs/audio.bin packs/core.json 2>&1 | grep -v -e JAVA_TOOL -e _JAVA
fi
python3 tools/konten/lengkap.py
python3 -c "
import json
s=open('packs/core.json').read()
d=json.loads(s)
assert s==json.dumps(d,ensure_ascii=False,indent=2)+'\n','core.json harus ditulis dengan json.dumps(ensure_ascii=False, indent=2) + newline'
print('format JSON sesuai aturan')"
