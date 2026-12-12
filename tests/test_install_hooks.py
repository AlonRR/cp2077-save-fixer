"""scripts/install-hooks.sh: the pre-push wrapper runs the existing gate (same args, same stdin, its refusal still stops the
push) and the repo's checks. Built on a throwaway repo with a dummy gate; the live hooks are never touched."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GIT = shutil.which("git")


def _bash():
    if GIT:  # git's own bash first: on Windows a bare `bash` may be WSL's
        cand = Path(GIT).resolve().parent.parent / "bin" / "bash.exe"
        if cand.exists():
            return str(cand)
    return shutil.which("bash")


BASH = _bash()
# without git's own variables: run from a hook (a push from a worktree sets GIT_DIR), they would point every git
# call here at the repo being pushed instead of the throwaway one
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
pytestmark = pytest.mark.skipif(not GIT, reason="git is missing")


def sh(*args, cwd=None, stdin=None):
    return subprocess.run([BASH, *args], cwd=cwd, input=stdin, capture_output=True, text=True, check=False, env=ENV)


@pytest.fixture
def repo(tmp_path):
    if not BASH:
        pytest.skip("bash is missing")
    r = tmp_path / "r"
    subprocess.run([GIT, "init", "-q", str(r)], check=True, env=ENV)
    hooks = r / ".git" / "hooks"
    # a dummy gate: records its args and stdin, refuses when the stdin says so
    (hooks / "pre-push").write_text(
        '#!/usr/bin/env bash\necho "$@" > "$(dirname "$0")/gate.args"\ncat > "$(dirname "$0")/gate.stdin"\n'
        'grep -q refuse "$(dirname "$0")/gate.stdin" && exit 7\nexit 0\n',
        newline="\n",
    )
    (hooks / "pre-push").chmod(0o755)  # a real gate is executable; Linux refuses one that is not, Windows never checks
    scripts = r / "scripts"
    scripts.mkdir()
    (scripts / "check.sh").write_text("#!/usr/bin/env bash\ntouch \"$(dirname \"$0\")/ran\"\n[ -e \"$(dirname \"$0\")/fail\" ] && exit 1\nexit 0\n", newline="\n")
    (scripts / "check.sh").chmod(0o755)
    return r


def install(repo):
    return sh((ROOT / "scripts" / "install-hooks.sh").as_posix(), repo.as_posix())


def push(repo, stdin="refs/heads/main abc refs/heads/main def\n"):
    return sh((repo / ".git" / "hooks" / "pre-push").as_posix(), "origin", "git@example.test:x.git", cwd=repo, stdin=stdin)


def test_the_old_hook_becomes_the_gate_and_still_runs_with_args_and_stdin(repo):
    out = install(repo)
    assert out.returncode == 0, out.stderr
    hooks = repo / ".git" / "hooks"
    assert (hooks / "pre-push.gate").read_text().startswith("#!/usr/bin/env bash\necho")
    r = push(repo)
    assert r.returncode == 0, r.stderr
    assert (hooks / "gate.args").read_text().strip() == "origin git@example.test:x.git"
    assert (hooks / "gate.stdin").read_text() == "refs/heads/main abc refs/heads/main def\n"
    assert (repo / "scripts" / "ran").exists()


def test_a_gate_refusal_still_refuses_and_keeps_its_exit_code(repo):
    install(repo)
    r = push(repo, stdin="refs/heads/main refuse refs/heads/main def\n")
    assert r.returncode == 7
    assert "secret gate refused" in r.stderr


def test_a_failing_check_refuses_though_the_gate_passes(repo):
    install(repo)
    (repo / "scripts" / "fail").write_text("")
    r = push(repo)
    assert r.returncode == 1
    assert "checks failed" in r.stderr


def test_install_twice_changes_nothing(repo):
    install(repo)
    hooks = repo / ".git" / "hooks"
    before = {p.name: p.read_bytes() for p in hooks.iterdir() if p.is_file()}
    again = install(repo)
    assert again.returncode == 0, again.stderr
    assert {p.name: p.read_bytes() for p in hooks.iterdir() if p.is_file()} == before


def test_a_second_unrelated_gate_is_not_overwritten(repo):
    install(repo)
    hooks = repo / ".git" / "hooks"
    (hooks / "pre-push").write_text("#!/bin/sh\nexit 0\n", newline="\n")  # someone replaced our hook with another
    r = install(repo)
    assert r.returncode == 1
    assert (hooks / "pre-push.gate").read_text().startswith("#!/usr/bin/env bash\necho")
