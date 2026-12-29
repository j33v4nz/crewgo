#!/bin/sh
set -eu
src=$(CDPATH='' cd "$(dirname "$0")/skills/crewgo" && pwd -P)
test -r "$src/SKILL.md"
usage() {
  echo "Usage: sh install.sh [codex|claude|both]" >&2
  exit 2
}
[ "$#" -le 1 ] || usage
case "${1-both}" in
  codex) set -- "$HOME/.agents/skills" ;;
  claude) set -- "$HOME/.claude/skills" ;;
  both) set -- "$HOME/.agents/skills" "$HOME/.claude/skills" ;;
  *) usage ;;
esac
case "${HOME-}" in
  /*) ;;
  *) echo "Set HOME to an absolute directory before installing." >&2; exit 1 ;;
esac
for dir do
  dst=$dir/crewgo
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    if [ ! -L "$dst" ] || [ "$(readlink "$dst" || true)" != "$src" ]; then
      echo "Keeping existing $dst. Resolve the conflict before installing." >&2
      exit 1
    fi
  fi
done
for dir do
  mkdir -p "$dir"
  [ -L "$dir/crewgo" ] || ln -s "$src" "$dir/crewgo"
  cmp "$src/SKILL.md" "$dir/crewgo/SKILL.md"
  echo "Verified $dir/crewgo"
done
