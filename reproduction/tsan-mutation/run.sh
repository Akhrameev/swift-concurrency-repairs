#!/bin/bash
# Thread Sanitizer mutation experiment on a copy of Kingfisher's CancellationDownloadTask (base 77173fa0, the #2526 merge).
# Three variants, each driven by two concurrent threads (cancel() vs setTask()) under --sanitize=thread:
#   baseline      : the component as shipped (lock + isCancelled latch)
#   lock-removed  : patches/lock-removed.patch   (NSLock calls removed; a real data race on `task` and `isCancelled`)
#   latch-removed : patches/latch-removed.patch  (lock kept, `isCancelled = true` removed; lost cancellation without a data race)
# Usage: run.sh <Kingfisher git clone> <scratch root (empty or new)> [runs per variant, default 3]
# Keeps SwiftPM scratch/cache paths under the scratch root. Writes raw logs and results.tsv to <scratch>/out.
set -uo pipefail
SRC="$1"; R="$2"; N="${3:-3}"; BASE=77173fa0
HERE="$(cd "$(dirname "$0")" && pwd)"
F=Sources/Networking/ImageDownloader.swift
mkdir -p "$R/out" "$R/swift-cache"
{ echo "date_utc=$(date -u +%FT%TZ)"; echo "arch=$(uname -m)"; sw_vers | tr '\t' ' '; swift --version 2>&1 | head -2; xcodebuild -version 2>&1 | head -2; echo "kingfisher_base=$(git -C "$SRC" rev-parse $BASE)"; } > "$R/out/environment.txt"
: > "$R/out/results.tsv"
for v in baseline lock-removed latch-removed; do
  T="$R/$v"; rm -rf "${T:?}"; mkdir -p "$T"
  git -C "$SRC" archive $BASE | tar -x -C "$T"
  ( cd "$T" && git init -q && git apply "$HERE/patches/package-manifest.patch" )
  [ "$v" != baseline ] && ( cd "$T" && git apply "$HERE/patches/$v.patch" )
  mkdir -p "$T/ResearchRepro" && cp "$HERE/fixture/DefectPath.swift" "$T/ResearchRepro/"
  copyhash=$(shasum -a 256 "$T/$F" | cut -d' ' -f1)
  for i in $(seq 1 "$N"); do
    L="$R/out/$v-$i.log"; s=$(date +%s)
    ( cd "$T" && swift test --disable-sandbox --scratch-path "$R/build-$v" --cache-path "$R/swift-cache" --sanitize=thread --filter DefectPath ) > "$L" 2>&1
    rc=$?; e=$(date +%s)
    tsan=$(grep -c 'WARNING: ThreadSanitizer: data race' "$L")
    lost=$(grep -o 'lostCancellations=[0-9]*/[0-9]*' "$L" | head -1)
    bin=$(find "$R/build-$v" -path '*xctest/Contents/MacOS/*' -type f | head -1)
    inst=$(nm "$bin" 2>/dev/null | grep -c '__tsan')
    printf '%s\trun%s\texit=%s\ttsan_reports=%s\t%s\ttsan_symbols_in_test_binary=%s\tseconds=%s\tcopy_sha256=%s\n' "$v" "$i" "$rc" "$tsan" "$lost" "$inst" "$((e-s))" "$copyhash" | tee -a "$R/out/results.tsv"
  done
done
