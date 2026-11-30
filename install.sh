#!/usr/bin/env bash
# Install agent skills from this collection.
#
#   ./install.sh                    -> ~/.agents/skills
#   ./install.sh ~/.claude/skills   -> Claude Code
#   ./install.sh --only discuss     -> one skill only
set -euo pipefail

TARGET="${HOME}/.agents/skills"
ONLY=""

while [ $# -gt 0 ]; do
  case "$1" in
    --only) ONLY="$2"; shift 2 ;;
    *) TARGET="$1"; shift ;;
  esac
done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$TARGET"
echo "target: $TARGET"

# skills.json is a flat list; parse name/repo pairs without extra dependencies
PAIRS="$(python3 -c '
import json,sys
data=json.load(open(sys.argv[1], encoding="utf-8"))
for s in data["skills"]:
    print(s["name"] + "\t" + s["repo"])
' "$ROOT/skills.json")"

while IFS="$(printf '\t')" read -r NAME REPO; do
  [ -z "$NAME" ] && continue
  [ -n "$ONLY" ] && [ "$NAME" != "$ONLY" ] && continue

  DEST="$TARGET/$NAME"
  if [ -d "$DEST/.git" ]; then
    echo "update $NAME"
    git -C "$DEST" pull --ff-only
  elif [ -e "$DEST" ]; then
    echo "skip $NAME - $DEST exists and is not a git checkout"
  else
    echo "clone $NAME"
    git clone --depth 1 "$REPO" "$DEST"
  fi
done <<< "$PAIRS"

echo "done."
