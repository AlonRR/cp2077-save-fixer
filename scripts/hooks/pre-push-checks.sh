#!/usr/bin/env bash
# pre-push wrapper (installed by scripts/install-hooks.sh): runs the machine's secret gate, then the repo's checks.
# The gate is the hook that was in place before the install, kept beside this one as pre-push.gate. It gets the same
# arguments and the same stdin (the lines git feeds a pre-push hook) as if it were the hook itself; its verdict is never
# skipped or reordered out. The push goes ahead only when the gate AND the checks both pass.
here=$(cd "$(dirname "$0")" && pwd)
gate="$here/pre-push.gate"
stdin_copy=$(mktemp) || exit 1
trap 'rm -f "$stdin_copy"' EXIT
cat > "$stdin_copy"

status=0
if [ -e "$gate" ]; then
  "$gate" "$@" < "$stdin_copy"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "pre-push: the secret gate refused the push (exit $rc)" >&2
    status=$rc
  fi
else
  echo "pre-push: no pre-push.gate beside this hook; only the repo's checks run" >&2
fi

root=$(git rev-parse --show-toplevel 2>/dev/null)
if [ -n "$root" ] && [ -x "$root/scripts/check.sh" ]; then
  "$root/scripts/check.sh" || { echo "pre-push: the checks failed" >&2; [ "$status" -eq 0 ] && status=1; }
else
  echo "pre-push: no scripts/check.sh in this checkout; the repo's checks were not run" >&2
fi
exit "$status"
