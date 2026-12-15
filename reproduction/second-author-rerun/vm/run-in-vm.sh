#!/bin/bash
SH="/Volumes/My Shared Files/research"
git config --global --add safe.directory '*'
R="$HOME/rerun"; rm -rf "$R"
"$SH/repo/reproduction/second-author-rerun/rerun.sh" "$SH/src/nuke.git" "$SH/src/kingfisher.git" "$SH/src/nio.git" "$R"
rm -rf "$SH/out/rerun"; cp -R "$R/logs" "$SH/out/rerun"
echo VM-DONE
