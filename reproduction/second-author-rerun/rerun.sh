#!/bin/bash
# Second-author rerun of the v1.0 replays (Nuke #916, Kingfisher #2526, NIO #3453) with the repository's own harness
# (reproduction/install_fixtures.py + reproduction/run_test.py). Production sources are not modified.
# Usage: rerun.sh <Nuke clone> <Kingfisher clone> <NIO clone> <scratch root (new)>
# Set TSAN=1 to run every label with --sanitize=thread (labels get a -tsan suffix, TSan reports and __tsan symbols are counted).
# Each label gets a fresh --shared clone checkout at the pinned revision and a clean build directory.
set -uo pipefail
NUKE="$1"; KF="$2"; NIO="$3"; R="$4"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$R/logs" "$R/cache" "$R/module-cache"
export REPRO_ROOT="$R"
{ echo "date_utc=$(date -u +%FT%TZ)"; echo "arch=$(uname -m)"; sw_vers | tr '\t' ' '; swift --version 2>&1 | head -2; xcodebuild -version 2>&1 | head -2; } > "$R/logs/environment.txt"
run() { # case clone label revision [flags...]
  c="$1"; src="$2"; label="$3"; rev="$4"; shift 4
  rm -rf "${R:?}/${c:?}"; git clone -q --shared "$src" "$R/$c" && git -C "$R/$c" checkout -q "$rev" || { echo "$label: checkout failed"; return; }
  [ "$c" = nio ] && cp "$REPO/reproduction/nio-Package.resolved" "$R/$c/Package.resolved"
  python3 "$REPO/reproduction/install_fixtures.py" --root "$R" --case "$c" > "$R/logs/$label.install.txt" 2>&1
  [ "${TSAN:-0}" = 1 ] && { label="$label-tsan"; set -- "$@" --sanitize=thread; }
  python3 "$REPO/reproduction/run_test.py" "$c" "$label" "$@" > "$R/logs/$label.meta.txt" 2>&1
  L="$R/logs/$label.log"
  bin=$(find "$R/$c/.build" -path '*xctest/Contents/MacOS/*' -type f 2>/dev/null | head -1)
  extra=""; [ "${TSAN:-0}" = 1 ] && extra=" tsan_reports=$(grep -c 'WARNING: ThreadSanitizer' "$L") tsan_symbols_in_test_binary=$(nm "$bin" 2>/dev/null | grep -c __tsan)"
  echo "$label rev=${rev:0:8} meta_exit=$(python3 -c "import json;print(json.load(open('$R/logs/$label.json'))['exit_code'])" 2>/dev/null) issues=$(grep -c 'recorded an issue' "$L") $(grep -E 'Test run with|Executed [0-9]+ tests?, with' "$L" | tail -1 | sed 's/^[[:space:]]*//' | cut -c1-110)$extra" | tee -a "$R/logs/summary.txt"
}
: > "$R/logs/summary.txt"
run nuke "$NUKE" nuke-faulty be75e5ff30d50ed6b7ce3fff6839d9b490678d20
run nuke "$NUKE" nuke-fixed 47bc90620d18f48e54668c26a34d0d14d554777a
run kingfisher "$KF" kingfisher-faulty-default fcf02a9ab324e2a346aa5f82480d60e1c6a04448 -Xswiftc -DREPRO_FAULTY
run kingfisher "$KF" kingfisher-faulty-complete fcf02a9ab324e2a346aa5f82480d60e1c6a04448 -Xswiftc -DREPRO_FAULTY -Xswiftc -strict-concurrency=complete
run kingfisher "$KF" kingfisher-fixed-default 77173fa007500c701392d8376a5fa43a4aee9990
run kingfisher "$KF" kingfisher-fixed-complete 77173fa007500c701392d8376a5fa43a4aee9990 -Xswiftc -strict-concurrency=complete
run nio "$NIO" nio-faulty 5bf841dde54db41048f17a394061753d91fc889a
run nio "$NIO" nio-fixed d2feeaa3631561117aa5276a5166505fe5dcfab7
