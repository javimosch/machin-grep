#!/usr/bin/env bash
# Build machin-grep: compose the flags module + the app, then compile to native.
# Point at a local machin build with MACHIN=/path/to/machin ./build.sh
set -euo pipefail
MACHIN="${MACHIN:-machin}"
"$MACHIN" encode flags.src grep.src > grep.mfl
"$MACHIN" build grep.mfl -o machin-grep
echo "built ./machin-grep"
