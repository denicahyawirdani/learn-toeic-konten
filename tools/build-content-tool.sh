#!/usr/bin/env bash
# Membangun content-tool dari modul engine repo app, tanpa Android SDK.
# Pemakaian: tools/build-content-tool.sh <jalur-checkout-repo-app> [folder-keluaran]
# Hasil: <folder-keluaran>/bin/content-tool (butuh JDK 17 dan Gradle 8.x di PATH).
set -euo pipefail
APP="$(cd "${1:?jalur repo app wajib}" && pwd)"
OUT="${2:-$(pwd)/tools/content-tool}"
[ -f "$APP/engine/build.gradle.kts" ] || { echo "Bukan repo app: $APP/engine tidak ada" >&2; exit 2; }
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
cat > "$W/settings.gradle.kts" <<EOF
pluginManagement { repositories { mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { mavenCentral() } }
rootProject.name = "content-tool-build"
include(":engine")
project(":engine").projectDir = file("$APP/engine")
EOF
cat > "$W/build.gradle.kts" <<'EOF'
plugins { id("org.jetbrains.kotlin.jvm") version "2.1.21" apply false }
EOF
( cd "$W" && gradle --no-daemon -q :engine:installDist )
rm -rf "$OUT"; mkdir -p "$(dirname "$OUT")"
cp -r "$APP/engine/build/install/content-tool" "$OUT"
echo "content-tool siap di $OUT/bin/content-tool"
