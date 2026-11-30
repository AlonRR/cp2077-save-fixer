"""Which of a save's nodes differ between saves, to see where a mod writes into a save. Read only.

  python -m cp2077_save_fixer.node_diff SAVE SAVE [SAVE ...]

Each SAVE is a save folder or its sav.dat. The first is the reference: every node whose bytes differ in any save is
listed with its size in each save (`-` when that save lacks it) and `*` where it differs from the first. A node is
named by its parents' names and its own, with `#k` for the k-th of same-named siblings. A parent's bytes hold its
children's, so a changed child shows its parents changed too.

Any two saves differ in some nodes (play time, position), so include a pair saved twice with nothing changed between
them: what differs there is noise, not the mod (`docs/research/controlled-tests.md`).
"""

import argparse
import sys
from pathlib import Path
from typing import NamedTuple

from . import save_reader as sr


class Row(NamedTuple):
    path: str
    sizes: list  # per save, None where the save lacks the node
    same: list  # per save, whether its bytes equal the first save's


def read_save(path):
    path = Path(path)
    return (path / "sav.dat" if path.is_dir() else path).read_bytes()


def node_bytes(raw):
    """{path: bytes} for every node of a sav.dat."""
    base, data = sr.decompress(raw)
    ns = sr.nodes(raw)
    parent = {}
    for n in ns:
        c = n["child"]
        while 0 <= c < len(ns) and c not in parent:
            parent[c] = n["id"]
            c = ns[c]["next"]
    paths, seen = {}, {}
    for n in ns:  # a parent always comes before its children in the table
        p = parent.get(n["id"])
        prefix = paths[p] + "/" if p is not None and p in paths else ""
        key = (p, n["name"])
        k = seen.get(key, 0)
        seen[key] = k + 1
        paths[n["id"]] = prefix + n["name"] + (f"#{k}" if k else "")
    return {paths[n["id"]]: data[n["offset"] - base : n["offset"] - base + n["size"]] for n in ns}


def diff(raws):
    maps = [node_bytes(r) for r in raws]
    order = list(maps[0])
    for m in maps[1:]:
        order += [p for p in m if p not in maps[0] and p not in order]
    rows = []
    for p in order:
        ref = maps[0].get(p)
        vals = [m.get(p) for m in maps]
        if all(v == ref for v in vals):
            continue
        rows.append(Row(p, [None if v is None else len(v) for v in vals], [v == ref for v in vals]))
    return rows


def innermost(rows):
    """The rows no other row lies inside: a parent's change is dropped when a child of it shows the change."""
    paths = [r.path for r in rows]
    return [r for r in rows if not any(p.startswith(r.path + "/") for p in paths)]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="node_diff", description=__doc__.splitlines()[0])
    ap.add_argument("saves", nargs="+", help="save folders or sav.dat files; the first is the reference")
    ap.add_argument("--innermost", action="store_true", help="list only the innermost differing nodes")
    a = ap.parse_args(argv)
    if len(a.saves) < 2:
        ap.error("give at least two saves")
    raws = [read_save(s) for s in a.saves]
    rows = diff(raws)
    if a.innermost:
        rows = innermost(rows)
    total = len({p for r in raws for p in node_bytes(r)})
    for k, s in enumerate(a.saves):
        print(f"  [{k}] {s}")
    for r in rows:
        cells = "  ".join(f"{'-' if z is None else z:>9}{' ' if s else '*'}" for z, s in zip(r.sizes, r.same, strict=True))
        print(f"{cells}  {r.path}")
    print(f"{len(rows)} of {total} nodes differ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
