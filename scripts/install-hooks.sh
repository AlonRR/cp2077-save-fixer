#!/usr/bin/env bash
# Make the repo's pre-push hook run the checks (scripts/check.sh) AND still run the pre-push hook already in place (the
# machine's secret gate). Idempotent. Run it once per clone; worktrees share the clone's hooks folder.
#
#   scripts/install-hooks.sh            install into this repo's hooks folder
#   scripts/install-hooks.sh <repo>     install into another repo (used by the test)
#
# An existing hook that is not ours is renamed to pre-push.gate (mode kept) and run by the wrapper with the same
# arguments and stdin. Nothing is ever deleted; a second pre-push.gate that differs is a refusal, not an overwrite.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/hooks/pre-push-checks.sh"
repo="${1:-.}"
hooks=$(git -C "$repo" rev-parse --path-format=absolute --git-path hooks)
mkdir -p "$hooks"
hook="$hooks/pre-push"
gate="$hooks/pre-push.gate"

if [ -e "$hook" ] && ! cmp -s "$hook" "$src"; then
  if ! grep -q "scripts/install-hooks.sh" "$hook"; then
    if [ -e "$gate" ]; then
      echo "install-hooks: $gate already exists and $hook is not ours; resolve by hand" >&2
      exit 1
    fi
    mv "$hook" "$gate"
    echo "install-hooks: the existing pre-push is now pre-push.gate"
  fi
fi
cp "$src" "$hook"
chmod +x "$hook"
echo "install-hooks: pre-push runs the gate (if any) and the checks, in $hooks"
