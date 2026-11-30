"""Which nodes of a save hold a name, to find where a fault lives. Read only.

  python -m cp2077_save_fixer.locate SAVE NAME [NAME ...]

SAVE is a save folder or its sav.dat. Each NAME is looked for in the forms the game stores names in, as measured on
2.5 saves (30 Nov 2026):
- text: the name's own bytes (appearance and option names such as `fpp_body_color`);
- record: a game record's id, the CRC32 of its name and then its length, 5 bytes (`Items.money` in inventory items).
Only the innermost nodes holding a form are listed, with how often it occurs there. A name made of other bytes in
another form (a hashed name, say) is not found: absent here does not prove absent from the save.
"""

import argparse
import struct
import sys
import zlib
from typing import NamedTuple

from . import node_diff


class Hit(NamedTuple):
    form: str
    path: str
    count: int


def forms(name):
    b = name.encode()
    return {"text": b, "record": struct.pack("<IB", zlib.crc32(b), len(b))}


def find(raw, name):
    nodes = node_diff.node_bytes(raw)
    hits = []
    for form, needle in forms(name).items():
        inside = [p for p, data in nodes.items() if needle in data]
        for p in inside:
            if not any(q.startswith(p + "/") for q in inside):
                hits.append(Hit(form, p, nodes[p].count(needle)))
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser(prog="locate", description=__doc__.splitlines()[0])
    ap.add_argument("save", help="a save folder or its sav.dat")
    ap.add_argument("names", nargs="+", help="names to look for, e.g. Items.money")
    a = ap.parse_args(argv)
    raw = node_diff.read_save(a.save)
    for name in a.names:
        hits = find(raw, name)
        if not hits:
            print(f"{name}: not found")
        for h in hits:
            print(f"{name}: {h.form:6} {h.count:4}x  {h.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
