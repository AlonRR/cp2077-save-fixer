#!/usr/bin/env bash
# Make the repo's pre-push hook run the checks (scripts/check.sh) AND still run the pre-push hook already in place (the
# machine's secret gate). Idempotent. Run it once per clone; worktrees share the clone's hooks folder.
#
#   scripts/install-hooks.sh            install into this repo's hooks folder
#   scripts/install-hooks.sh <repo>     install into another repo (used by the test)
#
# With a secret-scan kit on this machine (git config hooks.secretScanDir), the hook IS the kit's current gate, and the checks run
# from its per-repo slot, hooks.extraprepush, once the gate has passed. The kit's own installer then keeps the gate current: a
# copy kept here went stale (29 Dec 2026).
#
# Without a kit, the wrapper is installed. An existing hook that is not ours is renamed to pre-push.gate (mode kept) and run by the wrapper with the same
# arguments and stdin. Nothing is ever deleted; a second pre-push.gate that differs is a refusal, not an overwrite.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/hooks/pre-push-checks.sh"
repo="${1:-.}"
hooks=$(git -C "$repo" rev-parse --path-format=absolute --git-path hooks)
mkdir -p "$hooks"
hook="$hooks/pre-push"
gate="$hooks/pre-push.gate"

kit=$(git -C "$repo" config --type=path --get hooks.secretScanDir || true)
if [ -n "$kit" ]; then
  kit_gate="$kit/hooks/pre-push"
  slot='bash scripts/check.sh'
  if [ ! -f "$kit_gate" ]; then
    echo "install-hooks: hooks.secretScanDir is set, but $kit_gate is missing" >&2
    exit 1
  fi
  if [ -e "$hook" ] && ! grep -qE "scripts/install-hooks.sh|secretScanDir" "$hook"; then
    echo "install-hooks: $hook is neither ours nor the kit's; resolve by hand" >&2
    exit 1
  fi
  now=$(git -C "$repo" config --get hooks.extraprepush || true)
  if [ -n "$now" ] && [ "$now" != "$slot" ]; then
    echo "install-hooks: hooks.extraprepush already runs something else ($now); resolve by hand" >&2
    exit 1
  fi
  git -C "$repo" config hooks.extraprepush "$slot"
  cp "$kit_gate" "$hook"
  chmod +x "$hook"
  [ ! -e "$gate" ] || echo "install-hooks: $gate is no longer used and can be deleted"
  echo "install-hooks: pre-push is the kit's gate, then the checks (hooks.extraprepush), in $hooks"
  exit 0
fi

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
