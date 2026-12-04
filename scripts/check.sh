#!/usr/bin/env bash
# The repo's checks: ruff, then the full pytest suite. Each gate is judged by its own exit code (never through a pipe),
# both always run, and the script exits non-zero when either failed.
# pytest's --basetemp goes under $TMPDIR, or the repo's git-ignored work/ folder when TMPDIR is not set.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 2
base="${TMPDIR:-$root/work}/pytest-check"
mkdir -p "$base" || exit 2

fail=0
uv run ruff check . || { echo "check: ruff failed" >&2; fail=1; }
uv run pytest -q --basetemp="$base/run-$$" || { echo "check: pytest failed" >&2; fail=1; }
rm -rf "$base/run-$$"
[ "$fail" -eq 0 ] && echo "check: ruff and pytest passed"
exit "$fail"
