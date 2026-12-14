#!/bin/sh
# SPDX-License-Identifier: MPL-2.0
# Install the Breakage agent skills for Claude Code and Codex.
#   ./install.sh            into this machine's user skills (~/.claude/skills, ~/.codex/skills)
#   ./install.sh DIR        into a project instead (DIR/.claude/skills, DIR/.agents/skills)
#   ./install.sh --force    replace skills that are already there (otherwise they are left alone)
set -e
here=$(cd "$(dirname "$0")" && pwd)
force=0; dest=""
for a in "$@"; do case "$a" in --force) force=1 ;; *) dest="$a" ;; esac; done
if [ -n "$dest" ]; then targets="$dest/.claude/skills $dest/.agents/skills"
else targets="$HOME/.claude/skills $HOME/.codex/skills"; fi
for t in $targets; do
  mkdir -p "$t"
  for s in "$here"/skills/*/; do
    n=$(basename "$s")
    if [ -e "$t/$n" ] && [ $force = 0 ]; then echo "kept    $t/$n (already there; --force replaces it)"; continue; fi
    rm -rf "$t/$n"; cp -R "$s" "$t/$n"; echo "copied  $t/$n"
  done
done
