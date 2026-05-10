#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
target="${1:-codex}"

case "$target" in
  codex)
    dest="$HOME/.codex/skills"
    ;;
  claude)
    dest="$HOME/.claude/skills"
    ;;
  *)
    dest="$target"
    ;;
esac

if [ -L "$dest" ]; then
  resolved="$(readlink "$dest")"
  case "$resolved" in
    "$repo"|"$repo"/*)
      echo "error: $dest is a symlink into this repo ($resolved)." >&2
      echo "Remove it and re-run so per-skill links do not write back into the repo." >&2
      exit 1
      ;;
  esac
fi

mkdir -p "$dest"

find "$repo/skills" -name SKILL.md -not -path '*/node_modules/*' -print0 |
while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  name="$(basename "$src")"
  link="$dest/$name"

  if [ -e "$link" ] && [ ! -L "$link" ]; then
    echo "error: $link already exists and is not a symlink." >&2
    exit 1
  fi

  ln -sfn "$src" "$link"
  echo "linked $name -> $src"
done
