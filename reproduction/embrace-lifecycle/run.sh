#!/bin/bash
# Embrace lifecycle reruns: #632 (upload cancel vs completion) and #450 / PR #905 (session snapshot before lock).
# Reviewer-written probes, NOT part of the report's original reproduction. Production sources are never modified;
# only a test file is added to each extracted tree (and, for revisions where startSession needs an OTel handler,
# two marker lines in that test file are filled in).
# Usage: run.sh <embrace-apple-sdk git clone> <scratch root (new)>
set -uo pipefail
SRC="$1"; R="$2"; HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$R/logs" "$R/cache"
{ echo "date_utc=$(date -u +%FT%TZ)"; echo "arch=$(uname -m)"; sw_vers | tr '\t' ' '; swift --version 2>&1 | head -2; xcodebuild -version 2>&1 | head -2; } > "$R/logs/environment.txt"
st() { swift test --disable-sandbox --scratch-path "$R/build-$1" --cache-path "$R/cache" "${@:2}"; }

# ---- #632: faulty 84b84629 vs repair 3cb9067d. The PR's own test, 5 runs each, then the concurrent test plain and under TSan.
F632=84b846298a2c949bdc105e71a856a8c3cfdafef6; X632=3cb9067d141156d2fec61881715950f1c64323c5
U=Tests/EmbraceUploadInternalTests; TEST='EmbraceUploadOperationTests/test_completionFiresExactlyOnceWhenCancelledAfterSuccess'
for pair in "faulty:$F632" "fixed:$X632"; do v=${pair%%:*}; rev=${pair##*:}; T="$R/e632-$v"
  rm -rf "${T:?}"; mkdir -p "$T"; git -C "$SRC" archive "$rev" | tar -x -C "$T"
  [ "$v" = faulty ] && git -C "$SRC" show "$X632:$U/EmbraceUploadOperationTests.swift" > "$T/$U/EmbraceUploadOperationTests.swift"
  cp "$HERE/embrace-632/EmbraceUploadOperationConcurrencyTests.swift" "$T/$U/"
  for i in 1 2 3 4 5; do L="$R/logs/e632-$v-pr-test-$i.log"
    ( cd "$T" && st "e632-$v" --filter "$TEST" ) > "$L" 2>&1
    echo "e632 $v PR-test run$i: $(grep -oE "Test Case .*(passed|failed)" "$L" | tail -1 | grep -oE '(passed|failed)$')" | tee -a "$R/logs/summary.txt"; done
  L="$R/logs/e632-$v-concurrent.log"; ( cd "$T" && st "e632-$v" --filter EmbraceUploadOperationConcurrencyTests ) > "$L" 2>&1
  echo "e632 $v concurrent: $(grep REPLAY- "$L" | tr '\n' ' ')" | tee -a "$R/logs/summary.txt"
  L="$R/logs/e632-$v-concurrent-tsan.log"; ( cd "$T" && st "e632-$v-tsan" --sanitize=thread --filter EmbraceUploadOperationConcurrencyTests ) > "$L" 2>&1
  echo "e632 $v concurrent TSan: reports=$(grep -c 'WARNING: ThreadSanitizer' "$L") $(grep REPLAY-RESULT "$L" | tr '\n' ' ')" | tee -a "$R/logs/summary.txt"
done

# ---- #450 / PR #905: probe A (overlapping ends), B (heartbeat vs end), C (overlapping starts), D (orphaned part), 300 iterations each.
P=Tests/EmbraceCoreTests/Session/SessionControllerSnapshotRaceTests.swift
for pair in parent:8774f64d repair450:c46178f8 main-at-probe:40f9fc02faa954a519c94ee8231508aaf7718b94 pr905-base:5d03206cd2e0533bfec3f73d470fce61fd78f429 pr905-head:db260368339208a0dc57d28d5e24412043f2d2f2; do
  v=${pair%%:*}; rev=${pair##*:}; T="$R/e450-$v"
  rm -rf "${T:?}"; mkdir -p "$T"; git -C "$SRC" archive "$rev" | tar -x -C "$T"
  cp "$HERE/embrace-450/SessionControllerSnapshotRaceTests.swift" "$T/$P"
  if grep -q "var otel:" "$T/Sources/EmbraceCore/Session/SessionController.swift"; then
    sed -i '' 's|// OTEL-DECL|let otelMock = MockOTelSignalsHandler()|; s|// OTEL-HOOK|c.otel = otelMock|' "$T/$P"; fi
  # probe D reads stored parts through an API that older revisions lack: drop it there
  grep -q 'func fetchAllSessions' "$T/Sources/EmbraceStorageInternal/Operations/EmbraceStorage+Session.swift" 2>/dev/null || \
    python3 - "$T/$P" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p).read(); a=s.index('    // D: do overlapping starts'); b=s.rindex('}')
open(p,'w').write(s[:a].rstrip('\n')+'\n'+s[b:])
PY
  L="$R/logs/e450-$v.log"; ( cd "$T" && st "e450-$v" --filter SessionControllerSnapshotRaceTests ) > "$L" 2>&1
  echo "e450 $v ($rev): $(grep -E 'REPLAY-450|error:' "$L" | cut -c1-150 | tr '\n' '|')" | tee -a "$R/logs/summary.txt"
done
