#!/bin/bash
# Replay of flutter/packages #13037 (StoreKit 2 finish never completes for an already-finished consumable).
# Uses the PR's own test. Variants: faulty parent, repair, and a later upstream main revision.
# Raw logs contain the build environment. Publish only after sanitize_logs.py (see README).
# Usage: run.sh <flutter-packages clone> <work dir> <simulator udid> <upstream main sha>
set -uo pipefail
SRC="$1"; R="$2"; SIM="$3"; MAIN="$4"
FAULTY=5d34573522585a8024acbe49835bacfeca19eea1
FIXED=d0bf9548f414f10cbbad4a931840bcff9f749e88
P=packages/in_app_purchase/in_app_purchase_storekit
T=$P/example/shared/RunnerTests/InAppPurchaseStoreKit2PluginTests.swift
TEST=RunnerTests/InAppPurchase2PluginTests/testFinishTransactionSucceedsWhenAlreadyFinished
RUNS=${RUNS:-5}
mkdir -p "$R/logs" "$R/faulty" "$R/fixed" "$R/main"
{ echo "date: $(date -u +%FT%TZ)"; sw_vers; xcodebuild -version; flutter --version | head -3; swift --version 2>&1 | head -1
  xcrun simctl list devices | grep "$SIM"; xcrun simctl list runtimes | grep -iE "iOS (26|27)"
  echo "faulty=$FAULTY"; echo "fixed=$FIXED"; echo "main=$MAIN"; } > "$R/logs/environment.txt" 2>&1
git -C "$SRC" archive $FAULTY $P | tar -x -C "$R/faulty"
git -C "$SRC" archive $FIXED  $P | tar -x -C "$R/fixed"
git -C "$SRC" archive $MAIN   $P | tar -x -C "$R/main"
# Faulty tree: the PR's test with its 'try await' kept so it compiles against the throwing fetchTransaction.
sed 's/let transaction = await plugin.fetchTransaction(/let transaction = try await plugin.fetchTransaction(/' "$R/fixed/$T" > "$R/faulty/$T"
: > "$R/summary.txt"
for v in faulty fixed main; do
  E="$R/$v/$P/example"
  (cd "$E" && flutter pub get && flutter build ios --config-only --no-codesign) > "$R/logs/setup-$v.log" 2>&1
  for i in $(seq 1 $RUNS); do
    s=$(date +%s)
    (cd "$E/ios" && xcodebuild test -workspace Runner.xcworkspace -scheme Runner \
      -destination "platform=iOS Simulator,id=$SIM" -derivedDataPath "$R/dd-$v" \
      -only-testing:$TEST CODE_SIGNING_ALLOWED=NO) > "$R/logs/run-$v-$i.log" 2>&1
    rc=$?
    res=$(grep -E "Test Case .*(passed|failed)" "$R/logs/run-$v-$i.log" | tail -1 | sed -E 's/.*(passed|failed) \((.*) seconds\).*/\1 \2s/')
    echo "$v $i: exit=$rc ${res:-no-result} wall=$(( $(date +%s)-s ))s" | tee -a "$R/summary.txt"
  done
done
